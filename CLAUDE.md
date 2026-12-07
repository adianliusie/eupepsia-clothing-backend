# CLAUDE.md

Internal order-tracking API for Eupepsia (Happy Black Sheep). Python 3.12, AWS Lambda via SAM, MongoDB Atlas.

- `conda activate eupepsia` before running Python.
- Entry: `services/src/app.py` (Powertools `APIGatewayRestResolver`). Routers in `routers/`, MongoEngine docs in `models.py`, request bodies in `schema.py`.
- `catalogue.py` holds styles, prices, sizes, colours and knits. It mirrors `../hbs-brain/catalogue/catalogue.md` (currently the 18 Nov 2026 line sheet): update the brain first, then this. `LEGACY_STYLES` maps retired codes to new ones. Items snapshot `unit_price` at creation, so changing prices never rewrites history.
- Collections: `users` (first/last name only, unique with a case-insensitive collation; accounts later), `items` (one document per physical garment, ordered or made for stock; `customer_id`/`order_id` unset = free stock), `orders` (the wrapper for items ordered together; `status` and `total` are rolled up from its items by `Order.rollup`), `dispatches` (a saved sheet of ready items sent out together; items point at it with `dispatch_id` and only become delivered when the dispatch is marked delivered), `counters` (per-month order-number sequence, and the dispatch reference sequence).
- One status set for items and orders: ordered (not yet made) → ready (made, in the warehouse) → delivered, or cancelled. In stock = `ready`. Whatever changes item statuses must call `Order.rollup`.
- `GET /orders` is the admin query: filters, sort, offset paging, all done in Mongo (see README). `GET /items` is the Stock page's query; `POST /items` adds finished stock.
- No auth yet. CORS is wildcard.
- Only env vars: `MONGODB_URI`, `DB_NAME`. Deploy with the `happyblacksheep` AWS profile (us-east-1). Dev API: https://4uqxfo1oof.execute-api.us-east-1.amazonaws.com/Prod Never use credentials or services from other repos.
