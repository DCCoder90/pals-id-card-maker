"""
card_renderer.py – PIL-based CR80 card rendering (300 DPI).

CR80 standard: 3.375" x 2.125"  →  1013 x 638 px at 300 DPI
"""

from __future__ import annotations

from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

CARD_W = 1013   # 3.375" × 300 DPI
CARD_H = 638    # 2.125" × 300 DPI
DPI    = 300

_SCRIPT_DIR = Path(__file__).parent

_FONT_DIRS: list[Path] = [
    _SCRIPT_DIR / "assets",          # project-local fonts
    Path(r"C:\Windows\Fonts"),
    Path(r"C:\Program Files\LibreOffice\share\fonts\truetype"),
    Path(r"C:\Program Files (x86)\LibreOffice\share\fonts\truetype"),
]


def _find_font(*names: str) -> Path | None:
    for name in names:
        for d in _FONT_DIRS:
            p = d / name
            if p.exists():
                return p
    return None


def _truetype(size: int, *names: str) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = _find_font(*names)
    if path:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            pass
    return ImageFont.load_default()


def _name_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    # Liberation Sans Bold, then common Windows fallbacks
    return _truetype(
        size,
        "LiberationSans-Bold.ttf",
        "arialbd.ttf",
        "Arial Bold.ttf",
        "calibrib.ttf",
    )


def _since_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    # Mistral script, then cursive Windows fallbacks
    return _truetype(
        size,
        "MISTRAL.TTF",
        "Mistral.ttf",
        "SEGOEPR.TTF",       # Segoe Print
        "LCALLIG.TTF",       # Lucida Calligraphy
        "SCRIPTBL.TTF",      # Script Bold
        "PALSCRI.TTF",
    )


def _body_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    return _truetype(
        size,
        "LiberationSans-Regular.ttf",
        "LiberationSans.ttf",
        "arial.ttf",
        "Arial.ttf",
        "calibri.ttf",
    )


def load_logo(path: str) -> Image.Image:
    """Load an image and ensure it has an alpha channel."""
    return Image.open(path).convert("RGBA")


def _fit_image(img: Image.Image, max_w: int, max_h: int) -> Image.Image:
    """Scale image (up or down) to fit within max_w × max_h, preserving aspect ratio."""
    ratio = min(max_w / img.width, max_h / img.height)
    nw = max(1, round(img.width  * ratio))
    nh = max(1, round(img.height * ratio))
    return img.resize((nw, nh), Image.LANCZOS)


def _base_card(border_px: int) -> tuple[Image.Image, ImageDraw.ImageDraw, dict]:
    """Black card + optional white border. Returns (card, draw, inner geometry)."""
    card = Image.new("RGB", (CARD_W, CARD_H), "black")
    draw = ImageDraw.Draw(card)
    if border_px > 0:
        draw.rectangle([0, 0, CARD_W - 1, CARD_H - 1], fill="white")
        draw.rectangle([border_px, border_px, CARD_W - border_px - 1, CARD_H - border_px - 1], fill="black")
    pad = border_px + 6
    inner = {
        "x1": pad,
        "y1": pad,
        "w":  CARD_W - 2 * pad,
        "h":  CARD_H - 2 * pad,
    }
    return card, draw, inner


def render_front(
    member: dict,
    logo: Image.Image | None,
    border_px: int = 10,
    logo_scale: int = 100,
) -> Image.Image:
    """
    Render the front face of the ID card.

    member keys: 'id', 'name', 'year'
    logo_scale: percentage of the default logo size (10–200)
    """
    card, draw, inn = _base_card(border_px)
    x1, y1, iw, ih = inn["x1"], inn["y1"], inn["w"], inn["h"]

    # ── Logo zone – height scales with logo_scale ────────────────
    base_zone_h = int(ih * 0.38)
    if logo is not None:
        max_w = iw - 24
        max_h = max(1, round((base_zone_h - 20) * logo_scale / 100))
        logo_copy = _fit_image(logo, max_w, max_h)
        logo_zone_h = max(base_zone_h, logo_copy.height + 20)
        lx = x1 + (iw - logo_copy.width) // 2
        ly = y1 + (logo_zone_h - logo_copy.height) // 2
        card.paste(logo_copy, (lx, ly), logo_copy)
    else:
        logo_zone_h = base_zone_h

    # ── Name + Since zones take the remaining space ──────────────
    # Keep the same 38:24 ratio between them as the original design.
    remaining    = ih - logo_zone_h
    name_zone_h  = max(1, round(remaining * 0.613))   # 38/(38+24)
    name_y1      = y1 + logo_zone_h
    name = member["name"]

    # Shrink font until name fits horizontally
    font_size = 78
    font = _name_font(font_size)
    while font_size > 20:
        bbox = draw.textbbox((0, 0), name, font=font)
        if (bbox[2] - bbox[0]) <= iw - 24:
            break
        font_size -= 4
        font = _name_font(font_size)

    bbox = draw.textbbox((0, 0), name, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    nx = x1 + (iw - tw) // 2 - bbox[0]
    ny = name_y1 + (name_zone_h - th) // 2 - bbox[1]
    draw.text((nx, ny), name, fill="white", font=font)

    # ── Since zone – bottom 24 % ─────────────────────────────────
    since_y1    = name_y1 + name_zone_h
    since_zone_h = ih - logo_zone_h - name_zone_h
    since_text  = f"Member Since {member['year']}"
    since_font  = _since_font(52)

    bbox = draw.textbbox((0, 0), since_text, font=since_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    sx = x1 + (iw - tw) // 2 - bbox[0]
    sy = since_y1 + (since_zone_h - th) // 2 - bbox[1]
    draw.text((sx, sy), since_text, fill="white", font=since_font)

    return card


def render_back(member: dict, border_px: int = 10) -> Image.Image:
    """Render the back face of the ID card (QR code + disclaimer)."""
    card, draw, inn = _base_card(border_px)
    x1, y1, iw, ih = inn["x1"], inn["y1"], inn["w"], inn["h"]

    # ── Disclaimer – anchored to bottom ─────────────────────────
    disc_lines = [
        "This card is the property of PALS.",
        "Membership is subject to the Code of Conduct.",
    ]
    disc_font   = _body_font(30)
    line_bboxes = [draw.textbbox((0, 0), ln, font=disc_font) for ln in disc_lines]
    line_hs     = [b[3] - b[1] for b in line_bboxes]
    spacing     = 8
    disc_block_h = sum(line_hs) + spacing
    disc_margin  = 14
    disc_top     = y1 + ih - disc_block_h - disc_margin

    # ── QR code – fills the space above the disclaimer ───────────
    qr_zone_h = disc_top - y1 - 10
    qr_size   = min(iw - 30, qr_zone_h)

    url = f"https://pals-fl.com/verify/{member['id']}"
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="white", back_color="black").convert("RGB")
    qr_img = qr_img.resize((qr_size, qr_size), Image.NEAREST)
    qr_x = x1 + (iw - qr_size) // 2
    qr_y = y1 + (qr_zone_h - qr_size) // 2
    card.paste(qr_img, (qr_x, qr_y))

    # ── Draw disclaimer lines ────────────────────────────────────
    dy = disc_top
    for i, line in enumerate(disc_lines):
        bbox = line_bboxes[i]
        lw   = bbox[2] - bbox[0]
        lx   = x1 + (iw - lw) // 2 - bbox[0]
        draw.text((lx, dy - bbox[1]), line, fill="white", font=disc_font)
        dy += line_hs[i] + (spacing if i < len(disc_lines) - 1 else 0)

    return card
