"""Items across all orders and stock. The Stock page is GET /items (status defaults to ready)."""

from aws_lambda_powertools.event_handler.api_gateway import Router
from bson import ObjectId
from bson.errors import InvalidId

from src.catalogue import PRODUCTS, Status, styles_matching
from src.models import Item, Order, User
from src.schema import AddStockIn, UpdateItemsIn
from src.utils.responses import error, success

router = Router()

MAX_ITEMS = 1000


def items_json(items: list[Item]) -> list[dict]:
    """Items with who they are for and the order they came in on."""
    customers = {u.id: u.to_json() for u in User.objects(id__in=[i.customer_id for i in items if i.customer_id])}
    orders = {o.id: {"id": str(o.id), "order_number": o.order_number}
              for o in Order.objects(id__in=[i.order_id for i in items if i.order_id]).only("order_number")}
    return [{**i.to_json(), "customer": customers.get(i.customer_id), "order": orders.get(i.order_id)} for i in items]


@router.post("")
def add_stock(body: AddStockIn):
    """Finished pieces; they start ready. Lines tagged with a customer become one order per customer;
    the untagged ones are free stock sharing one batch number."""
    by_customer: dict[str, list] = {}
    for line in body.items:
        key = f"{line.first_name} {line.last_name}".lower() if line.first_name else ""
        by_customer.setdefault(key, []).append(line)

    created = []
    if free := by_customer.pop("", None):
        items = Item.from_lines(free, status=Status.READY.value, batch=Item.next_batch())
        Item.objects.insert(items)
        created += items
    for lines in by_customer.values():
        customer = User.find_or_create(lines[0].first_name, lines[0].last_name)
        _, items = Order.place(customer, lines, status=Status.READY.value)
        created += items
    return success(201, items_json(created))


@router.get("")
def list_items():
    """All params optional and ANDed. Returns the newest 1000 matches and the full count.

    status=ready (default) | csv | all     free=true (no customer)   undispatched=true (on no dispatch)
    type=Cardigan   fabric=wool   style=HBS-WL-C31[,HBS-CT-C31]   colour=029278   size=M
    customer_id=<id>   order_id=<id>
    """
    p = router.current_event.query_string_parameters or {}
    query: dict = {}

    status = p.get("status", Status.READY.value)
    if status != "all":
        wanted = [s for s in status.split(",") if s]
        if bad := [s for s in wanted if s not in {x.value for x in Status}]:
            return error(400, f"Unknown status '{bad[0]}'")
        query["status__in"] = wanted

    if codes := [s for s in p.get("style", "").split(",") if s]:
        if bad := [s for s in codes if s not in {s.value for s in PRODUCTS}]:
            return error(400, f"Unknown style '{bad[0]}'")
        query["style__in"] = codes
    elif p.get("type") or p.get("fabric"):
        query["style__in"] = styles_matching(p.get("type"), p.get("fabric"))
    for key in ("colour", "size"):
        if val := p.get(key):
            query[key] = val
    try:
        for key in ("customer_id", "order_id"):
            if val := p.get(key):
                query[key] = ObjectId(val)
    except InvalidId:
        return error(400, "Invalid customer_id or order_id")
    for flag, field in (("free", "customer_id"), ("undispatched", "dispatch_id")):
        if p.get(flag) == "true":
            query[field] = None

    qs = Item.objects(**query)
    return success(200, {"items": items_json(list(qs.order_by("-created_at", "-id").limit(MAX_ITEMS))), "total": qs.count()})


@router.patch("")
def update_items(body: UpdateItemsIn):
    try:
        ids = {ObjectId(i) for i in body.ids}
    except InvalidId:
        return error(400, "Invalid item id")
    items = list(Item.objects(id__in=ids))
    if len(items) != len(ids):
        return error(404, "Item not found")

    for item in items:
        if body.status:
            item.status = body.status.value
        if "note" in body.model_fields_set:
            item.note = (body.note or "").strip() or None
        item.save()
    Order.rollup_for(items)
    return success(200, items_json(items))
