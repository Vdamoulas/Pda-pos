"""
SQLite-backed persistence layer for the Crepa POS application.

The :class:`Database` class is intentionally thin: it exposes the few
operations the UI actually needs (load menu, persist orders, fetch
recent orders) and keeps the SQL inside this module.

The schema is created on first use, which means dropping the .db file
is the simplest way to reset the system during development.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

from .models import Category, MenuItem, Order, OrderItem, OrderSource, OrderType


SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL UNIQUE,
    display_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS menu_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    price       REAL NOT NULL CHECK (price >= 0),
    description TEXT NOT NULL DEFAULT '',
    available   INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS orders (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    source           TEXT NOT NULL,
    order_type       TEXT NOT NULL,
    table_number     INTEGER,
    delivery_address TEXT NOT NULL DEFAULT '',
    customer_phone   TEXT NOT NULL DEFAULT '',
    notes            TEXT NOT NULL DEFAULT '',
    total            REAL NOT NULL,
    created_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id      INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id  INTEGER NOT NULL REFERENCES menu_items(id),
    name          TEXT NOT NULL,
    unit_price    REAL NOT NULL,
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    note          TEXT NOT NULL DEFAULT ''
);
"""


class Database:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    # ---------- connection helpers ----------

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    # ---------- seeding ----------

    def is_empty(self) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS c FROM menu_items").fetchone()
            return row["c"] == 0

    def seed_from_json(self, json_path: Path | str) -> None:
        """Populate the menu from a JSON file when the database is empty."""
        json_path = Path(json_path)
        if not self.is_empty():
            return
        data = json.loads(json_path.read_text(encoding="utf-8"))
        with self._connect() as conn:
            for cat_order, cat in enumerate(data["categories"]):
                cursor = conn.execute(
                    "INSERT INTO categories(name, display_order) VALUES (?, ?)",
                    (cat["name"], cat_order),
                )
                cat_id = cursor.lastrowid
                for item in cat["items"]:
                    conn.execute(
                        "INSERT INTO menu_items(category_id, name, price, description)"
                        " VALUES (?, ?, ?, ?)",
                        (cat_id, item["name"], float(item["price"]),
                         item.get("description", "")),
                    )

    # ---------- queries ----------

    def list_categories(self) -> List[Category]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, name, display_order FROM categories ORDER BY display_order, name"
            ).fetchall()
        return [Category(id=r["id"], name=r["name"],
                         display_order=r["display_order"]) for r in rows]

    def list_items(self, category_id: Optional[int] = None) -> List[MenuItem]:
        sql = ("SELECT id, category_id, name, price, description, available "
               "FROM menu_items WHERE available = 1")
        params: tuple = ()
        if category_id is not None:
            sql += " AND category_id = ?"
            params = (category_id,)
        sql += " ORDER BY name"
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [MenuItem(id=r["id"], category_id=r["category_id"], name=r["name"],
                         price=r["price"], description=r["description"],
                         available=bool(r["available"])) for r in rows]

    # ---------- mutations ----------

    def save_order(self, order: Order) -> int:
        """Persist an order and its lines; returns the assigned order id."""
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO orders(source, order_type, table_number, delivery_address,"
                " customer_phone, notes, total, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    order.source.value,
                    order.order_type.value,
                    order.table_number,
                    order.delivery_address,
                    order.customer_phone,
                    order.notes,
                    order.total,
                    order.created_at.isoformat(timespec="seconds"),
                ),
            )
            order_id = cursor.lastrowid
            conn.executemany(
                "INSERT INTO order_items(order_id, menu_item_id, name, unit_price,"
                " quantity, note) VALUES (?, ?, ?, ?, ?, ?)",
                [(order_id, it.menu_item_id, it.name, it.unit_price,
                  it.quantity, it.note) for it in order.items],
            )
            order.id = order_id
            return order_id

    def recent_orders(self, limit: int = 20) -> List[Order]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            orders: List[Order] = []
            for r in rows:
                item_rows = conn.execute(
                    "SELECT menu_item_id, name, unit_price, quantity, note"
                    " FROM order_items WHERE order_id = ?", (r["id"],)
                ).fetchall()
                items = [OrderItem(menu_item_id=ir["menu_item_id"],
                                   name=ir["name"],
                                   unit_price=ir["unit_price"],
                                   quantity=ir["quantity"],
                                   note=ir["note"]) for ir in item_rows]
                orders.append(Order(
                    id=r["id"],
                    source=OrderSource(r["source"]),
                    order_type=OrderType(r["order_type"]),
                    items=items,
                    table_number=r["table_number"],
                    delivery_address=r["delivery_address"],
                    customer_phone=r["customer_phone"],
                    notes=r["notes"],
                    created_at=datetime.fromisoformat(r["created_at"]),
                ))
        return orders
