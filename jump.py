"""Build a test-only allscr.mrg where New Game jumps straight to any chosen scene.

  python jump.py <hunex_tools_dir> <base.mrg> <allscr_dir> <edit_dir> <target> <out.mrg>
  python jump.py --list <allscr_dir> [pattern]

<target> can be:
  - an entry number: 0709, 709, or 0709.bin
  - a scene-name glob matched against 0000.bin (e.g. '*十一日目-00')
  - 'debug' to jump straight into the engine's built-in *debug_mode menu in 0004.bin

Works by swapping entry 0237 (Prologue Day 1) in <base.mrg> so only 1-2 entries are
recompressed (~0.5 s). Never ship a jump build; keep <base.mrg> as your clean full build.
"""
import fnmatch
import re
import sys
from io import BytesIO
from pathlib import Path

from mrgd import build, read_entries
from port import scene_names

PROLOGUE_HUB = 236   # 0236.bin: sets f.scripttitle and _BCALs プロローグ1日目.ks
PROLOGUE_DAY1 = 237  # 0237.bin: first scene New Game runs
DEBUG_SCENE = 4      # 0004.bin: Saber Day 1-00, which carries *debug_mode


def resolve_target(allscr_dir, target):
    names = scene_names(allscr_dir)
    if target.lower() == 'debug':
        return DEBUG_SCENE, names[DEBUG_SCENE - 3], True
    m = re.fullmatch(r'(\d+)(?:\.bin)?', target)
    if m:
        idx = int(m.group(1))
        name = names[idx - 3] if 3 <= idx < len(names) + 3 else '(no name)'
        return idx, name, False
    hits = [(i + 3, n) for i, n in enumerate(names) if fnmatch.fnmatch(n, target)]
    if not hits:
        sys.exit(f'no scene matching {target!r}; try --list')
    if len(hits) > 1:
        preview = '\n'.join(f'  {i:04d}  {n}' for i, n in hits[:20])
        sys.exit(f'{len(hits)} scenes match {target!r}, be more specific:\n{preview}')
    return hits[0][0], hits[0][1], False


def load_scene(allscr_dir, edit_dir, idx):
    p = edit_dir / f'{idx:04d}.bin'
    if p.exists():
        return p.read_bytes(), 'edit'
    return (allscr_dir / f'{idx:04d}.bin').read_bytes(), 'orig'


def main(argv):
    if len(argv) >= 2 and argv[0] == '--list':
        allscr_dir = Path(argv[1])
        pat = argv[2] if len(argv) > 2 else '*'
        for i, n in enumerate(scene_names(allscr_dir)):
            if fnmatch.fnmatch(n, pat):
                print(f'{i + 3:04d}  {n}')
        return

    if len(argv) != 6:
        sys.exit(__doc__.strip())

    tools, base_mrg, allscr_dir, edit_dir, target, out_mrg = argv
    allscr_dir, edit_dir = Path(allscr_dir), Path(edit_dir)

    sys.path.insert(0, str(Path(tools) / 'tools'))
    from mzx.comp_mzx0 import mzx0_compress

    idx, name, is_debug = resolve_target(allscr_dir, target)
    raw, src = load_scene(allscr_dir, edit_dir, idx)
    if is_debug:
        text = raw.decode('cp932', 'surrogateescape')
        patched, n = re.subn(r'_IFF2\(G099,ne,0,debug_mode', '_GOTO(debug_mode', text, count=1)
        assert n == 1, 'could not find debug_mode gate in 0004.bin'
        raw = patched.encode('cp932', 'surrogateescape')

    entries = read_entries(Path(base_mrg).read_bytes())
    entries[PROLOGUE_DAY1] = bytes(mzx0_compress(BytesIO(raw), len(raw), xorff=True))

    # Keep 0236.bin's initial f.scripttitle in sync with the target scene's _LVSV( title, if any.
    text = raw.decode('cp932', 'surrogateescape')
    m = re.search(r'_LVSV\(([^;]*)', text)
    if m:
        hub_raw, _ = load_scene(allscr_dir, edit_dir, PROLOGUE_HUB)
        hub_text = hub_raw.decode('cp932', 'surrogateescape')
        hub_text = re.sub(r'f\.scripttitle=[^;]*', f'f.scripttitle={m.group(1)}', hub_text, count=1)
        hub_bytes = hub_text.encode('cp932', 'surrogateescape')
        entries[PROLOGUE_HUB] = bytes(mzx0_compress(BytesIO(hub_bytes), len(hub_bytes), xorff=True))

    Path(out_mrg).write_bytes(build(entries))
    mode = 'debug menu via ' if is_debug else ''
    print(f'New Game -> {mode}{idx:04d}.bin ({name}, {src}) -> {out_mrg}')


if __name__ == '__main__':
    main(sys.argv[1:])
