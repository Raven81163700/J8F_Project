"""Load the authored .blend, then export only the asset. Changes stay in memory."""
import bpy,sys,os,math,json,re,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import *
from studio import *
from mathutils import Matrix
E=BASE/'Exports'
def only(objs):
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objs:ob.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
def meshes():
 return [o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('module')]
def report(tag):
 import collections
 stats=collections.defaultdict(lambda:{'objects':0,'faces':0,'triangles':0})
 bad=[];lo=np.array([1e6]*3);hi=-lo.copy();num_uv=0
 for o in meshes():
  g=o['module'];me=o.data;me.calc_loop_triangles()
  stats[g]['objects']+=1;stats[g]['faces']+=len(me.polygons);stats[g]['triangles']+=len(me.loop_triangles)
  v=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',v)
  a=v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world.translation)
  lo=np.minimum(lo,a.min(0));hi=np.maximum(hi,a.max(0))
  if len(me.uv_layers):num_uv+=1
  else:bad.append(o.name)
 q=dict(groups=stats,minimum=lo.tolist(),maximum=hi.tolist(),size=(hi-lo).tolist(),uv_objects=num_uv,missing=bad)
 q.update({k:sum(t[k] for t in stats.values()) for k in ['faces','objects','triangles']})
 (CACHE/(tag+'.json')).write_text(json.dumps(q,indent=2),encoding='utf8')
 print('ASSET',tag,q['objects'],q['triangles'],q['size'],flush=True)
def interchange_shaders():
 # Standard direct image links for FBX. Its importers vary in PBR support.
 for key in ATLAS_SIZE:
  m=bpy.data.materials['J8F_'+key];t=m.node_tree
  b=t.nodes.get('Principled BSDF')
  for slot in ('Metallic','Roughness'):
   node=t.nodes.new('ShaderNodeTexImage')
   node.image=bpy.data.images.load(str(BASE/'Textures'/key/f'J8F_{key}_{slot}.png'),check_existing=True)
   node.image.colorspace_settings.name='Non-Color'
   t.links.new(node.outputs['Color'],b.inputs[slot])
def obj_export(items):
 only(items)
 dest=E/'OBJ';dest.mkdir(parents=True,exist_ok=True)
 path=dest/'J8F.obj'
 bpy.ops.wm.obj_export(filepath=str(path),export_selected_objects=True,export_uv=True,export_normals=True,export_materials=True,export_triangulated_mesh=True,export_pbr_extensions=True,forward_axis='NEGATIVE_Z',up_axis='Y',path_mode='RELATIVE')
 # Explicit PBR references that remain relative even after relocating the project.
 rows=['# J-8F   |   MTL, sRGB colour, linear tangent normals (+Y)']
 for key in ATLAS_SIZE:
  pre='../../Textures/'+key+'/J8F_'+key+'_'
  rows.extend(['','newmtl J8F_'+key,'Ka 1 1 1','Kd 1 1 1','Ks 0.15 0.15 0.15','Ns 48','illum 2','d '+('0.21' if key=='Glass' else '1.0'),'map_Kd '+pre+'BaseColor.png','map_Pr '+pre+'Roughness.png','map_Pm '+pre+'Metallic.png','norm '+pre+'Normal.png','map_Ka '+pre+'AO.png'])
 path.with_suffix('.mtl').write_text('\n'.join(rows)+'\n',encoding='utf-8')
 print('OBJ',path.stat().st_size,flush=True)
def fbx_export(items):
 only(items);interchange_shaders()
 d=CACHE/'fbx_stage';d.mkdir(exist_ok=True,parents=True);path=d/'J8F.fbx'
 # The embedded FBX has portable relative fallback paths. Do not leak a
 # workstation-specific staging directory into external media records.
 from io_scene_fbx import export_fbx_bin as backend
 old=backend._gen_vid_path;compound=backend.elem_props_compound
 def metadata(props,kind):
  add=compound(props,kind)
  def portable(t,n,v,*args,**kwargs):
   if n==b'ApplicationNativeFile':v='../Modeling/J8F.blend'
   return add(t,n,v,*args,**kwargs)
  return portable if kind==b'Original' else add
 def relative_media(image,scene_data):
  key=image.name.split('_')[1]
  rel='../Textures/'+key+'/'+image.name
  return rel,rel
 try:
  backend._gen_vid_path=relative_media;backend.elem_props_compound=metadata
  bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH','EMPTY'},axis_forward='-Z',axis_up='Y',global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,use_custom_props=True,use_triangles=True,use_tspace=False,mesh_smooth_type='FACE',path_mode='COPY',embed_textures=True)
 finally:backend._gen_vid_path=old;backend.elem_props_compound=compound
 import shutil;shutil.copy2(path,E/path.name)
 print('FBX',path.stat().st_size,flush=True)
def triangulate(m):
 bm=bmesh.new();bm.from_mesh(m)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
 # Explicit cleanup for tiny caps left by a simplified patch
 zero=[f for f in bm.faces if f.calc_area()<1e-12]
 if zero:raise ValueError('Unexpected degenerate triangles in '+m.name)
 bm.to_mesh(m);bm.free();m.update()
 if m.validate(verbose=False):raise ValueError('Unexpected invalid mesh: '+m.name)
def rawglb(name,items):
 only(items)
 path=CACHE/(name+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_extras=True,export_cameras=False,export_lights=False,export_animations=False,export_apply=True,export_image_format='NONE',export_materials='EXPORT',export_normals=True,export_tangents=True,export_texcoords=True,export_yup=True,export_attributes=False,export_draco_mesh_compression_enable=False)
 print('RAW',name,path.stat().st_size,flush=True)
def run():
 E.mkdir(exist_ok=True)
 items=meshes()+[o for o in bpy.context.scene.objects if o.type=='EMPTY']
 report('asset_stats')
 formats=os.environ.get('J8_FORMATS','obj,fbx,glb').split(',')
 if 'obj' in formats:obj_export(items)
 if 'fbx' in formats:fbx_export(items)
 if 'glb' in formats:
  for ob in meshes():triangulate(ob.data)
  rawglb('full',items)

if __name__=='__main__':run()
