"""Local plaza repairs derived from the nadir and facade checks, with photo-guided estimates."""
import math,bpy,numpy as np,random
from math import sin,cos,pi,radians
from mathutils import Vector
X=-13.55;Y=.04
def clear(v):
 x,y,z=v.T
 r=np.hypot(x-X,y-Y);a=np.arctan2(y-Y,x-X)
 mask=(r<43.95)&(r>11.25)&(abs(a)<1.19)&(z<127.7)&(z>120.5)
 # Compress spurious lumps in the two hedge bands and lower the broken tree surface.
 canopy=((x-5)**2/155+(y+25)**2/238<1.12)&(z<135)&(z>121)&(r<42.2)
 z[mask|canopy]=np.minimum(z[mask|canopy],122.34)
def upgrade(sc):
 D=bpy.data;col=D.collections.new('00b  广场绿化与立面 | 影像定位 · 局部近似');sc.collection.children.link(col)
 rng=random.Random(3001)
 def pigment(name,c,lit=.52,tiled=False):
  m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);m.cycles.emission_sampling='NONE'
  nodes=m.node_tree.nodes;wire=m.node_tree.links.new
  bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
  bs.inputs['Emission Color'].default_value=m.diffuse_color;bs.inputs['Emission Strength'].default_value=lit
  bs.inputs['Roughness'].default_value=.82
  if tiled:
   coord=nodes.new('ShaderNodeTexCoord');coord.location=(-840,0)
   brick=nodes.new('ShaderNodeTexBrick');brick.location=(-470,0)
   brick.inputs['Color1'].default_value=(*c,1);brick.inputs['Color2'].default_value=(*(x*.92 for x in c),1)
   brick.inputs['Mortar'].default_value=(.29,.275,.26,1);brick.inputs['Mortar Size'].default_value=.007
   brick.inputs['Scale'].default_value=1.65;brick.inputs['Brick Width'].default_value=.41;brick.inputs['Row Height'].default_value=.21
   wire(coord.outputs['Object'],brick.inputs[0]);wire(brick.outputs[0],bs.inputs['Base Color']);wire(brick.outputs[0],bs.inputs['Emission Color'])
  if name.startswith(('细叶','广场榕')):
   coord=nodes.new('ShaderNodeTexCoord');coord.location=(-990,0)
   noise=nodes.new('ShaderNodeTexNoise');noise.location=(-750,0);noise.inputs['Scale'].default_value=6.8;noise.inputs['Detail'].default_value=4
   ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-490,0)
   ramp.color_ramp.elements[0].position=.27;ramp.color_ramp.elements[1].position=.73
   ramp.color_ramp.elements[0].color=(*(x*.31 for x in c),1);ramp.color_ramp.elements[1].color=(*(x*1.68 for x in c),1)
   wire(coord.outputs['Object'],noise.inputs[0]);wire(noise.outputs[0],ramp.inputs[0])
   wire(ramp.outputs[0],bs.inputs['Base Color']);wire(ramp.outputs[0],bs.inputs['Emission Color'])
  return m
 paving=pigment('广场 · 灰白小砖',(.71,.68,.635),.43,True)
 brick=pigment('放射地砖',(.53,.395,.278),.44,True)
 dark=pigment('弧形嵌带',(.135,.136,.153),.34);white=pigment('弧廊 · 象牙白',(.595,.617,.607),.43)
 grey=pigment('窗格 · 蓝灰',(.034,.072,.097),.55);red=pigment('窗楣 · 砖红',(.55,.057,.047),.51)
 bark=pigment('树干',(.15,.078,.042),.27)
 foliage=[pigment('细叶 · '+str(i),c,.45) for i,c in enumerate([(.15,.235,.044),(.09,.166,.025),(.24,.31,.058),(.114,.218,.032),(.194,.266,.043),(.265,.325,.05)])]
 canopy=[pigment('广场榕 · '+str(i),c,.35) for i,c in enumerate([(.028,.096,.029),(.055,.135,.028),(.084,.166,.037),(.044,.125,.04),(.037,.099,.018),(.091,.154,.046)])]
 verts=[];faces=[];mats=[];ids=[]
 def poly(points,mat):
  base=len(verts);verts.extend(points);faces.append(tuple(range(base,base+len(points))))
  if mat not in mats:mats.append(mat)
  ids.append(mats.index(mat))
 def emit(name):
  me=D.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
  for m in mats:me.materials.append(m)
  me.polygons.foreach_set('material_index',np.asarray(ids,dtype=np.int32))
  ob=D.objects.new(name,me);col.objects.link(ob);ob['说明']='照片与局部网格定位的补绘构件，非独立测绘'
  if '树冠' in name or '球形' in name:me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
  verts.clear();faces.clear();mats.clear();ids.clear()
 def P(r,a,z):return (X+r*cos(a),Y+r*sin(a),z)
 def pavingband(r,R,start,end,z,m,n):
  for i in range(n):
   a=start+(end-start)*i/n;b=start+(end-start)*(i+1)/n
   poly([P(r,a,z),P(R,a,z),P(R,b,z),P(r,b,z)],m)
 pavingband(12.35,44.54,-1.224,1.224,122.465,paving,168)
 for r in [13.1,21.9,30.75,39.6]:
  pavingband(r,r+.32,-1.207,1.207,122.483,dark,152)
 for r in (16.55,25.4,34.1):
  pavingband(r,r+1.16,-1.207,1.207,122.48,brick,152)
 for i in range(-10,11):
  a=radians(i*6.43)
  pavingband(13.25,42.8,a-.0037,a+.0037,122.488,dark,1)
 emit('放射铺地 · 弧形砖带与切缝')
 def pole(start,end,r0,r1,m,n=10):
  st=Vector(start);en=Vector(end);u=(en-st).normalized()
  ax=u.orthogonal().normalized();ay=u.cross(ax)
  for j in range(n):
   a=j*2*pi/n;b=(j+1)*2*pi/n
   d=ax*cos(a)+ay*sin(a);e=ax*cos(b)+ay*sin(b)
   poly([st+d*r0,st+e*r0,en+e*r1,en+d*r1],m)
 def blob(c,d,mats0,n=25,fuzz=.065):
  rows=[]
  for i in range(n//2+1):
   b=pi*(i/(n//2)-.5);pts=[]
   for j in range(n):
    a=2*pi*j/n;h=1+rng.uniform(-fuzz,fuzz)
    pts.append((c[0]+d[0]*cos(a)*cos(b)*h,c[1]+d[1]*sin(a)*cos(b)*h,c[2]+d[2]*sin(b)*h))
   if rows:
    for j in range(n):
     k=(j+1)%n;poly([rows[-1][j],rows[-1][k],pts[k],pts[j]],rng.choice(mats0))
   rows.append(pts)
 # Screen points from the 1000 px, 100 m orthographic inspection. 10 pixels per metre.
 coords=[(151,475),(186,420),(228,373),(278,325),(340,294),(401,271),(470,258),(534,259),(599,267),(660,291),(711,317),(231,513),(331,402),(373,373),(424,354),(474,345),(525,345),(575,354)]
 for i,(u,v) in enumerate(coords):
  x=(500-v)/10;y=(500-u)/10
  pole((x,y,122.4),(x,y,123.27),.097,.085,bark)
  for j in range(24):
   a=2*pi*j/24;b=2*pi*(j+1)/24
   poly([(x,y,122.495),(x+.49*cos(a),y+.49*sin(a),122.495),(x+.49*cos(b),y+.49*sin(b),122.495)],bark)
  d=1.19 if i<11 else 1.07
  blob((x,y,123.58),(d,d,.94),foliage,36,.077)
 emit('两排球形灌木 · 18 株')
 for x,y,w,h in [(3.6,-21.2,5.8,7.35),(8.65,-28.1,6.05,9.4),(8.65,-33.7,5.85,8.25)]:
  pole((x,y,122.34),(x+.1,y,122+h-.92),.255,.16,bark)
  for j in range(13):
   a=j*2.4;dx,dy=cos(a)*w*.63,sin(a)*w*.68;z=121.65+h+rng.uniform(-1,1.15)
   pole((x,y,z-3.75),(x+dx,y+dy,z),.131,.046,bark,7)
   blob((x+dx,y+dy,z),(2.4,2.6,2.2),canopy,44,.132)
  blob((x,y,123.15+h),(3.93,4.23,2.27),canopy,54,.13)
 emit('广场南侧 · 两株树冠补形')
 def panel(r,deg,width,z1,z2,m,n=6):
  a=radians(deg);d=width/(2*r)
  for i in range(n):
   s=a-d+2*d*i/n;e=a-d+2*d*(i+1)/n
   poly([P(r,s,z1),P(r,s,z2),P(r,e,z2),P(r,e,z1)],m)
 # The lower facade was measured at about 48.1 m from the sundial, not a billboard.
 for i in range(-5,6):
  a=i*10
  if abs(i)==1:
   for j in range(-2,3):panel(47.76,a+j*1.25,.065,133.08,138.94,grey,1)
   for j in range(7):panel(47.76,a,6.23,133.1+j*.953,133.17+j*.953,grey)
   panel(47.74,a,6.4,138.96,139.08,red)
  elif i==0:
   for j in [-1,1]:
    pole(P(47.73,radians(j*.085),133.23),P(47.73,radians(j*3.44),139.02),.077,.083,red)
   for j in range(1,6):panel(47.74,0,j*.965,133.34+j*.92,133.409+j*.92,grey)
  for level in [132.76,140.94]:
   panel(47.73,a,8.34,level,level+.13,white)
  if abs(i)<=4:
   angle=radians(a+5)
   panel(47.68,a+5,.60,122.43,140.95,white,1)
   for s in [-1,1]:
    u=angle+s*.0075
    poly([P(47.68,u,122.43),P(49.15,u,122.43),P(49.15,u,140.93),P(47.68,u,140.93)],white)
   panel(47.65,a+5,.84,122.45,122.82,grey,1)
   # Preserve the upper photographic strip without projecting ornament onto it.
 emit('弧形立面 · 柱边、水平檐线与倒三角窗框')
