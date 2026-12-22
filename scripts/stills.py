from pathlib import Path
import bpy,sys,os,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];sc=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True
sc.render.use_persistent_data=True;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=5;sc.render.image_settings.color_mode='RGB'
args=sys.argv[sys.argv.index('--')+1:]
inside='路线' in sc
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.cycles.use_denoising=inside;sc.cycles.samples=6 if inside else 10
sc.cycles.max_bounces=1 if inside else 0
sc.render.use_overwrite=False
def solo(frame):
 if not inside:return
 routes=json.loads(sc['路线']);k=next(k for k,r in routes.items() if r['start']<=frame<=r['end'])
 for col in sc.collection.children:
  prefix=col.name.split()[0]
  col.hide_render=not(prefix==k or (prefix in ['W','W2'] and (k in ('L1','L2','L3','L4','L5','A'))))
 sc.cycles.use_light_tree=True
if args[0] in ('motion','test'):
 d=root/'check'/('tour5' if inside else 'site_movie');d.mkdir(exist_ok=True)
 sc.render.filepath=str(d)+os.sep
 if inside:spans=[(15,62),(175,210),(275,304),(319,353),(368,403),(419,450),(532,561),(586,629)]
 else:spans=[(1,216),(217,288)]
 for a,b in spans:
  solo(a)
  if args[0]=='test':b=a
  if not inside and a==217:sc.cycles.samples=17;sc.cycles.use_denoising=True
  sc.frame_start=a;sc.frame_end=b
  bpy.ops.render.render(animation=True)
else:
 sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.cycles.samples=16 if inside else 20;sc.cycles.use_denoising=True
 if inside:sc.cycles.max_bounces=2
 for f in args[1:]:
  solo(int(f));sc.frame_set(int(f));sc.cycles.use_denoising=inside or int(f)>216
  sc.render.filepath=str(root/'renders'/(('room_' if inside else 'site_')+f+'.png'))
  bpy.ops.render.render(write_still=True)
