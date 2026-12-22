"""Choose the short arc for each pair of camera rotation keyframes. Never interpolate across cuts."""
from pathlib import Path
import bpy,math,sys,json
root=Path(__file__).resolve().parents[1]
indoor=next(s for s in bpy.data.scenes if '路线' in s);cam=indoor.camera;changes=[]
for f in cam.animation_data.action.fcurves:
 if f.data_path!='rotation_euler':continue
 pts=f.keyframe_points
 for i in range(0,len(pts),2):
  start,end=pts[i],pts[i+1];jump=end.co.y-start.co.y
  if abs(jump)>math.pi:
   changes.append([f.array_index,int(start.co.x),int(end.co.x),round(math.degrees(jump),3)])
   end.co.y-=round(jump/(2*math.pi))*2*math.pi
 f.update()
out='HKUST_清水湾_室内外.blend' if len(bpy.data.scenes)>1 else 'HKUST_室内_v5.blend'
print('SHORT ARC',changes,flush=True)
if changes:
 (root/'check/rotation.json').write_text(json.dumps(changes))
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(root/out),compress=False,relative_remap=False)
