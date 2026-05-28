"""Unit tests for the database persistence layer."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from crepa_pos.database import Database
from crepa_pos.models import Order, OrderItem, OrderSource, OrderType


@pytest.fixture
def db(tmp_path: Path) -> Database:
    seed = tmp_path / "seed.json"
    seed.write_text(json.dumps({
        "categories": [
            {"name": "Drinks", "items": [
                {"name": "Espresso", "price": 1.80},
                {"name": "Water",    "price": 0.80},
            ]},
        ],
    }), encoding="utf-8")
    d = Database(tmp_path / "test.db")
    d.seed_from_json(seed)
    return d


def test_seed_populates_menu(db: Database) -> None:
    cats = db.list_categories()
    assert len(cats) == 1
    items = db.list_items()
    assert {it.name for it in items} == {"Espresso", "Water"}


def test_save_and_recall_order(db: Database) -> None:
    items = db.list_items()
    order = Order(
        id=None,
        source=OrderSource.SERVICE,
        order_type=OrderType.DINE_IN,
        items=[OrderItem(menu_item_id=items[0].id, name=items[0].name,
                         unit_price=items[0].price, quantity=2)],
        table_number=3,
    )
    new_id = db.save_order(order)
    assert new_id > 0

    recent = db.recent_orders()
    assert len(recent) == 1
    assert recent[0].total == pytest.approx(2 * 1.80)
    assert recent[0].order_type == OrderType.DINE_IN
    assert recent[0].table_number == 3
