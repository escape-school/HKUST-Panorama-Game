"""Visible layers with true parallax. Local surveyed canopy near, model islands far."""
from halls import *
import json
def context(sc):
 from pathlib import Path
 records=json.loads((root/'source/chosen.json').read_bytes())
 names={Path(q['uri']).stem for q in records if q['center'][0]-q['half'][0]>136 and q['center'][0]<709 and -151<q['center'][1]<303}
 with D.libraries.load(str(root/'HKUST_清水湾.blend'),link=False) as (src,dst):
  dst.objects=[k for k in src.objects if k in names or '模拟水域' in k]
 col=D.collections.new('W  窗外 | 东侧实景坡地与模拟海面');sc.collection.children.link(col)
 bpy.ops.object.select_all(action='DESELECT')
 for o in dst.objects:
  col.objects.link(o)
  # Keep the photo-mesh with the same ENU coordinates as in the original camera.
  o.select_set(True)
 bpy.context.view_layer.objects.active=dst.objects[0]
 bpy.ops.object.join()
 site=bpy.context.object;site.name='窗外 · 东侧地形与水面组合';site['依据']='CSDI 3D Visualisation Map，水为程序材质'
 if '原始图块' in site:del site['原始图块']
 s=Batch(sc,'W2  清水湾 | 远山示意')
 for i,(dist,c,h) in enumerate([(940,(.119,.241,.262),66),(1530,(.218,.356,.433),181),(2580,(.431,.582,.655),366)]):
  m=mat('海天远山'+str(i),c,1.02,.8,noise=.06)
  for j in range(401):
   a=-1.4+j*.007;rad=dist+134*sin(a*7+i)
   z=h*(.69+.174*sin(12*a+2*i)+.39*cos(a*5+i)+.066*sin(22*a)+.035*sin(77*a+i))
   if i==0:z-=43
   if i==1:z-=33
   q=Vector((74+rad*cos(a),64+rad*sin(a),z))
   if j:s.poly([q,prev,(prev.x,prev.y,-1),(q.x,q.y,-1)],m)
   prev=q
 s.finish('远山 · 三重等深面示意')
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=2.56
 sc['署名']='Map data © HKSAR Government, Lands Department & relevant organisations via CSDI Portal. Distant islands are approximated.'
def lg5(s):
 b=s.box
 # Trace the six groups and gate positions in the 710 x 684 inset. 
 def P(u,v):return (-51.1+(u-88)*.046,6-(v-73)*.046)
 b(-38,-5,-.1,26.4,22.5,.2,carpet);b(-38,-5,3.68,26.4,22.5,.142,chalk)
 for i in [-1,1]:
  b(-38,11*i-5,1.8,26,.15,3.6,chalk)
  b(-38+13*i,-5,1.8,.15,22,3.6,wall)
 for i in range(22):b(-38,i-15,3.574,26,.023,.02,seam)
 for x in range(-50,-25,2):
  b(x,-5,3.574,.023,22,.02,seam)
  for y in [-13,-8,-3,2]:b(x,y,3.526,.311,1.029,.06,lamp)
 for x in [-45,-35,-28]:s.area('LG5灯盘',(x,-4,3.385),(x,-4,0),6,16,326)
 s.finish('LG5 · 独立研习区与灯盘')
 for u,v,rows,vertical in [(138,198,3,1),(213,198,3,1),(285,161,1,1),(166,304,3,0),(166,387,3,0),(479,194,3,0),(598,194,2,0),(445,274,3,0),(576,274,3,0),(483,364,2,1),(559,364,2,1)]:
  x,y=P(u,v);base=len(s.v)
  for k in range(rows):
   x1=(k-(rows-1)/2)*1.55;desk(s,x1,0,0,1.526,1.34,oak)
   for sign in [-1,1]:
    for offset in [-.386,.386]:chair(s,x1+offset,sign*.993,0,fabric,-sign)
   if rng.random()<.7:b(x1,.225,.788,.245,.33,.039,ink,.095)
  for k in range(base,len(s.v)):
   X,Y,Z=s.v[k];s.v[k]=(x-Y,y+X,Z) if vertical else (x+X,y+Y,Z)
 s.finish('LG5 · 南北向与东西向拼桌群',.015)
 for u in [381,468,553,638]:
  x,y=P(u,492);b(x,y,1.801,.093,4.31,3.602,wall)
 for j in range(3):
  x,y=P(422+j*86,504);b(x,y-1.39,1.8,3.88,.17,3.61,cream)
  b(x,y+2.619,1.81,3.87,.095,3.598,chalk)
  b(x,y+2.72,1.25,2.23,.085,2.51,blue)
  for off in [-1.1,0,1.1]:b(x+off,y+2.79,1.26,.064,.081,2.52,ink);b(x,y+2.82,1.08,.69,.059,.067,silver)
  b(x,y+2.76,2.957,2.1,.126,.54,ink)
  text3(s,'LG5-0'+str(3-j),(x,y+2.85,2.96),.293,chalk,pi)
  s.rod((x,y,0),(x,y,.7),.103,silver)
  s.rod((x,y,.702),(x,y,.778),.685,oak,36)
  for k in [-1,1]:
   for a in [-.467,.467]:chair(s,x+a,y+k*.712,0,rail,-k)
 x,y=P(270,429)
 b(x,y,.57,2.52,1.96,1.14,honey);b(x,y,1.18,2.61,2.04,.08,chalk)
 b(x,y+.217,1.472,.731,.136,.492,ink)
 for j in range(3):
  a,b0=P(244+42*j,336);b(a,b0,.49,.187,1.469,.98,silver);b(a,b0,1.017,.23,1.51,.067,ink)
  b(a,b0+.58,1.06,.123,.23,.014,mint if j else red)
 s.rod((*P(354,337),0),(*P(354,337),3.66),.57,cream,32)
 s.finish('LG5 · 研习室 01 至 03、服务台、门禁和圆柱',.012)
