"""Handler routers, aggregated for a single include in the dispatcher."""

from aiogram import Router

from . import checkout, shop


def get_router() -> Router:
    router = Router(name="root")
    router.include_router(shop.router)
    router.include_router(checkout.router)
    return router
