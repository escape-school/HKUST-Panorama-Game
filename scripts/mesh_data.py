"""Read only the glTF 2.0 layout used by LandsD in this sheet. No geometry simplification."""
import numpy as np, json, struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=root/'source'
def read_mesh(j,buf):
 def view(i):
  v=j['bufferViews'][i]
  a=v.get('byteOffset',0)
  assert v.get('buffer',0)==0 
  return memoryview(buf)[a:a+v['byteLength']]
 def accessor(i):
  a=j['accessors'][i]
  n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
  dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
  assert j['bufferViews'][a['bufferView']].get('byteStride',np.dtype(dtype).itemsize*n)==np.dtype(dtype).itemsize*n
  return np.frombuffer(view(a['bufferView']),dtype=dtype,count=a['count']*n,offset=a.get('byteOffset',0)).reshape(-1,n)
 for p in (p for mesh in j['meshes'] for p in mesh['primitives']):
  assert p.get('mode',4)==4
  attr=p['attributes']
  xyz=accessor(attr['POSITION']).astype(np.float64)
  tri=accessor(p['indices']).reshape(-1,3).astype(np.int32)
  tc=accessor(attr['TEXCOORD_0']).copy()
  tc[:,1]=1-tc[:,1]
  mat=j['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
  idx=j['textures'][mat]['source']
  im=j['images'][idx]
  image=source/im['uri'] if 'uri' in im else bytes(view(im['bufferView']))
  yield xyz,tri,tc,image,idx
def reference():
 g=json.loads((root/'check/origin.json').read_text())
 lon,lat=np.deg2rad([g['lon'],g['lat']])
 sl,cl=np.sin(lon),np.cos(lon)
 sb,cb=np.sin(lat),np.cos(lat)
 return np.array(g['ecef']),np.array([[-sl,cl,0],[-sb*cl,-sb*sl,cb],[cb*cl,cb*sl,sb]])

def dataset(label):
 return json.loads((source/(label+'.json')).read_bytes())
def pathof(rec):
 return source/'public'/rec['uri']
def extract(rec):
 raw=pathof(rec).read_bytes()
 assert raw[:4]==b'b3dm'
 a=28+sum(struct.unpack_from('<4I',raw,12))
 assert raw[a:a+4]==b'glTF' and not b'RTC_CENTER' in raw[:a]
 n=struct.unpack_from('<I',raw,a+12)[0]
 j=json.loads(raw[a+20:a+20+n])
 assert not any(set(v)&{'translation','rotation','matrix','scale'} for v in j['nodes'])
 o,r=reference()
 for v,t,uv,img,i in read_mesh(j,raw[a+28+n:]):
  if rec['axis']=='Y':v=v[:,[0,2,1]]*[1,-1,1]
  v=(v+(np.array(rec['T'])-o))@r.T
  name=rec['uri'][:2]+'_'+Path(rec['uri']).stem+'_'+str(i)
  yield v,t,uv,img,name
