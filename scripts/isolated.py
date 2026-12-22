"""Render independent inspections and count unoccluded object samples in Cycles IndexOB."""
import bpy,numpy as np,os,sys,json,math,hashlib,time
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1];D=bpy.data;sc=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:];label=a[0];start=int(a[1]);end=int(a[2])
out=root/'审查'/label;out.mkdir(parents=True,exist_ok=True)
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
if any(d.use for d in p.devices):sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX';sc.cycles.denoising_use_gpu=True
sc.render.engine='CYCLES';sc.render.use_persistent_data=True
sc.render.resolution_percentage=100;sc.render.resolution_x=960;sc.render.resolution_y=540
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
sc.render.image_settings.color_mode='RGB'
sc.cycles.samples=3;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
sc.render.film_transparent=False
ca=D.cameras.new('QC');cam=D.objects.new('QC',ca);sc.collection.objects.link(cam)
sc.camera=cam;ca.clip_start=.05;ca.clip_end=15000
layer=sc.view_layers[0];layer.use_pass_object_index=True
sc.use_nodes=True;n=sc.node_tree.nodes;n.clear()
lay=n.new('CompositorNodeRLayers');lay.layer=layer.name
co=n.new('CompositorNodeComposite');sc.node_tree.links.new(lay.outputs['Image'],co.inputs['Image'])
idx=n.new('CompositorNodeOutputFile');idx.base_path=str(out);idx.file_slots[0].path='index_';idx.format.file_format='OPEN_EXR';idx.format.color_depth='32';idx.format.color_mode='RGB'
sc.node_tree.links.new(lay.outputs['IndexOB'],idx.inputs[0])
inv={}
for i,o in enumerate(sorted((o for o in sc.objects if o.type in ('MESH','CURVE','FONT') and not o.hide_render),key=lambda x:x.name),1):
 o.pass_index=i;v=np.array([tuple(o.matrix_world@Vector(b)) for b in o.bound_box]);inv[i]={'name':o.name,'group':o.users_collection[0].name,'lo':v.min(0).round(3).tolist(),'hi':v.max(0).round(3).tolist(),'data':o.get('原始图块','')}
(out/'objects.json').write_text(json.dumps(inv,ensure_ascii=False,indent=1),encoding='utf8')
def exterior(i):
 a=i*2.39996323;f=sin(i*1.459);g=cos(i*1.61)
 sets=[
 ('01','全范围与外围地形',(115,0,66),465,2250,27),
 ('02','主教学楼中庭',(58,0,134),112,113,40),
 ('03','广场与弧廊',(-3,0,126),48,62,34),
 ('04','图书馆及北翼',(84,78,119),113,98,39),
 ('05','南翼教学楼与平台',(38,-170,139),158,175,36),
 ('06','连廊与坡地道路',(209,-3,84),170,155,37),
 ('07','北部宿舍及阳台',(264,126,62),185,171,39),
 ('08','南宿舍与球场看台',(410,-102,45),180,163,38),
 ('09','泳池与体育馆',(386,61,23),98,105,37),
 ('10','跑道与海堤',(547,-31,10),178,186,37),
 ('11','逸夫演艺中心与西南坡地',(35,-395,145),146,151,40),
 ('12','南部海岸及校园东南片区',(390,-328,77),345,367,36),
 ('13','北侧树林与海岸',(158,303,73),307,339,37),
 ('14','日晷、窗格与绿化',(-13.55,.04,127.1),13.7,9.7,23),
 ('15','沿海步道与岬角',(615,-22,11),184,163,36),
 ('16','校园与西侧山地',(-162,-36,138),455,540,34)]
 for k,name,t,r,h,l in sets:
  angl=a+.641*int(k)
  if k=='14':angl=pi+.86*sin(i*3.47)
  if k=='01':angl=int(i%2)*pi+.089*f
  pos=(t[0]+r*cos(angl)*(1+.17*f),t[1]+r*sin(angl)*(1+.17*f),t[2]+h*(1+.28*g))
  yield k,name,pos,t,l+4*f
