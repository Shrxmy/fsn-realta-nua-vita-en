"""Swap named entries of allpac.hed/.nam/.mrg (the 1.5 GB asset archive) in place.

Entries can't move: the game preloads the UI parts as one block and crashes if one is relocated
(seen in Vita3K). So a new entry must fit in the old one's slot, i.e. up to where the next entry
starts. The first write to each slot saves its original bytes next to the archive; `restore`
puts every saved slot and the original .hed back. Index layout per Nanashi3's hedutil.py.

usage:
  python -I allpac.py <hunex_tools_dir> put     <image_dir> <ENTRY_NAME> <new_file>
  python -I allpac.py <hunex_tools_dir> restore <image_dir>
"""
import sys
from pathlib import Path


def main(tools, verb, img, name=None, new=None):
    sys.path.insert(0, str(Path(tools) / 'tools'))
    from hedutil import HedEntry
    img = Path(img)
    hed, mrg, bak = img / 'allpac.hed', img / 'allpac.mrg', img / 'allpac.orig'
    if verb == 'restore':
        h = bytearray((bak / 'allpac.hed').read_bytes())
        with open(mrg, 'r+b') as f:
            for p in bak.glob('*.slot'):
                f.seek(HedEntry(h[int(p.stem) * 8:][:8]).offset)
                f.write(p.read_bytes())
                p.unlink()
        hed.write_bytes(h)
        (bak / 'allpac.hed').unlink()
        bak.rmdir()
        print('allpac restored')
        return

    bak.mkdir(exist_ok=True)
    if not (bak / 'allpac.hed').exists():
        (bak / 'allpac.hed').write_bytes(hed.read_bytes())
    orig = (bak / 'allpac.hed').read_bytes()
    nam = (img / 'allpac.nam').read_bytes()
    names = [nam[i:i + 32].split(b'\0')[0].decode('cp932') for i in range(0, len(nam), 32)]
    i = names.index(name)
    e, nxt = HedEntry(orig[i * 8:][:8]), HedEntry(orig[i * 8 + 8:][:8])
    slot = nxt.offset - e.offset
    data = Path(new).read_bytes()
    assert len(data) <= slot, f'{name}: {len(data)} bytes does not fit its {slot}-byte slot'
    with open(mrg, 'r+b') as f:
        saved = bak / f'{i}.slot'
        if not saved.exists():
            f.seek(e.offset)
            saved.write_bytes(f.read(slot))
        f.seek(e.offset)
        f.write(data + b'\0' * (slot - len(data)))
    e.size = len(data)
    h = bytearray(hed.read_bytes())
    h[i * 8:i * 8 + 8] = e.to_block(8)
    assert HedEntry(h[i * 8:][:8]).size == len(data), 'hed cannot encode this size'
    hed.write_bytes(h)
    print(f'{name}: {len(data)} of {slot} bytes, in place')


if __name__ == '__main__':
    main(*sys.argv[1:])
