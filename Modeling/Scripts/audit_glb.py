"""Direct scan of GLB triangles. Includes cross-object UV pairs per material."""
import sys,collections
import shapely as sh
import numpy as np
from pack_glb import readglb
from settings import CACHE,BASE
import json
def audit(src,tag):
 d,buf=readglb(src)
 def arr(k):
  a=d['accessors'][k];v=d['bufferViews'][a['bufferView']]
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  return np.frombuffer(buf,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=n*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],n)
 groups=collections.defaultdict(list);pos=[];per_part={};errnorm=errtan=errorth=0.
 for ob in d['nodes']:
  if 'mesh' not in ob:continue
  assert not set(ob).intersection(['matrix','rotation','scale'])
  for pr in d['meshes'][ob['mesh']]['primitives']:
   s=d['materials'][pr['material']]['name'][4:];i=arr(pr['indices']).reshape(-1,3)
   pp,nn,tt,uv=[arr(pr['attributes'][q]).astype(float) for q in ['POSITION','NORMAL','TANGENT','TEXCOORD_0']]
   pp+=np.array(ob.get('translation',[0,0,0]))
   assert all(np.isfinite(x).all() for x in (pp,nn,tt,uv))
   errnorm=max(errnorm,float(np.max(np.abs(np.linalg.norm(nn,axis=1)-1))))
   errtan=max(errtan,float(np.max(np.abs(np.linalg.norm(tt[:,:3],axis=1)-1))))
   errorth=max(errorth,float(np.max(np.abs(np.sum(nn*tt[:,:3],axis=1)))))
   groups[s].append((ob['name'],uv[i],pp[i]))
   pos.append(pp)
   per_part[ob['name']]=dict(min=pp.min(0).tolist(),max=pp.max(0).tolist(),vertices=len(pp),triangles=len(i))
 p=np.vstack(pos);lo=p.min(0);hi=p.max(0)
 gear=[]
 for selection in (p[:,0]<0,(p[:,0]>0)&(p[:,2]>0),(p[:,0]>0)&(p[:,2]<0)):
  a=p[selection];z=a[:,1].min();gear.append(dict(min_height_m=float(z),touching_vertices=int(np.sum(np.abs(a[:,1])<1.e-6))))
 out=dict(file=src.name,triangles=0,draw_vertices=int(len(p)),mesh_count=len(d['meshes']),bounding_box_m=(hi-lo)[[0,2,1]].tolist(),tyres_N_L_R=gear,max_abs_normal_length_error=errnorm,max_abs_tangent_length_error=errtan,max_abs_normal_dot_tangent=errorth,atlases={},degenerate_3d=0,degenerate_uv=0,uv_positive_overlaps=0,uv_outside=0)
 for key,objs in groups.items():
  names=np.concatenate([np.full(len(uv),n,dtype=object) for n,uv,pp in objs])
  a=np.vstack([q[1] for q in objs]);b=np.vstack([q[2] for q in objs])
  poly=sh.polygons(a)
  area=sh.area(poly)
  geom=.5*np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)
  # Use only candidate intersections, then require non-zero area.
  i,j=sh.STRtree(poly).query(poly);use=i<j;i,j=i[use],j[use]
  overlaps=sh.relate_pattern(poly[i],poly[j],'2********')
  i=i[overlaps];j=j[overlaps]
  common=sh.area(sh.intersection(poly[i],poly[j]))
  good=common>1.e-13;i=i[good];j=j[good];common=common[good]
  pairs=collections.Counter((names[ia],names[jb]) for ia,jb in zip(i,j))
  x=dict(triangles=len(a),uv_range=[float(a.min()),float(a.max())],area_fraction=float(area.sum()),min_3d_tri_area=float(geom.min()),degenerate_3d=int((geom<1.e-12).sum()),degenerate_uv=int((area<1.e-15).sum()),uv_positive_overlaps=len(i),uv_outside=int(((a<0)|(a>1)).sum()),overlap_examples=pairs.most_common(12))
  out['atlases'][key]=x
  for q in ['triangles','degenerate_3d','degenerate_uv','uv_positive_overlaps','uv_outside']:out[q]+=x[q]
  print(tag,key,x['triangles'],'bad3d',x['degenerate_3d'],'badUV',x['degenerate_uv'],'overlap',len(i),x['overlap_examples'][:5],flush=True)
 (CACHE/(tag+'_geometry.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
 (CACHE/(tag+'_objects.json')).write_text(json.dumps(per_part,ensure_ascii=False,indent=2),encoding='utf8')
 print('GLB',tag,'TRIANGLES',out['triangles'],'OVERLAPS',out['uv_positive_overlaps'],'FLOOR',gear,'N/T/TN',errnorm,errtan,errorth,flush=True)
if __name__=='__main__':
 for tag in ['full','lod1']:
  file=CACHE/(tag+'.glb') if '--raw' in sys.argv else BASE/'Exports'/('J8F.glb' if tag=='full' else 'J8F_LOD1.glb')
  audit(file,tag)

