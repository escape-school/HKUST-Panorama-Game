"""Arrange our rendered frames without upscaling them."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
root=Path(__file__).resolve().parents[1];renders=root/'renders'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)
navy='#0c1e2c';paper='#edf2ee';mute='#a2b8be';teal='#74d8c4'
credit='3D map © HKSAR Government, Lands Department & relevant organisations  /  CSDI Portal'
def board(file,title,sub,cards,n=2,w=1200,attr=credit):
 h=round(w*9/16);r=(len(cards)+n-1)//n;W=n*(w+12)+88;H=192+(h+78)*r+77
 sheet=Image.new('RGB',(W,H),navy);draw=ImageDraw.Draw(sheet)
 draw.rectangle((49,47,61,111),fill=teal)
 draw.text((87,29),title,font=font(56,True),fill=paper)
 draw.text((89,114),sub,font=font(25),fill=mute)
 draw.text((W-55,49),'HKUST     /     CLEAR WATER BAY',anchor='ra',font=font(23,True),fill=teal)
 for i,(label,p) in enumerate(cards):
  x=50+(i%n)*(w+12);y=192+(i//n)*(h+78)
  draw.text((x,y-6),'%02d'%(i+1),font=font(22,True),fill=teal)
  draw.text((x+50,y-11),label,font=font(27,True),fill=paper)
  im=Image.open(root/p).convert('RGB');im.thumbnail((w,h),Image.Resampling.LANCZOS)
  sheet.paste(im,(x+(w-im.width)//2,y+44+(h-im.height)//2))
 draw.line((50,H-70,W-50,H-70),fill='#334652',width=1)
 draw.text((50,H-52),attr,font=font(18),fill=mute)
 sheet.save(root/file,compress_level=3)
def comp():
 for k,t,fn in [('atrium','中庭与弧形教学楼','同视角_中庭.png'),('campus','清水湾校区','同视角_校园.png')]:
  cards=[]
  for suffix,ty in [('', '材质'),('_clay','纯几何')]:
   for stage,n in [('old','原项目地表试验'),('new','第一版航测重建')]:
    cards.append((n+'   /   '+ty,'renders/'+k+'_'+stage+suffix+'.png'))
  board(fn,t+'   /   同机位对照','以日晷中心平移对齐，保留各自高度与原始比例。相机偏移、焦距和灰模光照一致。',cards,2,1280,credit+'     ·     © OpenStreetMap contributors  /  Mapzen  /  ESA WorldCover 2021  /  Copernicus Sentinel 2021')
 board('迭代_室内.png','从照片到分层空间','左列为初测，右列为调整后机位。家具和室内标高按校方资料近似。',[(t,'审查/'+f+'.jpg') for t,f in [('初测   /   单一窗外背景','室内首测/L1_01'),('1/F   /   东坡与分层远山','室内4/L1_01'),('初测   /   阅览区','室内首测/L5_01'),('LG4   /   长书架与面海自习位','室内4/L5_01'),('初测   /   通用窗带','室内首测/L6_01'),('LG5   /   研习室、拼桌与门禁','室内5/L6_01'),('初测   /   双人间','室内首测/H_01'),('一舍   /   床、书桌、层板及百叶','室内5/H_01')]],2,952)
 board('迭代_校园.png','从连续网格到局部修复','同区渲染抽查，近景和修复前的拍摄位置有差异。几何替换范围见记录。',[(a,b) for a,b in [('初始网格   /   雕塑缺失细节','check/v2_J.png'),('近景   /   双弯板、基座、日晷线','check/site_movie/0272.png'),('室外首测   /   运动场与岸边球场','审查/首版/10_01.jpg'),('复核   /   草地、跑道与沿岸球场','审查/岸线复核/10_01.jpg'),('室外首测   /   图像拉伸','审查/首版/06_02.jpg'),('复核   /   天桥拱架与檐口','审查/室外/06_02.jpg'),('首版   /   西南侧退台','审查/首版/11_01.jpg'),('原始分辨率重解码   /   屋面轮廓仍受网格限制','审查/室外/11_01.jpg')]],2,952)
def stills():
 board('清水湾_图览.png','清水湾   /   从山海到室内','校园航测与照片引导的室内研究    •    3D  /  BLENDER 4.5',[(a,b) for a,b in [('清水湾主校区','check/site_movie/0110.png'),('海滨运动设施与宿舍','check/site_movie/0022.png'),('红鸟广场','check/site_movie/0271.png'),('赛马会大堂','check/tour5/0033.png'),('图书馆   /   一楼','check/tour5/0190.png'),('图书馆   /   LG4','check/arc5/0336.png'),('一舍   /   双人样间','check/tour5/0426.png'),('逸夫演艺中心   /   剧场','check/tour5/0616.png')]],2,1140)
if __name__=='__main__':
 if 'stills' in sys.argv:stills()
 else:comp()
