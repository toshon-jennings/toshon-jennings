#!/usr/bin/env python3
"""Render the toshon-jennings GitHub social preview (1280x640 PNG).

Editable source for assets/og-image.png. Re-run after changing copy or colours:
    python3 assets/og-image/render.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 640
OUT = Path(__file__).resolve().parent.parent / "og-image.png"
ROOT = Path(__file__).resolve().parents[2]
MONO = "/System/Library/Fonts/SFNSMono.ttf"
SANS = "/System/Library/Fonts/SFNS.ttf"
SERIF = "/System/Library/Fonts/NewYork.ttf"
COND = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"


def font(size, weight="Regular", path=MONO):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def tint(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def tw(d, s, f):
    return d.textlength(s, font=f)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_rgba(img, path, box, mode="fit", radius=0):
    im = Image.open(path).convert("RGBA")
    bx1, by1, bx2, by2 = box
    bw, bh = bx2 - bx1, by2 - by1
    if mode == "stretch":
        im = im.resize((bw, bh), Image.LANCZOS)
    else:
        s = min(bw / im.width, bh / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        bx1 += (bw - im.width) // 2
        by1 += (bh - im.height) // 2
    if radius:
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
        im.putalpha(mask)
    img.paste(im, (int(bx1), int(by1)), im)
    return (int(bx1), int(by1), int(bx1 + im.width), int(by1 + im.height))


def save(img):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")

def main():
    BG, PANEL, LINE = "#0D1117", "#161B22", "#30363D"
    INK, MUTED, BLUE, BLUE_SOFT = "#F0F6FC", "#8B949E", "#4493F8", "#1F3A5F"
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # faint grid
    for x in range(0, W, 40):
        d.line((x, 0, x, H), fill="#11161d", width=1)
    for y in range(0, H, 40):
        d.line((0, y, W, y), fill="#11161d", width=1)

    # ---- left: name card ------------------------------------------------
    d.text((68, 54), "GITHUB.COM/TOSHON-JENNINGS", font=font(20, "Medium"), fill=MUTED)
    d.text((64, 88), "Toshon Jennings", font=font(80, "Heavy", SANS), fill=INK)
    d.text((68, 188), "forward deployed engineer \u00b7 it admin \u00b7 educator",
           font=font(22, "Medium"), fill=BLUE)

    d.line((68, 246, 640, 246), fill=LINE, width=1)
    tag = font(42, "Medium", SERIF)
    y = 274
    for line in ("turn complexity into", "something people can use."):
        d.text((68, y), line, font=tag, fill=INK)
        y += 54

    # build pills
    pf = font(20, "Medium")
    px, py = 68, 440
    for label, col in (("desktop tools", BLUE), ("knowledge systems", BLUE), ("civic technology", BLUE)):
        w = tw(d, label, pf) + 34
        if px + w > 656:
            px, py = 68, py + 52
        rr(d, (px, py, px + w, py + 42), 21, fill="#0f1b2d", outline="#1f3a5f", width=2)
        d.text((px + 17, py + 9), label, font=pf, fill="#9ecbff")
        px += w + 12

    d.text((68, 584), "seed \u2192 system", font=font(19), fill=MUTED)
    d.text((640, 584), "github.com/toshon-jennings", font=font(19), fill=MUTED, anchor="ra")

    # ---- right: seed grows into a connected system ----------------------
    px1, py1, px2, py2 = 736, 68, 1212, 572
    rr(d, (px1, py1, px2, py2), 22, fill=PANEL, outline=LINE, width=2)
    d.text((px1 + 26, py1 + 22), "profile.system", font=font(20, "Medium"), fill=MUTED)
    # window dots
    for i, c in enumerate(("#f7768e", "#e0af68", "#9ece6a")):
        cx = px2 - 30 - i * 20
        d.ellipse((cx - 5, py1 + 30, cx + 5, py1 + 40), fill=c)

    seed = Image.open(ROOT / "assets/profile-motion/profile-seed.png").convert("RGBA")
    s = 76 / seed.width
    seed = seed.resize((76, round(seed.height * s)), Image.NEAREST)
    img.paste(seed, ((px1 + px2) // 2 - 38, py1 + 66), seed)
    d.line(((px1 + px2) // 2, py1 + 148, (px1 + px2) // 2, py1 + 192), fill=BLUE, width=3)
    d.ellipse(((px1 + px2) // 2 - 5, py1 + 187, (px1 + px2) // 2 + 5, py1 + 197), fill=BLUE)

    # three inputs
    items = [("AI", py1 + 232), ("DEVELOPER\nEXPERIENCE", py1 + 302), ("TRUST", py1 + 388)]
    hub_x, hub_y = px1 + 226, py1 + 322
    ax, bx = px1 + 40, px1 + 188
    for label, cy in items:
        rr(d, (ax, cy - 30, bx, cy + 30), 12, fill="#10233d", outline=BLUE_SOFT, width=2)
        lines = label.split("\n")
        if len(lines) == 1:
            ff = font(22, "Semibold", SANS)
            d.text(((ax + bx) // 2, cy), lines[0], font=ff, fill=INK, anchor="mm")
        else:
            ff = font(15, "Semibold", SANS)
            d.text(((ax + bx) // 2, cy - 10), lines[0], font=ff, fill=INK, anchor="mm")
            d.text(((ax + bx) // 2, cy + 9), lines[1], font=ff, fill=INK, anchor="mm")
        d.line((bx, cy, hub_x, cy), fill=BLUE, width=3)
        d.line((hub_x, cy, hub_x, hub_y), fill=BLUE, width=3)

    # output box
    ox1, oy1, ox2, oy2 = px1 + 246, hub_y - 58, px2 - 24, hub_y + 58
    d.line((hub_x, hub_y, ox1, hub_y), fill=BLUE, width=3)
    d.ellipse((hub_x - 5, hub_y - 5, hub_x + 5, hub_y + 5), fill=BLUE)
    rr(d, (ox1, oy1, ox2, oy2), 14, fill="#10233d", outline=BLUE, width=2)
    d.text(((ox1 + ox2) // 2, oy1 + 22), "HUMAN-CENTERED", font=font(17, "Semibold", SANS), fill=BLUE, anchor="mm")
    d.text(((ox1 + ox2) // 2, oy2 - 30), "TOOLS", font=font(32, "Semibold", SERIF), fill=INK, anchor="mm")

    d.text((px2 - 26, py2 - 46), "complexity \u2192 clarity", font=font(18), fill=MUTED, anchor="ra")
    save(img)


if __name__ == "__main__":
    main()
