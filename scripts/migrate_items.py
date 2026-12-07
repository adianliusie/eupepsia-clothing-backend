"""One-off: move each order's embedded item lines into the `items` collection, one document per garment
(a line with quantity 3 becomes three), renaming retired style codes, setting their knit and mapping the old statuses to ordered / ready / delivered / cancelled.

Safe to re-run: only orders that still embed items are touched. Deploy the API right after --apply;
the old code needs the embedded lines and the new code rejects them.

    python3 scripts/migrate_items.py           # dry run: prints what would be written
    python3 scripts/migrate_items.py --apply
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "services"))
from src.catalogue import COLOURS, LEGACY_STYLES, PRODUCTS, STATUS_RANK, Style  # noqa: E402  (after the path setup)

load_dotenv(root / ".env")
db_name = os.environ.get("DB_NAME", "eupepsia-dev")
db = MongoClient(os.environ["MONGODB_URI"])[db_name]
apply = "--apply" in sys.argv
STATUS = {"pending": "ordered", "processing": "ordered", "complete": "ready", "delivered": "delivered", "cancelled": "cancelled"}

orders = list(db.orders.find({"items": {"$exists": True}}))
print(f"db={db_name}  orders to migrate={len(orders)}")
for order in orders:
    status = STATUS[order["status"]]
    items = []
    for line in order["items"]:
        style, knit = LEGACY_STYLES.get(line["style"], (line["style"], None))
        product = PRODUCTS.get(Style(style)) if style in Style._value2member_map_ else None
        if not product:
            sys.exit(f"{order['order_number']}: unknown style {style}; add it to LEGACY_STYLES first")
        if line["colour"] not in {c.value for c in COLOURS[product["fabric"]]}:
            print(f"  ! {order['order_number']}: colour {line['colour']} is no longer in the catalogue (kept as is)")
        knit = knit or (product["knits"][0].value if len(product["knits"]) == 1 else None)
        items += [
            {"style": style, "colour": line["colour"], "size": line["size"], "knit": knit,
             "unit_price": line["unit_price"], "status": status, "customer_id": order["customer_id"],
             "order_id": order["_id"], "note": line.get("note"),
             "created_at": order["created_at"], "updated_at": order["updated_at"]}
            for _ in range(line["quantity"])
        ]
    print(f"  {order['order_number']} ({order['status']} -> {status}): {len(items)} items")
    for i in items:
        print(f"    {i['style']} {i['colour']} {i['size']} {i['knit']} ${i['unit_price']:g}")
    if apply:
        db["items"].insert_many(items)
        db.orders.update_one({"_id": order["_id"]}, {"$unset": {"items": ""}, "$set": {"status": status, "status_rank": STATUS_RANK[status]}})

print("Migrated." if apply else "Dry run. Re-run with --apply to write.")
