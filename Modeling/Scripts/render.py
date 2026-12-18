"""Render one or more stills from a loaded J8F.blend. No save to the source file."""
import bpy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import VIEWS,render_views
from settings import BASE
scene=bpy.context.scene
sel=os.environ.get('J8_VIEWS','')
active=[int(i) for i in sel.split(',')] if sel else list(range(1,len(VIEWS)+1))
dest=Path(os.environ.get('J8_DEST',str(BASE/'Renders')))
dest.mkdir(exist_ok=True,parents=True)
scale=float(os.environ.get('J8_SCALE','1'))
# The source includes the entire rig. The script supplies the per-shot visibility and exposure.
for ix in active:
 name=VIEWS[ix-1][0]
 if os.environ.get('J8_RESUME')=='1' and (dest/(name+'.png')).is_file():
  print('SKIP',name,flush=True);continue
 default=56 if ix in (1,2,3,4,5,6) else 112 if ix in (7,8,9,13,19,20) else 80
 samples=int(os.environ.get('J8_SAMPLES',default))
 render_views(scene,[ix],dest,scale,samples)

