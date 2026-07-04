"""Checkout flow: collect contact details, place the order, notify the admin."""

from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from .. import cart
from ..config import Settings

router = Router(name="checkout")
log = logging.getLogger(__name__)


class Checkout(StatesGroup):
    name = State()
    phone = State()
    address = State()


@router.callback_query(F.data == "checkout")
async def start_checkout(callback: CallbackQuery, state: FSMContext) -> None:
    if not cart.items(callback.from_user.id):
        await callback.answer("Your cart is empty.", show_alert=True)
        return
    await state.set_state(Checkout.name)
    await callback.message.answer("Great! What name should we put on the order?")
    await callback.answer()


@router.message(StateFilter(Checkout.name), F.text)
async def got_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(Checkout.phone)
    await message.answer("Thanks. What's the best phone number to reach you?")


@router.message(StateFilter(Checkout.phone), F.text)
async def got_phone(message: Message, state: FSMContext) -> None:
    await state.update_data(phone=message.text.strip())
    await state.set_state(Checkout.address)
    await message.answer("And the delivery address?")


@router.message(StateFilter(Checkout.address), F.text)
async def got_address(message: Message, state: FSMContext, bot: Bot, settings: Settings) -> None:
    data = await state.update_data(address=message.text.strip())
    user_id = message.from_user.id

    lines = cart.items(user_id)
    if not lines:
        await state.clear()
        await message.answer("Your cart is empty — nothing to order.")
        return

    total = cart.total(user_id)
    summary = "\n".join(
        f"• {product.title} × {qty} — {settings.currency}{product.price * qty}"
        for product, qty in lines
    )

    await message.answer(
        "✅ <b>Order placed!</b>\n\n"
        f"{summary}\n\n"
        f"<b>Total: {settings.currency}{total}</b>\n\n"
        "We'll be in touch shortly to confirm. Thank you!"
    )

    await _notify_admin(bot, settings, message, data, summary, total)

    cart.clear(user_id)
    await state.clear()


async def _notify_admin(
    bot: Bot,
    settings: Settings,
    message: Message,
    data: dict,
    summary: str,
    total: int,
) -> None:
    """Best-effort admin notification — never let it break the customer flow."""
    if not settings.admin_id:
        log.info("New order from %s (no ADMIN_ID set to notify)", message.from_user.id)
        return

    username = f"@{message.from_user.username}" if message.from_user.username else "—"
    text = (
        "🆕 <b>New order</b>\n\n"
        f"<b>Name:</b> {data.get('name')}\n"
        f"<b>Phone:</b> {data.get('phone')}\n"
        f"<b>Address:</b> {data.get('address')}\n"
        f"<b>Telegram:</b> {username} (id {message.from_user.id})\n\n"
        f"{summary}\n\n"
        f"<b>Total: {settings.currency}{total}</b>"
    )
    try:
        await bot.send_message(settings.admin_id, text)
    except Exception as exc:  # noqa: BLE001 — notification must not crash checkout
        log.warning("Failed to notify admin: %s", exc)
