"""A tiny per-user cart store.

Carts live in memory keyed by Telegram user id. For production you would back
this with Redis or a database; the public API here would stay the same.
"""

from __future__ import annotations

from collections import defaultdict

from .catalog import Product, get_product

# user_id -> { product_id: quantity }
_CARTS: dict[int, dict[str, int]] = defaultdict(dict)


def add(user_id: int, product_id: str, qty: int = 1) -> None:
    cart = _CARTS[user_id]
    cart[product_id] = cart.get(product_id, 0) + qty


def remove(user_id: int, product_id: str) -> None:
    _CARTS[user_id].pop(product_id, None)


def clear(user_id: int) -> None:
    _CARTS.pop(user_id, None)


def items(user_id: int) -> list[tuple[Product, int]]:
    """Return (product, quantity) pairs, skipping anything no longer sold."""
    result: list[tuple[Product, int]] = []
    for product_id, qty in _CARTS.get(user_id, {}).items():
        product = get_product(product_id)
        if product is not None:
            result.append((product, qty))
    return result


def total(user_id: int) -> int:
    return sum(product.price * qty for product, qty in items(user_id))


def count(user_id: int) -> int:
    return sum(_CARTS.get(user_id, {}).values())
