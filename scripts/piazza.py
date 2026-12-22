"""HKUST front piazza. Photo-guided editable detail, not a measured scan."""
import bpy,math
from mathutils import Vector
from math import cos,sin,pi
import numpy as np
X,Y=-13.55,.04
def trim(v):
 r=np.hypot(v[:,0]-X,v[:,1]-Y)
 mask=(r<12.35)&(v[:,2]<127)&(v[:,2]>120)
 v[mask,2]=np.minimum(v[mask,2],121.83+np.clip((r[mask]-10)/2.35,0,1)*.58)
def add(sc):
 D=bpy.data
 col=D.collections.new('00  红鸟广场 | 照片近似修复');sc.collection.children.link(col)
 def material(name,color,rough=.56,metal=.0,tiles=False):
  m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
  nd=m.node_tree.nodes;wire=m.node_tree.links.new
  bs=nd.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
  if tiles:
   uv=nd.new('ShaderNodeTexCoord');uv.location=(-885,0)
   brick=nd.new('ShaderNodeTexBrick');brick.location=(-540,80);brick.offset=0
   brick.inputs['Color1'].default_value=(*color,1);brick.inputs['Color2'].default_value=(*(s*.82 for s in color),1)
   brick.inputs['Mortar'].default_value=(.16,.14,.125,1);brick.inputs['Mortar Size'].default_value=.006
   brick.inputs['Mortar Smooth'].default_value=.05;brick.inputs['Scale'].default_value=1.55;brick.inputs['Brick Width'].default_value=.18;brick.inputs['Row Height'].default_value=.18
   wire(uv.outputs['Object'],brick.inputs['Vector']);wire(brick.outputs[0],bs.inputs['Base Color'])
  # A low ambient term holds the colour in shadow without sampling noisy HDR sky.
  bs.inputs['Emission Strength'].default_value=.47 if name.startswith('红鸟') else .52
  if tiles:wire(brick.outputs[0],bs.inputs['Emission Color'])
  else:bs.inputs['Emission Color'].default_value=m.diffuse_color
  m.cycles.emission_sampling='NONE'
  return m
 red=material('红鸟 · 朱红钢面',(.85,.006,.011),.29,.18)
 side=material('红鸟 · 折面',(.59,.004,.004),.34,.13)
 stone=material('广场 · 小方砖',(.69,.64,.59),tiles=True)
 band=material('台阶 · 收边',(.88,.86,.81))
 riser=material('广场 · 立板',(.52,.43,.36),tiles=True)
 blue=material('日晷水池 · 青石',(.13,.28,.30),.19,.38)
 metal=material('晷针 · 钢',(.55,.58,.61),.26,.54)
 def mesh(name,vs,fs,mats,ids=None):
  me=D.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
  for m in mats:me.materials.append(m)
  if ids:me.polygons.foreach_set('material_index',np.asarray(ids,dtype=np.int32))
  ob=D.objects.new(name,me);col.objects.link(ob);ob.location=(X,Y,0);ob['性质']='局部按校方广场照片近似，位置由重建网格红色采样确定'
  return ob
 def ring(name,r0,r1,bottom,z,surface,theta=-pi,end=pi):
  steps=max(10,round((end-theta)*34));vs=[];faces=[];ids=[]
  for i in range(steps+1):
   a=theta+(end-theta)*i/steps
   for r,h in [(r0,bottom),(r0,z),(max(r0,r1-.067),z),(r1,z),(r1,bottom)]:
    vs.append((r*cos(a),r*sin(a),h))
   if not i:continue
   for j in range(4):
    k=(i-1)*5+j;faces.append((k,k+1,k+6,k+5));ids.append([1,0,2,1][j])
  faces.extend([(0,1,2,3,4)[::-1],tuple(range(len(vs)-5,len(vs)))])
  return mesh(name,vs,faces,[surface,riser,band],ids+[1,1])
 # Survey mesh at the outer paving is about 122.4 m. Stairs climb toward the sundial.
 ring('广场 · 外圈铺地',.001,12.95,120.9,122.48,stone)
 for i in range(6):
  r=12.12-1.26*i
  a=2.00-.102*i
  ring('弧阶 %02d'%(i+1),4.35,r,122.46,122.61+.158*i,stone,-a,a)
  for sign in [-1,1]:
   theta=sign*(a+.07)
   ring('侧梯 %02d'%(i+1),4.36,r,122.469,122.547+.158*i,stone,theta-.07,theta+.07)
 ring('圆形石台',2.54,4.39,122.42,123.55,stone)
 ring('浅池',1.13,2.55,122.45,123.46,blue)
 ring('中心基座',.001,1.16,122.42,123.66,stone)
 contact=material('钢座 · 暗色底缘',(.083,.055,.048),.68)
 ring('下沿',.001,.765,123.642,123.711,contact)
 ring('钢基脚',.001,.64,123.677,123.755,side)
 # A pair of crossing steel crescents. Explicit cross-section profiles describe the folds.
 def wing(name,rows,angle):
  arr=np.array(rows,float);pts=[]
  for i in range(len(rows)-1):
   a,b,c,d=arr[max(0,i-1)],arr[i],arr[i+1],arr[min(i+2,len(rows)-1)]
   for t in np.linspace(0,1,7,endpoint=False):pts.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
  pts.append(arr[-1])
  vs=[];fs=[];ids=[]
  for i,(u,z,w,d) in enumerate(pts):
   tang=pts[min(len(pts)-1,i+1)][:2]-pts[max(0,i-1)][:2];tang/=max(np.linalg.norm(tang),1e-7)
   for q,h in [(-1,0),(-.52,-.80),(.15,-1),(1,-.28),(1,.28),(.15,1),(-.52,.80)]:
    s=u-q*w*tang[1];dz=z+q*w*tang[0]
    vs.append((d*h*cos(angle)+s*sin(angle),d*h*sin(angle)-s*cos(angle),123.66+dz))
   if i:
    for j in range(7):
     k=i*7+j;v=i*7+(j+1)%7
     fs.append((k-7,v-7,v,k));ids.append(1 if j in (0,3,6) else 0)
  o=mesh(name,vs,fs,[red,side],ids)
  for f in o.data.polygons:f.use_smooth=True
  for e in o.data.edges:
   if e.vertices[0]%7==e.vertices[1]%7 and e.vertices[0]%7 in (0,3,4):e.use_edge_sharp=True
  return o
 wing('红鸟 · 主弯板',[(-1.74,8.5,.013,.011),(-1.22,7.65,.19,.1),(-1.07,6.66,.37,.24),(-1.29,5.5,.48,.34),(-1.55,4.25,.59,.47),(-1.59,3.0,.68,.61),(-1.25,1.71,.79,.76),(-.54,1.04,.9,.84),(.37,.88,.93,.83),(1.31,1.06,.74,.63),(2.14,1.63,.45,.37),(2.75,2.46,.19,.16),(2.99,3.36,.014,.014)],.08)
 wing('红鸟 · 交叉弯板',[(-2.44,4.68,.014,.016),(-2.1,3.82,.28,.29),(-1.89,2.9,.52,.48),(-1.61,1.86,.61,.68),(-.95,1.13,.78,.77),(0,.78,.91,.72),(1.12,1.04,.68,.68),(2.0,1.71,.44,.45),(2.65,2.79,.19,.22),(2.85,3.75,.01,.01)],1.64)
 cu=D.curves.new('晷针','CURVE');cu.dimensions='3D';cu.bevel_depth=.024;cu.bevel_resolution=3
 sp=cu.splines.new('POLY');sp.points.add(1)
 sp.points[0].co=(-.09,1.24,129.05,1);sp.points[1].co=(.233,-2.95,126.92,1)
 cu.materials.append(metal);o=D.objects.new('日晷 · 连线',cu);o.location=(X,Y,0);col.objects.link(o)
