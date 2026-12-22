from pathlib import Path
import bpy,numpy as np,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
D=bpy.data
sc=bpy.context.scene
im=[i for i in D.images if i.source=='FILE']
assert im and all(i.packed_file and min(i.size)>0 for i in im)
tileobs=[x for x in sc.objects if x.get('原始图块')]
expected=json.loads((root/'source/manifest.json').read_bytes())
assert len(tileobs)==len(expected)==len(set(x['原始图块'] for x in tileobs))
assert {x['原始图块'] for x in tileobs}=={item['uri'] for item in expected}
tri=0;alltri=0;bad=0
for o in sc.objects:
 if o.type!='MESH':continue
 m=o.data;count=sum(max(0,len(p.vertices)-2) for p in m.polygons)
 alltri+=count
 if o.get('原始图块'):
  tri+=count
  assert m.uv_layers.active and len(m.uv_layers.active.data)==len(m.loops)
  for mat in m.materials:
   assert any(n.type=='TEX_IMAGE' and n.image and n.image.packed_file for n in mat.node_tree.nodes)
  uv=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',uv)
  if not np.isfinite(uv).all():bad+=1
assert bad==0
# Do not compute physics collision volumes from the shell. Verify central ray and near-plane directions.
dist=[];fr=[];centres=[]
for t in range(1,289):
 sc.frame_set(t);cam=sc.camera;M=cam.matrix_world.copy()
 eye=M.translation;dirs=[Vector((0,0,-1))]
 dirs+=list(cam.data.view_frame(scene=sc))
 deps=bpy.context.evaluated_depsgraph_get()
 rays=[]
 for d in dirs:
  ray=M.to_quaternion()@d.normalized()
  hit,p,n,i,obj,world=sc.ray_cast(deps,eye,ray,distance=13000)
  rays.append(round((p-eye).length,3) if hit else None)
  if hit:dist.append((p-eye).length)
 assert rays[0] is not None,t
 centres.append(rays[0])
 fr.append([t,list(eye),rays])
stats={'version':bpy.app.version_string,'tiles':len(tileobs),'images_packed':len(im),'tile_triangles_original':sum(v['tris'] for v in expected),'tile_triangles_after_trim':tri,'all_mesh_triangles':alltri,'bad_uv_meshes':bad,'frames':len(fr),'cameras':len([o for o in sc.objects if o.type=='CAMERA']),'center_min_m':min(centres),'five_ray_min_m':round(min(dist),3),'clip_start_m':cam.data.clip_start}
print('CHECKS',stats,flush=True)
assert min(dist)>cam.data.clip_start
(root/'check/verified.json').write_text(json.dumps(stats,indent=2))
(root/'check/camera_rays.json').write_text(json.dumps(fr))
