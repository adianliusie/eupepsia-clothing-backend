# Eupepsia orders backend

Internal order-tracking API. Python 3.12 on AWS Lambda via SAM, MongoDB Atlas via MongoEngine.

## Setup

```bash
conda activate eupepsia                       # python 3.12 env with deps installed
cp .env.example .env                          # then fill in MONGODB_URI
```

## Run locally

Needs Docker running.

```bash
make layer        # once, and again whenever requirements.txt changes
make up           # http://localhost:8001
```

## Deploy

```bash
make layer
sam deploy --config-env dev --profile happyblacksheep \
  --parameter-overrides "MongoDbUri=<atlas uri> DbName=eupepsia-dev"
```

Dev API: https://4uqxfo1oof.execute-api.us-east-1.amazonaws.com/Prod (stack `eupepsia-orders-dev`, us-east-1).

## Endpoints

| Method | Path | Body |
|---|---|---|
| GET | `/catalogue` | – (products, colours, sizes, statuses for the form) |
| POST | `/orders` | `{first_name, last_name, items: [{style, colour, size, knit?, quantity, note?}], notes?}`. Creates one item per piece. |
| GET | `/orders` | query, all optional: `status` (csv, default `ordered`, or `all`), `q` (name or order no.), `customer_id`, `order_number` (prefix), `type`, `fabric`, `style` (csv), `colour`, `size`, `from`/`to` (YYYY-MM-DD), `sort` (`-created_at`, `order_number`, `total`, `status`), `page`, `page_size` (≤200). Returns `{items, page, page_size, total}`. Item filters must all match the same item. |
| GET | `/orders/{id}` | – |
| PATCH | `/orders/{id}/status` | `{status}`. Moves every item in the order that isn't cancelled. |
| POST | `/items` | `{items: [{style, colour, size, knit?, quantity, note?}]}`. Finished stock with no customer: created `ready`. |
| GET | `/items` | query, all optional: `status` (csv, default `ready` = in stock, or `all`), `free=true`, `undispatched=true`, `type`, `fabric`, `style` (csv), `colour`, `size`, `customer_id`, `order_id`. Returns `{items, total}`, newest 1000. |
| PATCH | `/items` | `{ids, status?, note?}`. Updates those items and rolls up their orders. |
| POST | `/dispatches` | `{kind: consignment or sale, item_ids, note?}`. Lists ready items on a new sheet (reference `C000NN` / `S000NN`); their status doesn't change. |
| GET | `/dispatches` | –. The newest 100, each with its items. |
| POST | `/dispatches/{id}/deliver` | –. Confirms the drop-off: the sheet's ready items become delivered. |
| DELETE | `/dispatches/{id}` | –. Only before delivery; frees its items. |
| GET | `/users` | – |

An item is one physical garment; an order's status and total are rolled up from its items (the least advanced item that isn't cancelled). Statuses: `ordered` (not yet made), `ready` (made, in the warehouse), `delivered`, `cancelled`.

Responses are `{success, message, data}`.
