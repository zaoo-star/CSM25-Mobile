"""Generate extraction metadata (file map) for an official CSM Clickteam installer.

Usage: python map_installer.py INSTALLER.exe OUT.json

Clickteam block layout referenced from cicdec (BSD-3-Clause, William Engelmann).
Every file is fully decompressed once here to prove the map is correct.
"""
import bz2, collections, hashlib, json, mmap, struct, sys, zlib
from pathlib import Path, PurePosixPath

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
sha = hashlib.sha256(src.read_bytes()).hexdigest()
u = lambda b, p: struct.unpack_from('<I', b, p)[0]
h = lambda b, p: struct.unpack_from('<H', b, p)[0]


def decode(b, method):
    if method == 0: return b
    if method == 1: return zlib.decompress(b)
    if method == 2: return bz2.decompress(b)
    raise ValueError(method)


with src.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as b:
    p = b.find(b'wwgT)H')
    assert p >= 0, 'not a Clickteam installer (signature wwgT)H not found)'
    p += 6
    blocks = {}
    while p + 8 <= len(b):
        t = h(b, p); n = u(b, p + 4); p += 8
        assert p + n <= len(b); blocks[t] = (p, n); p += n
    print('blocks', sorted(hex(k) for k in blocks))

    def unpack(code):
        p, n = blocks[code]
        x = decode(b[p + 5:p + n], b[p + 4]); assert len(x) == u(b, p); return x

    index = unpack(0x143a)
    data, ds = blocks[0x7f7f]
    out = []; types = collections.Counter(); paths = set(); exes = []
    p = 4
    for i in range(u(index, 0)):
        n = u(index, p); end = p + n; assert n >= 6 and end <= len(index), (i, p, n)
        t = h(index, p + 4); types[t] += 1
        if t == 0:
            if index[p + 9] == 0xe2:
                size = 0; dest = p + 40; offset = cl = kind = 0
            else:
                size, off, cl = struct.unpack_from('<III', index, p + 24); dest = p + 64
                offset = data + off + 4
                kind = b[offset]; offset += 1
            name = index[dest:end].split(b'\0', 1)[0].decode('cp1250').replace('\\', '/')
            parts = PurePosixPath(name).parts
            assert parts and (parts[0] in ('#InstallDir#', '#AppPath#') or not parts[0].startswith('#')), repr(name)
            if parts[0].startswith('#'): parts = parts[1:]
            assert parts and all(x not in ('..', '.') and ':' not in x for x in parts) and not name.startswith('/'), repr(name)
            name = '/'.join(parts)
            assert name.casefold() not in paths, name
            paths.add(name.casefold())
            if size:
                assert offset + cl - 1 <= len(b) and offset > data, (i, name, offset, cl, size, kind)
                comp = cl - 1
                if kind == 0: comp = size
                payload = decode(b[offset:offset + comp], kind)
                assert len(payload) == size, (name, size, len(payload), kind)
                if name.lower().endswith('.exe'):
                    exes.append((name, size, payload[:2].decode('latin1')))
            else:
                comp = 0; kind = 0; offset = 0
            out.append([name, offset, comp, size, kind])
        p = end

info = dict(size=src.stat().st_size, sha256=sha, files=len(out),
            unpacked=sum(x[3] for x in out), methods=dict(collections.Counter(x[4] for x in out)),
            max_file=max(x[3] for x in out), exes=exes,
            top=sorted(collections.Counter(x[0].split('/')[0] for x in out).most_common(15)))
print(json.dumps(info, ensure_ascii=False, indent=1))
dst.write_text(json.dumps(dict(size=info['size'], sha256=sha, files=out), separators=(',', ':'), ensure_ascii=False), encoding='utf-8')
Path(str(dst) + '.info.json').write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf-8')
