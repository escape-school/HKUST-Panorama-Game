import sys,bpy,numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'scripts'))
from forms import *
sc=bpy.context.scene
# N shore rift at contact of different LODs. Blend local surveyed beach heights into small gaps.
s=Batch(sc,'07  岸线与场地修补');h=np.load(root/'check/z.npy')
sand=mat('北滩细砂',(.576,.444,.281),.61,.9,noise=.5)
def p(x,y):
 z=3.37+.013*(297-x)+.19*sin(y*.19+x*.08)
 return x,y,z
for y in range(381,527):
 xmax=281+.277*(y-400)+9.4*sin((y-405)*.028)-max(0,y-494)*.39
 for x in range(217,round(xmax)):
  s.poly([p(x,y),p(x+1,y),p(x+1,y+1),p(x,y+1)],sand)
s.finish('北侧沙滩 · 补合水面穿透 | 估计岸高')
# Add a low ground return only along exposed tile edges; don't cover the terrain.
earth=mat('边缘回折',(.085,.12,.067),.54,.92,noise=.63)
for ob in list(sc.objects):
 if not ob.get('原始图块'):continue
 me=ob.data
 v=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 ids=np.empty(len(me.loops),dtype='i');me.loops.foreach_get('edge_index',ids)
 e=np.empty(len(me.edges)*2,dtype='i');me.edges.foreach_get('vertices',e)
 pts=v[e.reshape(-1,2)[np.bincount(ids,minlength=len(me.edges))==1]]
 if not len(pts):continue
 ok=(np.abs(pts[:,0,:2]-pts[:,1,:2]).min(1)<.025)&(pts[:,:,2].min(1)>4.5)&(np.linalg.norm(pts[:,0]-pts[:,1],axis=1)>.3)
 centers=pts[:,:,:2].mean(axis=1)
 ok&=(np.abs((centers+18.75)%37.5-18.75).min(1)<.69)
 ok&=((abs(centers[:,0])>152)|(abs(centers[:,1])>189))
 for u,w in pts[ok]:
  a=Vector(u);b=Vector(w);drop=Vector((0,0,4.5))
  s.poly([a,b,b-drop,a-drop],earth)
s.finish('山坡 · 图块接缝遮底 | 仅沿外露边')
# In the raw photo the courts beside the track were partly shadowed.
court=mat('场地边区',(.067,.246,.145),.52,.83,noise=1.3);blue=mat('网球场',(.081,.221,.238),.51,.81,noise=1.6)
white=D.materials['白色体育漆'];net=mat('挡网',(.031,.048,.058),.41)
for j,(x,y,z,a) in enumerate([(598.7,1.2,8.08,-.295),(622.6,-10.4,8.12,-1.87),(464,-72.94,20.576,-.785),(489.5,-98.3,19.887,-.785)]):
 s.origin=Vector((x,y,z));s.rot=a;b=s.box
 b(0,0,-.125,26.38,14.44,.25,court);b(0,0,.018,23.84,10.99,.036,blue)
 for u in [-1,1]:
  for k in [4.115,5.485]:b(0,k*u,.045,23.83,.076,.015,white)
  b(11.886*u,0,.044,.081,10.995,.016,white);b(6.44*u,0,.046,.075,8.3,.016,white)
  s.rod((0,5.97*u,0),(0,5.97*u,1.07),.063,net)
 b(0,0,.05,12.92,.076,.02,white);b(0,0,1.025,.058,11.99,.055,white)
 for k in range(9):b(0,0,.098*(k+1),.014,11.9,.018,net)
 for i in range(96):b(0,(i-47.5)*.124,.51,.012,.012,1,net)
 s.finish('场边网球场 '+str(j+1)+' | 位置按影像估计')
# Camera edits for display
sc.cycles.samples=24
sc['修补']='北侧海岸断口、外围图块露底，航测定位四片场地。器材与边线为近似。'
bpy.context.preferences.filepaths.save_version=0
with D.libraries.load(str(root/'HKUST_室内_v5.blend'),link=False) as (src,dst):
 dst.scenes=list(src.scenes)
inside=dst.scenes[0]
# Reuse the full native texture atlases for the views through windows.
for m in list(D.materials):
 if m.name.endswith('.001') and m.name.startswith(('12_Tile','11_Tile')) and D.materials.get(m.name[:-4]):
  m.user_remap(D.materials[m.name[:-4]]);D.materials.remove(m)
for im in list(D.images):
 if im.users==0 and im.source=='FILE':D.images.remove(im)
sc['版本']='05 | 室内外合本'
sc['切换场景']='右上角场景下拉框切换到 “室内 | 清水湾公共空间研究”。室内、室外独立展示。'
sc['照片归属']='仅参考校方照片，不含下载照片投影。三维地图原始航测纹理按地政总署署名。'
D.texts.new('01 | 编辑与来源').write(sc['切换场景']+'\n室内为公开平面与照片引导的样间，室外为航测网格与编辑构件。未将教学楼 BIM 研究数据混入。\n'+sc['数据署名'])
bpy.context.window.scene=sc
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HKUST_清水湾_室内外.blend'),compress=False,relative_remap=False)
