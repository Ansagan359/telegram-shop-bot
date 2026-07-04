# Telegram Shop Bot

A clean **Telegram storefront** built with [aiogram 3](https://docs.aiogram.dev/):
browse a catalog, add items to a cart, and place an order — the owner gets a
formatted notification for every sale. A solid starting point for small shops
that sell straight from Telegram.

![Python](https://img.shields.io/badge/Python-3.11+-141417?style=flat-square&logo=python&logoColor=6e56f7)
![aiogram 3](https://img.shields.io/badge/aiogram-3-141417?style=flat-square&logo=telegram&logoColor=6e56f7)
![Docker](https://img.shields.io/badge/Docker-ready-141417?style=flat-square&logo=docker&logoColor=6e56f7)
![License MIT](https://img.shields.io/badge/license-MIT-141417?style=flat-square)

## Features

- **Inline catalog** — one tap to view a product's details and price
- **Cart** — add / remove items, live totals, clear in one tap
- **Checkout flow** — collects name, phone and address via an FSM conversation
- **Order notifications** — the admin receives a formatted order the moment it's placed
- **Configurable** — shop name and currency from environment variables
- **Swappable data layer** — the catalog and cart hide behind small modules, so moving to a database is a local change
- **Docker-ready** — `Dockerfile` + `docker-compose.yml` included

## Quick start

```bash
# 1. install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. configure
cp .env.example .env
#   edit .env — set BOT_TOKEN (from @BotFather) and your ADMIN_ID

# 3. run
python -m bot
```

Or with Docker:

```bash
cp .env.example .env   # fill it in
docker compose up --build
```

## How to find your admin ID

Message [@userinfobot](https://t.me/userinfobot) on Telegram — it replies with
your numeric user id. Put that in `ADMIN_ID` to receive orders.

## Project layout

```
telegram-shop-bot/
├── bot/
│   ├── __main__.py      # entry point, dispatcher wiring
│   ├── config.py        # typed settings (pydantic-settings)
│   ├── catalog.py       # products (swap for a DB later)
│   ├── cart.py          # per-user cart store
│   ├── keyboards.py     # inline keyboards
│   └── handlers/
│       ├── shop.py      # catalog + cart
│       └── checkout.py  # order FSM + admin notify
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── pyproject.toml
```

## Notes

The catalog and carts are kept in memory to stay dependency-free. For
production, back `cart.py` with Redis and `catalog.py` with your database —
the handler code doesn't change, since it only talks to those modules'
functions.

## License

MIT — see [LICENSE](LICENSE).
