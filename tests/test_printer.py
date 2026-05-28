"""Unit tests for receipt formatting and the file-backed printer."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from crepa_pos.models import Order, OrderItem, OrderSource, OrderType
from crepa_pos.printer import Printer, PrinterConfig, format_receipt


def _build_order(order_type: OrderType = OrderType.DINE_IN) -> Order:
    return Order(
        id=42,
        source=OrderSource.PHONE,
        order_type=order_type,
        items=[
            OrderItem(menu_item_id=1, name="Nutella", unit_price=3.50, quantity=2),
            OrderItem(menu_item_id=2, name="Cappuccino", unit_price=2.50, quantity=1,
                      note="extra hot"),
        ],
        table_number=5,
        delivery_address="Egnatia 100",
        customer_phone="2310123456",
        created_at=datetime(2026, 5, 19, 12, 30),
    )


def test_receipt_contains_essentials() -> None:
    order = _build_order()
    text = format_receipt(order)
    assert "Order #42" in text
    assert "PHONE" in text
    assert "DINE-IN" in text
    assert "Nutella" in text
    assert "TOTAL" in text
    assert "9.50" in text  # 2 x 3.50 + 1 x 2.50


def test_delivery_receipt_includes_address() -> None:
    order = _build_order(order_type=OrderType.DELIVERY)
    text = format_receipt(order)
    assert "DELIVERY" in text
    assert "Egnatia 100" in text


def test_file_backend_writes_archive(tmp_path: Path) -> None:
    printer = Printer(PrinterConfig(backend="file", output_dir=tmp_path))
    order = _build_order()
    path = printer.print_order(order)
    assert path.exists()
    content = path.read_text(encoding="utf-8")
    assert "Nutella" in content
