# Contributing to Crepa POS

First of all - thank you for considering a contribution! Crepa POS is
a small project but contributions of every size are valued, whether
that is a bug report, a new feature, a translation, improved
documentation, or simply a question that exposes an unclear part of
the codebase.

## Code of conduct

Participation in this project is governed by our
[Code of Conduct](CODE_OF_CONDUCT.md), adapted from the
[Contributor Covenant](https://www.contributor-covenant.org/). By
contributing, you agree to abide by it.

## Ways to contribute

- **Reporting bugs**. Open an issue with a short, focused title,
  the steps to reproduce, what you expected to happen, what actually
  happened, and your platform (OS, Python version, printer model).
- **Suggesting enhancements**. Open an issue describing the use case
  and the proposed change. Discussion before coding saves everyone
  time.
- **Improving documentation**. Typo fixes, clarifications and
  translated `README` files are very welcome.
- **Submitting code**. Pull requests are reviewed against the
  guidelines below.

## Development setup

```bash
git clone https://github.com/vdamoulas/Pda-pos.git
cd crepa-pos
python -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
pytest
```

We target Python 3.10 and newer. The project uses [PyQt6](https://pypi.org/project/PyQt6/)
for the UI and [python-escpos](https://github.com/python-escpos/python-escpos)
for receipt printing.

## Branching and pull requests

1. Fork the repository and create a feature branch:
   `git checkout -b feature/short-description`.
2. Keep commits focused and use meaningful commit messages. We
   recommend the [Conventional Commits](https://www.conventionalcommits.org/)
   style: `feat: ...`, `fix: ...`, `docs: ...`, `test: ...`,
   `refactor: ...`.
3. Run the test suite before pushing: `pytest`.
4. Open a pull request against `main`. Link any related issue.

## Coding conventions

- Follow [PEP 8](https://peps.python.org/pep-0008/). We are happy
  to accept patches formatted with [Black](https://github.com/psf/black)
  and sorted with [isort](https://pycqa.github.io/isort/).
- Type-hint public functions and dataclasses.
- Keep modules small and focused. Each module should fit in a single
  screen of an editor where possible.
- Write tests for new behaviour. The `tests/` folder uses `pytest`
  and `tmp_path` fixtures for isolation.
- Avoid hard dependencies on the printer hardware in the application
  layer; use the existing `Printer` facade in `printer.py`.

## Good first issues

- Add a "modifier" dialog so the cashier can attach notes
  (e.g. "no sugar", "extra cheese") to a line item.
- Add CSV/Excel export of orders for accounting.
- Add an English/Greek language switcher to the UI.
- Add a category-management screen so non-technical users can edit
  the menu without touching JSON or SQL.

## License of contributions

By submitting a contribution you agree that your work is licensed
under the same license as the project, **GPL-3.0-or-later**, and that
you have the right to license it under those terms.
