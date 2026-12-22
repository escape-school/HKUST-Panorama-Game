from pathlib import Path
import sys,json,bpy
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'scripts'))
bpy.ops.wm.read_factory_settings(use_empty=True)
from halls import *
from reading import library
from venues import rooms
sc=bpy.context.scene;sc.name='室内 | 清水湾公共空间研究';sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES';sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.cycles.samples=28;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2;sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True;sc.render.fps=24;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=D.worlds.new('日光');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.54,.68,.85,1)
sc['依据']='校方楼层索引、图书馆平面、G/F 环景与场地实拍。分区示意，未测量室内精确尺寸。'
sc['查看']='空格播放，按 M 标记的位置已有时间轴书签。独立机位按房间编号命名。'
clay=mat('无贴图 · 检查真实几何',(.52,.588,.63),.37)
S={'A':atrium(sc),**library(sc),**rooms(sc)}
# path end points, eye and target in each space's axes
routes={
'A':((-4.5,-15.7,2.44),(3.1,-8.3,3.24),(-1.8,5,7.8),(-6.04,8.3,10.1),15.3),
'L1':((-10,4.8,1.58),(1,4.9,1.8),(0,12.1,1.28),(7,11.3,1.22),22),
'L2':((-7,-8.2,1.81),(3,-7.86,1.665),(-2,5.2,1.32),(7,6.4,1.38),21),
'L3':((-24,-7.23,1.67),(-14,-7.45,1.75),(-14,.6,1.042),(-7,1.74,1.231),23),
'L4':((-5,-2.11,1.64),(3,-2.14,1.54),(11,-2.11,1.55),(18,-2.22,1.47),20),
'L5':((-8,5.1,1.66),(4,5.17,1.78),(-3,10.6,.92),(7,12.4,1.12),23),
'L6':((-44,-13.6,1.84),(-40,-12.51,1.61),(-40,-4.5,1.23),(-33,1,1.09),22),
'H':((-.357,-2.31,1.64),(.21,-1.36,1.37),(.41,1.12,1.029),(-.31,1.94,.981),14.9),
'K':((1.98,-2.45,1.63),(.06,-2.55,1.55),(-.7,.34,1.23),(-1.2,.86,1.31),18.5),
'T':((-7.43,-14.66,6.2),(2.6,-10.45,5.5),(1,6.7,4.47),(-3,8.36,4.22),23),
'I':((4.35,-7.49,3.74),(-2,-6.45,3.78),(1.64,5,2.19),(-1,6,2.25),20)}
def camera(n):
 d=D.cameras.new(n);d.clip_start=.032;d.clip_end=700;o=D.objects.new(n,d);sc.collection.objects.link(o);return o
def pose(c,loc,t,l):
 c.location=loc;c.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.data.lens=l
for m in D.materials:
 if m.use_nodes:
  b=m.node_tree.nodes.get('Principled BSDF')
  if b and b.inputs['Emission Strength'].default_value<.9:b.inputs['Emission Strength'].default_value*=.49
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.48
sc.view_settings.exposure=-.075
cam=camera('00 · 室内运镜');sc.camera=cam
book={};start=1
for k in ('A','L2','L1','L3','L4','L5','L6','H','K','I','T'):
 s=S[k];p,q,u,v,l=routes[k]
 eye0,eye1,aim0,aim1=[s.point(j) for j in [p,q,u,v]]
 dur={'A':96,'L2':72,'L1':48,'L3':48,'L4':48,'L5':48,'L6':48,'H':60,'K':48,'I':60,'T':84}[k]
 name=s.col.name;sc.timeline_markers.new(name,frame=start)
 book[k]=dict(name=name,origin=list(s.origin),rot=s.rot,p=list(eye0),q=list(eye1),u=list(aim0),v=list(aim1),lens=l,start=start,end=start+dur-1)
 pose(camera(name),eye0.lerp(eye1,.48),aim0.lerp(aim1,.48),l)
 for i in [0,dur-1]:
  t=i/(dur-1);pose(cam,eye0.lerp(eye1,t),aim0.lerp(aim1,t),l+t*.7)
  cam.keyframe_insert(data_path='location',frame=start+i);cam.keyframe_insert(data_path='rotation_euler',frame=start+i);cam.data.keyframe_insert(data_path='lens',frame=start+i)
 start+=dur
for act in [cam.animation_data.action,cam.data.animation_data.action]:
 for f in act.fcurves:
  for j,k in enumerate(f.keyframe_points):k.interpolation='CONSTANT' if j%2 else 'LINEAR'
sc.frame_end=start-1;sc.frame_set(31);sc.render.filepath='//renders/inside_'
sc['路线']=json.dumps(book,ensure_ascii=False);(root/'check/routes.json').write_text(json.dumps(book,ensure_ascii=False,indent=1),encoding='utf8')
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.overlay.show_overlays=False;sp.clip_end=3000;sp.clip_start=.025
  sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8;sp.region_3d.view_location=(74,0,129);sp.region_3d.view_distance=36
  sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
D.texts.new('说明').write(sc['依据']+'\n中庭及图书馆按场地对齐，演艺中心、一舍和高研院为独立样间。各处为分镜展示，窗外为模拟天光，没有把室内照片贴在墙面。\nhttps://lbcone.hkust.edu.hk/floorplans/\nhttps://cmo.hkust.edu.hk/venue-photos\nhttps://digitaltwin.hkust.edu.hk/\nhttps://cdo.hkust.edu.hk/projects/shaw-auditorium\nhttps://ias.hkust.edu.hk/about-us/our-facilities\nhttps://shrl.hkust.edu.hk/residential-halls/ug/ughall1')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HKUST_室内精细版.blend'),compress=False)
