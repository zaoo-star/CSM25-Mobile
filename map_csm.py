"""Generate and validate extraction metadata for the exact official CSM installer.
Clickteam block layout referenced from cicdec (BSD-3-Clause, William Engelmann).
"""
from pathlib import Path, PurePosixPath
import struct,mmap,bz2,zlib,json,hashlib,collections
F=Path("csm25_v2_install.exe")
SHA="23d3620c837abc45990126f66719204e9f1386242848e8fc70a62199eb450013"
with F.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==SHA
u=lambda b,p:struct.unpack_from('<I',b,p)[0]
h=lambda b,p:struct.unpack_from('<H',b,p)[0]
def decode(b,method):
 if method==0:return b
 if method==1:return zlib.decompress(b)
 if method==2:return bz2.decompress(b)
 raise ValueError(method)
with F.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
 p=b.find(b'wwgT)H')+6; blocks={}
 while p+8<=len(b):
  t=h(b,p);n=u(b,p+4);p+=8;assert p+n<=len(b);blocks[t]=(p,n);p+=n
 def unpack(code):
  p,n=blocks[code];x=decode(b[p+5:p+n],b[p+4]);assert len(x)==u(b,p);return x
 index=unpack(0x143a)
 print("registry block",unpack(0x1445).hex(),"count",u(index,0))
 data,ds=blocks[0x7f7f]
 out=[];types=collections.Counter();paths=set()
 p=4
 for i in range(u(index,0)):
  n=u(index,p);end=p+n;assert n>=6 and end<=len(index),(i,p,n)
  t=h(index,p+4);types[t]+=1
  if t==0:
   if index[p+9]==0xe2:
    size=0; dest=p+40; offset=cl=kind=0
   else:
    size,off,cl=struct.unpack_from('<III',index,p+24);dest=p+64
    offset=data+off+4
    kind=b[offset];offset+=1
   name=index[dest:end].split(b'\0',1)[0].decode('cp1250').replace('\\','/')
   parts=PurePosixPath(name).parts
   assert parts and parts[0]=='#InstallDir#' or parts and parts[0]=='#AppPath#' or parts and not parts[0].startswith('#'),repr(name)
   if parts[0].startswith('#'):parts=parts[1:]
   assert parts and all(x not in ('..','.') and ':' not in x for x in parts) and not name.startswith('/'),repr(name)
   name='/'.join(parts)
   assert name.casefold() not in paths,name
   paths.add(name.casefold())
   if size:
    assert offset+cl-1 <=len(b) and offset>data,(i,name,offset,cl,size,kind,data+ds); comp=cl-1
    if kind==0: comp=size
    payload=decode(b[offset:offset+comp],kind)
    assert len(payload)==size,(name,size,len(payload),kind)
    if name.lower().endswith('.exe'): print('GAME EXE',name,payload[:2],len(payload))
   else:comp=0;kind=0;offset=0
   out.append([name,offset,comp,size,kind])
  p=end
 print('types',types,'files',len(out),'methods',collections.Counter(x[-1] for x in out),'size',sum(x[3] for x in out))
 print('sample',out[:12],out[-5:])
 Path('archive-map.json').write_text(json.dumps(dict(size=F.stat().st_size,sha256=SHA,files=out),separators=(',',':'),ensure_ascii=False),encoding='utf-8')
