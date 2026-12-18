"""Transparent still from the full master with reflections preserved. No resave."""
import sys,os,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import BASE
from studio import setup_gpu
if not bpy.app.background:raise RuntimeError("Use a background Blender process.")
s=bpy.context.scene
cam=bpy.data.objects['13_Quarter'];s.camera=cam
floor=bpy.data.objects['Floor · satin grey']
floor.visible_camera=False
setup_gpu(s)
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=60
s.render.resolution_x=int(cam['resolution_x'])
s.render.resolution_y=int(cam['resolution_y'])
s.render.resolution_percentage=100
s.view_settings.exposure=-.52
s.cycles.samples=112
s.cycles.adaptive_threshold=.017
folder=Path(os.environ.get('J8_DEST',str(BASE/'Renders'/'Transparent')))
folder.mkdir(exist_ok=True,parents=True)
s.render.filepath=str(folder/'J8F_Quarter_RGBA.png')
bpy.ops.render.render(write_still=True)

