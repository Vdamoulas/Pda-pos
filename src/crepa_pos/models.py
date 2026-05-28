"""
Domain models for the Crepa POS application.

These dataclasses describe the entities flowing through the system:
menu categories, menu items, orders and individual order lines.
Keeping them as plain dataclasses (rather than ORM-mapped objects)
preserves a clean separation between the persistence layer
(database.py) and the rest of the application (UI, printer).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional


class OrderSource(str, Enum):
    """Where the order was placed from."""
    PHONE = "phone"
    SERVICE = "service"


class OrderType(str, Enum):
    """How the order will be fulfilled."""
    DINE_IN = "dine_in"
    DELIVERY = "delivery"


@dataclass
class Category:
    """A grouping of menu items, e.g. 'Sweet Crepes', 'Drinks'."""
    id: Optional[int]
    name: str
    display_order: int = 0


@dataclass
class MenuItem:
    """A single item that can be added to an order."""
    id: Optional[int]
    category_id: int
    name: str
    price: float
    description: str = ""
    available: bool = True


@dataclass
class OrderItem:
    """A line within an order: a menu item plus quantity and optional note."""
    menu_item_id: int
    name: str
    unit_price: float
    quantity: int = 1
    note: str = ""

    @property
    def subtotal(self) -> float:
        return round(self.unit_price * self.quantity, 2)


@dataclass
class Order:
    """A complete order produced by the cashier."""
    id: Optional[int]
    source: OrderSource
    order_type: OrderType
    items: List[OrderItem] = field(default_factory=list)
    table_number: Optional[int] = None
    delivery_address: str = ""
    customer_phone: str = ""
    notes: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    @property
    def total(self) -> float:
        return round(sum(item.subtotal for item in self.items), 2)

    def validate(self) -> List[str]:
        """Return a list of human-readable validation errors (empty if valid)."""
        errors: List[str] = []
        if not self.items:
            errors.append("Order has no items.")
        if self.order_type == OrderType.DINE_IN and self.table_number is None:
            errors.append("Dine-in orders require a table number.")
        if self.order_type == OrderType.DELIVERY and not self.delivery_address.strip():
            errors.append("Delivery orders require an address.")
        if self.source == OrderSource.PHONE and not self.customer_phone.strip():
            errors.append("Phone orders should record the customer phone number.")
        return errors
