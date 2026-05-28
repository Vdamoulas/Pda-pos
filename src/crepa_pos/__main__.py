"""Entry point for ``python -m crepa_pos``."""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from .database import Database
from .printer import Printer, PrinterConfig
from .ui.main_window import MainWindow


DATA_DIR = Path.home() / ".crepa_pos"


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    db = Database(DATA_DIR / "crepa.db")
    seed_path = Path(__file__).resolve().parent.parent.parent / "data" / "seed_menu.json"
    if seed_path.exists():
        db.seed_from_json(seed_path)

    printer = Printer(PrinterConfig(
        backend="file",                          # change to "usb" or "network" in production
        output_dir=DATA_DIR / "tickets",
    ))

    app = QApplication(sys.argv)
    window = MainWindow(db=db, printer=printer)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
