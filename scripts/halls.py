"""Modular HKUST interiors in metres. Floor plan measurements and photos, not a BIM export."""
from forms import *
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
rng=random.Random(5431)
wall=mat('暖白马赛克',(.758,.748,.687),.29,.7,2.5);chalk=mat('暖白哑光',(.78,.788,.776),.28)
silver=mat('拉丝钢',(.36,.41,.445),.21,.27,metal=.56);rail=mat('钴蓝烤漆',(.015,.11,.285),.31,.33)
black=mat('炭灰',(.024,.032,.046),.27);ink=mat('靛蓝',(.008,.032,.085),.26,.26)
blue=mat('蓝玻璃',(.016,.076,.186),.23,.145,metal=.39);red=mat('绯红漆',(.58,.021,.018),.34,.27)
cream=mat('大理石',(.705,.65,.563),.24,.31,1.2);seam=mat('嵌带',(.156,.174,.188),.25,.55,2.4)
honey=mat('桦木',(.621,.327,.116),.36,.55,3);timber=mat('胡桃木',(.358,.131,.042),.27,.64,2)
oak=mat('浅木',(.72,.493,.23),.26,.53,3.2);fabric=mat('软座',(.483,.029,.038),.26,.82,36)
glass=mat('漫透天窗',(.41,.641,.845),1.43,.22,noise=.09);sea=mat('海蓝',(.082,.317,.437),.94,.28,noise=.25)
lamp=mat('灯光亚克力',(.995,.922,.791),4.2);carpet=mat('地毯',(.186,.204,.223),.24,.93,noise=8)
moss=mat('叶片',(.07,.212,.043),.32,.8,3);mint=mat('黄绿',(.309,.454,.055),.32)
tile=mat('磨砂小砖',(.7,.695,.616),.26,.46)
nd=tile.node_tree.nodes;lk=tile.node_tree.links.new
tx=nd.new('ShaderNodeTexCoord');tex=nd.new('ShaderNodeTexBrick');tex.offset=0
for a,v in [('Scale',1.),('Mortar Size',.003),('Brick Width',.133),('Row Height',.133),('Color1',(.70,.687,.64,1)),('Color2',(.63,.596,.522,1)),('Mortar',(.19,.189,.175,1))]:tex.inputs[a].default_value=v
lk(tx.outputs['Object'],tex.inputs[0]);lk(tex.outputs[0],nd.get('Principled BSDF').inputs[0])
def text3(s,txt,pos,size,m,angle=0):
 f=D.curves.new(txt,'FONT');f.body=txt;f.size=size;f.extrude=.012;f.align_x='CENTER';f.align_y='CENTER';f.bevel_depth=.003
 o=D.objects.new(txt,f);s.col.objects.link(o);o.location=s.point(pos);o.rotation_euler=(pi/2,0,s.rot+angle);f.materials.append(m)
def chair(s,x,y,z,m=ink,k=1):
 b=s.box
 b(x,y,z+.454,.49,.455,.082,m);b(x,y-k*.213,z+.72,.477,.065,.316,m)
 for off in (-.196,.196):b(x+off,y-k*.211,z+.52,.025,.035,.209,silver)
 for i in [-1,1]:
  for j in [-1,1]:b(x+.195*i,y+.168*j,z+.21,.03,.032,.42,silver)
def desk(s,x,y,z,w,d,m=oak):
 b=s.box;b(x,y,z+.739,w,d,.055,m)
 for i in [-1,1]:
  for j in [-1,1]:b(x+i*(w/2-.085),y+j*(d/2-.085),z+.356,.053,.053,.716,silver)
def window(s,x,y,z,w,h,n):
 b=s.box
 b(x,y+.112,z+h*.5,w,.077,h,glass);b(x,y+.06,z+.162*h,w,.03,.324*h,mat('窗台浅蓝',(.168,.398,.486),.825,.58))
 for side in (-1,1):
  for i in range(8):b(x+side*(w*.5-.27),y-.05,z+h*(1-.04*i),.54,.081,.026,cream)
 for v in range(8):b(x,y-.04,z+h-.079*v,w,.083,.027,cream)
 for i in range(n+1):b(x-w/2+i*w/n,y,z+h*.5,.067,.098,h,ink)
 for hh in [0,.4*h,h]:b(x,y,z+hh,w,.106,.073,ink)
