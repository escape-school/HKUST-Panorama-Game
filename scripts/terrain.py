"""HKUST sample from the LandsD 3D Visualisation Map, published CSDI example endpoint.
For new downloads provide your own LandsD key in HK_3D_KEY. Local rebuilds are offline."""
import os,sys,json,numpy as np,urllib.request as u,time,gzip,threading
from pathlib import Path
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
from mesh_data import reference,root
os.chdir(root)
O,R=reference()
base='https://data.map.gov.hk/api/3d-data/3dtiles/f2/'
def retrieve(path):
 dest=Path('source/public')/path
 if dest.exists():return dest.read_bytes()
 assert path.startswith(('12/','11/')) and '..' not in path
 for attempt in range(5):
  try:
   with u.urlopen(base+path+'?key='+os.environ['HK_3D_KEY'],timeout=30) as r:d=r.read()
   if d[:2]==b'\x1f\x8b':d=gzip.decompress(d)
   if path.endswith('.json'):json.loads(d)
   else:assert d[:4]==b'b3dm' and int.from_bytes(d[8:12],'little')==len(d)
   dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(d)
   print(path,len(d),flush=True)
   return d
  except Exception as e:
   print(type(e).__name__,path,flush=True);time.sleep(1+attempt*2)
 raise IOError(path)
def pick(path,T,area):
 j=json.loads(retrieve(path));result=[];sub=[]
 def visit(c,offset):
  if 'transform' in c:
   assert np.allclose(c['transform'][:12],np.eye(4).flatten()[:12])
   offset=offset+np.array(c['transform'][12:15])
  a=np.array(c['boundingVolume']['box']).reshape(4,3)
  v=(a[0]+offset-O)@R.T;d=np.abs(a[1:]@R.T).sum(0)
  l,b,r,t=area
  x,y=v[:2];w,h=d[:2]
  if x+w<l+3 or x-w>r-3 or y+h<b+3 or y-h>t-3:return
  uri=urljoin(path,c.get('content',{}).get('uri',''))
  if 'content' in c and uri.endswith('.json'):
   sub.append((uri,offset,area));return
  # Area of interest is chosen at parent level to keep adjacent LODs exclusive.
  level=2
  def overlap(x1,y1,x2,y2):return x+w>x1+2 and x-w<x2-2 and y+h>y1+2 and y-h<y2-2
  if overlap(-450,-750,1050,750):level=1
  if overlap(-150,-450,750,450):level=16
  if overlap(-150,-300,300,150):level=17
  if overlap(-75,-150,150,150):level=18
  if overlap(-38,-38,75,38):level=19
  if overlap(-37.5,-37.5,0,0):level=20
  if 'detail' in sys.argv or 'plus' in sys.argv:
   if overlap(0,-225,150,150):level=max(level,18)
   if overlap(-37.5,-38,112.5,112.5):level=max(level,19)
   if overlap(-19,-19,37.5,18.75):level=20
   if overlap(300,0,450,150) or overlap(450,-150,750,75):level=max(level,18)
   if overlap(150,-150,300,300):level=max(level,18)
  if 'plus' in sys.argv:
   if overlap(300,-150,450,0):level=max(level,18)
   if overlap(0,-56,75,56):level=max(level,20)
   if overlap(75,37,150,150):level=max(level,19)
   if overlap(0,-300,150,-150):level=max(level,18)
   if overlap(300,150,450,300):level=max(level,17)
  name=Path(uri).stem
  which=int(name.split('_L')[-1].split('_')[0]) if '_L' in name else 999
  enough=(which>=16 and which>=level) or (which<16 and level<16 and which<=level)
  if 'content' in c and (enough or not c.get('children')):
   result.append(dict(uri=uri,T=offset.tolist(),center=v.tolist(),half=d.tolist(),level=which,axis=j['asset'].get('gltfUpAxis','Y')))
  else:
   for ch in c.get('children',[]):visit(ch,offset)
 visit(j['root'],T)
 return result,sub
def select(k,area):
 todo=[(k+'/tileset.json',np.zeros(3),area)];tiles=[]
 with ThreadPoolExecutor(6) as pool:
  while todo:
   new=[]
   for a,b in pool.map(lambda args:pick(*args),todo):
    tiles.extend(a);new.extend(b)
   todo=new
 return tiles
def download(label,k,area):
 dest=Path('source')/(label+'.json')
 tiles=json.loads(dest.read_bytes()) if dest.exists() else select(k,area)
 tiles.sort(key=lambda e:np.linalg.norm(e['center'][:2]))
 dest.write_text(json.dumps(tiles,indent=1),encoding='utf8')
 print('selected',len(tiles),flush=True)
 with ThreadPoolExecutor(7) as pool:
  omit=set()
  if label=='outer' and Path('source/core.json').exists():
   omit={x['uri'] for x in json.loads(Path('source/core.json').read_bytes())}
  list(pool.map(lambda x:retrieve(x['uri']),[x for x in tiles if x['uri'] not in omit]))
 print('COMPLETE',label,flush=True)
if __name__=='__main__':
 if 'detail' in sys.argv:download('detail','12',(-150,-1050,1050,1050))
 if 'core' in sys.argv:download('core','12',(-150,-450,750,450))
 if 'outer' in sys.argv:download('outer','12',(-150,-1050,1050,1050))
 if 'west' in sys.argv:download('west','11',(-750,-1050,-150,1050))
 if 'plus' in sys.argv:download('plus','12',(-150,-1050,1050,1050))
