import re
from datetime import datetime

from aws_lambda_powertools.event_handler.api_gateway import Router
from bson import ObjectId
from bson.errors import InvalidId
from mongoengine.queryset.visitor import Q

from src.catalogue import PRODUCTS, Status, styles_matching
from src.models import Item, Order, User
from src.schema import CreateOrderIn, UpdateStatusIn
from src.utils.responses import error, success

router = Router()

SORTS = {"created_at", "order_number", "total", "status"}
MAX_PAGE_SIZE = 200


def _orders_json(orders: list[Order]) -> list[dict]:
    ids = [o.id for o in orders]
    customers = {u.id: u for u in User.objects(id__in=[o.customer_id for o in orders])}
    items: dict = {}
    for i in Item.objects(order_id__in=ids).order_by("id"):
        items.setdefault(i.order_id, []).append(i)
    return [o.to_json(customers.get(o.customer_id), items.get(o.id, [])) for o in orders]


@router.post("")
def create_order(body: CreateOrderIn):
    customer = User.find_or_create(body.first_name, body.last_name)
    order = Order(order_number=Order.next_order_number(), customer_id=customer.id, notes=body.notes).save()
    items = Item.from_lines(body.items, order_id=order.id, customer_id=customer.id)
    Item.objects.insert(items)
    return success(201, order.rollup(items).to_json(customer, items))


@router.get("")
def list_orders():
    """Query orders. All params optional and ANDed.

    status=ordered (default) | csv | all     q=<name or order number>
    customer_id=<id>   order_number=<prefix>        type=Cardigan   fabric=wool
    style=HBS-WL-C31[,HBS-CT-C31]   colour=029278   size=M       from=2026-10-01  to=2026-10-31
    (type/fabric/style/colour/size must all match the same item)
    sort=-created_at (created_at|order_number|total|status, leading - = desc; status sorts in workflow order)
    page=1  page_size=50 (max 200)
    """
    p = router.current_event.query_string_parameters or {}

    # --- status
    status = p.get("status", Status.ORDERED.value)
    if status == "all":
        query = Q()
    else:
        wanted = [s for s in status.split(",") if s]
        bad = [s for s in wanted if s not in {x.value for x in Status}]
        if bad:
            return error(400, f"Unknown status '{bad[0]}'")
        query = Q(status__in=wanted)

    # --- customer / order number / free text
    if cid := p.get("customer_id"):
        try:
            query &= Q(customer_id=ObjectId(cid))
        except InvalidId:
            return error(400, "Invalid customer_id")
    if prefix := p.get("order_number"):
        query &= Q(order_number__istartswith=prefix)
    if q := p.get("q", "").strip():
        rx = re.compile(re.escape(q), re.IGNORECASE)
        users = User.objects(Q(first_name=rx) | Q(last_name=rx)).only("id")
        ids = [u.id for u in users]
        # whole-name search: "ada love"
        parts = q.split()
        if len(parts) >= 2:
            fr, lr = re.compile(re.escape(parts[0]), re.I), re.compile(re.escape(" ".join(parts[1:])), re.I)
            ids += [u.id for u in User.objects(first_name=fr, last_name=lr).only("id")]
        query &= Q(order_number__icontains=q) | Q(customer_id__in=ids)

    # --- items: style / type / fabric / colour / size, all on the same item
    item: dict = {}
    if codes := [s for s in p.get("style", "").split(",") if s]:
        if bad := [s for s in codes if s not in {s.value for s in PRODUCTS}]:
            return error(400, f"Unknown style '{bad[0]}'")
        item["style__in"] = codes
    elif p.get("type") or p.get("fabric"):
        item["style__in"] = styles_matching(p.get("type"), p.get("fabric"))
    if colour := p.get("colour"):
        item["colour"] = colour
    if size := p.get("size"):
        item["size"] = size
    if item:
        query &= Q(id__in=Item.objects(order_id__ne=None, **item).distinct("order_id"))

    # --- date range
    for key, op in (("from", "created_at__gte"), ("to", "created_at__lte")):
        if val := p.get(key):
            try:
                query &= Q(**{op: datetime.fromisoformat(val)})
            except ValueError:
                return error(400, f"Invalid {key} date, use YYYY-MM-DD")

    # --- sort + page
    sort = p.get("sort", "-created_at")
    if sort.lstrip("-") not in SORTS:
        return error(400, f"Unknown sort '{sort}'")
    try:
        page = max(1, int(p.get("page", 1)))
        page_size = min(MAX_PAGE_SIZE, max(1, int(p.get("page_size", 50))))
    except ValueError:
        return error(400, "page and page_size must be integers")

    # Status sorts in workflow order, not alphabetically.
    order_field = sort.replace("status", "status_rank")

    qs = Order.objects(query)
    total = qs.count()
    orders = list(qs.order_by(order_field, "-_id").skip((page - 1) * page_size).limit(page_size))
    return success(200, {
        "items": _orders_json(orders),
        "page": page,
        "page_size": page_size,
        "total": total,
    })


@router.get("/<order_id>")
def get_order(order_id: str):
    order = _find(order_id)
    if not order:
        return error(404, "Order not found")
    return success(200, _orders_json([order])[0])


@router.patch("/<order_id>/status")
def update_status(order_id: str, body: UpdateStatusIn):
    """Moves every item in the order that isn't cancelled (all of them if all are)."""
    order = _find(order_id)
    if not order:
        return error(404, "Order not found")
    items = list(Item.objects(order_id=order.id).order_by("id"))
    for i in [i for i in items if i.status != Status.CANCELLED.value] or items:
        i.status = body.status.value
        i.save()
    order.rollup(items)
    return success(200, _orders_json([order])[0])


def _find(order_id: str) -> Order | None:
    try:
        return Order.objects(id=ObjectId(order_id)).first()
    except InvalidId:
        return None
