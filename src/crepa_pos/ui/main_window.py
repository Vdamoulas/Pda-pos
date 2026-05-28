"""
Main window for the Crepa POS application.

The layout is deliberately simple to stay readable on a small POS-style
touchscreen:

    +------------------------------+----------------------+
    |  Category tabs               |  Order metadata      |
    |  (Sweet / Savory / Drinks)   |  - source            |
    |                              |  - type              |
    |  +----+ +----+ +----+ +----+ |  - table / address   |
    |  | I1 | | I2 | | I3 | | I4 | |                      |
    |  +----+ +----+ +----+ +----+ |  Current order       |
    |  +----+ +----+              | |  ----------------   |
    |  | I5 | | I6 |              | |  2 x Nutella  5.00  |
    |  +----+ +----+              | |  1 x Cappuc.  2.50  |
    |                              |                      |
    |                              |  TOTAL       12.00   |
    |                              |  [Print]  [Cancel]   |
    +------------------------------+----------------------+
"""

from __future__ import annotations

from typing import Dict, List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QInputDialog,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPushButton, QSpinBox, QStackedWidget, QTabWidget, QTextEdit, QToolBar,
    QVBoxLayout, QWidget,
)

from ..database import Database
from ..models import (Category, MenuItem, Order, OrderItem, OrderSource,
                      OrderType)
from ..printer import Printer


class MenuItemButton(QPushButton):
    """A large, touch-friendly button representing a single menu item."""

    def __init__(self, item: MenuItem):
        super().__init__(f"{item.name}\n{item.price:0.2f} EUR")
        self.item = item
        self.setMinimumSize(140, 90)
        self.setStyleSheet(
            "QPushButton { font-size: 14px; padding: 6px;"
            " border: 1px solid #888; border-radius: 6px;"
            " background-color: #f7f7f7; }"
            "QPushButton:hover { background-color: #e0eaff; }"
        )


