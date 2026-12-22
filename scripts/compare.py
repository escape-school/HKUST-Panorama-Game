"""Identical camera, focal length and light with local translations to align the piazza origins."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
D=bpy.data
old='--old' in sys.argv
if old:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 archive=next((root.parent/'项目恢复').rglob('香港·卫星街区.blend'))
 with D.libraries.load(str(archive)) as (src,dst):
  dst.objects=[k for k in src.objects if k.startswith(('香港科技大学','卫星地形','水面'))]
 sc=bpy.context.scene
 for ob in dst.objects:sc.collection.objects.link(ob)
 sc.world=D.worlds.new('同机位天光');sc.world.use_nodes=True
else:
 sc=bpy.context.scene
 for ob in list(sc.objects):
  if ob.type=='LIGHT':ob.hide_render=True
 sc.render.use_persistent_data=True
light=D.lights.new('比较用光','SUN');light.energy=2.65;light.angle=.18
sun=D.objects.new('比较用光',light);sun.rotation_euler=Vector((.83,.45,-1.12)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(sun)
sc.world.cycles.sampling_method='AUTOMATIC'
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.84,.91,1,1);bg.inputs[1].default_value=.7
sc.render.engine='CYCLES';sc.cycles.max_bounces=2;sc.cycles.use_light_tree=False;sc.cycles.use_denoising=True;sc.cycles.samples=12
p=bpy.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='OPTIX';p.refresh_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX'
except:pass
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='Khronos PBR Neutral'
ca=D.cameras.new('对照');cam=D.objects.new('对照',ca);sc.collection.objects.link(cam);sc.camera=cam;ca.clip_end=4500
mat=D.materials.new('无材质对照');mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.52,.61,.68,1);bs.inputs['Roughness'].default_value=.91
origin=Vector((7776.22,9682.38,164.0) if old else (-13.55,.04,122.48))
for name,eye,target,lens in [('campus',(-316,-268,470),(136,-37,-35),37),('atrium',(-130,-67,145),(54,0,14),37)]:
 cam.location=origin+Vector(eye)
 cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler();ca.lens=lens
 for clay in (False,True):
  sc.view_layers[0].material_override=mat if clay else None
  sc.view_settings.view_transform='AgX' if clay else 'Khronos PBR Neutral'
  sc.view_settings.look='AgX - Medium High Contrast' if clay else 'None'
  sc.render.filepath=str(root/'renders'/(name+('_old' if old else '_new')+('_clay' if clay else '')+'.png'))
  bpy.ops.render.render(write_still=True)
