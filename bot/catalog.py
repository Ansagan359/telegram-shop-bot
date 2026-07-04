"""In-memory product catalog.

Swap this module for a database query when you outgrow a static list — every
handler talks to the catalog only through the functions below, so nothing else
has to change.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: str
    title: str
    price: int
    description: str


CATALOG: list[Product] = [
    Product("aurora-tee", "Aurora T-shirt", 25, "Soft cotton tee with a subtle print."),
    Product("nova-hoodie", "Nova Hoodie", 55, "Heavyweight hoodie, unisex fit."),
    Product("orbit-cap", "Orbit Cap", 18, "Six-panel cap with an embroidered mark."),
    Product("pulse-mug", "Pulse Mug", 12, "350 ml ceramic mug, dishwasher safe."),
    Product("flux-tote", "Flux Tote", 15, "Canvas tote, holds a laptop and more."),
]

_BY_ID = {p.id: p for p in CATALOG}


def all_products() -> list[Product]:
    return CATALOG


def get_product(product_id: str) -> Product | None:
    return _BY_ID.get(product_id)
