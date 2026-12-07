"""Dispatches: a saved sheet of ready items to send out together.
Creating one only lists the items; they become delivered when the drop-off is confirmed."""

from aws_lambda_powertools.event_handler.api_gateway import Router
from bson import ObjectId
from bson.errors import InvalidId

from src.catalogue import Status
from src.models import Dispatch, Item, Order, now
from src.routers.items import items_json
from src.schema import CreateDispatchIn
from src.utils.responses import error, success

router = Router()


def _json(dispatches: list[Dispatch]) -> list[dict]:
    items: dict = {}
    for i in items_json(list(Item.objects(dispatch_id__in=[d.id for d in dispatches]).order_by("style", "colour", "size"))):
        items.setdefault(i["dispatch_id"], []).append(i)
    return [d.to_json(items.get(str(d.id), [])) for d in dispatches]


def _find(dispatch_id: str) -> Dispatch | None:
    try:
        return Dispatch.objects(id=ObjectId(dispatch_id)).first()
    except InvalidId:
        return None


@router.post("")
def create_dispatch(body: CreateDispatchIn):
    try:
        ids = {ObjectId(i) for i in body.item_ids}
    except InvalidId:
        return error(400, "Invalid item id")
    items = list(Item.objects(id__in=ids))
    if len(items) != len(ids):
        return error(404, "Item not found")
    if any(i.status != Status.READY.value or i.dispatch_id for i in items):
        return error(400, "Only ready items that aren't on another dispatch can be added")

    dispatch = Dispatch(reference=Dispatch.next_reference(body.kind), kind=body.kind.value,
                        note=(body.note or "").strip() or None).save()
    Item.objects(id__in=ids).update(dispatch_id=dispatch.id)
    return success(201, _json([dispatch])[0])


@router.get("")
def list_dispatches():
    """The newest 100, each with its items."""
    return success(200, _json(list(Dispatch.objects.order_by("-created_at").limit(100))))


@router.post("/<dispatch_id>/deliver")
def deliver(dispatch_id: str):
    """Confirm the drop-off: every item on the sheet that is still ready becomes delivered."""
    dispatch = _find(dispatch_id)
    if not dispatch:
        return error(404, "Dispatch not found")
    items = list(Item.objects(dispatch_id=dispatch.id, status=Status.READY.value))
    for item in items:
        item.status = Status.DELIVERED.value
        item.save()
    Order.rollup_for(items)
    dispatch.delivered_at = dispatch.delivered_at or now()
    dispatch.save()
    return success(200, _json([dispatch])[0])


@router.delete("/<dispatch_id>")
def delete_dispatch(dispatch_id: str):
    """Discard a sheet that hasn't been delivered; its items go back to plain stock."""
    dispatch = _find(dispatch_id)
    if not dispatch:
        return error(404, "Dispatch not found")
    if dispatch.delivered_at:
        return error(400, "A delivered dispatch can't be deleted")
    Item.objects(dispatch_id=dispatch.id).update(unset__dispatch_id=1)
    dispatch.delete()
    return success(200)
