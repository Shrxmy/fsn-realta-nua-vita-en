"""Minimal KiriKiri XP3 (v2) reader: list or extract files matching a glob.

usage: python -I xp3.py <archive.xp3> list [glob]
       python -I xp3.py <archive.xp3> extract <out_dir> [glob]
"""
import fnmatch
import struct
import sys
import zlib
from pathlib import Path

MAGIC = b'XP3\r\n \n\x1a\x8b\x67\x01'


def read_index(f):
    assert f.read(11) == MAGIC, 'not an XP3 archive'
    ofs, = struct.unpack('<Q', f.read(8))
    if ofs == 0x17:  # v2 header: skip to the real index pointer
        f.seek(0x17)
        f.read(1 + 8)  # 0x80 flag + reserved
        ofs, = struct.unpack('<Q', f.read(8))
    f.seek(ofs)
    flag = f.read(1)[0]
    if flag & 1:
        packed, raw = struct.unpack('<QQ', f.read(16))
        index = zlib.decompress(f.read(packed))
        assert len(index) == raw
    else:
        size, = struct.unpack('<Q', f.read(8))
        index = f.read(size)
    return index


def files(index):
    pos = 0
    while pos < len(index):
        tag, size = index[pos:pos + 4], struct.unpack_from('<Q', index, pos + 4)[0]
        body, pos = index[pos + 12:pos + 12 + size], pos + 12 + size
        if tag != b'File':
            continue  # e.g. protection chunks; nothing to extract there
        name, segs, enc = None, [], 0
        p = 0
        while p < len(body):
            ctag, csize = body[p:p + 4], struct.unpack_from('<Q', body, p + 4)[0]
            c = body[p + 12:p + 12 + csize]
            if ctag == b'info':
                enc, _, _, nlen = struct.unpack_from('<IQQH', c)
                name = c[22:22 + nlen * 2].decode('utf-16-le')
            elif ctag == b'segm':
                segs = [struct.unpack_from('<IQQQ', c, i) for i in range(0, len(c), 28)]
            p += 12 + csize
        yield name, enc, segs


def read_file(f, segs):
    out = bytearray()
    for flags, ofs, raw, packed in segs:
        f.seek(ofs)
        d = f.read(packed)
        out += zlib.decompress(d) if flags & 7 == 1 else d
    return bytes(out)


def main(arc, verb, *rest):
    with open(arc, 'rb') as f:
        entries = list(files(read_index(f)))
        if verb == 'list':
            pat = rest[0] if rest else '*'
            for name, enc, segs in entries:
                if fnmatch.fnmatch(name, pat):
                    print(f'{sum(s[2] for s in segs):>10} {"E" if enc else " "} {name}')
            print(len(entries), 'files total', file=sys.stderr)
        elif verb == 'extract':
            out, pat = Path(rest[0]), rest[1] if len(rest) > 1 else '*'
            n = 0
            for name, enc, segs in entries:
                if not fnmatch.fnmatch(name, pat):
                    continue
                dst = out / name
                # archive names come from an untrusted file: refuse anything escaping out_dir
                if not dst.resolve().is_relative_to(out.resolve()):
                    raise ValueError(f'unsafe path in archive: {name!r}')
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(read_file(f, segs))
                n += 1
            print(n, 'files extracted', file=sys.stderr)


if __name__ == '__main__':
    main(*sys.argv[1:])
