import bpy,os,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_data import *
import piazza,site_detail
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
D=bpy.data;sc=bpy.context.scene
sc.name='清水湾 | 香港科技大学'
draft='--draft' in sys.argv
credits='© 香港特别行政区政府 地政总署及相关机构 · Map data from CSDI Portal / 3D Visualisation Map (Tile-based models) · https://portal.csdi.gov.hk/csdi-webpage/doc/TNC'
sc['数据署名']=credits
sc['坐标']='本地东、北、上，米。HK1980 (845150,822050) 转 WGS84，椭球高 0 m 为局部切平面。'
sc['镜头']='时间轴播放校园飞行。数字小键盘 0 切换相机。F12 渲染当前帧。'
sc.unit_settings.system='METRIC'
def group(name):
 c=D.collections.new(name);sc.collection.children.link(c);return c
central=group('01  主教学楼与广场 | 近景')
coast=group('02  清水湾校区 | 山坡与海滨')
fringe=group('03  周围地形 | 远景')
helpers=group('04  飞行相机与灯光')
water=group('05  海面 | 展示用模拟水面')
def basic(name):
 m=D.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE'
 tree=m.node_tree;tree.nodes.clear()
 out=tree.nodes.new('ShaderNodeOutputMaterial');out.location=(560,0)
 return m,tree.nodes,tree.links.new,out
def texture(n):
 texroot=root/'check/tex'
 p=next(p for p in [texroot/(n+'.jpg'),texroot/(n+'.png')] if p.exists())
 im=D.images.load(str(p));im.pack();im.filepath='//textures/'+p.name
 m,nd,lk,out=basic(n)
 pic=nd.new('ShaderNodeTexImage');pic.image=im;pic.location=(-420,0);pic.interpolation='Linear';pic.extension='EXTEND'
 hs=nd.new('ShaderNodeHueSaturation');hs.location=(-100,0);hs.inputs['Saturation'].default_value=1.09
 em=nd.new('ShaderNodeEmission');em.location=(245,10);em.inputs['Strength'].default_value=1.00
 gam=nd.new('ShaderNodeGamma');gam.inputs[1].default_value=.802;gam.location=(-270,-190)
 lk(pic.outputs['Color'],gam.inputs[0]);lk(gam.outputs[0],hs.inputs['Color']);lk(hs.outputs[0],em.inputs[0]);lk(em.outputs[0],out.inputs[0])
 if '_+301_+14' in n or '_+300_+14' in n:
  attr=nd.new('ShaderNodeAttribute');attr.attribute_name='ArcadeLight';attr.location=(-320,-440)
  lk(attr.outputs['Fac'],em.inputs['Strength'])
 nd.active=pic
 return m
tcache={}
def build(rec):
 mats=[];vs=[];fs=[];uvs=[];inds=[];n=0
 for v,t,uv,img,k in extract(rec):
  if k not in tcache:tcache[k]=texture(k)
  mat=tcache[k]
  if mat not in mats:mats.append(mat)
  vs.append(v);fs.append(t+n);uvs.append(uv[t.ravel()]);inds.extend([mats.index(mat)]*len(t));n+=len(v)
 v=np.concatenate(vs);f=np.concatenate(fs)
 old_z=v[:,2].copy()
 piazza.trim(v);site_detail.clear(v)
 # Remove transition triangles stretched by the local canopy repair. Only directly above the new paving.
 if np.any(old_z-v[:,2]>1):
  mid=v[f].mean(1)
  over=(np.hypot(mid[:,0]+13.55,mid[:,1])<44.4)&(np.abs(np.arctan2(mid[:,1],mid[:,0]+13.55))<1.21)
  keep=~(over & ((old_z-v[:,2])[f].max(1)>1.0) & (np.ptp(v[f,2],1)>1.0))
  f=f[keep];uvs=[np.concatenate(uvs).reshape((-1,3,2))[keep].reshape(-1,2)];inds=np.array(inds)[keep]
 name=Path(rec['uri']).stem
 me=D.meshes.new(name);me.vertices.add(len(v));me.loops.add(f.size);me.polygons.add(len(f))
 me.vertices.foreach_set('co',np.ascontiguousarray(v,dtype=np.float32).ravel())
 me.loops.foreach_set('vertex_index',np.ascontiguousarray(f,dtype=np.int32).ravel())
 me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32))
 me.update(calc_edges=True)
 if '_+301_+14' in name or '_+300_+14' in name:
  r=np.hypot(v[:,0]+13.55,v[:,1]-.04)
  boost=np.clip(1.0-np.abs(r-48.5)/2.25,0,1)*np.clip((v[:,2]-122.34)/2.8,0,1)*np.clip((141.7-v[:,2])/1.7,0,1)
  tag=me.attributes.new('ArcadeLight','FLOAT','POINT')
  tag.data.foreach_set('value',np.ascontiguousarray(1+2.1*boost,dtype=np.float32))
 tex=me.uv_layers.new(name='UVMap')
 tex.data.foreach_set('uv',np.ascontiguousarray(np.concatenate(uvs),dtype=np.float32).ravel())
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',np.asarray(inds,dtype=np.int32))
 assert len(me.polygons)==len(f) and len(me.loops)==len(f)*3
 ob=D.objects.new(name,me)
 x,y,z=rec['center']
 col=fringe if rec['level']<16 else (central if -151<x<160 and -250<y<151 else coast)
 col.objects.link(ob);ob['原始图块']=rec['uri'];ob['来源']=credits
 return len(f)
