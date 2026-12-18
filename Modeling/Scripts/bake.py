"""Bake static, short-range ambient occlusion in a temporary joined copy."""
import os,sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemble import assemble
from studio import setup_gpu
from settings import *
os.environ['J8_AO']='1'
scene=assemble(False)
scl=float(os.environ.get('J8_BAKE_SCALE','1'))
folder=CACHE/'AO';folder.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='DESELECT')
objs=[]
for ob in list(scene.objects):
 if ob.type=='MESH':
  if not ob.get('module') or all(s.material.name=='Bake / Glass' for s in ob.material_slots):
   bpy.data.objects.remove(ob,do_unlink=True)
  else:ob.select_set(True);objs.append(ob)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.object.join()
mesh=bpy.context.active_object
images={}
for mat in mesh.data.materials:
 key=mat.name.split(' / ')[-1]
 size=max(256,int(ATLAS_SIZE[key]*scl))
 im=bpy.data.images.new('AO_'+key,size,size,alpha=False,float_buffer=False)
 im.colorspace_settings.name='Non-Color'
 im.generated_color=(1,1,1,1)
 images[key]=im
 t=mat.node_tree;t.nodes.clear();nodes=t.nodes;link=t.links.new
 out=nodes.new('ShaderNodeOutputMaterial')
 node=nodes.new('ShaderNodeAmbientOcclusion');node.samples=int(os.environ.get('J8_BAKE_SAMPLES','24'));node.inputs['Distance'].default_value=.583
 emit=nodes.new('ShaderNodeEmission');link(node.outputs['AO'],emit.inputs['Color']);link(emit.outputs[0],out.inputs['Surface'])
 dest=nodes.new('ShaderNodeTexImage');dest.image=im;nodes.active=dest
scene.cycles.samples=1;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False
scene.render.bake.margin_type='EXTEND';scene.render.bake.use_clear=False
setup_gpu(scene)
print('AO BAKE',len(mesh.data.polygons),[i.name for i in images.values()],flush=True)
bpy.ops.object.bake(type='EMIT',margin=round(5*scl),margin_type='EXTEND',use_clear=False,use_selected_to_active=False)
for k,im in images.items():
 im.filepath_raw=str(folder/(k+'.png'));im.file_format='PNG';im.save()
 print('AO SAVED',k,im.size[0],flush=True)
