import bpy,numpy as np,json,sys
from pathlib import Path
from mathutils import Vector
from collections import Counter
root=Path(__file__).resolve().parents[1];D=bpy.data
images=[i for i in D.images if i.source=='FILE'];assert all(i.packed_file and min(i.size)>0 for i in images)
assert len(images)>=272
info={'packed':len(images),'sizes':dict(Counter(max(i.size) for i in images)),'scenes':{}}
for sc in D.scenes:
 bpy.context.window.scene=sc
 sub={};info['scenes'][sc.name]=sub
 sub['camera_count']=len([o for o in sc.objects if o.type=='CAMERA']);sub['triangles']=sum(sum(max(len(f.vertices)-2,0) for f in o.data.polygons) for o in sc.objects if o.type=='MESH')
 tiles=[o for o in sc.objects if o.get('原始图块')];sub['tiles']=len(tiles)
 for o in tiles:
  me=o.data
  assert len(me.loops)==len(me.uv_layers.active.data)
  t=np.empty(len(me.loops)*2,dtype='f');me.uv_layers.active.data.foreach_get('uv',t);assert np.isfinite(t).all()
  for m in me.materials:assert any(n.type=='TEX_IMAGE' and n.image and n.image.packed_file for n in m.node_tree.nodes)
 c=sc.camera;sub['clip']=c.data.clip_start;sub['frames']=sc.frame_end
 rays=[]
 for i in range(1,sc.frame_end+1):
  sc.frame_set(i)
  d=bpy.context.evaluated_depsgraph_get();r=[]
  for v in [Vector((0,0,-1)),*c.data.view_frame(scene=sc)]:
   h,pt,_,_,o,_=sc.ray_cast(d,c.location,c.matrix_world.to_quaternion()@v.normalized())
   r.append([round((pt-c.location).length,4) if h else 100000,o.name if o else '-'])
  rays.append(r)
 sub['centerMin']=min(r[0][0] for r in rays)
 sub['cornerMin']=min(v[0] for r in rays for v in r)
 sub['close']=[i+1 for i,r in enumerate(rays) if r[0][0]<.47 or min(v[0] for v in r)<.13]
 (root/'check'/('rays'+str(sc.frame_end)+'.json')).write_text(json.dumps(rays,ensure_ascii=False),encoding='utf8')
(root/'check/verified_5.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8');print('OK',str(info)[:720],flush=True)
