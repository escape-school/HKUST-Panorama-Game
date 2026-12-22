from pathlib import Path
import sys,bpy,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'scripts'))
import coast
from forms import *
from collections import Counter
sc=bpy.context.scene
p=root/'check/native';changed=Counter()
for img in list(D.images):
 if not img.packed_file:continue
 path=p/img.filepath.replace(chr(92),'/').split('/')[-1]
 if not path.exists():print('missing',path);continue
 new=D.images.load(str(path));new.pack();new.filepath='//native/'+path.name
 changed[(max(img.size),max(new.size))]+=1
 img.user_remap(new);D.images.remove(img)
print('NATIVE',changed,flush=True)
coast.enhance(sc)
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.cycles.samples=16
sc['版本']='02 | 航测原生像素与海岸运动设施'
sc['近似']='三段连廊屋架和分段钢撑、泳池分道及起跳台、球场划线、植被按影像和网格估计。'
bpy.context.preferences.filepaths.save_version=0
sc.camera.data.dof.aperture_fstop=.56
sc.frame_set(142)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HKUST_室外精细版.blend'),compress=False,relative_remap=False)
