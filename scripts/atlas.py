"""Render one 4K detail view per inspection area with the final geometry."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sc=next(s for s in bpy.data.scenes if '清水湾 | 香港' in s.name)
bpy.context.window.scene=sc
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
if any(d.use for d in p.devices):
 sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True
sc.render.use_persistent_data=True;sc.render.resolution_percentage=100
sc.render.resolution_x=3840;sc.render.resolution_y=2160
sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=9;sc.render.image_settings.color_mode='RGB'
sc.cycles.use_denoising=False;sc.cycles.samples=12;sc.cycles.max_bounces=0
sc.view_settings.view_transform='Khronos PBR Neutral'
ca=bpy.data.cameras.new('Atlas');cam=bpy.data.objects.new('Atlas',ca);sc.collection.objects.link(cam);sc.camera=cam
ca.clip_start=.05;ca.clip_end=15000
records=[]
for i,j in enumerate([3,11,3,11,1,11,1,11,1,11,11,3,3,3,1,11],1):
 stem=f'{i:02}_{j:02}'
 src=root/'审查/室外'/(stem+'.json')
 a=json.loads(src.read_bytes())
 cam.location=a['eye'];cam.rotation_euler=(Vector(a['target'])-Vector(a['eye'])).to_track_quat('-Z','Y').to_euler()
 ca.lens=a['lens']
 sc.cycles.samples=20 if i in [3,14] else 12
 sc.cycles.use_denoising=i==14;sc.cycles.max_bounces=1 if i==14 else 0
 dst=root/'renders'/f'area_{i:02}.png'
 records.append([a['zone'],dst.name,src.name])
 if dst.exists():continue
 sc.render.filepath=str(dst)
 bpy.ops.render.render(write_still=True)
(root/'check/atlas.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),encoding='utf8')
