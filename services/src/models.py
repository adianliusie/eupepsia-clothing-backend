"""MongoEngine documents. Collections: users, orders, items and dispatches."""

from datetime import UTC, datetime

from mongoengine import (
    DateTimeField,
    Document,
    FloatField,
    IntField,
    ObjectIdField,
    StringField,
)
from mongoengine.connection import get_db

from src.catalogue import PRODUCTS, STATUS_RANK, DispatchKind, Status


def now() -> datetime:
    return datetime.now(UTC)


CI = {"locale": "en", "strength": 2}


def next_seq(counter: str) -> int:
    """Next number of a named sequence. Atomic via the counters collection."""
    doc = get_db()["counters"].find_one_and_update({"_id": counter}, {"$inc": {"seq": 1}}, upsert=True, return_document=True)
    return doc["seq"]


def monthly_number(prefix: str, counter: str) -> str:
    """PREFIX-YYMM-NNN; the sequence resets each month."""
    key = now().strftime("%y%m")
    return f"{prefix}-{key}-{next_seq(f'{counter}-{key}'):03d}"


class User(Document):
    # Case-insensitive collation: "ada lovelace" and "Ada Lovelace" are one user.
    meta = {
        "collection": "users",
        "indexes": [{"fields": ["first_name", "last_name"], "unique": True, "collation": CI}],
    }

    first_name = StringField(required=True)
    last_name = StringField(required=True)
    created_at = DateTimeField(default=now)
    # later: email, password_hash, role ...

    @classmethod
    def find_or_create(cls, first_name: str, last_name: str) -> "User":
        first, last = first_name.strip(), last_name.strip()
        user = cls.objects(first_name=first, last_name=last).collation(CI).first()
        if user:
            return user
        return cls(first_name=first, last_name=last).save()

    def to_json(self) -> dict:
        return {"id": str(self.id), "first_name": self.first_name, "last_name": self.last_name}


class Item(Document):
    """One physical garment, from ordered (or made for stock) to delivered. In stock = ready."""

    meta = {
        "collection": "items",
        "indexes": ["status", "order_id", "customer_id", "dispatch_id", ("style", "colour", "size"), "-created_at"],
    }

    style = StringField(required=True)       # Style value, e.g. HBS-WL-C31
    colour = StringField(required=True)      # mill code
    size = StringField(required=True)
    knit = StringField()                     # Knit value; unset on items made before knits existed
    unit_price = FloatField(required=True)   # snapshotted from PRODUCTS at creation
    status = StringField(required=True, choices=[s.value for s in Status], default=Status.ORDERED.value)
    customer_id = ObjectIdField()            # unset = free stock
    order_id = ObjectIdField()
    dispatch_id = ObjectIdField()            # the dispatch sheet it is listed on, if any
    batch = StringField()                    # STK-YYMM-NNN: free stock added together
    note = StringField()
    created_at = DateTimeField(default=now)
    updated_at = DateTimeField(default=now)

    def save(self, *args, **kwargs):
        self.updated_at = now()
        return super().save(*args, **kwargs)

    @staticmethod
    def next_batch() -> str:
        return monthly_number("STK", "stock")

    @classmethod
    def from_lines(cls, lines, **fields) -> list["Item"]:
        """One unsaved Item per piece: a line with quantity 3 becomes three items."""
        return [
            cls(style=l.style.value, colour=l.colour, size=l.size.value, knit=l.knit.value,
                unit_price=PRODUCTS[l.style]["price"],
                note=(l.note or "").strip() or None, **fields)
            for l in lines
            for _ in range(l.quantity)
        ]

    def to_json(self) -> dict:
        return {
            "id": str(self.id), "style": self.style, "colour": self.colour, "size": self.size, "knit": self.knit,
            "unit_price": self.unit_price, "status": self.status, "note": self.note,
            "dispatch_id": str(self.dispatch_id) if self.dispatch_id else None, "batch": self.batch,
            "created_at": self.created_at.isoformat(), "updated_at": self.updated_at.isoformat(),
        }


class Order(Document):
    """The wrapper for items ordered together. `status` and `total` are rolled up from its items
    (see rollup) and stored so GET /orders can filter and sort in Mongo."""

    meta = {
        "collection": "orders",
        "indexes": [{"fields": ["order_number"], "unique": True}, "status", "-created_at"],
    }

    order_number = StringField(required=True)
    customer_id = ObjectIdField(required=True)
    status = StringField(required=True, choices=[s.value for s in Status], default=Status.ORDERED.value)
    status_rank = IntField()                 # workflow position of `status`, for sorting
    total = FloatField(required=True, default=0)
    notes = StringField()
    created_at = DateTimeField(default=now)
    updated_at = DateTimeField(default=now)

    def save(self, *args, **kwargs):
        self.updated_at = now()
        self.status_rank = STATUS_RANK[self.status]
        return super().save(*args, **kwargs)

    def rollup(self, items: list[Item]) -> "Order":
        """The order is as far along as its least advanced item; cancelled items don't count unless all are."""
        live = [i for i in items if i.status != Status.CANCELLED.value] or items
        self.status = min((i.status for i in live), key=STATUS_RANK.get)
        self.total = sum(i.unit_price for i in live)
        return self.save()

    @classmethod
    def rollup_for(cls, items: list[Item]) -> None:
        """Roll up every order these items belong to, after their statuses changed."""
        for order in cls.objects(id__in={i.order_id for i in items if i.order_id}):
            order.rollup(list(Item.objects(order_id=order.id)))

    @staticmethod
    def next_order_number() -> str:
        return monthly_number("EUP", "orders")

    @classmethod
    def place(cls, customer: "User", lines, notes: str | None = None, **item_fields) -> tuple["Order", list[Item]]:
        """A new order for `customer`: one item per piece in `lines`, then its status and total rolled up."""
        order = cls(order_number=cls.next_order_number(), customer_id=customer.id, notes=notes).save()
        items = Item.from_lines(lines, order_id=order.id, customer_id=customer.id, **item_fields)
        Item.objects.insert(items)
        return order.rollup(items), items

    def to_json(self, customer: User | None, items: list[Item]) -> dict:
        return {
            "id": str(self.id),
            "order_number": self.order_number,
            "customer": customer.to_json() if customer else {"id": str(self.customer_id)},
            "status": self.status,
            "items": [i.to_json() for i in items],
            "total": self.total,
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class Dispatch(Document):
    """A sheet of ready items sent out together. Items point at it (Item.dispatch_id) and stay ready
    until the drop-off is confirmed, which sets `delivered_at`."""

    meta = {"collection": "dispatches", "indexes": [{"fields": ["reference"], "unique": True}, "-created_at"]}

    reference = StringField(required=True)
    kind = StringField(required=True, choices=[k.value for k in DispatchKind])
    note = StringField()
    created_at = DateTimeField(default=now)
    delivered_at = DateTimeField()

    @staticmethod
    def next_reference(kind: DispatchKind) -> str:
        """C00012 / S00013: one sequence for both kinds, continuing the spreadsheets (last was 00011)."""
        return f"{kind.value[0].upper()}{next_seq('dispatches') + 11:05d}"

    def to_json(self, items: list[dict]) -> dict:
        return {
            "id": str(self.id), "reference": self.reference, "kind": self.kind, "note": self.note, "items": items,
            "created_at": self.created_at.isoformat(),
            "delivered_at": self.delivered_at.isoformat() if self.delivered_at else None,
        }
