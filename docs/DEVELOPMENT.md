# PALS ID Card Generator — Developer Notes

For end-user install and usage instructions, see the [README](../README.md).

## Requirements

- Windows (printing uses the Win32 GDI / `pywin32`)
- Python 3.10+

## Setup

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Or double-click `install.bat` to install the dependencies into your current Python.

## Running

```bat
python main.py
```

Or double-click `run.bat`.

## Member CSV format

No header row. Each line is `id,name,year`:

```csv
10001,John Smith,2021
10002,Jane Doe,2019
```

See [`examples/members.sample.csv`](../examples/members.sample.csv).

> **Privacy:** real member rosters contain personal information. `*.csv`
> files are git-ignored (except the sample in `examples/`) — keep real data
> out of the repository.

## Customizing the card

See [CUSTOMIZING-THE-CARD.md](CUSTOMIZING-THE-CARD.md) for colors, fonts,
layout, QR code settings and the logo.

## Project layout

| File | Purpose |
| --- | --- |
| `main.py` | Entry point |
| `app.py` | tkinter UI (member list, live preview, print controls) |
| `card_renderer.py` | PIL rendering of card front/back |
| `printer_utils.py` | Windows printer enumeration and GDI printing |
| `assets/` | Logo and preview images |
