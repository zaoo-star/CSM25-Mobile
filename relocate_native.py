from pathlib import Path
src=Path('winlator-app/app/src/main')
old=b'/data/data/com.winlator/'
new=b'/data/data/cz.csm.mobil/'
assert len(new)==len(old)
for p in (src/'jniLibs').rglob('*.so'):
 b=p.read_bytes()
 if old in b:
  print(p.name,b.count(old))
  p.write_bytes(b.replace(old,new))
for p in (src/'cpp').rglob('*.h'):
 b=p.read_bytes()
 if old in b:p.write_bytes(b.replace(old,new))
p=src/'java/com/winlator/core/AppUtils.java'
b=p.read_bytes();p.write_bytes(b.replace(old,new))
# The upstream guest runtime embeds its private Android path in the loader,
# fonts, ALSA, X11, Vulkan and Box64. Repackage with equal-length replacement.
import io,os,tarfile,zstandard
old=old.rstrip(b'/')
new=new.rstrip(b'/')
for p in (src/'assets').rglob('*.tzst'):
 tmp=p.with_suffix('.relocated')
 changes=0
 with p.open('rb') as f, zstandard.ZstdDecompressor().stream_reader(f) as zr, tarfile.open(fileobj=zr,mode='r|') as inp, tmp.open('wb') as out, zstandard.ZstdCompressor(level=7).stream_writer(out) as zw, tarfile.open(fileobj=zw,mode='w|',format=tarfile.PAX_FORMAT) as tar:
  for m in inp:
   if not m.isreg():
    if old.decode() in m.linkname:
     changes+=1
     m.linkname=m.linkname.replace(old.decode(),new.decode())
     if 'linkpath' in m.pax_headers: m.pax_headers['linkpath']=m.linkname
    tar.addfile(m)
    continue
   b=inp.extractfile(m).read()
   if old in b:
    changes+=b.count(old)
    b=b.replace(old,new)
   tar.addfile(m,io.BytesIO(b))
 if changes:
  print(p.name,changes,flush=True)
  os.replace(tmp,p)
 else:tmp.unlink()
