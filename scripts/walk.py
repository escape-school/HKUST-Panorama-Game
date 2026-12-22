"""Choose clear, supported aisle shots in each independent raw BIM floor."""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];D=bpy.data;sc=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True;sc.cycles.samples=9;sc.cycles.max_bounces=2
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.use_persistent_data=True
sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=17
sc.render.filepath='//renders/bim_'
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.596,.711,.839,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.84
overview=sc.camera
overview.location=(81,-118,338);overview.rotation_euler=(.237,0,0);overview.data.ortho_scale=395
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.frame_end=240
allviews=[]
for i in range(1,6):
 tag=str(i)+'F';ob=[o for o in sc.objects if o.type=='MESH' and o.name.startswith(tag)];floor=next(o for o in ob if '板' in o.name)
 def dist(p,v,objects,limit=90):
  t=limit
  for o in objects:
   hit,loc,_,_=o.ray_cast(p,v,distance=t)
   if hit:t=min(t,(loc-p).length)
  return t
 def support(pt):
  return dist(pt,Vector((0,0,-1)),[floor],8)
 best=None
 for y in [-33,-32,-30,-28,-25,-24,-12,-1,5,13,21,29,-48,-55,-65]:
  for x in range(2,187,4):
   pt=Vector((x,y,1.62));under=support(pt)
   if abs(under-1.62)>.37:continue
   for sg in [1,-1]:
    d=dist(pt,Vector((sg,0,0)),ob,50)
    if d<10:continue
    left=dist(pt,Vector((0,1,0)),ob,20);right=dist(pt,Vector((0,-1,0)),ob,20)
    if min(left,right)<1.01:continue
    m=sum(abs(support(pt+Vector((sg*dx,0,0)))-under)<.2 for dx in [1,3,5,7,9,11])
    score=d*.21+2.25*m-abs(3.2-left)*1.2-abs(3.4-right)*1.2
    if best is None or score>best[0]:best=(score,pt,sg,d,under)
 assert best,tag
 _,pt,sg,d,under=best
 loc=pt+floor.location
 allviews.append([tag,list(pt),sg,d,under])
 def make(n,eye,aim,l):
  data=D.cameras.new(n);data.lens=l;data.clip_start=.07;data.clip_end=165
  cam=D.objects.new(n,data);sc.collection.objects.link(cam);cam.location=eye;cam.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();return cam
 cam=make(tag+' | 人视 · 走廊净空检查',loc,loc+Vector((sg*12,.5,-.28)),21)
 close=make(tag+' | 俯视 · 构件连接',loc+Vector((-8,-7,15)),loc+Vector((sg*4,0,0)),31)
 whole=make(tag+' | 平面',Vector((80+(0 if i<=2 else 13),floor.location.y-39,549)),Vector((80+(0 if i<=2 else 13),floor.location.y-39,0)),49)
 whole.data.type='ORTHO';whole.data.ortho_scale=385;whole.data.clip_end=1000
 for j,cc in enumerate([whole,close,cam]):
  t=(i-1)*48+1+j*16;mark=sc.timeline_markers.new(cc.name,frame=t);mark.camera=cc
print('Aisles',allviews,flush=True)
(root/'check/aisles.json').write_text(json.dumps(allviews))
sc['观察']='每层三个真实结构机位，每隔 16 帧切换总图、斜切和走廊，层间沿 Y 轴分开。源文件没有家具或完整天花。'
sc.frame_set(17);sc.camera=next(o for o in sc.objects if '1F | 俯视' in o.name)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'教学楼_SLABIM_分层巡检.blend'),compress=False)
for i in range(1,6):
 for j,k in enumerate(['plan','section','view']):
  sc.frame_set((i-1)*48+1+j*16)
  sc.render.filepath=str(root/'renders'/f'BIM_{i}_{k}.png')
  bpy.ops.render.render(write_still=True)
