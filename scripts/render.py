"""Render comparison views or lossless movie frames. Run with Blender in background."""
import bpy,sys,time,os
from pathlib import Path
D=bpy.data;sc=bpy.context.scene;root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
prefix=args[0];pct=int(args[1])
sc.render.resolution_percentage=pct;sc.render.use_persistent_data=True
sc.render.image_settings.compression=12
sc.cycles.samples=2 if pct<60 else (4 if pct<100 else 8)
sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
cam=sc.camera
if os.environ.get('HKUST_OPTIX')=='1':
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):
  sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True
  print('Optix on',flush=True)
if prefix=='hd':
 sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=5
 sc.render.use_overwrite=False
 sc.render.filepath=str(root/'check/hd')+os.sep
 for a,b,n,denoise in [(1,216,7,False),(217,288,10,True)]:
  sc.frame_start=a;sc.frame_end=b;sc.cycles.samples=n;sc.cycles.use_denoising=denoise
  bpy.ops.render.render(animation=True)
elif prefix=='frames':
 sc.cycles.samples=3 if int(args[2])<217 else 10
 sc.cycles.use_denoising=int(args[2])>=217
 sc.render.resolution_x=1280;sc.render.resolution_y=720
 sc.render.resolution_percentage=100
 sc.render.filepath=str(root/('check/frames' if args[2]=='1' else 'check/frames_final'))+os.sep
 sc.render.use_overwrite=False
 sc.frame_start=int(args[2]);sc.frame_end=int(args[3])
 bpy.ops.render.render(animation=True)
else:
 for item in args[2:]:
  grey=item.endswith('g')
  target=item.rstrip('g')
  if target.isnumeric():
   sc.camera=cam;sc.frame_set(int(target))
  else:sc.camera=next(o for o in D.objects if o.type=='CAMERA' and o.name.startswith(target))
  sc.view_layers[0].material_override=D.materials['无贴图 · 检查真实几何'] if grey else None
  sc.cycles.samples=(12 if grey else 8) if pct>=100 else 2
  sc.cycles.max_bounces=2 if grey else 0;sc.cycles.use_denoising=grey or (target.isnumeric() and int(target)>=217) or target in ('E','J')
  if sc.cycles.use_denoising:sc.cycles.samples=16 if pct>=100 else 5
  sc.view_settings.view_transform='AgX' if grey else 'Khronos PBR Neutral'
  sc.render.filepath=str(root/('renders' if pct>=100 else 'check')/(prefix+item+'.png'))
  bpy.ops.render.render(write_still=True)
