"""
printer_utils.py – Windows printer enumeration and raw image printing.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import Image

# ── GDI32 entry points ─────────────────────────────────────────
_gdi32 = ctypes.windll.gdi32
_gdi32.GetDeviceCaps.restype  = ctypes.c_int
_gdi32.StartDocW.restype      = ctypes.c_int
_gdi32.StartPage.restype      = ctypes.c_int
_gdi32.EndPage.restype        = ctypes.c_int
_gdi32.EndDoc.restype         = ctypes.c_int
_gdi32.AbortDoc.restype       = ctypes.c_int
_gdi32.DeleteDC.restype       = ctypes.c_int


class _DOCINFOW(ctypes.Structure):
    _fields_ = [
        ("cbSize",       ctypes.c_int),
        ("lpszDocName",  ctypes.c_wchar_p),
        ("lpszOutput",   ctypes.c_wchar_p),
        ("lpszDatatype", ctypes.c_wchar_p),
        ("fwType",       ctypes.c_int),
    ]


# GDI device-capability indices (subset used here)
_HORZRES = 8
_VERTRES  = 10


def list_printers() -> list[str]:
    """Return all locally available printer names."""
    try:
        import win32print
        flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
        return [info[2] for info in win32print.EnumPrinters(flags)]
    except Exception:
        return []


def _build_devmode(printer_name: str, landscape: bool):
    """Return a PyDEVMODE with the requested orientation, or None on failure."""
    import win32print, win32con
    try:
        hPrinter = win32print.OpenPrinter(printer_name)
        try:
            dm = win32print.GetPrinter(hPrinter, 2).get("pDevMode")
            if dm is not None:
                dm.Orientation = (win32con.DMORIENT_LANDSCAPE if landscape
                                  else win32con.DMORIENT_PORTRAIT)
                dm.Fields = dm.Fields | win32con.DM_ORIENTATION
            return dm
        finally:
            win32print.ClosePrinter(hPrinter)
    except Exception:
        return None


def print_images(
    images: list["Image.Image"],
    printer_name: str,
    landscape: bool = True,
) -> None:
    """
    Send a list of PIL Images to the named printer, one image per page.

    Uses win32gui.CreateDC with a modified DEVMODE so orientation is baked
    into the DC before StartDoc.  All GDI print calls go through ctypes
    against the raw HDC — no win32ui CDC wrapper — to avoid double-free and
    spooler-abort issues that arise from CreateDCFromHandle.
    """
    import win32gui
    from PIL import ImageWin

    devmode = _build_devmode(printer_name, landscape)

    # CreateDC returns a PyHANDLE; convert to plain int so every call site
    # uses the same Python integer and there is exactly one owner.
    hdc = int(win32gui.CreateDC("WINSPOOL", printer_name, devmode))
    if not hdc:
        raise OSError(f"CreateDC failed for printer '{printer_name}'")

    try:
        pw = _gdi32.GetDeviceCaps(hdc, _HORZRES)
        ph = _gdi32.GetDeviceCaps(hdc, _VERTRES)

        docinfo = _DOCINFOW()
        docinfo.cbSize      = ctypes.sizeof(_DOCINFOW)
        docinfo.lpszDocName = "PALS ID Cards"

        job_id = _gdi32.StartDocW(hdc, ctypes.byref(docinfo))
        if job_id <= 0:
            raise OSError(f"StartDoc failed (GLE={ctypes.GetLastError()})")

        try:
            for img in images:
                if _gdi32.StartPage(hdc) <= 0:
                    raise OSError(f"StartPage failed (GLE={ctypes.GetLastError()})")

                rgb  = img.convert("RGB")
                iw, ih = rgb.size
                scale  = min(pw / iw, ph / ih)
                draw_w = round(iw * scale)
                draw_h = round(ih * scale)
                ox = (pw - draw_w) // 2
                oy = (ph - draw_h) // 2

                ImageWin.Dib(rgb).draw(hdc, (ox, oy, ox + draw_w, oy + draw_h))

                if _gdi32.EndPage(hdc) <= 0:
                    raise OSError(f"EndPage failed (GLE={ctypes.GetLastError()})")

        except Exception:
            _gdi32.AbortDoc(hdc)
            raise

        if _gdi32.EndDoc(hdc) <= 0:
            raise OSError(f"EndDoc failed (GLE={ctypes.GetLastError()})")

    finally:
        _gdi32.DeleteDC(hdc)
