"""Run from Blender in factory startup. Save an appendable relative-path material library."""
from pathlib import Path
import os, sys, json, bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import BASE, CACHE, ATLAS_SIZE
from shaders import atlas_material
from studio import rgb
folder=BASE/'Materials'
folder.mkdir(exist_ok=True)
library=folder/'J8F_Materials.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
for k,n in ATLAS_SIZE.items():
    m=atlas_material(k)
    m.use_fake_user=True
    m.asset_mark()
    m.asset_data.description='J-8F  /  '+k+'  /  '+str(n)+' px  /  UVMap + OpenGL tangent normals'
    m.asset_data.tags.new('J8F')
    m.asset_data.tags.new('PBR')
    m['atlas']=k
    m['maps']='BaseColor / ORM (AO, Roughness, Metallic) / Normal +Y'
    pic=BASE/'Viewer'/'swatches'/(k+'.jpg')
    if pic.exists():
        with bpy.context.temp_override(id=m):
            bpy.ops.ed.lib_id_load_custom_preview(filepath=str(pic))
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath:
        k=im.name.split('_')[1]
        im.filepath='//../Textures/'+k+'/'+im.name
bpy.ops.wm.save_as_mainfile(filepath=str(library),compress=True,relative_remap=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(library),link=False,assets_only=True) as (src,dst):
    assert len(src.materials)==9,src.materials
    dst.materials=list(src.materials)
result={}
for mat in dst.materials:
    nodes=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
    k=mat.name[4:];size=ATLAS_SIZE[k]
    assert len(nodes)==3
    for n in nodes:
        assert Path(bpy.path.abspath(n.image.filepath)).resolve()==(BASE/'Textures'/k/n.image.name).resolve()
        assert list(n.image.size)==[size,size],(n.image.name,list(n.image.size))
    result[k]=dict(images=[n.image.name for n in nodes],size=size,preview=list(mat.preview.image_size) if mat.preview else [0,0])
(CACHE/'library.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print('MATERIAL LIBRARY:',len(result),'materials loaded from relative path library',result,flush=True)

