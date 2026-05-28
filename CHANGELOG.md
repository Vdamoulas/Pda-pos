# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Modifier dialog for per-line notes (e.g. "no sugar", "extra cheese")
- CSV/Excel export of orders
- Greek/English language toggle in the UI
- Configuration screen for printer settings

## [0.1.0] - 2026-05-19

### Added
- Initial public release.
- Touch-friendly PyQt6 main window with tabbed category menu grid.
- Order metadata capture: source (phone vs. service) and type
  (dine-in with table number vs. delivery with address).
- SQLite-backed persistence for menu items, categories and orders.
- ESC/POS receipt formatting via `python-escpos`, with four
  configurable backends: `file`, `dummy`, `usb`, `network`.
- JSON seed file for fast menu setup.
- Pytest suite covering the database and printer modules.
- Project documentation: README, CONTRIBUTING, CODE_OF_CONDUCT.

[Unreleased]: https://github.com/vdamoulas/Pda-pos/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/vdamoulas/Pda-pos/releases/tag/v0.1.0
