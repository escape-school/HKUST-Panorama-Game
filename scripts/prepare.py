"""Decode LandsD's original KTX2 photographs for Blender and validate tile alignment."""
from mesh_data import *
import subprocess,os,zlib,hashlib,sys
from PIL import Image
os.chdir(root)
tex=root/'check/tex'
tex.mkdir(exist_ok=True)
names={};stats=[];missing=[];records={}
for label in sys.argv[1:]:
 if not (source/(label+'.json')).exists():continue
 for rec in dataset(label):
  if not pathof(rec).exists():
   missing.append(rec['uri']);continue
  records[rec['uri']]=rec
for rec in records.values():
 path=pathof(rec)
 polycount=0
 for v,t,uv,img,name in extract(rec):
  assert np.isfinite(v).all() and np.isfinite(uv).all() and t.max()<len(v)
  assert img.startswith(b'\xabKTX 20')
  (tex/(name+'.ktx2')).write_bytes(img)
  names[name]=rec['level'];polycount+=len(t)
  assert (np.abs(v-np.array(rec['center'])) < np.array(rec['half'])+5).all(),name
 stats.append(dict(uri=rec['uri'],sha256=hashlib.sha256(path.read_bytes()).hexdigest(),tris=polycount))
print('ready',len(records),'missing',len(missing),'materials',len(names),'triangles',sum(e['tris'] for e in stats),flush=True)
subprocess.run(['node','scripts/decode.cjs'],check=True)
for p in tex.glob('*.rgba'):
 raw=p.read_bytes()
 w,h=struct.unpack_from('<2I',raw)
 im=Image.frombytes('RGBA',(w,h),raw[8:])
 # Photographs are already lit. Preserve UV space, use smaller mipmaps only for distant terrain.
 size=2048 if names.get(p.stem,18)>=18 else (1024 if names.get(p.stem,18)>=16 else 768)
 if max(w,h)>size:im.thumbnail((size,size),Image.Resampling.LANCZOS)
 if im.getextrema()[-1][0]<128:
  im.save(p.with_suffix('.png'),compress_level=2)
 else:
  im.convert('RGB').save(p.with_suffix('.jpg'),quality=96,subsampling=0)
 p.unlink()
(root/'check/tiles.json').write_text(json.dumps(list(records.values()),indent=1))
(root/'source/manifest.json').write_text(json.dumps(stats,indent=1))
print('done',len(stats),missing[:2])
