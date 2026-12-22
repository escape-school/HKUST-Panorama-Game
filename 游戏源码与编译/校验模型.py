"""Verify each native scene block and optionally compare with the export."""
import sys,struct,zlib,hashlib
from pathlib import Path

def inspect_model(p):
    with p.open('rb') as f:
        if f.read(9)!=b'BLENDER-v':raise ValueError('Expected an uncompressed Blender model')
        f.seek(12)
        entries={}
        while True:
            typ,size,ptr,sdna,n=struct.unpack('<4sIQii',f.read(24))
            if typ==b'ENDB':break
            start=f.tell()
            if typ==b'DATA' and size>=128 and f.read(8)==b'CWB79BL1':
                name,limit,offset,count,crc=struct.unpack('<96sQQII',f.read(120))
                name=name.split(b'\0',1)[0].decode('utf8')
                if count+128!=size or count>32*1024*1024 or not count:raise ValueError(name)
                entries.setdefault(name,[]).append((offset,f.tell(),count,crc,limit))
            f.seek(start+size)
    if len(entries)!=42:raise ValueError(len(entries))
    return entries

def verify(model,compare=None):
    sources=inspect_model(model)
    total=blocks=0
    if compare:
        assert set(sources)=={p.name for p in compare.iterdir() if p.suffix.lower() in ('.dat','.cut','.bin')}
    with model.open('rb') as f:
        for name in sorted(sources):
            position=0
            digest=hashlib.sha256()
            size=sources[name][0][-1]
            for offset,start,count,crc,limit in sorted(sources[name]):
                f.seek(start)
                data=f.read(count)
                if position!=offset or zlib.crc32(data)!=crc or len(data)!=count or limit!=size:raise ValueError(name)
                position+=count;total+=count;blocks+=1
                digest.update(data)
            if position!=size:raise ValueError(name)
            if compare:
                with (compare/name).open('rb') as other:
                    if hashlib.file_digest(other,'sha256').digest()!=digest.digest():raise ValueError(name)
            print(digest.hexdigest(),size,name)
    print('Verified',len(sources),'assets',blocks,'blocks',total,'bytes')

if __name__=='__main__':
    verify(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
