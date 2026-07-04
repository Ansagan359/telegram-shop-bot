"""Inline keyboard builders for the shop."""

from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .catalog import Product


def catalog_keyboard(products: list[Product], currency: str) -> InlineKeyboardMarkup:
    """One button per product, plus a link to the cart."""
    kb = InlineKeyboardBuilder()
    for product in products:
        kb.button(
            text=f"{product.title} — {currency}{product.price}",
            callback_data=f"view:{product.id}",
        )
    kb.button(text="🛒 Cart", callback_data="cart:open")
    kb.adjust(1)
    return kb.as_markup()


def product_keyboard(product: Product) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Add to cart", callback_data=f"add:{product.id}")
    kb.button(text="⬅ Back to catalog", callback_data="catalog:open")
    kb.adjust(1)
    return kb.as_markup()


def cart_keyboard(product_ids: list[str]) -> InlineKeyboardMarkup:
    """Remove buttons for each line, plus checkout / continue / clear."""
    kb = InlineKeyboardBuilder()
    for product_id in product_ids:
        kb.button(text="✕ Remove", callback_data=f"del:{product_id}")
    kb.adjust(1)

    kb.row(
        InlineKeyboardButton(text="✅ Checkout", callback_data="checkout"),
        InlineKeyboardButton(text="🧹 Clear", callback_data="cart:clear"),
    )
    kb.row(InlineKeyboardButton(text="⬅ Continue shopping", callback_data="catalog:open"))
    return kb.as_markup()
