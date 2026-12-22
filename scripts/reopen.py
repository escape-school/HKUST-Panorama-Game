"""Read the standalone stages without saving changes to any Blender file."""
from pathlib import Path
import json
import bpy
root=Path(__file__).resolve().parents[1]
report={}
for p in sorted(root.glob('*.blend')):
    assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    d=bpy.data
    imgs=[i for i in d.images if i.source=='FILE']
    scenes={}
    for s in d.scenes:
        cams=[o for o in s.objects if o.type=='CAMERA']
        meshes=[o for o in s.objects if o.type=='MESH']
        marks=sorted([m for m in s.timeline_markers if m.camera],key=lambda m:m.frame)
        shots=[]
        for m in marks:
            s.frame_set(m.frame)
            shots.append([m.frame,m.camera.name,s.camera==m.camera])
        scenes[s.name]=dict(meshes=len(meshes),cameras=len(cams),frames=[s.frame_start,s.frame_end],markers=shots)
        if '分层巡检' in p.name:
            assert len(meshes)==20 and len(marks)==15 and all(k[-1] for k in shots)
    report[p.name]=dict(bytes=p.stat().st_size,scenes=scenes,files=len(imgs),packed=sum(bool(i.packed_file) for i in imgs),unavailable=[i.name for i in imgs if not (i.packed_file or Path(bpy.path.abspath(i.filepath)).is_file())],libraries=[l.name for l in d.libraries])
    print('CHECK',p.name,len(scenes),len(imgs),report[p.name]['unavailable'][:5],flush=True)
    (root/'check/reopen.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
