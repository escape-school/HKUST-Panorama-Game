"""Encode the rendered image sequence using Blender's bundled FFmpeg and verify with a fresh VSE."""
import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
check=root/'check'
preview='--preview' in sys.argv
def scene():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 s.render.fps=24;s.frame_start=1;s.frame_end=288
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 s.view_settings.view_transform='Standard';s.view_settings.look='None'
 s.render.image_settings.color_mode='RGB';s.render.use_sequencer=True
 return s,s.sequence_editor_create().strips
def write(s,frame,name):
 s.frame_set(frame);s.render.image_settings.file_format='PNG';s.render.filepath=str(check/(name+'.png'))
 bpy.ops.render.render(write_still=True)
s,ed=scene()
movie=root/'HKUST_清水湾飞行.mp4'
if '--verify' not in sys.argv:
 for a,b,folder in [(1,84,'frames'),(85,288,'frames_final')]:
  if preview and a>1:break
  directory=check/folder
  paths=[directory/f'{i:04d}.png' for i in range(a,b+1)]
  assert all(p.is_file() and p.stat().st_size>1000 for p in paths)
  strip=ed.new_image(name=folder,filepath=str(paths[0]),channel=1,frame_start=a)
  for p in paths[1:]:strip.elements.append(p.name)
  strip.frame_final_duration=len(paths)
 zh=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
 regular=bpy.data.fonts.load('C:/Windows/Fonts/msyh.ttc')
 def caption(text,ch,a,b,x,y,size,font,align='LEFT'):
  q=ed.new_effect(name=text,type='TEXT',channel=ch,frame_start=a,frame_end=b+1)
  q.font=font;q.font_size=size;q.text=text
  q.location=(x,y);q.anchor_x=align;q.anchor_y='CENTER'
  q.color=(1,1,1,1);q.use_shadow=True;q.shadow_color=(.01,.025,.045,.85);q.shadow_offset=.09;q.shadow_blur=.32
  q.blend_type='ALPHA_OVER';q.use_outline=True;q.outline_width=.022;q.outline_color=(.02,.03,.04,.44)
  return q
 for i,(a,b,cn,en) in enumerate([(1,84,'清水湾 · 海滨运动场','HKUST    /    CLEAR WATER BAY'),(85,216,'主教学楼与中庭','HKUST    /    ACADEMIC BUILDING'),(217,288,'红鸟日晷','HKUST    /    SUNDIAL PLAZA')]):
  for q in [caption(cn,3,a,b,.035,.914,29,zh),caption(en,4,a,b,.036,.866,13,regular)]:
   for f,val in [(a,.4),(a+6,1),(b-9,1),(b,0)]:
    q.blend_alpha=val;q.keyframe_insert(data_path='blend_alpha',frame=f)
 c=caption('3D map © HKSAR Government, Lands Department & relevant organisations  /  CSDI Portal',5,1,288,.98,.032,12,regular,'RIGHT')
 c.use_box=True;c.box_margin=.004;c.box_color=(.005,.015,.027,.46)
 if preview:write(s,31,'layout')
 else:
  s.render.image_settings.file_format='FFMPEG';f=s.render.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS';f.ffmpeg_preset='GOOD';f.gopsize=24;f.audio_codec='NONE'
  s.render.filepath=str(movie);s.render.use_file_extension=False
  bpy.ops.render.render(animation=True)
if not preview:
 s,ed=scene()
 mv=ed.new_movie(name='verify',filepath=str(movie),channel=1,frame_start=1)
 meta={'file':movie.name,'bytes':movie.stat().st_size,'frames':mv.frame_duration,'fps':mv.fps,'width':mv.elements[0].orig_width,'height':mv.elements[0].orig_height}
 print('VERIFY',meta,flush=True)
 assert meta['frames']==288 and meta['width']==1280 and meta['height']==720 and round(meta['fps'])==24
 for index in (1,42,84,85,144,216,217,254,288):write(s,index,'decoded_'+str(index))
 (check/'movie.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf8')
