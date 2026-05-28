# Usage

A short walk-through of the cashier's workflow.

## Starting a new order

1. Launch the application with `crepa-pos` (or `python -m crepa_pos`).
2. On the right-hand panel choose the **Source** of the order:
   - **Service (in-store)** - the customer is at the counter or table.
   - **Phone** - the customer called in. The Phone field appears so
     you can capture the customer's number.
3. Choose the **Type**:
   - **Dine-in** - select the table number with the spin box.
   - **Delivery** - type the customer's address.
4. Click items in the left-hand category grid. Each click adds one
   unit to the current order. The line is updated automatically if
   the same item is clicked again.
5. To remove a line, double-click it in the "Current order" list.
6. Add any free-form notes for the kitchen.
7. Press **Send to Printer**. The order is validated, persisted in
   the database and a kitchen ticket is generated.

## Inspecting kitchen tickets

In the default configuration, tickets are written as plain-text
files under `~/.crepa_pos/tickets/` with one file per order, named
`order-<id>-<timestamp>.txt`. Open them in any text editor.

Example output:

```
                CREPA CAFE
              Kitchen Ticket
==========================================
Order #7                     2026-05-19 12:30
Source:                                PHONE
Type:                               DELIVERY
Addr : Egnatia 100, Thessaloniki
Phone: 2310123456
------------------------------------------
2 x Nutella                       7.00 EUR
1 x Cappuccino                    2.50 EUR
   * extra hot
------------------------------------------
TOTAL                             9.50 EUR
==========================================
              Thank you!
```

## Reviewing recent orders

Click **Recent Orders** in the toolbar to see a summary of the
fifteen most recent orders with their totals and item counts.

## Replacing the printer backend

By default Crepa POS writes tickets to disk; this is ideal for
development and demonstration. To wire it up to a real ESC/POS
thermal printer, edit `src/crepa_pos/__main__.py`:

```python
printer = Printer(PrinterConfig(
    backend="usb",
    vendor_id=0x04b8,    # Epson
    product_id=0x0202,
))
```

or for a network printer:

```python
printer = Printer(PrinterConfig(
    backend="network",
    host="192.168.1.50",
    port=9100,
))
```

The text receipt is still archived to `output_dir`, which is useful
for accounting and tax inspection.

## Editing the menu

The menu is loaded from `data/seed_menu.json` the first time the
application is started. After that, the menu lives inside the SQLite
database at `~/.crepa_pos/crepa.db`. There are two ways to update it:

- **Reset and reseed**: edit `seed_menu.json`, delete
  `~/.crepa_pos/crepa.db`, and restart the application.
- **Direct SQL edits**: open the database with any SQLite client and
  modify the `categories` and `menu_items` tables.

A graphical menu editor is on the roadmap (see CONTRIBUTING.md).
