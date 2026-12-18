"""Image-space agreement of the two GLB meshes. Not an assessment against aircraft photos."""
from settings import BASE,CACHE
from pack_glb import readglb
import numpy as np,cv2,json
from pathlib import Path
def flatten(p):
 doc,b=readglb(p)
 def get(i,n):
  a=doc['accessors'][i];view=doc['bufferViews'][a['bufferView']]
  return np.frombuffer(b,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*(1 if n==1 else n),offset=view.get('byteOffset',0)+a.get('byteOffset',0))
 points=[];tri=[];offset=0
 for node in doc['nodes']:
  if 'mesh' not in node:continue
  assert not set(node).intersection(['scale','matrix','rotation'])
  for pr in doc['meshes'][node['mesh']]['primitives']:
   pos=get(pr['attributes']['POSITION'],3).reshape(-1,3)+np.array(node.get('translation',[0.,0.,0.]))
   points.append(pos[:,[0,2,1]]*np.array([1.,-1.,1.]))
   tri.append(get(pr['indices'],1).reshape(-1,3).astype(np.int32)+offset)
   offset+=len(pos)
 return np.vstack(points),np.vstack(tri)
def projection(direction):
 n=np.array(direction,dtype=float);n/=np.linalg.norm(n)
 x=np.cross([0,0,1],n) if abs(n[2])<.999 else np.array([1.,0.,0.])
 x/=np.linalg.norm(x)
 y=np.cross(n,x)
 return np.array([x,-y]).T
def fill(arr,tri,shape):
 a=np.zeros(shape,dtype=np.uint8)
 for v in np.int32(np.rint(arr*16))[tri]:cv2.fillConvexPoly(a,v,255,shift=4)
 return a
def compare(models):
 out={}
 angles={'Front':[-1,0,0],'Side':[0,-1,0],'Top':[0,0,1],'Front_45':[-1,-1,.496],'Rear_45':[1,1,.515]}
 # Opposite orthographic views cast identical unlit silhouettes.
 for key,dir in angles.items():
  proj=projection(dir);uu=[verts@proj for verts,tris in models]
  mx=uu[0].max(0);mn=uu[0].min(0);s=3900./(mx-mn).max()
  shape=tuple((np.ceil((mx-mn)[::-1]*s)+101).astype(int))
  a,b=[fill((u-mn)*s+50,m[1],shape) for u,m in zip(uu,models)]
  common=np.count_nonzero(a&b);union=np.count_nonzero(a|b)
  out[key]={'pixels_per_metre':s,'intersection_px':common,'union_px':union,'iou':common/union,'only_full_px':np.count_nonzero(a>b),'only_lod1_px':np.count_nonzero(a<b)}
  print(key,round(100*common/union,4),'%',flush=True)
  cv2.imwrite(str(CACHE/('silhouette_'+key+'.png')),a)
  cv2.imwrite(str(CACHE/('delta_'+key+'.png')),a^b)
 (CACHE/'silhouettes.json').write_text(json.dumps(out,indent=2),encoding='utf8')
if __name__=='__main__':compare([flatten(BASE/'Exports'/p) for p in ['J8F.glb','J8F_LOD1.glb']])

