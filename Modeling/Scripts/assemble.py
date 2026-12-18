"""Run with Blender in --background --factory-startup mode. Creates a new scene."""
import os,sys,bpy,json,gzip,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from settings import *
from mathutils import Vector
def assemble(preview=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene;scene.name='J-8F  |  Static display';scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
 with gzip.open(CACHE/'mesh.json.gz','rt',encoding='utf8') as f:db=json.load(f)
 charts=db['charts'];models=collection('J8F  |  Airframe',scene.collection);by={};base={}
 root=linked(models,'J8F',None);root.empty_display_size=.27
 root['scope']='Static art model / closed canopy / unarmed'
 root['evidence']='Overall envelope from CCTV 2025. Local details approximate. See Research and Documentation.'
 root['units']='metres, forward -X, up +Z'
 if not preview:
  note=bpy.data.texts.new('00 · 从这里开始  |  Readme')
  note.write('歼-8F  /  静态外观习作\n\n'
      '模型采用米制，机头朝 −X，正上方为 +Z，原点在地面。\n'
      'Airframe 下为 15 个部件集合。座舱置于 Canopy 内。工作室和相机独立。\n'
      '已打包 9 组 BaseColor、ORM 和切线空间法线图。按 Z 选择材质预览或渲染模式查看。\n'
      '按 F12 渲染默认斜视。批量复现其他角度请使用同目录 Scripts/render.py。\n'
      '地面闭舱展示，未制作可操作系统。座舱、管线、细分接缝及使用痕迹为美术近似。\n'
      '完整资料和限制见项目根目录 README.md。\n')
 for name,label in GROUPS.items():
  group=collection(label,by.get('Canopy',models) if name=='Cockpit' else models)
  parent=linked(group,name,None);parent.parent=base.get('Canopy',root) if name=='Cockpit' else root;parent.empty_display_size=.15
  by[name]=group;base[name]=parent
 cache={};pts=[]
 for part in db['parts']:
  name=part['name'];g=part['group'];verts=part['verts'];pts.extend(verts)
  center=np.array(part['pivot'] if part['pivot'] else (np.amin(verts,axis=0)+np.amax(verts,axis=0))*.5)
  me=bpy.data.meshes.new(name)
  me.from_pydata((np.array(verts)-center).tolist(),[],[a[0] for a in part['faces']]);me.update()
  ob=linked(by[g],name,me);ob.parent=base[g];ob.location=shift(center)
  mat_ids=[];keys=[];uvs=[]
  for ids,fuv,chartid in part['faces']:
   ch=charts[chartid];key=ch['mat'] if preview else ch['sheet']
   if key not in cache:
    if preview:cache[key]=mat_plain('Study / '+key,*SURFACES[key],key=='glass')
    else:
     from shaders import atlas_material
     cache[key]=atlas_material(key)
   if key not in keys:keys.append(key);me.materials.append(cache[key])
   mat_ids.append(keys.index(key))
   if preview:uvs.extend(fuv)
   else:
    x,y,w,h,rot=ch['uvbox']
    uvs.extend([(x+v*w,y+(1-u)*h) if rot else (x+u*w,y+v*h) for u,v in fuv])
  me.polygons.foreach_set('material_index',np.array(mat_ids,dtype=np.int32))
  me.polygons.foreach_set('use_smooth',np.ones(len(mat_ids),dtype=bool))
  layer=me.uv_layers.new(name='UVMap')
  layer.data.foreach_set('uv',np.asarray(uvs,dtype=np.float32).ravel())
  me.update();me.set_sharp_from_angle(angle=math.radians(38.5))
  ob['module']=g
  if g=='Cockpit':ob['evidence']='Speculative appearance · no systems'
  if me.validate(verbose=False):print('MESH_VALIDATE',name,flush=True)
 for name,c in by.items():
  if not any(o.type=='MESH' for o in c.objects):print('Empty',name)
 rig,floor=make_studio(scene);cams=make_cameras(scene,pts)
 scene.render.filepath='//../Renders/Preview_'
 for ob in scene.objects:
  if ob.type=='CAMERA' or ob.type=='LIGHT':ob.hide_select=True
 for key,m in cache.items():
  if not preview:
   m['atlas']=key;m['maps']='BaseColor / ORM (AO, Roughness, Metallic) / Normal +Y'
 for area in bpy.context.screen.areas if bpy.context.screen else []:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
   sp.overlay.show_extras=False;sp.clip_start=.01;sp.clip_end=2000
   sp.region_3d.view_location=(0,0,2.47);sp.region_3d.view_distance=16.5;sp.region_3d.view_rotation=cams['13_Quarter'].rotation_euler.to_quaternion()
   sp.region_3d.view_perspective='ORTHO'
 return scene
if __name__=='__main__':
 s=assemble(os.environ.get('J8_DRAFT')=='1')
 if os.environ.get('J8_SAVE'):
  bpy.context.preferences.filepaths.save_version=0
  if os.environ.get('J8_DRAFT')!='1':
   bpy.ops.file.pack_all()
   for im in bpy.data.images:
    if im.packed_file:
     key=im.name.split('_')[1]
     im.filepath='//../Textures/'+key+'/'+im.name
     for packed in im.packed_files:packed.filepath=im.filepath
  # The relative paths have already been written for the destination.
  bpy.ops.wm.save_as_mainfile(filepath=os.environ['J8_SAVE'],compress=True,relative_remap=False)
 if os.environ.get('J8_VIEWS'):
  ix=[int(i) for i in os.environ['J8_VIEWS'].split(',')]
  render_views(s,ix,Path(os.environ.get('J8_DEST',str(CACHE/'draft'))),float(os.environ.get('J8_SCALE','.32')),int(os.environ.get('J8_SAMPLES','6')))
