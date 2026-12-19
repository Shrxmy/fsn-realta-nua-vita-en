"""Redraw the Vita's Japanese UI art in English.

Each edit wipes a box in a decoded MZP and draws the English there in the game's own look:
italic with a soft glow, colours sampled from the label being replaced. The game crops each
label out of its texture at fixed coordinates, so every box below was measured from the art.

usage: python -I -X utf8 ui.py <hunex_tools_dir> <in_XXX_PARTS.mrg> <out.mrg> [preview_dir]
       (CONF_PARTS or DISP_PARTS, picked by the input's name)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import mrgd
import mzp

FONT = 'C:/Windows/Fonts/seguisbi.ttf'  # Segoe UI Semibold Italic; close to the JP rounded italic gothic
UPRIGHT = 'C:/Windows/Fonts/seguisb.ttf'  # for the in-game notices, which are upright gothic
GLOW = (92, 196, 193)
NORMAL = dict(fill=(199, 255, 246), glow=110)
LIT = dict(fill=(255, 255, 255), glow=180)


def tabs():
    """02: the six tab labels; left = idle, right = selected. JP centred at x 60.5 / 180.5, rows 40 px."""
    names = ['Display', 'Sound', 'Voice', 'Text', 'Playback', 'Controls']
    return [((x - 60.5, y - 20, x + 67.5, y + 20), t, dict(style, center=(x, y), glow_rgb=GLOW))
            for r, t in enumerate(names) for y in [20 + 40 * r]
            for x, style in ((60.5, NORMAL), (180.5, LIT))]


def options(names):
    """04-09: option names, left-aligned at x 5, one per 60 px; the underline 2 px below stays."""
    return [((0, max(0, 60 * r - 8), 512, 60 * r + 28), t, dict(center=(5, 60 * r + 15), align='left', size=21))
            for r, t in enumerate(names)]


def grid(cells):
    """03: value words, 32 px rows; (row, centre x, box x0, box x1, text)."""
    return [((x0, 32 * r, x1, 32 * r + 32), t, dict(center=(cx, 32 * r + 16), size=20))
            for r, cx, x0, x1, t in cells]


def rows(texts, x0, pitch, size, cols, width=None):
    """21 / 26: one entry per row; cols = [(box x0, box x1, anchor x, align)]."""
    return [((bx0, pitch * r, bx1, pitch * r + pitch), t,
             dict(center=(ax, pitch * r + pitch / 2), align=al, size=size, width=width))
            for r, t in enumerate(texts) if t for bx0, bx1, ax, al in cols]


CONF = {
    2: tabs(),
    3: grid([(0, 96, 0, 290, 'Reset to defaults'), (0, 360, 290, 440, 'Shadow'),
             (1, 72, 0, 150, 'All text'), (1, 216, 150, 290, 'At choices'),
             (2, 72, 0, 150, 'Read only'), (2, 216, 150, 290, 'Normal'),
             (3, 72, 0, 150, 'Each chapter'), (3, 216, 150, 290, 'Medium'),
             (4, 72, 0, 150, 'Gothic'), (4, 216, 150, 290, 'Wide'),
             (5, 72, 0, 150, 'Mincho'), (5, 216, 150, 290, 'Unread'),
             (6, 72, 0, 150, 'Pop'), (6, 216, 150, 290, 'Read'),
             (7, 72, 0, 150, 'Rounded'), (7, 216, 150, 290, 'Outline')]),  # row 8 (ON / OFF) is already English
    4: options(['Screen mode', 'Auto-scroll', 'Wallpaper', 'Window style', 'Window opacity']),
    5: options(['BGM volume', 'Voice volume', 'SE volume', 'System volume', 'Lower BGM during voices']),
    7: options(['Text speed', 'Font', 'Read text colour', 'Text outline', 'Text shadow']),
    8: options(['Auto-advance speed', 'Skip mode', 'Stop skipping at choices', 'Auto quick save', 'Show help']),
    9: options(['Rear touch', 'Button layout']),
    # 19: slider-end marks in 32 px cells, too small for words:
    #     slow fast small big right left / up down dense thin dark bright
    19: [((32 * c, 32 * r, 32 * c + 32, 32 * r + 32), t, dict(size=20))
         for r, line in enumerate([['−', '+', '−', '+', '→', '←'], ['↑', '↓', '+', '−', '−', '+']])
         for c, t in enumerate(line)],
    # 21: button help; the page shows two columns of these, so a line gets 290 px like the JP did
    21: rows(['Auto mode on/off', 'Cancel, hide text, stop skipping', 'Quick save', 'Skip on/off',
              'Change pages (Save / Config)', 'Open backlog', 'Replay voice', 'Advance text',
              'Open menu', 'Open mode panel', 'Rewind while held', 'Hold to fast-forward, pick choice',
              'Switch screen mode', 'Confirm, advance text', 'Jump to next chapter', 'Jump to previous chapter'],
             0, 32, 19, [(119, 512, 125, 'left')], width=290),
    26: rows(['Shirou', 'Saber', 'Rin', 'Sakura', 'Illya', 'Taiga', 'Archer', 'Lancer', 'Rider', 'Caster',
              'Kojirou', 'Berserker', 'Gilgamesh', 'Hassan', 'Kiritsugu', 'Kirei', 'Shinji', 'Kuzuki', 'Issei',
              'Zouken', 'Ayako', 'Others', '???', 'Yukika', 'Kaede', 'Kane', 'Sella', 'Leysritt'],
             0, 24, 15, [(0, 128, 60, 'center'), (128, 256, 180, 'center')]),
    # buttons: text sits on opaque art, so the box is refilled from a clean column of the same button row
    27: [((35, 72 * s + 14, 112, 72 * s + 56), 'Mute', dict(center=(74, 72 * s + 34), size=20, bg_col=34))
         for s in range(4)],
    29: [b for s in range(4) for b in (
        ((20, 56 * s + 6, 118, 56 * s + 39), 'New BGM', dict(center=(67.5, 56 * s + 21.5), size=18, bg_col=17)),
        ((184, 56 * s + 6, 314, 56 * s + 39), 'Original BGM', dict(center=(249.5, 56 * s + 21.5), size=18, bg_col=17)))],
}


def pills(img, texts):
    """59: the in-game notices, one teal pill per 40 px row. A pill is a left cap, a flat middle and a
    right cap; the faintest pixel across all eleven rows is the bare pill (text and its outline only add
    alpha), so build that once and cut each row to its English. Shorter than the JP is always safe, the
    game crops the whole old rect and the rest is clear."""
    a = img.getchannel('A').load()
    ends = [max(x for x in range(img.width) if a[x, 40 * r + 20] > 30) + 1 for r in range(len(texts))]
    def bare(x_of):  # min-alpha over rows of the column at x_of(row end)
        return [min((img.getpixel((x_of(e), 40 * r + y)) for r, e in enumerate(ends)), key=lambda p: p[3]) for y in range(40)]
    cap = 10
    left = [bare(lambda e, x=x: x) for x in range(cap)]
    right = [bare(lambda e, x=x: e - cap + x) for x in range(cap)]
    flat = [min(col, key=lambda p: p[3]) for col in zip(*(bare(lambda e, x=x: x) for x in range(cap, min(ends) - cap)))]
    font = ImageFont.truetype(UPRIGHT, 19)
    for r, (t, e) in enumerate(zip(texts, ends)):
        w = cap + 2 + round(font.getlength(t)) + 2 + cap
        if w > e:
            print(f'  too long: {t!r} needs {w} px, the JP pill is {e}')
        y0 = 40 * r
        img.paste((0, 0, 0, 0), (0, y0, img.width, y0 + 40))
        for x, col in [*enumerate(left), *((w - cap + i, c) for i, c in enumerate(right))] + [(x, flat) for x in range(cap, w - cap)]:
            for y, px in enumerate(col):
                img.putpixel((x, y0 + y), px)
        label(img, (cap, y0 + 4, w - cap, y0 + 36), t, fill=(255, 255, 255), center=(cap + 2, y0 + 21), align='left',
              size=19, bg_col=cap, font=UPRIGHT, stroke=(50, 114, 113), width=e)


NOTICE = dict(fill=(70, 38, 60), glow=0, size=17, font=UPRIGHT)  # dark text on the lavender banner, between its icons
DISP = {
    16: [((21, 1, 154, 28), 'Quick saved', dict(NOTICE, center=(87.5, 15), bg_col=141))],
    44: [((21, 1, 154, 28), 'Tips updated', dict(NOTICE, center=(87.5, 15), bg_col=128))],
    49: [((2, 0, 480, 22), 'Install data unavailable, reading from the UMD',
          dict(bg_col=2, fill=(255, 255, 255), size=14, font=UPRIGHT, center=(6, 11), align='left'))],  # PSP leftover
    # zoom keys: L / R and the dots stay; the panel's bevel starts at x 141
    56: [((70, y - 16, 141, y + 16), t, dict(bg_col=15, fill=(255, 255, 255), center=(74, y), align='left'))
         for y, t in ((31.5, 'Shrink'), (66.5, 'Grow'))],
    59: lambda img: pills(img, [
        'Status and weapon info updated', 'Weapon info updated', 'Skipping to the next choice', 'Skip cancelled',
        'Quick saved', 'Status info updated', 'Auto mode on', 'Auto mode off', 'Sound settings updated',
        'Settings updated', 'Skipping to next choice or unread text']),
    61: rows(['Illya', 'Rin', 'Taiga', 'Yukika', 'Liz', '???'], 0, 36, 22, [(0, 84, 42, 'center')]),
}


UNDERLINED = (4, 5, 7, 8, 9)


def clean_underlines(imgs):
    """Old glyph glow bleeds onto the shared underline under long labels. The line is the same 1 px
    row under every label, so the faintest pixel across all of them is the bare line: stamp it back.
    imgs: [(image, number of labels)]. The line sits at 60r + 28, except the art's last row is 1 px
    lower, so find it: the row solid across 50 px (glyph strokes never are)."""
    rows = []
    for im, n in imgs:
        a = im.getchannel('A').load()
        for r in range(n):
            y = next(y for y in range(60 * r + 26, min(60 * r + 33, im.height))
                     if min(a[x, y] for x in range(10, 60)) >= 200)
            im.paste((0, 0, 0, 0), (0, 60 * r + 28, im.width, y))  # glyph glow above a low line
            rows.append((im, y))
    lines = [list(im.crop((0, y, im.width, y + 1)).get_flattened_data()) for im, y in rows]
    clean = Image.new('RGBA', (rows[0][0].width, 1))
    clean.putdata([min(px, key=lambda p: p[3]) for px in zip(*lines)])
    for im, y in rows:
        im.paste(clean, (0, y))


def _mean(px):
    px = list(px)
    return tuple(sum(p[i] for p in px) // len(px) for i in range(3)) if px else None


def label(img, box, text, fill=None, glow=110, glow_rgb=None, center=None, size=22, align='center', bg_col=None,
          width=None, font=FONT, stroke=None):
    """Replace what's in box with text in the game's glow style.

    Colours default to the ones in the box (bright core = fill, soft halo = glow colour).
    bg_col: the box sits on opaque art; rebuild it row by row from that clean column instead of clearing.
    width: most px the text may take (default: what the box allows); past it, it warns and shrinks.
    stroke: rgb of a hard outline drawn instead of the glow (the in-game notices).
    Vertical centring uses cap height, so descenders (p, y) don't push a word up."""
    x0, y0, x1, y1 = box = tuple(round(v) for v in box)
    old = list(img.crop(box).get_flattened_data())
    if bg_col is None:
        fill = fill or _mean(p for p in old if p[3] >= 230)
        glow_rgb = glow_rgb or _mean(p for p in old if 30 <= p[3] <= 120) or GLOW
        img.paste((0, 0, 0, 0), box)
    else:
        bright = sorted(old, key=lambda p: sum(p[:3]))[-max(1, len(old) // 30):]  # the old text's core
        fill = fill or _mean(bright)
        glow_rgb = glow_rgb or fill
        for y in range(y0, y1):
            img.paste(img.getpixel((bg_col, y)), (x0, y, x1, y + 1))
    face, font = font, ImageFont.truetype(font, size)
    cx, cy = center or ((x0 + x1) / 2, (y0 + y1) / 2)
    room = width or ((x1 - cx - 4) if align == 'left' else (x1 - x0) - 10)
    if font.getlength(text) > room:  # a smaller font looks off next to its neighbours: re-translate shorter instead
        print(f'  too long: {text!r} is {font.getlength(text):.0f} px, room {room:.0f}')
    while font.getlength(text) > room and size > 8:
        size -= 1
        font = ImageFont.truetype(face, size)
    ink = font.getbbox(text, anchor='ls')
    cap = font.getbbox('H', anchor='ls')
    x = cx - ink[0] if align == 'left' else cx - (ink[0] + ink[2]) / 2
    mask = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).text((x - x0, cy - y0 - (cap[1] + cap[3]) / 2), text, font=font, fill=255, anchor='ls')
    if stroke:
        halo, glow_rgb = mask.filter(ImageFilter.MaxFilter(5)).point(lambda v: v * 225 // 255), stroke
    else:
        halo = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2.5))
        halo = halo.point(lambda v: min(255, v * glow // 128))
    layer = Image.new('RGBA', mask.size, glow_rgb + (0,))
    layer.putalpha(halo)
    layer.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', mask.size, fill).split(), mask)))
    img.alpha_composite(layer, (x0, y0))


def main(tools, src, dst, preview=None):
    decomp = mzp.codec(tools)
    entries = mrgd.read_entries(Path(src).read_bytes())  # untouched art keeps its original bytes
    table = DISP if 'DISP' in Path(src).name.upper() else CONF
    imgs = {i: mzp.decode(entries[i], decomp) for i in table}
    if table is CONF:
        clean_underlines([(imgs[i], len(CONF[i])) for i in UNDERLINED])
    for i, edits in table.items():
        img = imgs[i]
        if callable(edits):
            edits(img)
            edits = []
        for box, text, style in edits:
            label(img, box, text, **style)
        entries[i] = mzp.encode(entries[i], img)
        if preview:
            mzp.decode(entries[i], decomp).save(Path(preview) / f'{i:02d}.png')  # what the game will see
    out = mrgd.build(entries)
    Path(dst).write_bytes(out)
    print(f'{len(table)} images redrawn -> {dst} ({len(out)} bytes, was {Path(src).stat().st_size})')


if __name__ == '__main__':
    main(*sys.argv[1:])
