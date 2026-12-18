"""Render controlled visual checks from both reimported GLBs. Input: the saved master.
Only writes proof renders to the build cache."""
import bpy, sys, os, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import BASE,CACHE
from studio import render_views

def main():
    if not bpy.app.background:raise RuntimeError('Use a background process.')
    s=bpy.context.scene
    sel=[13,9,10,12]
    dest=CACHE/'Exchange_Render'
    dest.mkdir(exist_ok=True,parents=True)
    files=[('blend',None),('full','J8F.glb'),('lod1','J8F_LOD1.glb')]
    info={}
    for tag,file in files:
        if file:
            for obj in list(s.objects):
                if obj.type in ('MESH','EMPTY') and obj.name!='Floor · satin grey':bpy.data.objects.remove(obj,do_unlink=True)
            bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
            bpy.ops.import_scene.gltf(filepath=str(BASE/'Exports'/file),import_pack_images=True)
            bpy.context.view_layer.update()
        objects=[o for o in s.objects if o.type=='MESH' and o.name!='Floor · satin grey']
        assert len(objects)==(9 if tag=='lod1' else 194)
        info[tag]={'meshes':len(objects)}
        print('COMPARE',tag,len(objects),flush=True)
        render_views(s,sel,dest/tag,.4,22)
    (dest/'summary.json').write_text(json.dumps({'set':info,'ids':sel,'scale':.4,'samples':22},indent=2),encoding='utf8')
if __name__=='__main__':main()

