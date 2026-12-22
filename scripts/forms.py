"""Metric architectural primitives. Vertices editable by category and room."""
import bpy,math,random
from math import sin,cos,pi
from mathutils import Vector
D=bpy.data
def mat(name,c,lit=.18,rough=.56,noise=0,metal=0):
 m=D.materials.get(name)
 if m:return m
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);m.cycles.emission_sampling='NONE'
 nd=m.node_tree.nodes;lk=m.node_tree.links.new
 b=nd.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough
 b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=lit;b.inputs['Metallic'].default_value=metal
 if noise:
  tex=nd.new('ShaderNodeTexCoord');tex.location=(-890,0)
  n=nd.new('ShaderNodeTexNoise');n.location=(-680,0);n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=6
  ra=nd.new('ShaderNodeValToRGB');ra.location=(-405,0)
  for e,f in zip(ra.color_ramp.elements,(.51,1.38)):e.color=(*(x*f for x in c),1)
  lk(tex.outputs['Object'],n.inputs['Vector']);lk(n.outputs[0],ra.inputs[0]);lk(ra.outputs[0],b.inputs['Base Color']);lk(ra.outputs[0],b.inputs['Emission Color'])
 return m
class Batch:
 def __init__(s,sc,name,pos=(0,0,0),a=0):
  s.col=D.collections.new(name);sc.collection.children.link(s.col);s.origin=Vector(pos);s.rot=a;s.v=[];s.f=[];s.mat=[];s.ix=[];s.local=(0,0,0)
 def point(s,p):
  x,y,z=p;dx,dy,theta=s.local
  x,y=x*cos(theta)-y*sin(theta)+dx,x*sin(theta)+y*cos(theta)+dy
  return s.origin+Vector((x*cos(s.rot)-y*sin(s.rot),x*sin(s.rot)+y*cos(s.rot),z))
 def add(s,vertices,faces,m):
  i=len(s.v);s.v.extend(vertices);s.f.extend([tuple(i+v for v in face) for face in faces])
  if m not in s.mat:s.mat.append(m)
  s.ix.extend([s.mat.index(m)]*len(faces))
 def poly(s,pts,m):s.add(pts,[range(len(pts))],m)
 def box(s,x,y,z,w,d,h,m,a=0):
  c=cos(a);q=sin(a)
  s.add([(x+i*c-j*q,y+i*q+j*c,z+k) for k in (-h/2,h/2) for i,j in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def rod(s,p,q,r,m,n=10,r2=None):
  v=Vector(p);u=Vector(q);z=(u-v).normalized();x=z.orthogonal().normalized();y=z.cross(x)
  if r2 is None:r2=r
  vs=[o+(x*cos(i*2*pi/n)+y*sin(i*2*pi/n))*radius for o,radius in ((v,r),(u,r2)) for i in range(n)]
  s.add(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
 def line(s,pts,r,m,n=8):
  for i in range(len(pts)-1):s.rod(pts[i],pts[i+1],r,m,n)
 def arc(s,x,y,z,r,a,b,wide,m,n=64):
  for i in range(n):
   a1,a2=[a+(b-a)*(i+j)/n for j in [0,1]]
   s.poly([(x+u*cos(t),y+u*sin(t),z) for t,u in [(a1,r),(a1,r+wide),(a2,r+wide),(a2,r)]],m)
 def finish(s,name,bevel=0,description='照片与平面图引导的近似构件'):
  if not s.v:return
  me=D.meshes.new(name);me.from_pydata(s.v,[],s.f);me.update()
  for m in s.mat:me.materials.append(m)
  me.polygons.foreach_set('material_index',s.ix)
  o=D.objects.new(name,me);s.col.objects.link(o);o.location=s.point((0,0,0));o.rotation_euler.z=s.rot+s.local[2];o['说明']=description
  if bevel:
   mod=o.modifiers.new('圆角','BEVEL');mod.width=bevel;mod.segments=2
  s.v=[];s.f=[];s.ix=[];s.mat=[];return o
 def area(s,name,p,target,w,h,power,c=(1,.89,.76)):
  d=D.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=w;d.size_y=h;d.energy=power;d.color=c
  o=D.objects.new(name,d);s.col.objects.link(o);o.location=s.point(p);o.rotation_euler=(s.point(target)-o.location).to_track_quat('-Z','Y').to_euler()
  return o