lst=json.loads((root/'check/tiles.json').read_bytes())
piazza.add(sc);site_detail.upgrade(sc)
total=sum(build(r) for r in lst)
print('Imported',len(lst),'tiles',total,'triangles,',len(tcache),'packed images',flush=True)
# Water is synthetic and only used as a continuation of the sea outside the shore.
m,nd,lk,out=basic('清水湾 | 海面模拟 · 非航拍')
tex=nd.new('ShaderNodeTexCoord');tex.location=(-1050,0)
scale=nd.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-840,0);scale.inputs[1].default_value=(.07,.29,.08);lk(tex.outputs['Object'],scale.inputs[0])
noise=nd.new('ShaderNodeTexNoise');noise.location=(-620,0);noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=3.5;noise.inputs['Roughness'].default_value=.64;lk(scale.outputs[0],noise.inputs[0])
ramp=nd.new('ShaderNodeValToRGB');ramp.location=(-380,0)
ramp.color_ramp.elements[0].color=(.016,.115,.16,1)
ramp.color_ramp.elements[1].color=(.136,.404,.456,1)
ramp.color_ramp.elements.new(.63).color=(.029,.215,.269,1);lk(noise.outputs['Fac'],ramp.inputs[0])
em=nd.new('ShaderNodeEmission');em.location=(225,0);lk(ramp.outputs[0],em.inputs[0]);lk(em.outputs[0],out.inputs[0])
me=D.meshes.new('海面');z=2.68;s=9000
me.from_pydata([(-s,-s,z),(s,-s,z),(s,s,z),(-s,s,z)],[],[(0,1,2,3)]);me.materials.append(m)
ob=D.objects.new('模拟水域 · 可关闭',me);water.objects.link(ob)
world=D.worlds.new('海湾天光');sc.world=world;world.use_nodes=True;world.cycles.sampling_method='NONE'
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.59,.75,.93,1);bg.inputs[1].default_value=.6
dat=D.lights.new('灰模 · 斜照','SUN');dat.energy=2.1;dat.angle=.047;dat.color=(1,.934,.85)
sun=D.objects.new('灰模日光',dat);helpers.objects.link(sun);sun.location=(-250,200,418)
sun.rotation_euler=Vector((.97,.42,-1.15)).to_track_quat('-Z','Y').to_euler()
clay=D.materials.new('无贴图 · 检查真实几何');clay.use_nodes=True
s=clay.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(.47,.55,.62,1);s.inputs['Roughness'].default_value=.88
sc.view_layers[0].name='实景'
layer=sc.view_layers.new('纯几何');layer.material_override=clay;layer.use=False
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.max_bounces=0;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.look='None'
sc.render.resolution_percentage=100;sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.render.fps=24
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.filepath='//renders/HKUST_'
sc.render.use_persistent_data=True;sc.cycles.use_light_tree=False
def camera(name):
 data=D.cameras.new(name);data.clip_start=.35;data.clip_end=16000
 ob=D.objects.new(name,data);helpers.objects.link(ob);return ob
def pose(ob,loc,aim,lens):
 ob.location=loc;ob.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler();ob.data.lens=lens
