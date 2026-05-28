"""
Thin abstraction over the python-escpos library.

We support three backends so the application is useful both in
production (a real Epson/Star thermal printer) and in development /
on assessment day (a Dummy backend that captures the raw ESC/POS
byte stream and a File backend that writes a plain-text receipt
preview for inspection or attachment to documentation).

Switching backends is a one-line change in the configuration, which
illustrates a key benefit of programming against a stable open
standard (ESC/POS) implemented by an open-source library.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import Order, OrderSource, OrderType


# ---------------------------------------------------------------------------
# Receipt formatting
# ---------------------------------------------------------------------------

LINE_WIDTH = 42  # Typical 80 mm thermal printer width in monospace columns.


def _hr(char: str = "-") -> str:
    return char * LINE_WIDTH


def _row(left: str, right: str) -> str:
    """Render a two-column row that fits LINE_WIDTH characters."""
    space = LINE_WIDTH - len(left) - len(right)
    if space < 1:
        # Truncate the left column if the row is too long.
        left = left[: LINE_WIDTH - len(right) - 1]
        space = 1
    return f"{left}{' ' * space}{right}"


def format_receipt(order: Order, shop_name: str = "CREPA CAFE") -> str:
    """Build a human-readable kitchen ticket for the given order."""
    lines = []
    lines.append(shop_name.center(LINE_WIDTH))
    lines.append("Kitchen Ticket".center(LINE_WIDTH))
    lines.append(_hr("="))

    order_no = f"#{order.id}" if order.id else "#NEW"
    timestamp = order.created_at.strftime("%Y-%m-%d %H:%M")
    lines.append(_row(f"Order {order_no}", timestamp))

    source_label = "PHONE" if order.source == OrderSource.PHONE else "SERVICE"
    lines.append(_row("Source:", source_label))

    if order.order_type == OrderType.DINE_IN:
        lines.append(_row("Type:", f"DINE-IN  Table {order.table_number}"))
    else:
        lines.append(_row("Type:", "DELIVERY"))
        if order.delivery_address:
            lines.append(f"Addr : {order.delivery_address}")
        if order.customer_phone:
            lines.append(f"Phone: {order.customer_phone}")

    lines.append(_hr("-"))

    for item in order.items:
        head = f"{item.quantity} x {item.name}"
        lines.append(_row(head, f"{item.subtotal:0.2f} EUR"))
        if item.note:
            lines.append(f"   * {item.note}")

    lines.append(_hr("-"))
    lines.append(_row("TOTAL", f"{order.total:0.2f} EUR"))

    if order.notes:
        lines.append(_hr("-"))
        lines.append("Notes:")
        lines.append(order.notes)

    lines.append(_hr("="))
    lines.append("Thank you!".center(LINE_WIDTH))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Printer backends
# ---------------------------------------------------------------------------

@dataclass
class PrinterConfig:
    """Configuration for selecting a backend at runtime."""
    backend: str = "file"           # one of: "file", "dummy", "usb", "network"
    output_dir: Path = Path("tickets")
    # USB backend
    vendor_id: Optional[int] = None
    product_id: Optional[int] = None
    # Network backend
    host: Optional[str] = None
    port: int = 9100


class Printer:
    """Facade that hides backend differences from the rest of the code."""

    def __init__(self, config: PrinterConfig):
        self.config = config
        self.config.output_dir.mkdir(parents=True, exist_ok=True)

    def print_order(self, order: Order) -> Path:
        """Print the receipt and return a Path to the captured artifact.

        For real printers we still write a plain-text copy to ``output_dir``
        for archiving and audit purposes; this is helpful in regulated
        contexts (e.g. tax inspection).
        """
        text = format_receipt(order)
        archive_path = self._archive(text, order)

        backend = self.config.backend.lower()
        if backend == "file":
            # No physical print; the archive file IS the ticket.
            return archive_path
        if backend == "dummy":
            self._print_dummy(text)
            return archive_path
        if backend in ("usb", "network"):
            self._print_escpos(text)
            return archive_path

        raise ValueError(f"Unknown printer backend: {self.config.backend}")

    # -- private helpers -----------------------------------------------------

    def _archive(self, text: str, order: Order) -> Path:
        ts = order.created_at.strftime("%Y%m%d-%H%M%S")
        oid = order.id if order.id is not None else "new"
        path = self.config.output_dir / f"order-{oid}-{ts}.txt"
        path.write_text(text, encoding="utf-8")
        return path

    def _print_dummy(self, text: str) -> None:
        """Use python-escpos Dummy printer to capture the byte stream."""
        try:
            from escpos.printer import Dummy
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "python-escpos is not installed. Run: pip install python-escpos"
            ) from exc
        p = Dummy()
        p.set(align="center", bold=True)
        p.text("CREPA CAFE\n")
        p.set(align="left", bold=False)
        p.text(text)
        p.cut()
        # The captured bytes are available in ``p.output`` for inspection.
        raw_path = self.config.output_dir / "last_dummy_output.bin"
        raw_path.write_bytes(p.output)

    def _print_escpos(self, text: str) -> None:  # pragma: no cover - hardware
        from escpos.printer import Usb, Network
        if self.config.backend == "usb":
            if self.config.vendor_id is None or self.config.product_id is None:
                raise ValueError("USB backend requires vendor_id and product_id")
            p = Usb(self.config.vendor_id, self.config.product_id)
        else:
            if not self.config.host:
                raise ValueError("Network backend requires a host")
            p = Network(self.config.host, port=self.config.port)
        try:
            p.set(align="center", bold=True)
            p.text("CREPA CAFE\n")
            p.set(align="left", bold=False)
            p.text(text)
            p.cut()
        finally:
            try:
                p.close()
            except Exception:
                pass
