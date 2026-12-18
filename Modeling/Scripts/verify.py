"""Background round-trip testing. Switch formats with J8_CHECK. No writes to source assets."""
import bpy,sys,os,math,json,collections,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import *
def summary(tag,standard=False):
 scene=bpy.context.scene;scene.view_layers[0].update()
 meshes=[o for o in scene.objects if o.type=='MESH' and (not standard or o.get('module'))]
 lo=np.ones(3)*1.e6;hi=-lo.copy();UV=0;empty=[];nv=nf=nt=0;invalid=[];names=[];zerot=[];small=[]
 mats={};uv_min=1;uv_max=0;images={};ground={};problems=[]
 for ob in meshes:
  me=ob.data
  if me.validate(verbose=False):invalid.append(ob.name)
  me.calc_loop_triangles()
  v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v)
  pos=v.reshape(-1,3)@np.array(ob.matrix_world)[:3,:3].T+np.asarray(ob.matrix_world.translation)
  if len(pos)==0:empty.append(ob.name);continue
  assert np.isfinite(pos).all(),ob.name
  lo=np.minimum(pos.min(0),lo);hi=np.maximum(pos.max(0),hi)
  for part,mask in [('Nose',pos[:,0]<0),('Main.L',(pos[:,0]>0)&(pos[:,1]<0)),('Main.R',(pos[:,0]>0)&(pos[:,1]>0))]:
   if mask.any():ground[part]=min(ground.get(part,1.e5),float(pos[mask,2].min()))
  nv+=len(me.vertices);nf+=len(me.polygons);nt+=len(me.loop_triangles)
  tris=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',tris)
  a,b,c=np.transpose(pos[tris.reshape(-1,3)],(1,0,2));ar=np.linalg.norm(np.cross(b-a,c-a),axis=-1)*.5
  if np.any(ar<1e-12):
   zero=np.nonzero(ar<1e-12)[0]
   zerot.append((ob.name,len(zero),np.round(np.vstack([a[zero[0]],b[zero[0]],c[zero[0]]]),8).tolist()))
  if np.any(ar<1e-9):small.append((ob.name,int(np.sum(ar<1e-9))))
  if me.uv_layers:
   UV+=1;uv=np.zeros(len(me.loops)*2,np.float32)
   me.uv_layers[0].data.foreach_get('uv',uv);uv_min=min(uv_min,float(uv.min()));uv_max=max(uv_max,float(uv.max()))
   assert np.isfinite(uv).all()
  for m in me.materials:
   if m is None or m.name in mats:continue
   imgs=[]
   if m.use_nodes:
    for n in m.node_tree.nodes:
     if n.type=='TEX_IMAGE' and n.image:
      imgs.append([n.image.name,list(n.image.size),bool(n.image.packed_file)])
      im=n.image
      if im.name not in images:
       if im.size[0]==0 or im.size[1]==0:problems.append('missing '+im.name)
       if tag=='blend' and not im.filepath.replace(chr(92),'/').startswith('//../Textures/'):problems.append('filepath '+im.name)
       if tag!='obj' and not im.packed_file:problems.append('unpacked '+im.name)
       if tag in ('fbx','blend') and im.packed_file:
        leaf=im.name.split('_')
        dest=BASE/'Textures'/leaf[1]/im.name
        if not dest.is_file() or hashlib.sha256(im.packed_file.data).digest()!=hashlib.sha256(dest.read_bytes()).digest():problems.append('payload '+im.name)
       images[im.name]=True
   mats[m.name]=imgs
  names.append(ob.name)
 data={'tag':tag,'mesh_count':len(meshes),'vertices':nv,'polygons':nf,'triangles':nt,'uv_mesh_count':UV,'uv_min':uv_min,'uv_max':uv_max,'bounding_box_m':(hi-lo).tolist(),'low':lo.tolist(),'high':hi.tolist(),'invalid':invalid,'empty':empty,'degenerate':zerot,'tiny_faces':small,'materials':mats,'images':len(set(a[0] for m in mats.values() for a in m))}
 data['ground_m']=ground;data['image_issues']=problems
 print('CHECK',tag,len(meshes),nt,'UV',UV,'bounds',np.round(hi-lo,7),'materials',len(mats),'images',data['images'],'invalid',invalid[:4],'zero',zerot[:2],'image issues',problems[:4],flush=True)
 (CACHE/('roundtrip_'+tag+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 return data
def check():
 E=Path(os.environ.get('J8_CHECK_DIR',str(BASE/'Exports')))
 for tag in os.environ.get('J8_CHECK','full,lod1,fbx,obj').split(','):
  print('IMPORT',tag,flush=True)
  if tag=='blend':summary(tag,True);continue
  bpy.ops.wm.read_factory_settings(use_empty=True)
  if tag in ('full','lod1'):bpy.ops.import_scene.gltf(filepath=str(E/('J8F.glb' if tag=='full' else 'J8F_LOD1.glb')),import_pack_images=True)
  if tag=='obj':bpy.ops.wm.obj_import(filepath=str(BASE/'Exports/OBJ/J8F.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=True)
  if tag=='fbx':bpy.ops.import_scene.fbx(filepath=str(E/'J8F.fbx'),use_image_search=False)
  bpy.context.view_layer.update();summary(tag)
if __name__=='__main__':check()
