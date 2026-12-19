"""Port the PC Ultimate Edition English script onto a Vita allscr.mrg scene.

  python -I -X utf8 port.py <vita_scene.bin> <pc_jp.ks> <pc_en.ks> <out.bin>

How the mapping works:
  Vita JP line  --(fuzzy text match)-->  PC JP line  --(same *page, same slot)-->  PC EN line
PC JP and PC EN share *pageN labels, so EN is looked up per page. When a page has a different
number of lines in EN (translators sometimes merge lines), its EN lines fill the Vita slots in order.
"""
import difflib
import re
import sys
import textwrap
import unicodedata

WIDTH = 54  # half-width columns per Vita text line; ~58 fit, leave room for the page cursor
VITA_TEXT = re.compile(r'(_(?:ZM[0-9a-f]{5}|MSA2|MSAD)\()(\^*)(.*?)(@n)?$', re.S)


def pc_pages(path):
    """[(page, [text lines])] in order; text = what the reader sees on that line."""
    pages, cur = [], ['head', []]
    for line in open(path, encoding='utf-8').read().splitlines():
        s = line.strip()
        if s.startswith('*'):
            pages.append(cur)
            cur = [s.split('|')[0], []]
        elif s.startswith('@align') and 'text=' in s:
            cur[1].append(re.search(r'text="(.*)"', s).group(1))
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
    # Vita draws dashes with private codes (EC4A start, EC46 middle, EC48 end), one per [lineN] unit
    b = s.encode('cp932', 'surrogateescape')
    for code in (b'\xec\x4a', b'\xec\x46', b'\xec\x48'):
        b = b.replace(code, '―'.encode('cp932'))
    s = b.decode('cp932', 'ignore')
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
    s = re.sub(r'\[line(\d)\]', lambda m: DASH * 2 * int(m.group(1)), en)
    s = strip_ks(s).replace('―', '—')
    s = ''.join(ASCII.get(c, c) for c in unicodedata.normalize('NFKC', s))
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()  # é -> e; the font is ASCII-only
    indent = len(s) - len(s.lstrip(' '))
    lines = textwrap.wrap(s.strip(), WIDTH - indent, break_long_words=False) or ['']
    return re.sub(DASH + '+', lambda m: vita_dash(m.group()), ' ' * indent + '^'.join(lines))


def main(vita_bin, jp_ks, en_ks, out_bin):
    cmds = open(vita_bin, 'rb').read().decode('cp932', 'surrogateescape').split(';')
    vita = [(i, m) for i, c in enumerate(cmds) if (m := VITA_TEXT.match(c))]

    jp, en = pc_pages(jp_ks), pc_pages(en_ks)
    assert [p for p, _ in jp] == [p for p, _ in en], 'PC JP/EN page labels differ'
    slots = [(pi, li) for pi, (_, lines) in enumerate(jp) for li in range(len(lines))]
    jp_keys = [norm(jp[pi][1][li]) for pi, li in slots]
    vita_keys = [norm(m.group(3)) for _, m in vita]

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
                best = max(range(b, b1), default=None,
                           key=lambda j: difflib.SequenceMatcher(None, vita_keys[a], jp_keys[j]).ratio())
                if best is not None and difflib.SequenceMatcher(None, vita_keys[a], jp_keys[best]).ratio() > 0.6:
                    match[a], b = best, best + 1

    # PC slot -> EN text, page by page.
    en_of = {}
    for pi, (_, jl) in enumerate(jp):
        el = en[pi][1]
        for li in range(len(jl)):
            en_of[(pi, li)] = el[li] if len(el) == len(jl) else (
                ' '.join(el[li:]) if li == len(jl) - 1 else el[li] if li < len(el) else '')

    done = 0
    for k, (ci, m) in enumerate(vita):
        if k in match:
            cmds[ci] = m.group(1) + m.group(2) + to_vita(en_of[slots[match[k]]]) + (m.group(4) or '')
            done += 1
        else:
            print(f'  unmatched vita line {k}: {m.group(3)[:50]}', file=sys.stderr)
    open(out_bin, 'wb').write(';'.join(cmds).encode('cp932', 'surrogateescape'))
    uneven = sum(len(e[1]) != len(j[1]) for j, e in zip(jp, en))
    print(f'{done}/{len(vita)} Vita lines translated, {uneven} pages with uneven EN line counts')


if __name__ == '__main__':
    main(*sys.argv[1:])
