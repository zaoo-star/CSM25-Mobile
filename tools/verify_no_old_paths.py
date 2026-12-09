"""Fail the build if any old Winlator private path survived the relocation."""
import sys, tarfile, zstandard
from pathlib import Path
src = Path('winlator-app/app/src/main')
needles = [b'/data/data/com.winlator', b'/data/user/0/com.winlator']
bad = []
for p in (src / 'jniLibs').rglob('*.so'):
    b = p.read_bytes()
    for n in needles:
        if n in b: bad.append(f'{p.name}: {n.decode()} x{b.count(n)}')
for p in (src / 'java').rglob('*.java'):
    b = p.read_bytes()
    for n in needles:
        if n in b: bad.append(f'{p}: {n.decode()}')
for p in (src / 'assets').rglob('*.tzst'):
    with p.open('rb') as f, zstandard.ZstdDecompressor().stream_reader(f) as zr, tarfile.open(fileobj=zr, mode='r|') as t:
        for m in t:
            if any(n.decode() in m.linkname for n in needles): bad.append(f'{p.name}/{m.name} link -> {m.linkname}')
            if m.isreg():
                b = t.extractfile(m).read()
                for n in needles:
                    if n in b: bad.append(f'{p.name}/{m.name}: {n.decode()} x{b.count(n)}')
for line in bad: print('OLD PATH LEFT:', line)
print(f'checked, {len(bad)} problems')
sys.exit(1 if bad else 0)
