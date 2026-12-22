from pathlib import Path
import numpy as np,json,zipfile,io,re
from PIL import Image,ImageDraw
from boards import *
def load(k):
 z=zipfile.ZipFile(root/'source/BIM.zip')
 f=z.read('BIM/1F/mesh/'+k+'.ply');n=int(re.search(rb'element vertex (\d+)',f)[1]);d=f.split(b'end_header\r\n')[1]
 return np.loadtxt(io.BytesIO(d),max_rows=n,usecols=(0,1,2))
col=load('columns');walls=load('walls')
x,y,z=col.T;fits=[]
for r in (56,68):
 m=(y<-23)&(abs(np.hypot(x,y+89)-r)<.75)
 a,b=np.unique(np.column_stack((x[m],y[m])).round(2),axis=0).T
 i,j,k=np.linalg.lstsq(np.column_stack((2*a,2*b,np.ones_like(a))),a*a+b*b,rcond=None)[0]
 R=np.sqrt(k+i*i+j*j);fits.append([float(i),float(j),float(R),float(np.std(np.hypot(a-i,b-j)))])
(root/'check/circle.json').write_text(json.dumps(fits,indent=1))
def xy(src):
 # Align 1F arc centre and axis to the survey sundial, no scale fit.
 return np.column_stack((src[:,1]+88.765-13.55,-src[:,0]+.04))
img=Image.open(root/'check/map3.png').convert('RGB').crop((435,1050,1320,2385))
back=Image.new('RGB',(1950,1650),navy);d=ImageDraw.Draw(back)
d.text((60,37),'主教学楼   /   BIM 与航测平面对照',fill=paper,font=font(48,True))
d.text((60,118),'北向上    ·    同尺度    ·    金色为 1F 柱网，青色为墙体顶点    ·    细线为两圈柱网的半径拟合',fill=mute,font=font(25))
back.paste(img,(60,185));back.paste(Image.eval(img,lambda x:x*.49),(1005,185))
for arr,color in [(walls,teal),(col,'#ffbd32')]:
 q=xy(arr);pts=(q*np.array([3,-3])+[1320,635]).round().astype('i')
 d.point([tuple(pt) for pt in np.unique(pts,axis=0)],fill=color)
for i,j,r,sd in fits:
 x,y=1320-13.55*3,635-.04*3
 d.arc((x-r*3,y-r*3,x+r*3,y+r*3),-90,90,fill='#f09935',width=2)
for x in [60,1005]:
 d.rectangle((x+26,1457,x+176,1464),fill='#fff');d.text((x+26,1416),'50 m',font=font(21,True),fill='#fff',stroke_width=1,stroke_fill=navy)
d.text((60,1540),'以弧心对齐日晷并转向 90°。半径约 %.1f 和 %.1f 米。不同楼层的外挑与屋面遮挡会影响重合程度，未做测量级配准。'%(fits[0][2],fits[1][2]),fill=paper,font=font(24))
d.text((60,1592),'Huang et al.   /   SLABIM, ICRA 2025   ·   '+credit,fill=mute,font=font(18))
back.save(root/'教学楼_平面对照.png')
print(fits)
