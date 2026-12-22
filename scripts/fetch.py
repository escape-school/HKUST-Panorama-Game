"""Download selected HKUST terrain and buildings from the public LandsD sheet URLs."""
from pathlib import Path
import os,sys
os.chdir(Path(__file__).resolve().parents[1])
import json,urllib.request as u
G={f['properties']['SHEETNO']:f for f in json.load(open('check/grid.geojson'))['features']}
import zipfile,io,struct,pathlib
def toc(t):
 d=pathlib.Path('check/'+t+'.toc').read_bytes()
 off=sum(struct.unpack('<II',d[-10:-2]))+22-len(d)
 z=zipfile.ZipFile(io.BytesIO(d))
 for i in z.infolist():i.header_offset+=off
 return z.infolist()
import time,concurrent.futures,zlib,threading
from pathlib import Path
sheet='12-NW-6C'

url=G[sheet]['properties']['Format_3D_Tiles']
def chunk(url,a,b):
 for attempt in range(6):
  try:
   req=u.Request(url,headers={'Range':f'bytes={a}-{b}'})
   with u.urlopen(req,timeout=55) as r:
    if r.status!=206 or not r.headers['Content-Range'].startswith(f'bytes {a}-{b}/'): raise ValueError(r.status)
    data=r.read()
    if len(data)!=b-a+1: raise IOError('length')
    return data
  except Exception as e:
   print(e,flush=True)
   time.sleep(attempt+1)
 raise IOError(a)
folder=Path('source/mesh')
folder.mkdir(parents=True,exist_ok=True)
def entry(i):
 url=G[i.filename.split("/")[0].rsplit("-",1)[0]]["properties"]["Format_3D_Tiles"]
 out=folder/i.filename
 out.parent.mkdir(exist_ok=True)
 if out.exists() and zlib.crc32(out.read_bytes())==i.CRC:return
 d=chunk(url,i.header_offset,i.header_offset+30+len(i.filename)+28+i.compress_size-1)
 a=30+sum(struct.unpack('<HH',d[26:30]))
 data=d[a:a+i.compress_size]
 if i.compress_type==8:data=zlib.decompress(data,-15)
 assert zlib.crc32(data)==i.CRC
 out.write_bytes(data);print(out,len(data),flush=True)
def getindex(k):
 path=Path('check/'+k+'-cs.toc')
 if not path.exists():
  with u.urlopen(u.Request(G[k]['properties']['Format_3D_Tiles'],headers={'Range':'bytes=-65536'}),timeout=60) as r:
   assert r.status==206
   d=r.read();size=struct.unpack('<I',d[-10:-6])[0]+22
   print(k,'TOC',size,flush=True)
  if size>len(d):
   n=int(r.headers['Content-Range'].split('/')[-1])
   d=chunk(G[k]['properties']['Format_3D_Tiles'],n-size,n-len(d)-1)+d
  path.write_bytes(d)
 return toc(k+'-cs')

sheets=['12-NW-6C','12-NW-6A','12-NW-6D','12-NW-11A','12-NW-11B','11-NE-10D','11-NE-10B','11-NE-15B']
def index():
 with concurrent.futures.ThreadPoolExecutor(6) as pool:
  for k,info in zip(sheets,pool.map(getindex,sheets)):
   print(k,len(info),flush=True)
if __name__=='__main__' and 'index' in sys.argv:index()
