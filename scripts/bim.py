from pathlib import Path
import bpy,sys,os,zipfile,json,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forms import *
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='教学楼 | SLABIM · 独立研究核对'
sc['来源']='Huang et al. SLABIM, ICRA 2025 • https://huggingface.co/datasets/BobH62/SLABIM • https://github.com/HKUST-Aerial-Robotics/SLABIM'
sc['说明']='五层独立坐标，每层集合平移便于查看。各级高度非叠层标高，原始 PLY 无外景投影。数据授权未明确，限本地研究比对，不进入发布场景。'
sc.world=D.worlds.new('天光');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.36,.46,.66,1)
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.max_bounces=1;sc.render.resolution_percentage=100
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.unit_settings.system='METRIC'
sun=D.lights.new('日光','SUN');sun.energy=2.6;sun.angle=.13
o=D.objects.new('日光',sun);sc.collection.objects.link(o);o.rotation_euler=(.55,.41,.3)
ca=D.cameras.new('五层结构');ca.type='ORTHO';ca.ortho_scale=417;ca.clip_end=3000
cam=D.objects.new('五层结构',ca);sc.collection.objects.link(cam);sc.camera=cam
table=[]
with zipfile.ZipFile(root/'source/BIM.zip') as z:
 for i in range(1,6):
  name=str(i)+'F';group=D.collections.new(name);sc.collection.children.link(group)
  for tag,title,c in [('walls','墙',(.81,.8,.74)),('floors','板',(.24,.335,.385)),('columns','柱',(.13,.28,.385)),('doors','门',(.82,.36,.102))]:
   k='BIM/'+name+'/mesh/'+tag+'.ply'
   path=root/'check'/('local_'+name+tag+'.ply');path.write_bytes(z.read(k))
   bpy.ops.wm.ply_import(filepath=str(path),forward_axis='Y',up_axis='Z',import_colors='NONE',merge_verts=False)
   obj=bpy.context.object;path.unlink()
   obj.name=name+' | '+title;obj['文件']=k;obj['来源']=sc['来源'];obj.data.materials.append(mat('SLABIM '+title,c,.22))
   for col in list(obj.users_collection):col.objects.unlink(obj)
   group.objects.link(obj)
   obj.location.y=(i-1)*250
   bounds=np.array(list(obj.bound_box))
   rec=[name,tag,len(obj.data.vertices),len(obj.data.polygons),bounds.min(0).round(3).tolist(),bounds.max(0).round(3).tolist()]
   table.append(rec);print('PLY',rec,flush=True)
(root/'check/bim.json').write_text(json.dumps(table,indent=1))
cam.location=(53,-66,282);cam.rotation_euler=(.22,0,0)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.clip_end=4000;sp.region_3d.view_distance=200;sp.region_3d.view_location=(52,0,0);sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
D.texts.new('说明').write(sc['来源']+'\n'+sc['说明'])
bpy.ops.wm.save_as_mainfile(filepath=str(root/'教学楼_SLABIM_核对.blend'),compress=False)
