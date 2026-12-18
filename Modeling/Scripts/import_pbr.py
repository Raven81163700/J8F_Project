"""Import the supplied OBJ or FBX in a new Blender scene and reconnect project PBR nodes.
Usage: blender --background --factory-startup --python-exit-code 1 --python import_pbr.py -- obj
Only writes to a new .blend file. Never replaces the master or another saved file.
"""
import sys, os, json, bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import BASE, CACHE, ATLAS_SIZE

def run(fmt,output):
    if not bpy.app.background:raise RuntimeError('Run in a separate background Blender process.')
    if fmt not in ('obj','fbx'):raise ValueError('Expected obj or fbx')
    master=BASE/'Modeling'/'J8F.blend'
    output=Path(output).resolve()
    if output.exists() or output.suffix.lower()!='.blend' or output==master.resolve():
        raise FileExistsError('Choose a new .blend file: '+str(output))
    output.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    if fmt=='obj':
        bpy.ops.wm.obj_import(filepath=str(BASE/'Exports/OBJ/J8F.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=True)
    else:
        bpy.ops.import_scene.fbx(filepath=str(BASE/'Exports/J8F.fbx'),use_image_search=False)
    bpy.context.view_layer.update()
    refs={}
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for o in meshes:
        assert len(o.data.uv_layers)>0
        o.data.uv_layers.active.name='UVMap'
        for j,m in enumerate(o.data.materials):
            if m is None:raise ValueError('Empty slot in '+o.name)
            key=m.name.split('.')[0]
            if key[4:] not in ATLAS_SIZE:raise ValueError(key)
            refs.setdefault(key,[]).append((o,j))
    assert len(refs)==9
    for m in list(bpy.data.materials):
        if m.name in refs:m.name='Initial / '+m.name
    for image in list(bpy.data.images):
        if image.name.startswith('J8F_'):image.name='Initial / '+image.name
    with bpy.data.libraries.load(str(BASE/'Materials/J8F_Materials.blend'),link=False) as (src,dst):
        dst.materials=[m for m in src.materials if m in refs]
    for mat in dst.materials:
        for obj,slot in refs[mat.name]:obj.data.materials[slot]=mat
    for m in list(bpy.data.materials):
        if m.name.startswith('Initial / '):bpy.data.materials.remove(m)
    for image in list(bpy.data.images):
        if image.name.startswith('Initial / '):bpy.data.images.remove(image)
    for im in list(bpy.data.images):
        if im.name.startswith('J8F_'):
            expected=BASE/'Textures'/im.name.split('_')[1]/im.name
            assert Path(bpy.path.abspath(im.filepath)).resolve()==expected.resolve(),im.filepath
            if not im.packed_file:im.pack()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(output),load_ui=False)
    names=[];count=0
    for mat in bpy.data.materials:
        if mat.name not in refs:continue
        nodes=mat.node_tree.nodes
        bsdf=nodes.get('Principled BSDF')
        assert all(bsdf.inputs[k].is_linked for k in ['Base Color','Metallic','Roughness','Normal'])
        assert any(n.type=='GROUP' and n.inputs.get('Occlusion') and n.inputs['Occlusion'].is_linked for n in nodes)
        files=[n.image for n in nodes if n.type=='TEX_IMAGE']
        assert len(files)==3 and all(im.packed_file and min(im.size)>0 for im in files)
        names.append(mat.name);count+=len(files)
    nmesh=len([o for o in bpy.context.scene.objects if o.type=='MESH'])
    assert nmesh==len(meshes) and count==27
    log={'input':fmt,'mesh_count':nmesh,'materials':sorted(names),'packed_images':count,'node_links_verified':True,'reopened':True}
    (CACHE/('reconnected_'+fmt+'.json')).write_text(json.dumps(log,indent=2),encoding='utf8')
    print('PBR CHECK',fmt,nmesh,len(names),count,'OK',flush=True)
if __name__=='__main__':
    flags=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not flags:raise ValueError('Provide -- obj or -- fbx and optionally a new file path.')
    fmt=flags[0].lower()
    run(fmt,flags[1] if len(flags)>1 else CACHE/('J8F_from_'+fmt+'.blend'))

