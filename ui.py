"""Redraw the Vita's Japanese UI art in English.

Each edit wipes a box in a decoded MZP and draws the English label there in the game's own
look: pale cyan italic with a teal glow (colours sampled from CONF_PARTS).

usage: python -I -X utf8 ui.py <hunex_tools_dir> <in_parts.mrg> <out_parts.mrg> [preview_dir]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import mrgd
import mzp

FONT = 'C:/Windows/Fonts/seguisbi.ttf'  # Segoe UI Semibold Italic; close to the JP rounded italic gothic
GLOW = (92, 196, 193)
NORMAL = dict(fill=(199, 255, 246), glow=110)
LIT = dict(fill=(255, 255, 255), glow=180)

# CONF_PARTS entry 02: the six tab labels, rows measured from the art; left = idle, right = selected
TABS = ['Display', 'Sound', 'Voice', 'Text', 'Playback', 'Controls']
# rows are 40 px apart; the JP text is centred at x 60.5 / 180.5 (measured), not mid-column
CONF = {2: [((x - 60.5, y - 20, x + 67.5, y + 20), text, dict(style, center=(x, y)))
            for r, text in enumerate(TABS) for y in [20 + 40 * r]
            for x, style in ((60.5, NORMAL), (180.5, LIT))]}


def label(img, box, text, fill, glow, center=None, size=None):
    """Clear box, then draw text with the game's glow, centred on `center` (default: the box's).
    Vertical centring uses cap height, so descenders (p, y) don't push a word up."""
    x0, y0, x1, y1 = box = tuple(round(v) for v in box)
    img.paste((0, 0, 0, 0), box)
    h = y1 - y0
    size = size or 22
    font = ImageFont.truetype(FONT, size)
    while font.getlength(text) > (x1 - x0) - 10 and size > 8:  # shrink long words to fit
        size -= 1
        font = ImageFont.truetype(FONT, size)
    cx, cy = center or ((x0 + x1) / 2, (y0 + y1) / 2)
    ink = font.getbbox(text, anchor='ls')
    cap = font.getbbox('H', anchor='ls')
    mask = Image.new('L', (x1 - x0, h), 0)
    ImageDraw.Draw(mask).text((cx - x0 - (ink[0] + ink[2]) / 2, cy - y0 - (cap[1] + cap[3]) / 2),
                              text, font=font, fill=255, anchor='ls')
    halo = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2.5))
    halo = halo.point(lambda v: min(255, v * glow // 128))
    layer = Image.new('RGBA', mask.size, GLOW + (0,))
    layer.putalpha(halo)
    layer.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', mask.size, fill).split(), mask)))
    img.alpha_composite(layer, (x0, y0))


def main(tools, src, dst, preview=None):
    decomp = mzp.codec(tools)
    entries = mrgd.read_entries(Path(src).read_bytes())  # untouched art keeps its original bytes
    for i, edits in CONF.items():
        img = mzp.decode(entries[i], decomp)
        for box, text, style in edits:
            label(img, box, text, **style)
        entries[i] = mzp.encode(entries[i], img)
        if preview:
            mzp.decode(entries[i], decomp).save(Path(preview) / f'{i:02d}.png')  # what the game will see
    out = mrgd.build(entries)
    Path(dst).write_bytes(out)
    print(f'{len(CONF)} images redrawn -> {dst} ({len(out)} bytes, was {Path(src).stat().st_size})')


if __name__ == '__main__':
    main(*sys.argv[1:])
