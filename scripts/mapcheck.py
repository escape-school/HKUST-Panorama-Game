from pathlib import Path
import bpy,json
from mathutils import Vector
D=bpy.data;sc=bpy.context.scene;root=Path(__file__).resolve().parents[1]/'check'
ca=D.cameras.new('roof');ca.type='ORTHO';ca.ortho_scale=1000;camera=D.objects.new('roof',ca)
sc.collection.objects.link(camera);camera.location=(250,0,680);sc.camera=camera
sc.render.resolution_x=sc.render.resolution_y=3000
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
sc.cycles.device='GPU';sc.cycles.samples=3;sc.cycles.use_denoising=False;sc.render.filepath=str(root/'map3.png')
bpy.ops.render.render(write_still=True)
deps=bpy.context.evaluated_depsgraph_get()
import numpy as np
h=np.zeros((1000,1000),dtype='f')
for i in range(1000):
 for j in range(1000):
  h[i,j]=sc.ray_cast(deps,Vector((j-250,500-i,500)),Vector((0,0,-1)))[1][2]
np.save(root/'z.npy',h)