def run(i,k,name,pos,aim,lens,grey):
 stem=f'{k}_{i:02}';dst=out/(stem+'.jpg')
 if (out/(stem+'.json')).exists() and dst.exists():return
 cam.location=pos;cam.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler();ca.lens=lens
 layer.material_override=D.materials.get('无贴图 · 检查真实几何') if grey else None
 for o in sc.objects:
  if o.type=='LIGHT' and o.data.type=='SUN':o.rotation_euler=Vector((cos(.53*i),sin(.53*i),-1.21)).to_track_quat('-Z','Y').to_euler()
 sc.cycles.samples=4 if grey else 3;sc.cycles.use_denoising=grey;sc.cycles.max_bounces=1 if grey else 0
 if label=="BIM":sc.cycles.samples=4;sc.cycles.use_denoising=True
 sc.view_settings.view_transform='AgX' if grey else 'Khronos PBR Neutral'
 if label.startswith('室内'):
  sc.cycles.samples=5;sc.cycles.max_bounces=1;sc.cycles.use_denoising=True
  sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.render.filepath=str(dst)
 bpy.ops.render.render(write_still=True)
 tmp=next(out.glob('index_*.exr'));im=D.images.load(str(tmp),check_existing=False)
 buf=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(buf);D.images.remove(im);tmp.unlink()
 hits=np.bincount(np.rint(buf[::4]).astype('i'));assert len(hits)<=len(inv)+1
 rec=dict(zone=name,round=i,eye=list(pos),target=list(aim),lens=lens,clay=grey,size=[sc.render.resolution_x,sc.render.resolution_y],jpg=dst.name,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),pixels={str(j):int(n) for j,n in enumerate(hits) if j and n})
 (out/(stem+'.json')).write_text(json.dumps(rec,ensure_ascii=False),encoding='utf8')
 print('DONE',stem,len(rec['pixels']),sum(rec['pixels'].values()),flush=True)

if label=='分离核对':
 # Show all sources poorly covered by the full-scene cameras in separate positions and relative scale. Label as diagnostic only.
 counts={}
 for name in ['室外','岸线复核']:
  q=root/'审查'/name;ob=json.loads((q/'objects.json').read_bytes())
  for f in q.glob('*_*.json'):
   r=json.loads(f.read_bytes())
   for j,n in r['pixels'].items():
    if n>=16:
     k=ob[j]['name'];counts[k]=counts.get(k,0)+1
 chosen=sorted((o for o in sc.objects if o.type=='MESH' and counts.get(o.name,0)<30),key=lambda x:x.name)
 print('INSPECT',len(chosen),flush=True)
 for o in sc.objects:
  if o.type in ('CURVE','MESH','FONT') and o not in chosen:o.hide_render=True
 ca.type='ORTHO';ca.ortho_scale=17.4;sc.render.resolution_x=1536;sc.render.resolution_y=864
 for j,o in enumerate(chosen):
  lo=Vector(o.bound_box[0]);hi=Vector(o.bound_box[6])
  k=1.83/max(hi-lo);o.scale=(k,k,k);o.location=Vector(((j%8-3.5)*2.09,(1.52-j//8)*2.1,0))-(lo+hi)*(.5*k)
 for i in range(start,end+1):
  a=2.4*i;u=.15+.8*(.5+.5*sin(.728*i))
  for o in chosen:
   o.rotation_euler=(u,.135*sin(2.73*i),a)
   lo=Vector(o.bound_box[0]);hi=Vector(o.bound_box[6])
   o.location=Vector(((chosen.index(o)%8-3.5)*2.09,(1.52-chosen.index(o)//8)*2.1,0))-o.rotation_euler.to_quaternion()@((lo+hi)*(.5*o.scale.x))
  run(i,'X','分离显示 · 含水下、被遮蔽图块',(0,0,16),(0,0,0),40,True)