def tree(s,x,y,z,h):
 s.box(x,y,z+.31,1.68,1.68,.62,cream);s.box(x,y,z+.622,1.48,1.48,.02,timber)
 s.rod((x,y,z+.5),(x,y,z+h*.78),.105,timber,12,.052)
 for k in range(20):
  a=k*2.399;w=rng.uniform(.35,1.6);p=Vector((x+w*cos(a),y+w*sin(a),z+h+rng.uniform(-1.4,.65)))
  s.rod((x,y,z+h*.49),p,.042,timber,6,.014)
  for _ in range(107):
   b=rng.random()*2*pi;L=rng.random()*.81;v=p+Vector((L*cos(b),L*sin(b),rng.uniform(-.34,.67)))
   d=Vector((cos(b)*.18,sin(b)*.18,.085));q=Vector((-.075*sin(b),.075*cos(b),.024))
   s.poly([v-d,v-q,v+d,v+q],mint if rng.random()<.18 else moss)
def atrium(sc):
 s=Batch(sc,'A  赛马会大堂 | G/F',(74,-.65,122.46),-pi/2);b=s.box
 b(0,0,-.186,34,44,.36,tile)
 for x in [-13,-8.8,8.8,13]:b(x,0,.003,.46,42,.018,seam)
 for y in [-16,-10,0,10,16]:b(0,y,.004,33,.48,.018,seam)
 for x in [-12,-4,4,12]:
  for y in [-14,-5,5,14]:b(x,y,.009,1.5,1.5,.018,seam,pi/4)
 s.finish('大堂 | 瓷砖、十字嵌带与方饰')
 # Four internal elevations. The roof footprint measures approximately 36 by 30 metres.
 for x in [-15.36,15.36]:
  b(x,0,17.37,.44,39,21.7,wall)
  k=1 if x>0 else -1
  for row in range(4):
   z=9.24+row*4.96;b(x-k*.27,0,z-1.51,.17,37.6,.18,chalk)
   for i in range(10):
    y=-16.2+i*3.6
    b(x-.265*k,y,z,.14,1.6,1.76,rail);b(x-.358*k,y,z,.065,1.367,1.514,blue)
    b(x-.41*k,y,z,.07,.064,1.47,rail);b(x-.417*k,y,z+.36,.07,1.42,.052,rail)
    if row==0 and i%2==0:
     s.poly([(x-.45*k,y-.69,7.94),(x-.45*k,y+.69,7.94),(x-.45*k,y,6.89)],red)
  for y in [-17,-8.5,0,8.5,17]:
   s.rod((x-1.5*k,y,0),(x-1.5*k,y,7.92),.69,chalk,40)
  b(x-k,0,7.39,2.6,39,1.15,chalk)
  b(x+2*k,0,7.21,4.74,39,.33,cream)
  if k<0:
   for y in [-12,12]:b(x-2.2,y,3.55,.31,9,7.1,wall)
   for i in range(12):
    y=-7.16+1.3*i;b(x-1.9,y,2.09,.14,1.25,4.09,blue);b(x-1.75,y-.605,2,.15,.083,4,rail)
    b(x-1.73,y,3.18,.16,1.25,.084,rail)
   b(x-1.9,0,5.61,.59,16.16,3.13,wall)
   text3(s,'Lee Shau Kee Library',(x-1.54,0,5.54),.64,black,pi/2)
  else:
   b(x+2,0,3.53,.32,38,7.1,wall)
   for i in range(4):
    for j in [-1,1]:b(x+1.7,(5+i*3.1)*j,1.85,.17,2.83,3.7,blue)
   b(x+1.53,0,2.98,.23,8,5.95,mint)
 s.finish('弧顶下 | 四层蓝窗、白柱和红三角',.022)
 for k in [-1,1]:
  y=k*18.55
  b(0,y,19.05,31,.48,18.56,wall)
  for j in range(3):
   z=13.46+5*j
   for i in range(-4,5):
    x=i*3.26;b(x,y-k*.29,z,1.77,.138,1.72,rail);b(x,y-k*.38,z,1.55,.065,1.50,blue)
    b(x,y-k*.435,z,.07,.075,1.5,rail)
    if j==0 and not i%2:s.poly([(x-.88,y-k*.48,z-1.47),(x+.88,y-k*.48,z-1.47),(x,y-k*.48,z-2.72)],red)
  b(0,y,9.69,31,1.19,.62,chalk)
  for x in [-13,-6,6,13]:s.rod((x,y,0),(x,y,10),.77,wall,36)
  for x in [-10.58,10.58]:
   b(x,y+2*k,4.65,9.01,.4,9.3,wall)
  # Semicircular opening under a skybridge
  for i in range(42):
   p=i*pi/42;q=(i+1)*pi/42
   s.poly([(6*cos(p),y,3.4+5.92*sin(p)),(6*cos(q),y,3.4+5.92*sin(q)),(6*cos(q),y,9.4),(6*cos(p),y,9.4)],wall)
  b(0,y+3.4*k,4.65,12,.23,9.37,glass);b(0,y+2.9*k,.67,12,.25,1.34,cream)
  for j in range(-5,6):b(j,y+2.9*k,1.63,.044,.044,.64,ink)
  b(0,y+2.9*k,1.98,11.9,.076,.083,red)
 s.finish('东西端 | 拱形洞口与过桥')
 # Barrel vault with cylindrical glazing and triangulated steel lattice
 def pt(i,y,up=0):
  a=(i/32-.5)*1.235
  return (26.4*sin(a),y,6.68+26.4*cos(a)+up)
 for y in [-18.21,18.21]:
  b(0,y,27.39,31.4,.74,2.17,red)
  for i in range(32):s.poly([pt(i,y),pt(i+1,y),(pt(i+1,y)[0],y,28),(pt(i,y)[0],y,28)],glass)
 for x in [-15,15]:b(x,0,27.41,.87,37,2.17,red)
 for j in range(21):
  y=-18.3+j*1.83
  s.line([pt(i,y) for i in range(33)],.107 if not j%4 else .055,silver)
  if not j%4:
   s.line([pt(i,y,-1.13) for i in range(33)],.099,rail)
   for i in range(32):s.rod(pt(i,y,-1.13*(i%2)),pt(i+1,y,-1.13*((i+1)%2)),.043,silver)
  if j==20:continue
  for i in range(32):
   s.poly([pt(i,y,.11),pt(i+1,y,.11),pt(i+1,y+1.83,.11),pt(i,y+1.83,.11)],glass)
 for i in range(33):s.rod(pt(i,-18.5),pt(i,18.5),.061,ink)
 for i in range(-4,5):
  x=3.24*i
  for y in [-13.2,-4.2,4.2,13.2]:
   s.rod((x,y,24),(x,y,28.25),.017,black)
   s.rod((x,y,23.65),(x,y,24),.259,ink,14,.102)
   s.rod((x,y,23.63),(x,y,23.66),.236,lamp,14)
 s.finish('红檐 · 弧形天窗与空间钢桁架')
 for offset in [9.8,12.1]:
  for i in range(22):b(offset,-4.93+.343*i,.085*(i+1),1.74,.347,.17*(i+1),seam)
  for sign in [-1,1]:
   x=offset+sign*.9
   for z,r,m in [(.26,.103,silver),(1.07,.065,black)]:s.rod((x,-5,z),(x,2.6,3.74+z),r,m)
   for i in range(9):s.rod((x,-5+.95*i,.455*i),(x,-5+.95*i,1.04+.455*i),.037,silver)
 b(11,4.45,1.868,5.05,3.71,3.74,wall)
 for i in range(22):b(7,-4.93+.343*i,.085*(i+1),2.07,.347,.17*(i+1),cream)
 s.rod((6,-5,1),(6,2.6,4.74),.051,red)
 s.finish('东侧楼梯及两座扶梯 | 位置近似',.017)
 for x,y in [(-10,-9),(-10,9),(10,-11),(10,11)]:tree(s,x,y,0,4.72)
 for k in [-1,1]:
  b(k*9.5,0,.318,2.17,9.4,.636,cream);b(k*9.5,0,.66,2.29,9.49,.062,seam)
  b(k*9.5,0,.71,1.52,8.93,.08,moss)
  for j in range(27):
   x=k*9.5+rng.uniform(-.45,.45);y=j*.315-4.1
   for i in range(15):
    a=i*2.4;w=.247+(.18*rng.random());u=Vector((x,y,.67));d=Vector((w*cos(a),w*sin(a),.36+rng.random()*.38));e=Vector((-.104*sin(a),.104*cos(a),.025))
    s.poly([u,u+d*.57+e,u+d,u+d*.59-e],moss if i%3 else mint)
 s.finish('大堂 · 花槽与树')
 for x in [-8,8]:
  for y in [-11,11]:
   s.area('天窗漫射',(x,y,26),(x*.5,y*.5,0),12,14,2570,(.88,.95,1))
 for y in [-17.4,17.4]:s.area('出入口天光',(0,y,5),(0,0,2),9,7,785,(.82,.92,1))
 s.area('中庭反射光',(0,0,5),(0,1,19),19,19,2130)
 return s