cam=camera('A | 清水湾 · 连续飞行');sc.camera=cam
sc.frame_start=1;sc.frame_end=288
def flight(i):
 if i<=84:
  u=(i-1)/83;u=.57*u+.43*u*u*(3-2*u)
  # Offshore approach. Carry the line of the coastal track toward the library.
  return (878-401*u,142+134*u,319+2*u),(512-386*u,-48+44*u,9+89*u),33+8*u
 if i<=216:
  u=(i-85)/131;t=.61*u+.39*(3*u*u-2*u*u*u)
  r=528*(.204**t)
  a=math.radians(-33+51*t)
  aim=(141*(1-t)+8,-15+15*t,73+46*t)
  loc=(aim[0]-r*math.cos(a),aim[1]+r*math.sin(a),aim[2]+r*(.972-.265*t))
  return loc,aim,36+1.7*t
 u=(i-217)/71;t=.49*u+.51*(3*u*u-2*u*u*u)
 a=math.radians(-17+16*t);r=10.2-.47*t
 return (-13.55-r*math.cos(a),r*math.sin(a),135.15-5.58*t),(-13.55,0,127.9+.13*t),20.6-2.14*t
for i in sorted({1,84,85,216,217,288,*range(6,289,6)}):
 pose(cam,*flight(i))
 cam.keyframe_insert(data_path='location',frame=i);cam.keyframe_insert(data_path='rotation_euler',frame=i);cam.data.keyframe_insert(data_path='lens',frame=i)
for a in [cam.animation_data.action,cam.data.animation_data.action]:
 for fcu in a.fcurves:
  for k in fcu.keyframe_points:k.interpolation='CONSTANT' if k.co.x in (84,216) else 'LINEAR'
pose(camera('B | 广场与中庭'),(-109,-44,206),(22,1,121),36)
pose(camera('E | 红鸟广场'),(-23.1,-3.8,136.4),(-13.55,0,127.8),21)
pose(camera('F | 中庭与玻璃拱顶'),(-55,40,196),(38,0,132),43)
pose(camera('G | 海滨运动场'),(755,-236,254),(531,-32,15),34)
pose(camera('H | 图书馆与阶梯平台'),(235,145,197),(82,77,112),49)
pose(camera('I | 宿舍与海岸'),(553,378,229),(247,92,59),42)
pose(camera('J | 日晷近景'),(-23.1,1.4,130.4),(-13.6,0,127.9),18)
pose(camera('C | 校园海岸'),(-400,-230,586),(210,2,78),35)
pose(camera('D | 山海阶梯'),(532,308,375),(90,-42,101),41)
for i,tag in [(1,'海滨运动场'),(84,'图书馆'),(85,'山海全景'),(168,'主教学楼'),(216,'中庭与弧廊'),(217,'红鸟日晷')]:sc.timeline_markers.new(tag,frame=i)
focus=D.objects.new('焦点 | 红鸟日晷',None);helpers.objects.link(focus);focus.location=(-13.55,0,127.83);focus.empty_display_size=.35
# Switch aperture only after the aerial camera cut.
cam.data.dof.focus_object=focus
cam.data.dof.use_dof=False
cam.data.dof.keyframe_insert(data_path='use_dof',frame=216)
cam.data.dof.use_dof=True
cam.data.dof.keyframe_insert(data_path='use_dof',frame=217)
cam.data.dof.aperture_fstop=.31;cam.data.dof.aperture_blades=7
for ob in helpers.objects:
 if ob.type=='CAMERA' and ob.name[0] in ('J','E'):
  ob.data.dof.use_dof=True;ob.data.dof.focus_object=focus;ob.data.dof.aperture_fstop=.135
sc.frame_set(116)
for screen in D.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.overlay.show_overlays=False;sp.clip_end=15000;sp.clip_start=.2
   sp.shading.type='SOLID';sp.shading.light='FLAT';sp.shading.color_type='TEXTURE';sp.shading.show_object_outline=False;sp.shading.show_specular_highlight=False
   sp.region_3d.view_location=(52,0,120);sp.region_3d.view_distance=405;sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10
D.texts.new('00 | 来源与查看说明.txt').write('香港科技大学 · 清水湾实景\n播放时间轴可预览飞行，数字小键盘 0 切换相机与自由观察，F12 渲染。\nA 为 12 秒飞行相机，1–84 海滨，85–216 校园，217–288 广场。B 到 J 为独立观察机位。海面为模拟。建筑、树木、地面为连续航测表面；日晷和基座按照片近似。\n'+credits+'\nhttps://portal.csdi.gov.hk/csdi-webpage/apidoc/3d-visualisation-map-api\n')
bpy.ops.wm.save_as_mainfile(filepath=str(root/('check/preview.blend' if draft else 'HKUST_清水湾.blend')),compress=False,relative_remap=False)
