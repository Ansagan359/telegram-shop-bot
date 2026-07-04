"""Catalog browsing and cart management."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from .. import cart
from ..catalog import all_products, get_product
from ..config import Settings
from ..keyboards import cart_keyboard, catalog_keyboard, product_keyboard

router = Router(name="shop")


def _catalog_text(settings: Settings) -> str:
    return (
        f"<b>{settings.shop_name}</b>\n\n"
        "Pick a product to see the details, then add it to your cart. "
        f"You have <b>{{count}}</b> item(s) in your cart."
    )


@router.message(CommandStart())
async def on_start(message: Message, settings: Settings) -> None:
    text = _catalog_text(settings).format(count=cart.count(message.from_user.id))
    await message.answer(text, reply_markup=catalog_keyboard(all_products(), settings.currency))


@router.message(Command("catalog"))
async def cmd_catalog(message: Message, settings: Settings) -> None:
    await on_start(message, settings)


@router.callback_query(F.data == "catalog:open")
async def open_catalog(callback: CallbackQuery, settings: Settings) -> None:
    text = _catalog_text(settings).format(count=cart.count(callback.from_user.id))
    await callback.message.edit_text(
        text, reply_markup=catalog_keyboard(all_products(), settings.currency)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("view:"))
async def view_product(callback: CallbackQuery, settings: Settings) -> None:
    product = get_product(callback.data.split(":", 1)[1])
    if product is None:
        await callback.answer("This product is no longer available.", show_alert=True)
        return
    text = (
        f"<b>{product.title}</b>\n"
        f"{product.description}\n\n"
        f"Price: <b>{settings.currency}{product.price}</b>"
    )
    await callback.message.edit_text(text, reply_markup=product_keyboard(product))
    await callback.answer()


@router.callback_query(F.data.startswith("add:"))
async def add_to_cart(callback: CallbackQuery, settings: Settings) -> None:
    product = get_product(callback.data.split(":", 1)[1])
    if product is None:
        await callback.answer("This product is no longer available.", show_alert=True)
        return
    cart.add(callback.from_user.id, product.id)
    await callback.answer(f"Added {product.title} to cart ✓")
    await show_cart(callback, settings)


@router.callback_query(F.data == "cart:open")
async def cart_open(callback: CallbackQuery, settings: Settings) -> None:
    await show_cart(callback, settings)
    await callback.answer()


@router.callback_query(F.data.startswith("del:"))
async def del_from_cart(callback: CallbackQuery, settings: Settings) -> None:
    cart.remove(callback.from_user.id, callback.data.split(":", 1)[1])
    await show_cart(callback, settings)
    await callback.answer("Removed")


@router.callback_query(F.data == "cart:clear")
async def cart_clear(callback: CallbackQuery, settings: Settings) -> None:
    cart.clear(callback.from_user.id)
    await show_cart(callback, settings)
    await callback.answer("Cart cleared")


async def show_cart(callback: CallbackQuery, settings: Settings) -> None:
    """Render the current cart into the message the button belongs to."""
    user_id = callback.from_user.id
    lines = cart.items(user_id)
    if not lines:
        await callback.message.edit_text(
            "🛒 Your cart is empty.",
            reply_markup=catalog_keyboard(all_products(), settings.currency),
        )
        return

    body = "\n".join(
        f"• {product.title} × {qty} — {settings.currency}{product.price * qty}"
        for product, qty in lines
    )
    total = cart.total(user_id)
    text = f"<b>Your cart</b>\n\n{body}\n\n<b>Total: {settings.currency}{total}</b>"
    await callback.message.edit_text(
        text, reply_markup=cart_keyboard([product.id for product, _ in lines])
    )
