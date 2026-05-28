# Crepa POS

An open-source, touch-friendly point-of-sale (POS) application designed
for crepe cafes and small food service businesses. Built with Python
and PyQt6, it captures orders, distinguishes phone orders from in-store
service, supports dine-in and delivery flows, and prints kitchen
tickets through any ESC/POS-compatible thermal printer.

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## Why this exists

Commercial POS platforms (Square, Toast, EpsilonNet, and others) charge
monthly subscriptions, take a cut of every transaction, and lock small
businesses into proprietary ecosystems they cannot escape without
losing their data. For a single-location crepe cafe this can amount
to thousands of euros every year. Crepa POS is a deliberately small,
auditable codebase that demonstrates that the same core workflow -
take an order, print a kitchen ticket, archive it - can be delivered
as free software with no subscriptions, no transaction fees, and full
data ownership for the operator.

## Features

- Touch-friendly category-tabbed menu grid suitable for tablet POS terminals
- Order metadata captured at point of sale:
  - **Source**: phone order vs. in-store service
  - **Type**: dine-in (with table number) vs. delivery (with address)
  - Customer phone, free-form kitchen notes
- ESC/POS receipt formatting via [python-escpos](https://github.com/python-escpos/python-escpos),
  with USB and Ethernet/Wi-Fi printer support out of the box
- Plain-text and Dummy backends so the application is fully usable
  in development or on hardware without a thermal printer attached
- Local SQLite persistence: menu, orders and order lines are stored
  on the device with no cloud dependency
- Recent-orders overview for quick reconciliation
- Importable JSON seed menu for fast initial setup

## Screenshots

Add screenshots to `screenshots/` and reference them here, e.g.
`![Main window](screenshots/main_window.png)`.

## Installation

### Requirements

- Python 3.10 or newer
- A POSIX-compatible OS (Linux, macOS) or Windows 10/11
- (Optional) an ESC/POS-compatible thermal printer for production use
  (e.g. Epson TM-T20, Star TSP100, or any 80 mm thermal printer)

### From source

```bash
git clone https://github.com/vdamoulas/Pda-pos.git
cd crepa-pos
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -e .
crepa-pos
```

On first run, a SQLite database is created under `~/.crepa_pos/` and
seeded from `data/seed_menu.json`. Replace this file (or edit the
database directly) to customise the menu for your shop.

### Running tests

```bash
pip install -e ".[test]"
pytest
```

## Configuring the printer

The default configuration uses the **file** backend, which writes a
plain-text copy of each kitchen ticket to `~/.crepa_pos/tickets/`.
This is ideal for development and for the assessment demo: the
generated files can be opened with any text viewer.

To use a real ESC/POS thermal printer, edit `src/crepa_pos/__main__.py`
and choose the appropriate backend:

| Backend     | Use case                              | Required config            |
|-------------|---------------------------------------|----------------------------|
| `file`      | Development, demo, audit trail        | `output_dir`               |
| `dummy`     | Capture raw ESC/POS byte stream       | `output_dir`               |
| `usb`       | USB-connected thermal printer         | `vendor_id`, `product_id`  |
| `network`   | Ethernet/Wi-Fi thermal printer        | `host`, `port` (default 9100) |

USB vendor and product IDs can be discovered with `lsusb` on Linux or
Zadig on Windows.

## Project layout

```
crepa-pos/
├── src/crepa_pos/         # application package
│   ├── __main__.py        # entry point
│   ├── database.py        # SQLite persistence
│   ├── models.py          # domain dataclasses
│   ├── printer.py         # ESC/POS abstraction (file / dummy / usb / network)
│   └── ui/main_window.py  # PyQt6 main window
├── data/seed_menu.json    # default menu loaded on first run
├── tests/                 # pytest suite
├── docs/                  # installation & usage notes
└── screenshots/
```

## Contributing

Contributions are very welcome - see [CONTRIBUTING.md](CONTRIBUTING.md)
for the workflow, coding conventions and how to propose new features.
By participating in this project you agree to abide by its
[Code of Conduct](CODE_OF_CONDUCT.md).

## License

Crepa POS is free software released under the **GNU General Public
License v3.0 or later** (GPL-3.0-or-later). See the [LICENSE](LICENSE)
file for the full text.

This choice of license is deliberate. Crepa POS depends on PyQt6,
which is itself distributed under the GPL: the [Riverbank Computing
licensing terms](https://www.riverbankcomputing.com/software/pyqt/)
require that applications built on PyQt6 also be released under a
GPL-compatible licence. Beyond that practical constraint, GPL-3.0
embodies the strong-copyleft philosophy that makes the project's
benefits durable: every fork, every redistribution and every
modification must remain free software. If you need a permissive
licence for proprietary use, consider [PySide6](https://wiki.qt.io/Qt_for_Python)
(LGPL) as a drop-in alternative.

## Acknowledgements

This project was developed as the portfolio coursework for the
**SWE6005 Open-Source Software Development** module at the University
of Bolton (delivered at New York College, Thessaloniki). It builds on
the work of the wider Python and Qt communities and would not be
possible without them.
