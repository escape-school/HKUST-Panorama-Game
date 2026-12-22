from pathlib import Path
import bpy
from mathutils import Vector
D=bpy.data;sc=bpy.context.scene
for obj in D.objects:
 if obj.type=='MESH':
  obj.hide_render=not ('Tile_+30' in obj.name and min(x[0] for x in obj.bound_box)<60 and max(x[0] for x in obj.bound_box)>-65 and min(x[1] for x in obj.bound_box)<62 and max(x[1] for x in obj.bound_box)>-62)
ca=D.cameras.new('roof');ca.type='ORTHO';ca.ortho_scale=82;ca.clip_start=41;camera=D.objects.new('roof',ca)
sc.collection.objects.link(camera)
camera.location=(-18,0,136);camera.rotation_euler=(1.5707963268,0,-1.5707963268)
sc.camera=camera
sc.render.resolution_x=1230;sc.render.resolution_y=510
sc.cycles.samples=2;sc.cycles.use_denoising=False;sc.render.filepath=str(Path(__file__).resolve().parents[1]/'check/wall.png')
bpy.ops.render.render(write_still=True)