class MainWindow(QMainWindow):
    """Top-level window for the cashier."""

    COLS = 4  # menu grid columns

    def __init__(self, db: Database, printer: Printer):
        super().__init__()
        self.db = db
        self.printer = printer
        self.current_items: List[OrderItem] = []

        self.setWindowTitle("Crepa POS")
        self.resize(1100, 700)

        self._build_ui()
        self._load_menu()
        self._refresh_order_view()

    # ------------------------------------------------------------------ UI

    def _build_ui(self) -> None:
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        new_action = QAction("New Order", self)
        new_action.triggered.connect(self._on_new_order)
        toolbar.addAction(new_action)
        recent_action = QAction("Recent Orders", self)
        recent_action.triggered.connect(self._on_show_recent)
        toolbar.addAction(recent_action)

        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)

        # ----- left: category tabs with item grids
        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, stretch=3)

        # ----- right: order metadata + current order
        right = QVBoxLayout()
        outer.addLayout(right, stretch=2)
        right.addWidget(self._build_meta_box())
        right.addWidget(self._build_order_box(), stretch=1)

    def _build_meta_box(self) -> QGroupBox:
        box = QGroupBox("Order details")
        layout = QGridLayout(box)

        layout.addWidget(QLabel("Source:"), 0, 0)
        self.cmb_source = QComboBox()
        self.cmb_source.addItem("Service (in-store)", OrderSource.SERVICE)
        self.cmb_source.addItem("Phone", OrderSource.PHONE)
        self.cmb_source.currentIndexChanged.connect(self._on_source_changed)
        layout.addWidget(self.cmb_source, 0, 1)

        layout.addWidget(QLabel("Type:"), 1, 0)
        self.cmb_type = QComboBox()
        self.cmb_type.addItem("Dine-in", OrderType.DINE_IN)
        self.cmb_type.addItem("Delivery", OrderType.DELIVERY)
        self.cmb_type.currentIndexChanged.connect(self._on_type_changed)
        layout.addWidget(self.cmb_type, 1, 1)

        self.lbl_table = QLabel("Table:")
        self.spn_table = QSpinBox()
        self.spn_table.setRange(1, 99)
        layout.addWidget(self.lbl_table, 2, 0)
        layout.addWidget(self.spn_table, 2, 1)

        self.lbl_addr = QLabel("Address:")
        self.txt_addr = QLineEdit()
        self.txt_addr.setPlaceholderText("Street, number, city, floor")
        layout.addWidget(self.lbl_addr, 3, 0)
        layout.addWidget(self.txt_addr, 3, 1)

        self.lbl_phone = QLabel("Phone:")
        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("Customer phone")
        layout.addWidget(self.lbl_phone, 4, 0)
        layout.addWidget(self.txt_phone, 4, 1)

        layout.addWidget(QLabel("Notes:"), 5, 0)
        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(60)
        layout.addWidget(self.txt_notes, 5, 1)

        self._on_type_changed()
        self._on_source_changed()
        return box

    def _build_order_box(self) -> QGroupBox:
        box = QGroupBox("Current order")
        layout = QVBoxLayout(box)

        self.lst_items = QListWidget()
        self.lst_items.itemDoubleClicked.connect(self._on_remove_item)
        layout.addWidget(self.lst_items, stretch=1)

        self.lbl_total = QLabel("TOTAL: 0.00 EUR")
        self.lbl_total.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.lbl_total.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.lbl_total)

        buttons = QHBoxLayout()
        btn_print = QPushButton("Send to Printer")
        btn_print.setStyleSheet("background-color: #2e7d32; color: white; padding: 8px;")
        btn_print.clicked.connect(self._on_print_order)
        buttons.addWidget(btn_print)
        btn_clear = QPushButton("Clear")
        btn_clear.clicked.connect(self._on_new_order)
        buttons.addWidget(btn_clear)
        layout.addLayout(buttons)
        return box

    # ----------------------------------------------------------- menu loading

    def _load_menu(self) -> None:
        self.tabs.clear()
        for category in self.db.list_categories():
            page = QWidget()
            grid = QGridLayout(page)
            grid.setSpacing(8)
            items = self.db.list_items(category_id=category.id)
            for index, item in enumerate(items):
                row, col = divmod(index, self.COLS)
                button = MenuItemButton(item)
                button.clicked.connect(lambda _checked, it=item: self._on_add_item(it))
                grid.addWidget(button, row, col)
            # Fill empty cells so buttons stay top-left aligned.
            grid.setRowStretch(grid.rowCount(), 1)
            self.tabs.addTab(page, category.name)

    # --------------------------------------------------------- event handlers

    def _on_add_item(self, item: MenuItem) -> None:
        for existing in self.current_items:
            if existing.menu_item_id == item.id and not existing.note:
                existing.quantity += 1
                self._refresh_order_view()
                return
        self.current_items.append(OrderItem(
            menu_item_id=item.id,  # type: ignore[arg-type]
            name=item.name,
            unit_price=item.price,
            quantity=1,
        ))
        self._refresh_order_view()

    def _on_remove_item(self, list_item: QListWidgetItem) -> None:
        index = self.lst_items.row(list_item)
        if 0 <= index < len(self.current_items):
            del self.current_items[index]
            self._refresh_order_view()

    def _on_source_changed(self) -> None:
        is_phone = self.cmb_source.currentData() == OrderSource.PHONE
        self.lbl_phone.setVisible(is_phone)
        self.txt_phone.setVisible(is_phone)

    def _on_type_changed(self) -> None:
        is_dine_in = self.cmb_type.currentData() == OrderType.DINE_IN
        self.lbl_table.setVisible(is_dine_in)
        self.spn_table.setVisible(is_dine_in)
        self.lbl_addr.setVisible(not is_dine_in)
        self.txt_addr.setVisible(not is_dine_in)

    def _on_new_order(self) -> None:
        self.current_items.clear()
        self.txt_addr.clear()
        self.txt_phone.clear()
        self.txt_notes.clear()
        self.spn_table.setValue(1)
        self._refresh_order_view()

    def _on_print_order(self) -> None:
        order = self._build_order()
        errors = order.validate()
        if errors:
            QMessageBox.warning(self, "Cannot print", "\n".join(errors))
            return
        self.db.save_order(order)
        path = self.printer.print_order(order)
        QMessageBox.information(
            self, "Order sent",
            f"Order #{order.id} sent to printer.\nTicket archived at:\n{path}",
        )
        self._on_new_order()

    def _on_show_recent(self) -> None:
        orders = self.db.recent_orders(limit=15)
        lines = []
        for o in orders:
            label = (f"#{o.id}  {o.created_at.strftime('%H:%M')}  "
                     f"{o.source.value:>7}  {o.order_type.value:>8}  "
                     f"{o.total:6.2f} EUR  ({len(o.items)} item(s))")
            lines.append(label)
        QMessageBox.information(
            self, "Recent orders",
            "\n".join(lines) if lines else "No orders yet.",
        )

    # ------------------------------------------------------------- order build

    def _build_order(self) -> Order:
        source: OrderSource = self.cmb_source.currentData()
        order_type: OrderType = self.cmb_type.currentData()
        order = Order(
            id=None,
            source=source,
            order_type=order_type,
            items=list(self.current_items),
            table_number=(self.spn_table.value()
                          if order_type == OrderType.DINE_IN else None),
            delivery_address=self.txt_addr.text().strip(),
            customer_phone=self.txt_phone.text().strip(),
            notes=self.txt_notes.toPlainText().strip(),
        )
        return order

    def _refresh_order_view(self) -> None:
        self.lst_items.clear()
        for it in self.current_items:
            display = f"{it.quantity} x {it.name:<25} {it.subtotal:6.2f} EUR"
            self.lst_items.addItem(display)
        order = self._build_order()
        self.lbl_total.setText(f"TOTAL: {order.total:0.2f} EUR")
