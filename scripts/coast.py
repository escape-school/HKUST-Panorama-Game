from forms import *
import numpy as np
def enhance(sc):
 # Top view check/sport.png, 3 px per metre, origin 320 E 118 N. z from check/z.npy.
 track=(545.38,-38.42,11.79);angle=-.792
 pool=(372.1,66.93,24.71)
 for o in sc.objects:
  if not o.get('原始图块'):continue
  v=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
  changed=False
  for c,a,kind in [(track,angle,1),(pool,-.789,0)]:
   x,y,z=c;u=v[:,0]-x;t=v[:,1]-y
   X=u*cos(a)+t*sin(a);Y=t*cos(a)-u*sin(a)
   if kind:
    dist=np.hypot(np.maximum(abs(X)-42.65,0),Y)
    mask=((dist<45.7)|((abs(X)<51.6)&(abs(Y)<35.9)))&(abs(v[:,2]-z)<2.1)
   else:mask=(abs(X)<25.5)&(abs(Y)<10.65)&(abs(v[:,2]-z)<.7)
   if mask.any():v[mask,2]=z-.075;changed=True
  if changed:o.data.vertices.foreach_set('co',v.ravel());o.data.update()
 s=Batch(sc,'06  海滨 | 影像量取与局部重绘',track,angle);b=s.box
 white=mat('白色体育漆',(.89,.872,.786),.64)
 edge=mat('轨道边缘',(.365,.082,.060),.54,noise=1.7)
 paint=mat('红陶橡胶',(.47,.117,.088),.61,noise=1.72)
 alum=mat('栏杆 · 银色',(.47,.495,.54),.48,.42,metal=.36)
 ink=mat('深蓝',(.012,.05,.134),.53);red=mat('浮标',(.75,.079,.022),.52)
 green=[mat('草坪条纹'+str(i),(.089+.008*i,.193+.014*i,.084+.006*i),.66,noise=1.16) for i in range(2)]
 # 400 m oval. Six to eight markings are not measurable at the image limit, use eight equal bays.
 b(0,0,-.05,85.4,92.5,.1,paint)
 for sign in [-1,1]:
  a=0 if sign==1 else pi
  s.arc(42.68*sign,0,0,0,a-pi/2,a+pi/2,46.25,paint,112)
 for i in range(9):
  r=36.19+1.212*i
  for sign in [-1,1]:
   a=0 if sign==1 else pi
   s.arc(42.68*sign,0,.012,r,a-pi/2,a+pi/2,.095 if i in (0,8) else .057,white,128)
   b(0,sign*(r+.029),.011,85.36,.057,.008,white)
 for j in [-1,1]:
  b(j*42.68,41.1,.015,.105,9.8,.01,white)
 for j in range(8):
  for i in range(4):b(-41+8.5*i+1.19*j,-36.8-1.21*j,.016,.08,1.17,.011,white)
 s.finish('八线环形跑道 | 影像拟合，分道近似')
 for i in range(16):b(-47.8125+6.375*i,0,.018,6.376,70,.02,green[i%2])
 for h in [-1,1]:
  b(0,h*33.31,.043,99,.13,.014,white)
  b(h*49.45,0,.043,.14,66.7,.014,white)
  for dx,dy in [(16.48,20.12),(5.5,9.15)]:
   b(h*(49.45-dx),0,.043,.13,dy*2,.014,white)
   for j in [-1,1]:b(h*(49.45-dx/2),j*dy,.043,dx,.14,.014,white)
  s.arc(h*38.45,0,.056,9.13,pi-.91 if h==1 else -.91,pi+.91 if h==1 else .91,.125,white)
  for j in [-1,1]:
   s.rod((h*49.46,j*3.66,.02),(h*49.46,j*3.66,2.48),.068,white)
   s.rod((h*49.46,j*3.66,2.48),(h*51.24,j*3.66,.02),.045,alum)
  s.rod((h*49.46,-3.66,2.48),(h*49.46,3.66,2.48),.071,white)
 b(0,0,.044,.145,66.62,.01,white);s.arc(0,0,.056,9.08,0,2*pi,.14,white,112)
 s.finish('草坪 · 中圈、禁区与两端球门')
 s.origin=Vector(pool);s.rot=-.789
 blue=mat('泳池水纹',(.028,.479,.673),.86,.27,noise=2.5)
 b(0,0,-.058,50.05,20,.123,blue)
 for i in range(8):
  y=-8.75+i*2.5
  b(0,y,.01,46,.15,.005,ink)
  for sign in [-1,1]:
   b(sign*22.96,y,.012,.15,1.18,.008,ink)
   b(sign*25.35,y,.28,.65,.53,.58,white)
   b(sign*25.35,y,.598,.7,.57,.086,ink)
 for i in range(9):
  y=-10+i*2.5
  for j in range(100):s.rod((-25+j*.5,y,.044),(-24.51+j*.5,y,.044),.076,(red if j<10 or j>89 else ink) if j%2 else white,6)
 for sign in [-1,1]:
  b(0,10.17*sign,.075,50.6,.31,.15,white)
  for j in [-1,1]:
   for x in [j*21,j*21+.65]:
    s.line([(x,10.75*sign,0),(x,10.75*sign,.67),(x,10.6*sign,.81),(x,10.16*sign,.81),(x,9.94*sign,.66),(x,9.94*sign,.03)],.043,alum)
 s.finish('室外泳池 · 分道、起跳台与扶手')
 # Three photographed spans at four elevations. Do not bridge the stair towers with a continuous deck.
 s.origin=Vector((0,0,0));s.rot=0
 roof=mat('拱顶磨砂白',(.57,.65,.72),.54,.41)
 beam=mat('天桥桁架',(.47,.068,.045),.52)
 for start,end,y,z in [(117.8,174.1,-1.48,108.2),(197.1,249.7,-1.8,103.2),(290,320.7,-1.65,70.74),(324,353.8,-1.7,69.28)]:
  count=round((end-start)/3.9)
  def row(x):return [(x,y+3.35*sin(a*pi/20),z-2.03*(1-cos(a*pi/20))) for a in range(-10,11)]
  for j in range(count+1):
   x=start+(end-start)*j/count
   v=row(x);s.line(v,.081,alum)
   if j:
    for k in range(20):s.poly([old[k],v[k],v[k+1],old[k+1]],roof)
   old=v
   for sign in [-1,1]:
    b(x,y+sign*3.35,z-3.68,.147,.147,3.56,beam)
    if j: s.rod((x,y+sign*3.35,z-4.29),(x-(end-start)/count,y+sign*3.35,z-2.11),.064,beam)
  for sign in [-1,1]:
   b((start+end)/2,y+sign*3.33,z-4.61,end-start,.16,.96,white)
   b((start+end)/2,y+sign*3.36,z-4.04,end-start,.19,.105,beam)
 s.finish('山海连廊 · 分段拱面与红钢撑')
 # Contour and rails along the straight seawall. Heights sampled over the measured path.
 h=np.load(__import__('pathlib').Path(__file__).resolve().parents[1]/'check/z.npy')
 for p,q in [((458,66),(602,27)),((659,24),(624,-103))]:
  v=Vector(q)-Vector(p);n=round(v.length/2)
  L=[]
  for i in range(n+1):
   x,y=Vector(p)+v*i/n;z=float(np.median(h[499-round(y):502-round(y),249+round(x):252+round(x)]))
   if z<4 or z>14:
    L=[];continue
   s.rod((x,y,z-.19),(x,y,z+1.02),.044,alum)
   if L and abs(z-L[-1][-1])<.8:
    for dz in [.51,1.02]:s.rod((L[-1][0],L[-1][1],L[-1][2]+dz),(x,y,z+dz),.045,alum)
   L.append((x,y,z))
 s.finish('东侧海堤 · 步道栏杆')
 # Spread the growth of each shrub independently, add actual leaf silhouettes in clusters.
 rng=random.Random(693);s.origin=Vector((0,0,0));s.rot=0
 obj=next(o for o in sc.objects if '球形灌木' in o.name)
 coords=[(151,475),(186,420),(228,373),(278,325),(340,294),(401,271),(470,258),(534,259),(599,267),(660,291),(711,317),(231,513),(331,402),(373,373),(424,354),(474,345),(525,345),(575,354)]
 palette=[mat('叶簇'+str(i),c,.45,.84) for i,c in enumerate([(.096,.205,.037),(.176,.28,.043),(.16,.229,.044),(.062,.139,.019),(.236,.305,.054)])]
 vs=np.empty(len(obj.data.vertices)*3,dtype=np.float32);obj.data.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3)
 for i,(u,v) in enumerate(coords):
  x=(500-v)/10;y=(500-u)/10;z=123.58
  sel=((vs[:,0]-x)**2+(vs[:,1]-y)**2<2.0)&(vs[:,2]>122.52)
  factor=np.array([rng.uniform(.78,1.06),rng.uniform(.81,1.12),rng.uniform(.81,1.16)])
  vs[sel]=(vs[sel]-[x,y,z])*factor+[x,y,z]
  for _ in range(1550):
   a=rng.uniform(0,2*pi);b=math.asin(rng.uniform(-1,1))
   R=(1.19 if i<11 else 1.07)*(1+.068*sin(5*a+2*b+i)+rng.uniform(-.05,.12))
   center=Vector((x+factor[0]*R*cos(a)*cos(b),y+factor[1]*R*sin(a)*cos(b),z+factor[2]*.93*R*sin(b)))
   l=Vector((.07*cos(a),.07*sin(a),rng.uniform(-.037,.099)));w=Vector((-.047*sin(a),.047*cos(a),.011))
   s.poly([center-l,center-w,center+l,center+w],rng.choice(palette))
 obj.data.vertices.foreach_set('co',vs.ravel());obj.data.update();s.finish('十八株灌木 · 不规则轮廓与叶片')
 for m in D.materials:
  if m.name.startswith(('细叶','广场榕')):m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.28
