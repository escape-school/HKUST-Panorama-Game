from halls import *
# Ground floor information commons and five public library plans. y faces the sea.
def library(sc):
 panels=[mat('书脊'+str(i),c,.42,.86) for i,c in enumerate([(.13,.22,.325),(.643,.451,.21),(.4,.095,.033),(.593,.60,.52),(.031,.158,.13),(.031,.065,.087)])]
 far=mat('远山雾蓝',(.326,.512,.631),1.1);near=mat('湾岸',(.142,.323,.424),.95)
 data={}
 for j,(name,z,L,R) in enumerate([('1F',4.1,-29,32),('GF',0,-32,32),('LG1',-4.1,-53,33),('LG3',-12.3,-53,33),('LG4',-16.4,-53,42),('LG5',-20.5,-51,-25)]):
  s=Batch(sc,'L'+str(j+1)+'  图书馆 | '+name,(74,64,122.46+z),-pi/2);b=s.box
  data['L'+str(j+1)]=s;M=(L+R)/2;w=R-L;H=3.82
  if j==5:
   from windowview import lg5
   lg5(s)
   continue
  # Slabs match a stepped footprint with a curved reading room at the bay end.
  b(M,-5,-.108,w,22,.216,carpet);b(M,-5,H+.069,w,22,.138,chalk)
  b(M,-16,1.9,w,.16,H,wall)
  for x in [L,R]:
   if x==32 and j==1:
    for y,d in [(-12,8),(3,6)]:b(x,y,H/2,.18,d,H,wall)
    for y in range(-8,1):b(x,y,1.5,.17,.077,3,rail)
    b(x,-4,3.45,.2,8,.8,wall)
   else:b(x,-5,1.91,.18,22,H,wall)
  if j!=5:
   for x0,x1 in [(L,-22),(22,R)]:
    b((x0+x1)/2,6,H/2,x1-x0,.14,H,wall)
   def p(u):return (26.15*sin(u),26.15*cos(u)-8.133)
   for i in range(32):
    a=-.999+1.998*i/32;t=-.999+1.998*(i+1)/32
    x,y=p(a);u,v=p(t)
    for zh,m in [(-.002,carpet),(H,chalk)]:
     s.poly([(x,5.999,zh),(u,5.999,zh),(u,v,zh),(x,y,zh)],m)
    s.poly([(x,y,0),(u,v,0),(u,v,.475),(x,y,.475)],cream)
    s.rod((x,y,0),(x,y,H),.064,ink,8)
    for h in [.55,1.52,3.12,3.77]:s.rod((x,y,h),(u,v,h),.056,ink)
  else:window(s,M,6,.28,w,3.42,12)
  s.finish(name+' · 退台楼板、海湾窗与周界')
  for x in range(int(L+2),int(R),3):
   b(x,-5,H-.014,.022,21.85,.018,seam)
   for y in [-12,-7,-2,3,8,13]:
    if y>5 and (j==5 or abs(x)>18 or (x**2+(y+8.8)**2)>26**2):continue
    b(x,y,H-.064,1.38,.411,.075,lamp)
  for y in range(-15,7):b(M,y,H-.018,w,.022,.023,seam)
  for x in range(int(L+4),int(R-1),12):
   for y in [-10,4]:
    s.rod((x,y,0),(x,y,H),.325,chalk,28)
    s.rod((x,y,.005),(x,y,.167),.338,silver,28)
  if j!=5:
   for x in [-12,12]:
    b(x,-13,1.91,4.6,5.6,3.82,cream)
    b(x,-10.15,1.25,2.21,.131,2.5,black)
    for off in [-.51,.51]:b(x+off,-10.06,1.2,.995,.063,2.4,silver)
    b(x,-10.05,2.83,.524,.055,.283,ink)
  s.finish(name+' · 柱网、电梯门与格栅灯')
  if j in [0,1,2,4,5]:
   positions=[]
   if j==0:positions=[(x,y) for x in range(-16,17,4) for y in [7.7,11.34,14.65] if x*x+(y+9.2)**2<24.5**2]
   if j==1:positions=[(x,y) for x in [-20,-15,-10,-5,0,5,10,15,20] for y in [-5,-.5,5.7,10.74] if x*x+(y+9)**2<24.6**2 or y<0]
   if j==2:positions=[(x,y) for x in [-45,-40,-35,-30,-25,-18,-12,-6,0,6,12,18,24] for y in [-5,1,8.8] if y<5 or x*x+(y+9)**2<24.6**2]
   if j==4:positions=[(x,y) for x in range(-17,18,3) for y in [7,10.1,13.2] if x*x+(y+9)**2<25**2]
   if j==5:positions=[(x,y) for x in range(-48,-26,5) for y in [-10,-5,1]]
   for x,y in positions:
    desk(s,x,y,0,2.67,1.35,oak if j!=2 else chalk)
    for d in [-1,1]:
     for e in [-1,1]:
      chair(s,x+.646*d,y+.99*e,0,fabric if j in (1,2) else ink,-e)
      if j==1 and y<6:
       b(x+.65*d,y+.129*e,.945,.062,.061,.414,silver)
       b(x+.65*d,y+.189*e,1.146,.577,.062,.344,black)
       b(x+.65*d,y+.223*e,1.146,.53,.014,.30,blue)
       b(x+.65*d,y+.48*e,.778,.42,.156,.019,black)
     if j==4 or j==0:b(x+1.313*d,y,1.035,.048,1.43,.76,honey)
    if j in [0,4]:b(x,y,1.045,2.69,.042,.67,oak)
   for xx,yy in positions[::2]:
    for count in range(3):
     b(xx+.393,yy-.429,.78+count*.024,.26,.178,.021,rng.choice(panels),.13*count)
    b(xx-.433,yy+.434,.882,.073,.082,.238,blue)
   s.finish(name+' · 阅览桌、椅与设备',.012)
  if j in [0,3,4]:
   # Read the row orientation and the central aisle from the colour-coded stack blocks.
   for x in (range(-6,9,2) if j==0 else range(-46,31,2)):
    for y in ([-3] if j==0 else [-5.5,1.4]):
     if j==4 and (x<-20 or x in (-12,8,16)):continue
     b(x,y,.996,.081,5.36,2,cream)
     for k in range(6):b(x,y,.068+.375*k,.625,5.43,.048,oak)
     for v in [-1,1]:b(x,y+v*2.66,.997,.61,.069,1.99,honey)
     for side in [-1,1]:
      for i in range(5):
       yy=-2.575
       while yy<2.5:
        w0=rng.uniform(.028,.081);h0=rng.choice([.165,.202,.223,.231,.264,.294,.323])+rng.uniform(-.023,.015)
        if abs(x)>22 and j!=4:w0*=1.74
        m=rng.choice(panels)
        a=x+side*rng.uniform(.235,.298);z0=.097+.375*i
        y1=y+yy;y2=y+yy+w0-.003
        s.poly([(a,y1,z0),(a,y2,z0),(a,y2,z0+h0),(a,y1,z0+h0)],m)
        s.poly([(a,y1,z0+h0),(a,y2,z0+h0),(x,y2,z0+h0),(x,y1,z0+h0)],cream)
        if rng.random()<.53:
         a+=side*.002
         s.poly([(a,y1,z0+.032),(a,y2,z0+.032),(a,y2,z0+.052),(a,y1,z0+.052)],chalk)
        yy+=w0
   s.finish(name+' · 分区书库与合并书列')
  if j==4:
   for x in [-46,-39,-32,-25]:
    for y in [-2.6,1.8]:
     s.rod((x,y,0),(x,y,.73),.12,silver)
     s.rod((x,y,.731),(x,y,.78),1.14,oak,32)
     for k in [-1,1]:
      for a in [-.52,.52]:chair(s,x+a,y+k*1.27,0,rail,-k)
   s.finish('LG4 · 西侧圆桌区',.01)
  if j in (2,3,4):
   for x in [-24,-18,-12,-6,0,6]:
    b(x,-12,1.9,.102,7.9,3.8,wall)
    b(x+2,-8,1.9,3.95,.086,3.8,wall);b(x+4.92,-8,1.49,1.78,.057,2.95,blue)
    b(x+3,-15.92,1.6,3.6,.07,1.56,chalk)
    desk(s,x+3,-12,0,2.4,1.26,chalk)
    for a in [-1,1]:
     for k in [-1,1]:chair(s,x+3+.75*a,-12+k,0,rail,-k)
   s.finish(name+' · 小组讨论室与白板')
  for x in range(int(L+6),int(R),12):
   s.area('阅览灯带',(x,-3,3.54),(x,-3,0),10,12,230)
  if j!=5:s.area('海侧天光',(0,15.4,2.12),(0,1,1.15),20,3,520,(.8,.92,1))
 return data
