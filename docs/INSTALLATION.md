# Installation

This document expands on the quick-start in the README and covers the
nuances of getting Crepa POS running on each major platform.

## Prerequisites

| Component       | Minimum version | Notes                                  |
|-----------------|-----------------|----------------------------------------|
| Python          | 3.10            | 3.11 and 3.12 are tested               |
| pip             | 22              | shipped with modern Python             |
| Git             | 2.x             | for cloning the repository             |
| (optional) USB lib | libusb 1.0   | required only for USB thermal printers |

## Linux (Debian / Ubuntu)

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip git libusb-1.0-0 libxcb-cursor0

git clone https://github.com/vdamoulas/Pda-pos.git
cd crepa-pos
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
crepa-pos
```

For USB thermal printers you will also need to grant your user access
to the printer device. Create `/etc/udev/rules.d/99-escpos.rules`:

```
SUBSYSTEM=="usb", ATTR{idVendor}=="04b8", MODE="0666"
```

(The `idVendor` shown is for Epson; change it to match your printer.)
Run `sudo udevadm control --reload-rules` and replug the printer.

## macOS

```bash
brew install python git libusb
git clone https://github.com/vdamoulas/Pda-pos.git
cd crepa-pos
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
crepa-pos
```

## Windows

1. Install Python 3.11 or 3.12 from <https://www.python.org/downloads/>
   making sure to tick *"Add Python to PATH"*.
2. Install Git for Windows from <https://git-scm.com/download/win>.
3. Open *PowerShell* and run:

   ```powershell
   git clone https://github.com/vdamoulas/Pda-pos.git
   cd crepa-pos
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e .
   crepa-pos
   ```

For USB thermal printers on Windows you must install the WinUSB driver
for the printer using [Zadig](https://zadig.akeo.ie/). Note the
vendor and product IDs Zadig shows - you will need them when
configuring the printer backend.

## Troubleshooting

- **`ModuleNotFoundError: No module named 'PyQt6'`**: the virtual
  environment is not active, or `pip install -e .` did not complete.
- **The window opens but no items appear**: the seed file
  `data/seed_menu.json` was not found relative to the package.
  Re-clone the repository or pass an explicit path to
  `Database.seed_from_json()`.
- **`Errno 13: Permission denied` when printing over USB**: see the
  udev rules section above (Linux) or reinstall the WinUSB driver
  via Zadig (Windows).
