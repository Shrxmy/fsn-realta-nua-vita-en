"""Port the PC Ultimate Edition English script onto a Vita allscr.mrg scene.

  python -I -X utf8 port.py <allscr_dir> <pc_dir> <out_dir> [scene_glob]

allscr_dir: entries from `mrgd.py unpack`; pc_dir: jp/ and en/ scene .ks files (UTF-8, from xp3.py),
plus po/translation.po from patch_lang_english.xp3 (scene titles).
Writes out_dir/NNNN.bin for every scene that has a PC match or a scene title, plus report.txt.

How the mapping works:
  Vita JP line  --(fuzzy text match)-->  PC JP line  --(same *page, same slot)-->  PC EN line
PC JP and PC EN share *pageN labels, so EN is looked up per page. When a page has a different
number of lines in EN (translators sometimes merge lines), its EN lines fill the Vita slots in order.
"""
import difflib
import fnmatch
import re
import sys
import textwrap
import unicodedata
from pathlib import Path

# Half-width columns per Vita text line. The engine hard-breaks at 55 (ruler test), but in play
# 53-col lines still spill their last word or period, apparently room kept for the page cursor. 52 fits.
WIDTH = 52
LABEL = re.compile(r'\*[A-Za-z_]\w*(\||$)')
VITA_TEXT = re.compile(r'(_(?:ZM[0-9a-f]{5}|MSA2|MSAD)\()(\^*)(.*?)((?:@[a-z])*)$', re.S)
DOUBLE = '\x02'  # joins the two halves of simultaneous speech (PC @doublecolumn, Vita @u..^@l..)

# Vita-only system lines with no PC source; translated by hand.
FIXED = {'この先はタイガー道場です。アドバイスを受けますか？': 'Ahead lies the Tiger Dojo. Will you seek its advice?'}


def pc_pages(path):
    """[(page, [text lines])] in order; text = what the reader sees on that line."""
    pages, cur = [], ['head', []]
    for line in open(path, encoding='utf-8').read().splitlines():
        s = line.strip()
        if LABEL.match(s):  # *page12| or *ad; not story text like "*Brrrrrr* Leaving..."
            pages.append(cur)
            cur = [s.split('|')[0], []]
        elif s.startswith('@align') and 'text=' in s:
            m = re.search(r'text=(?:"([^"]*)"|(\S+))', s)
            cur[1].append(m.group(1) if m.group(1) is not None else m.group(2))
        elif s.startswith('@doublecolumn'):
            # values are split on ASCII spaces only: JP values may contain or start with U+3000
            v = {k: a or b for k, a, b in re.findall(r'(upper|lower)=(?:"([^"]*)"|([^ ]+))', s)}
            cur[1].append(DOUBLE + v['upper'] + DOUBLE + v['lower'])
        elif s and s[0] not in '@;':
            cur[1].append(line.rstrip())  # keep the narration indent
    pages.append(cur)
    return pages


def strip_ks(s):
    s = re.sub(r'\[ruby[^\]]*\]', '', s)
    s = re.sub(r'\[line(\d)\]', lambda m: '―' * int(m.group(1)), s)
    return re.sub(r'\[[^\]]*\]', '', s)


def norm(s):
    """Comparison key: drop markup, ruby readings, Vita control codes and punctuation."""
    s = re.sub(r'<([^,>]*),[^>]*>', r'\1', s)                    # Vita ruby <base,reading>
    s = re.sub(r'@s\(\d+\)|@[a-z]|\^', '', s)
    # Vita draws dashes with private codes (EC4A start, EC46 middle, EC48 end), one per [lineN] unit.
    # Byte 0xEC isn't valid CP932, so it arrives here as the surrogate \udcec followed by J/F/H.
    s = re.sub('\udcec[JFH]', '―', s)
    s = re.sub('\udcec.', '', s)
    # dashes stay in the key: lines like 「――っ」 are otherwise nearly empty
    return ''.join(c for c in strip_ks(s) if c == '―' or unicodedata.category(c)[0] in 'LN')


ASCII = {'‘': "'", '’': "'", '“': '"', '”': '"', '…': '...', '—': '--', '―': '--', '–': '-',
         ';': ',', '@': 'at', '^': '', '<': '(', '>': ')', '\u3000': '  '}


DASH = '\x01'  # placeholder for one full-width dash unit while wrapping (2 columns)


