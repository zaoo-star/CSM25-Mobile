from pathlib import Path
import zstandard,tarfile
needle=b'/data/data/com.winlator'
needle2=b'/data/user/0/com.winlator'
for file in Path('winlator-app/app/src/main/assets').rglob('*.tzst'):
 with file.open('rb') as f, zstandard.ZstdDecompressor().stream_reader(f) as zr, tarfile.open(fileobj=zr,mode='r|') as t:
  for m in t:
   if needle.decode() in m.linkname or needle2.decode() in m.linkname: print(file.name,m.name,'link',m.linkname)
   if m.isreg():
    b=t.extractfile(m).read()
    if needle in b or needle2 in b: print(file.name,m.name,b.count(needle),b.count(needle2))
