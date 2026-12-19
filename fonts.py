"""Give the Pop and Rounded fonts Gothic's Latin letters.

Each font (gotn/gotf Gothic, seif/sein Mincho, marn/marf Rounded, popn/popf Pop) is a mrgd00 of
22 glyph pages; page 1 holds the half-width set (ASCII + half-width kana) in 21x36 cells. Pop's and
Rounded's Latin glyphs are wide and the engine clips their right side in play ("lunch" -> "lurch"),
while Gothic's render clean. Swapping in Gothic's page fixes English and leaves the kanji/kana alone.
Mincho (the default) keeps its own letters: they render fine and the user likes them.

usage: python -I fonts.py <game image dir> <out dir>    (writes marn/marf/popn/popf.mrg)
"""
import sys
from pathlib import Path

import mrgd

LATIN = 1  # page index of the half-width set


def main(image, out):
    image, out = Path(image), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for kind in 'nf':
        gothic = mrgd.read_entries((image / f'got{kind}.mrg').read_bytes())
        for name in (f'mar{kind}', f'pop{kind}'):
            pages = mrgd.read_entries((image / f'{name}.mrg').read_bytes())
            pages[LATIN] = gothic[LATIN]
            (out / f'{name}.mrg').write_bytes(mrgd.build(pages))
            print(f'{name}.mrg: Latin page from got{kind}')


if __name__ == '__main__':
    main(*sys.argv[1:])
