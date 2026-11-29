# Customizing the Card Design

This is a developer guide to changing how the ID cards look: colors, fonts,
layout, text, the QR code and the logo.

Nearly all card drawing happens in **`card_renderer.py`**. A few defaults for
the editor window live in **`app.py`**. Line numbers below are approximate.
Search for the quoted code if they've drifted.

> **End users:** to put a different logo on the cards, you don't need to edit
> any code. See [Changing the logo](#changing-the-logo).

---

## Contents

- [How a card is drawn](#how-a-card-is-drawn)
- [Colors](#colors)
- [Changing the logo](#changing-the-logo)
- [Fonts](#fonts)
- [Front layout](#front-layout)
- [Back: QR code and disclaimer](#back-qr-code-and-disclaimer)
- [Card size and resolution](#card-size-and-resolution)
- [Editor defaults (border, logo size, orientation)](#editor-defaults)
- [App window theme (not the card)](#app-window-theme-not-the-card)
- [Testing your changes](#testing-your-changes)

---

## How a card is drawn

Both sides start from `_base_card()` (`card_renderer.py` ~line 95). It:

1. Creates a `CARD_W × CARD_H` image filled with the **background color**.
2. If the border width is > 0, fills the whole card with the **border
   color**, then draws a background-colored rectangle inset by `border_px`.
   The leftover strip is the border.
3. Returns an **inner area** (`x1`, `y1`, `w`, `h`) that is inset by
   `border_px + 6` px. Everything else is placed inside this area.

Then:

- **`render_front()`** divides the inner area into three stacked zones:
  **logo**, **name** and **"Member Since"**.
- **`render_back()`** places the **disclaimer** at the bottom and fills the
  remaining space above it with the **QR code**.

Everything is drawn at 300 DPI with Pillow (`PIL`). The app's preview is just
a scaled-down copy of the same image, so what you see is what prints.

---

## Colors

The colors are currently written directly into the drawing calls. Pillow
accepts color names (`"white"`), hex strings (`"#c0392b"`) or RGB tuples
(`(192, 57, 43)`).

| Element | File / line | Current value |
| --- | --- | --- |
| Card background | `card_renderer.py` ~97 **and** ~101 | `"black"` |
| Border | `card_renderer.py` ~100 | `"white"` |
| Member name | `card_renderer.py` ~161 | `"white"` |
| "Member Since" text | `card_renderer.py` ~173 | `"white"` |
| QR code modules / background | `card_renderer.py` ~208 | `fill_color="white"`, `back_color="black"` |
| Disclaimer text (back) | `card_renderer.py` ~220 | `"white"` |

> **Watch out:** the background color appears **twice** in `_base_card()`:
> once for the initial fill and once for the inner rectangle that forms the
> border. Change both, or the area outside the border won't match.

### Recommended: pull the colors into constants

If you plan to change colors more than once, define them at the top of
`card_renderer.py` next to `CARD_W` / `CARD_H`:

```python
# ── Card colors ─────────────────────────────────────────────
CARD_BG     = "black"
BORDER      = "white"
NAME_COLOR  = "white"
SINCE_COLOR = "white"
TEXT_COLOR  = "white"     # back-side disclaimer
QR_FG       = "white"
QR_BG       = CARD_BG
```

Then replace each literal in the table above with its constant, e.g.
`draw.text(..., fill=NAME_COLOR, font=font)`. After that, a theme change
means editing just these lines.

### Example: red accent theme

```python
CARD_BG     = "black"
BORDER      = "#c0392b"   # PALS red border
NAME_COLOR  = "white"
SINCE_COLOR = "#e74c3c"   # red script line
TEXT_COLOR  = "#bdc3c7"   # softer grey disclaimer
QR_FG       = "white"
QR_BG       = CARD_BG
```

### Color tips

- **Check contrast against the logo.** The logo is pasted with its
  transparency onto the background. The bundled red-on-transparent logo
  works on dark backgrounds but would look different on white.
- **Card printers render colors differently from screens.** Saturated reds
  and dark navy often come out darker. Print a test card before committing
  to a palette.
- **Large solid black areas** use a lot of ribbon on YMCKO printers. If
  ribbon cost matters, a lighter background is cheaper.

---

## Changing the logo

### For end users (no code)

- **Just for this session:** click **Change Logo** in the toolbar and pick
  an image. The app returns to the default logo the next time it starts.
- **Permanently:** replace the file **`assets/logo.png`** in the program
  folder with your own image, keeping the exact name `logo.png`. Restart the
  program.

For best results, use a **PNG with a transparent background**, about
**1000 px wide** or larger. A logo with a solid white box behind it will
print as a white box on the card.

Use the **Logo size (%)** box in the program to make the logo bigger or
smaller.

### For developers

- The default path is `_DEFAULT_LOGO` in `app.py` (~line 24).
- `cr.load_logo()` converts any image to RGBA so transparency is kept.
- In `render_front()`, the logo is fitted (scaled up or down, keeping its
  shape) into a box of:
  - width: inner width − 24 px
  - height: `(38% of inner height − 20) × logo_scale / 100`

  When the logo grows past 100%, the logo zone grows and the name and "Member
  Since" zones shrink to make room.

---

## Fonts

Fonts are looked up by **file name**, in this order of folders
(`_FONT_DIRS`, `card_renderer.py` ~line 20):

1. `assets/` (the project folder, checked first)
2. `C:\Windows\Fonts`
3. LibreOffice's bundled fonts folder (both Program Files locations)

Each text style tries a list of fonts and uses the **first one found**:

| Function | Used for | Tries, in order |
| --- | --- | --- |
| `_name_font()` ~47 | Member name | Liberation Sans Bold → Arial Bold → Calibri Bold |
| `_since_font()` ~58 | "Member Since …" | Mistral → Segoe Print → Lucida Calligraphy → Script Bold → Palace Script |
| `_body_font()` ~71 | Back disclaimer | Liberation Sans → Arial → Calibri |

If none is found, Pillow's tiny built-in bitmap font is used. If text
suddenly looks small and pixelated, that's why.

### Using a custom font

1. Drop the `.ttf` / `.otf` file into **`assets/`**. This also makes the card
   look the same on every computer, rather than depending on what's
   installed.
2. Put its **exact file name** first in the matching function:

   ```python
   def _name_font(size: int):
       return _truetype(
           size,
           "Montserrat-Bold.ttf",        # ← new, in assets/
           "LiberationSans-Bold.ttf",
           "arialbd.ttf",
       )
   ```

3. Check the font's license allows redistribution before committing it to
   the repository. Google Fonts and the SIL Open Font License are fine;
   Windows system fonts like Mistral are **not** redistributable.

File names are matched exactly. On Windows the case doesn't matter, but
spelling does. To find a system font's real file name, open
`C:\Windows\Fonts`, right-click the font and choose **Properties**.

---

## Front layout

All in `render_front()`:

| What | Line | Value | Effect |
| --- | --- | --- | --- |
| Logo zone height | ~128 | `ih * 0.38` | Share of the inner height reserved for the logo at 100% |
| Name vs. "Since" split | ~143 | `0.613` | Of the space left under the logo, 61.3% goes to the name and the rest to "Member Since" |
| Name starting size | ~148 | `78` px | Largest name font size |
| Name minimum size | ~150 | `20` px | Long names shrink in 4 px steps until they fit, but never below this |
| "Since" font size | ~167 | `52` px | Fixed size, no auto-shrink |
| "Since" wording | ~166 | `f"Member Since {member['year']}"` | Change to e.g. `f"Est. {member['year']}"` |
| Inner padding | ~102 | `border_px + 6` | Gap between border and content |

All text is centered horizontally within its zone and vertically within the
zone's height.

> At 300 DPI, **1 point ≈ 4.17 px**, so the 78 px name is about 19 pt and
> the 52 px script line is about 12.5 pt.

---

## Back: QR code and disclaimer

All in `render_back()`:

| What | Line | Value |
| --- | --- | --- |
| Disclaimer text | ~184 | `disc_lines = [...]`. Add, remove or edit lines freely, and the QR code resizes to fit. |
| Disclaimer font size | ~188 | `30` px |
| Space between lines | ~191 | `8` px |
| Gap below disclaimer | ~193 | `14` px |
| **QR code URL** | ~200 | `https://pals-fl.com/verify/{member['id']}` |
| QR error correction | ~202 | `ERROR_CORRECT_M` (~15% damage tolerance). `_Q` or `_H` survive scuffs better but make denser codes. |
| QR quiet zone | ~204 | `border=2` modules |

> **Changing the URL** changes where **every new card** points. Cards
> already printed keep the old URL, so make sure the old one keeps working
> or redirects.

### QR readability

The current design is **inverted** (white code on black). Most modern phone
cameras read this fine, but some older scanner apps and hardware readers
only handle dark-on-light codes. If members report scan failures, try
`fill_color="black", back_color="white"`. Keep `border` at 2 or more so
the code has a light quiet zone around it.

---

## Card size and resolution

`card_renderer.py` lines ~14–16:

```python
CARD_W = 1013   # 3.375" × 300 DPI
CARD_H = 638    # 2.125" × 300 DPI
DPI    = 300
```

These match a standard **CR80** card (credit-card size). Only change them
if your printer uses a different card stock. Keep `CARD_W / CARD_H` and
`PREVIEW_W / PREVIEW_H` in `app.py` (~line 20) at the same aspect ratio,
or the preview will look stretched.

For printing, the image is scaled to fit the printer's printable area and
centered (`printer_utils.py`), so small size differences won't break
printing.

---

## Editor defaults

Starting values and limits for the controls in the left panel, in `app.py`:

| Control | Default | Range | Where |
| --- | --- | --- | --- |
| Border (px) | `10` | 0–30 | `border_var` ~46; spinbox ~158; clamped again in `_get_border()` |
| Logo size (%) | `100` | 10–200 | `logo_scale_var` ~47; spinbox ~167; clamped in `_get_logo_scale()` |
| Landscape orientation | on | — | `landscape_var` ~48 |

If you change a range, update **both** the spinbox and the matching
`_get_…()` clamp.

The sample member shown before any CSV is loaded is in `_current_member()`
(~line 316).

---

## App window theme (not the card)

The colors at the top of `app.py` (~lines 27–31: `BG`, `PANEL`, `ACCENT`,
`FG`, `MUTED`) style the **program window only**: buttons, list, toolbar.
They don't affect the printed card.

---

## Testing your changes

Render a card straight to a PNG without opening the app or using a printer:

```bat
python -c "import card_renderer as cr; m={'id':'42','name':'John Smith','year':'2021'}; logo=cr.load_logo('assets/logo.png'); cr.render_front(m, logo).save('test_front.png'); cr.render_back(m).save('test_back.png')"
```

Open `test_front.png` / `test_back.png` to check the result. Try a **very
long name** too, to make sure the auto-shrink still looks good.

If you change the design, regenerate `assets/preview_front.png` and
`assets/preview_back.png` the same way so the README shows the new look.
Then do a real test print, because printers shift colors and margins.
