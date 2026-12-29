# blender -b -P cine_video.py -- PASTA_PNG SAIDA.mp4 QPS
import bpy,sys,glob,os
P,SAI,Q=sys.argv[sys.argv.index('--')+1:];f=sorted(glob.glob(P+'/*.png'));bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;w=bpy.data.images.load(f[0]).size;S.render.resolution_x,S.render.resolution_y=w;S.render.fps=int(Q);S.frame_start=1;S.frame_end=len(f)
e=S.sequence_editor_create();c=e.strips;s=c.new_image('q',f[0],1,1);[s.elements.append(os.path.basename(x)) for x in f[1:]]
S.view_settings.view_transform='Standard';r=S.render
try:r.image_settings.media_type='VIDEO'
except Exception:pass
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='HIGH';r.filepath=SAI;bpy.ops.render.render(animation=True);print('video',len(f))