def vita_dash(run):
    """A run of placeholders -> the Vita's own connected dash glyph codes."""
    n = max(2, len(run) // 2)
    return '\udcecJ' + '\udcecF' * (n - 2) + '\udcecH'  # bytes EC4A EC46.. EC48 via surrogateescape


def to_vita(en):
    """Clean EN text: KiriKiri tags out, Vita-unsafe characters swapped, wrapped with ^."""
    if en.startswith(DOUBLE):
        upper, lower = en[1:].split(DOUBLE)
        return '@u' + to_vita(upper) + '^@l' + to_vita(lower)
    s = re.sub(r'\[line(\d)\]', lambda m: DASH * 2 * int(m.group(1)), en)
    s = strip_ks(s).replace('―', '—')
    s = ''.join(ASCII.get(c, c) for c in unicodedata.normalize('NFKC', s))
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()  # é -> e; the font is ASCII-only
    # PC sometimes pads with dozens of spaces to push text right; keep at most half a line of that
    indent = min(len(s) - len(s.lstrip(' ')), WIDTH // 2)
    # only the first line carries the indent; continuation lines start at the margin
    lines = textwrap.wrap(s.strip(), WIDTH, initial_indent=' ' * indent, break_long_words=False) or ['']
    return re.sub(DASH + '+', lambda m: vita_dash(m.group()), '^'.join(lines))


def port_scene(vita, jp_ks, en_ks):
    """Translate one decompressed Vita scene. Returns (new bytes, translated, total, unmatched JP lines)."""
    cmds = vita.decode('cp932', 'surrogateescape').split(';')
    lines = [(i, m) for i, c in enumerate(cmds) if (m := VITA_TEXT.match(c))]

    jp, en = pc_pages(jp_ks), pc_pages(en_ks)
    assert [p for p, _ in jp] == [p for p, _ in en], 'PC JP/EN page labels differ'
    slots = [(pi, li) for pi, (_, pl) in enumerate(jp) for li in range(len(pl))]
    jp_keys = [norm(jp[pi][1][li]) for pi, li in slots]
    vita_keys = [norm(m.group(3)) for _, m in lines]

    # Vita line k -> PC slot; exact runs first, then fuzzy pairs inside each changed block.
    match = {}
    sm = difflib.SequenceMatcher(None, vita_keys, jp_keys, autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == 'equal':
            match.update({a0 + k: b0 + k for k in range(a1 - a0)})
        elif tag == 'replace' and a1 - a0 == b1 - b0:  # same shape: the lines were just reworded
            match.update({a0 + k: b0 + k for k in range(a1 - a0)})
        elif tag == 'replace':
            b = b0
            for a in range(a0, a1):
                ratio = lambda j: difflib.SequenceMatcher(None, vita_keys[a], jp_keys[j]).ratio()
                best = max(range(b, b1), default=None, key=ratio)
                if best is not None and ratio(best) > 0.6:
                    match[a], b = best, best + 1

    # PC slot -> EN text, page by page; pages with a different EN line count fill slots in order.
    en_of = {}
    for pi, (_, jl) in enumerate(jp):
        el = en[pi][1]
        for li in range(len(jl)):
            en_of[(pi, li)] = el[li] if len(el) == len(jl) else (
                ' '.join(el[li:]) if li == len(jl) - 1 else el[li] if li < len(el) else '')

    unmatched = []
    for k, (ci, m) in enumerate(lines):
        if k in match:
            cmds[ci] = m.group(1) + m.group(2) + to_vita(en_of[slots[match[k]]]) + m.group(4)
        elif m.group(3).strip() in FIXED:
            cmds[ci] = m.group(1) + m.group(2) + to_vita(FIXED[m.group(3).strip()]) + m.group(4)
        else:
            unmatched.append(m.group(3))
    out = ';'.join(cmds).encode('cp932', 'surrogateescape')
    return out, len(lines) - len(unmatched), len(lines), unmatched


TITLE = re.compile(r'(f\.scripttitle=|_LVSV\()([^;]*)')  # the scene title Save/Load and the flowchart show


def po_table(path):
    """msgid -> msgstr of a gettext .po, keyed on letters and digits only: the Vita writes
    '2日前-プロローグ' and 'YoureMyOnlyStar' where the PC has '2日前/プロローグ' and 'Youre My Only Star'."""
    text = Path(path).read_text(encoding='utf-8')
    unq = lambda block: ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', block)).replace('\\"', '"').replace('\\n', ' ')
    pairs = re.findall(r'^msgid ((?:".*"\n)+)msgstr ((?:".*"\n?)+)', text, re.M)
    return {title_key(unq(i)): unq(t) for i, t in pairs if unq(t)}


def title_key(s):
    return ''.join(c for c in unicodedata.normalize('NFKC', s) if unicodedata.category(c)[0] in 'LN')


TITLE_MAX = 60  # save-slot title buffer is 60 CP932 bytes (engine auto-squishes to fit left of the date)


def trim_title(s, limit=TITLE_MAX):
    """Fit a scene title into the 60-byte save buffer without chopping mid-word."""
    if len(s.encode('cp932')) <= limit:
        return s
    # Drop trailing words/chars until it fits with '...' (3 bytes).
    out = s
    while len(out.encode('cp932')) > limit - 3:
        cut = out.rfind(' ')
        out = out[:cut] if cut > 0 else out[:-1]
    return out.rstrip(' -/:,，') + '...'


def port_titles(data, table):
    """Swap every scene title in one script for its PC English. Returns (bytes, swapped, missed)."""
    text, missed = data.decode('cp932', 'surrogateescape'), []

    def swap(m):
        en = table.get(title_key(m.group(2)))
        if en is None:
            missed.append(m.group(2))
            return m.group()
        en = ''.join(ASCII.get(c, c) for c in unicodedata.normalize('NFKC', en))
        en = unicodedata.normalize('NFKD', en).encode('ascii', 'ignore').decode().strip()
        # _LVSV( splits arguments on ASCII ',', so swap ', ' for full-width '，' (same 2-byte cost, safe).
        en = en.replace(', ', '，').replace(',', '，')
        return m.group(1) + trim_title(en)

    text, n = TITLE.subn(swap, text)
    return text.encode('cp932', 'surrogateescape'), n - len(missed), missed


def scene_names(allscr):
    """Entry 0000 is a table of 32-byte records (CP932 name, NUL pad, CRLF); scene i is entry i+3."""
    b = (allscr / '0000.bin').read_bytes()
    return [b[i:i + 30].rstrip(b'\0 ').decode('cp932') for i in range(0, len(b), 32)]


def resolve(allscr, pc):
    """[(entry file, PC scene name)] for every Vita scene we can pair with a PC script.

    The Vita name table chops the front off long names ('セイバールート十一日目-00' is stored as
    '一日目-00'), so names that don't match exactly are resolved by suffix + shared text."""
    names = scene_names(allscr)
    files = {p.stem for p in (pc / 'jp').glob('*.ks') if (pc / 'en' / p.name).exists()}
    pairs = {i: n for i, n in enumerate(names) if n in files}
    free = files - set(pairs.values())
    keys = lambda texts: {k for k in map(norm, texts) if len(k) > 4}  # short lines are too generic
    for i, n in enumerate(names):
        cands = [f for f in free if n and f.endswith(n)] if i not in pairs else []
        if not cands:
            continue
        vita = (allscr / f'{i + 3:04d}.bin').read_bytes().decode('cp932', 'surrogateescape').split(';')
        vk = keys(m.group(3) for c in vita if (m := VITA_TEXT.match(c)))
        score = {f: len(vk & keys(t for _, ts in pc_pages(pc / 'jp' / f'{f}.ks') for t in ts)) / max(len(vk), 1)
                 for f in cands}
        best = max(cands, key=score.get)
        # console rewrites keep only part of the PC text; wrong candidates score ~0, so 25% is safe
        if score[best] > 0.25:
            pairs[i] = best
            free.discard(best)
    return [(f'{i + 3:04d}.bin', pairs[i]) for i in sorted(pairs)]


def main(allscr, pc, out, pattern='*'):
    allscr, pc, out = Path(allscr), Path(pc), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    report, done_all, total_all, written = [], 0, 0, set()
    for entry, name in resolve(allscr, pc):
        if not fnmatch.fnmatch(name, pattern):
            continue
        jp, en = pc / 'jp' / f'{name}.ks', pc / 'en' / f'{name}.ks'
        try:
            data, done, total, unmatched = port_scene((allscr / entry).read_bytes(), jp, en)
        except Exception as e:  # one odd scene shouldn't sink the batch; it stays Japanese
            report.append(f'{entry} {name}: ERROR {type(e).__name__}: {e}')
            continue
        (out / entry).write_bytes(data)
        written.add(entry)
        done_all, total_all = done_all + done, total_all + total
        report.append(f'{entry} {name}: {done}/{total}')
        report += [f'    unmatched: {u[:60]}' for u in unmatched]
    # scene titles live in hub scripts too, so this pass covers every entry, ported or not
    table, swapped, missed = po_table(pc / 'po' / 'translation.po'), 0, set()
    table[title_key('ラストエピソード')] = 'Last Episode'  # Vita-only bonus scene; the PC has no title for it
    for src in sorted(allscr.glob('[0-9][0-9][0-9][0-9].bin')):
        done = out / src.name  # this run's output only: an older run's titles are English already
        data, n, miss = port_titles((done if src.name in written else src).read_bytes(), table)
        if n:
            done.write_bytes(data)
        swapped, missed = swapped + n, missed | set(miss)
    report += [f'titles: {swapped} swapped'] + [f'    title missed: {t}' for t in sorted(missed)]
    print(f'titles: {swapped} swapped, {len(missed)} distinct missed')
    (out / 'report.txt').write_text('\n'.join(report) + '\n', encoding='utf-8', errors='backslashreplace')
    print(f'{len([r for r in report if not r.startswith(" ")])} scenes, '
          f'{done_all}/{total_all} lines translated ({done_all / max(total_all, 1):.1%}); see {out / "report.txt"}')


if __name__ == '__main__':
    main(*sys.argv[1:])
