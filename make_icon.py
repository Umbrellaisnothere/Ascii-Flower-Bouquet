#!/usr/bin/env python3
"""Draw the round ASCII flower icon (needs Pillow). Writes into ./icons/."""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BG_IN, BG_OUT = (30, 44, 37), (13, 20, 16)       # site --surface-2 .. --bg
RING = (180, 226, 188)                              # site --accent
PINK, PINK_LT = (244, 163, 191), (255, 211, 226)    # --pink
GOLD = (241, 201, 121)                              # --gold
LEAF, LEAF2 = (127, 207, 147), (95, 184, 120)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def build_grid(cols, rows, cw, scale, heavy=False):
    """Return {(col,row): (char, rgb)}; coordinates in 'unit' space (1 row = 1)."""
    cells = {}
    cx, cy = (cols // 2 + 0.5) * cw, rows * 0.40   # centre of a whole cell, so the stem lines up
    R, rp, rc = 3.2 * scale, 2.05 * scale, 1.4 * scale
    centres = [(cx + R * math.cos(math.radians(-90 + 72 * k)),
                cy + R * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    for r in range(rows):
        for c in range(cols):
            x, y = (c + 0.5) * cw, r + 0.5
            if math.hypot(x - cx, y - cy) < rc:
                cells[(c, r)] = ("@" if math.hypot(x - cx, y - cy) < rc * 0.5 else "o", GOLD)
                continue
            best = min(math.hypot(x - px, y - py) / rp for px, py in centres)
            if best < 1.0:
                ch = "@" if heavy or best < 0.40 else "#" if best < 0.72 else "*"
                col = PINK_LT if best < 0.5 else PINK
                cells[(c, r)] = (ch, col)
    # stem and leaves
    sc = cols // 2
    wide = 1
    for r in range(int(cy + R * 0.9 + rp * 0.5), rows):
        for k in range(wide):
            cells[(sc - wide // 2 + k + (0 if wide == 2 else 0), r)] = ("H" if cols >= 16 else "|", LEAF)
    lr = int(rows - max(2, rows * 0.28))
    ll = max(2, int(cols * 0.13))
    for k in range(ll):
        cells[(sc + wide + k, lr - k // 2)] = ("@", LEAF)
        cells[(sc - wide - k - 1 + 1, lr + 1 - k // 2)] = ("@", LEAF2)
    return cells

def icon(size, cols, rows, scale, sparkle=True, heavy=False):
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # radial background inside a ring
    bg = Image.new("RGBA", (S, S))
    px = bg.load()
    for y in range(S):
        for x in range(S):
            t = min(1.0, math.hypot(x - S * .5, y - S * .38) / (S * .72))
            px[x, y] = tuple(int(BG_IN[i] + (BG_OUT[i] - BG_IN[i]) * t) for i in range(3)) + (255,)
    ring_w = max(int(S * 0.045), 10)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S - 1, S - 1), fill=255)
    img.paste(bg, (0, 0), mask)
    d.ellipse((0, 0, S - 1, S - 1), outline=RING + (255,), width=ring_w)
    # ascii art, fitted into the circle
    cw_u = 0.60                                    # monospace cell width / height
    unit = S * 0.90 / max(cols * cw_u, rows) # pixels per row-height
    font = ImageFont.truetype(FONT, int(unit * 1.25))
    ox = (S - cols * cw_u * unit) / 2
    oy = (S - rows * unit) / 2
    cells = build_grid(cols, rows, cw_u, scale, heavy)
    if sparkle:
        for (c, r, ch) in [(1, rows // 2, "+"), (cols - 2, rows // 3, "*"), (cols - 3, rows // 2 + 2, "."), (2, rows // 4, ".")]:
            cells.setdefault((c, r), (ch, RING))
    for (c, r), (ch, col) in cells.items():
        x = ox + (c + 0.5) * cw_u * unit
        y = oy + (r + 0.5) * unit
        d.text((x, y), ch, font=font, fill=col + (255,), anchor="mm")
    return img.resize((size, size), Image.LANCZOS)

def main(out):
    out.mkdir(exist_ok=True)
    big = lambda s: icon(s, 26, 18, 1.0)
    small = lambda s: icon(s, 13, 10, 0.50, sparkle=False, heavy=True)
    big(512).save(out / "icon-512.png")
    big(192).save(out / "icon-192.png")
    # Apple draws its own rounded square, so it gets the art on a full dark square.
    a = Image.new("RGB", (180, 180), BG_OUT)
    c = big(150); a.paste(c, (15, 15), c); a.save(out / "apple-touch-icon.png")
    small(32).save(out / "icon-32.png")
    small(16).save(out / "icon-16.png")
    ico = [small(s) for s in (16, 32, 48)]
    ico[2].save(out / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=ico[:2])

if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "icons"))
