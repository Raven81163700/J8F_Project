"""Parametric mesh authoring, independent of Blender. Grids use row=v, column=u.
Vertices are welded per part. UV chart seams are loop attributes.
"""
import math, os, json, gzip
from math import sin,cos,sqrt,pi,tau,atan2,radians
import numpy as np
from settings import *
def V(v):return np.array(v,dtype=float)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def norm(v):
 a=np.linalg.norm(v)
 return v/max(a,1e-12)
def signpow(v,q):return np.sign(v)*np.abs(v)**q
def mix(a,b,t):return a+(b-a)*t
def sat(t):return np.clip(t,0.0,1.0)
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def seq(a,b,n):return np.linspace(a,b,n+1)
def joined(*args):
 # Deduplicate by a rounded key but keep the *original* values. Rounding pi
 # itself leaves a narrow unclosed strip on superelliptic profiles.
 a=np.concatenate(args).astype(float,copy=False)
 return a[np.unique(np.round(a,8),return_index=True)[1]]
def sample(profile,at):
 """Piecewise monotone cubic Hermite, supports ndarray arguments."""
 b=np.asarray(profile,float);x=b[:,0];y=b[:,1:];h=np.diff(x)
 m=np.diff(y,axis=0)/h[:,None];s=np.zeros_like(y);s[0]=m[0];s[-1]=m[-1]
 up=m[1:];lo=m[:-1];w1=(2*h[1:]+h[:-1])[:,None];w2=(h[1:]+2*h[:-1])[:,None]
 with np.errstate(divide='ignore',invalid='ignore'):
  s[1:-1]=np.where(up*lo>0,(w1+w2)/(w1/lo+w2/up),0.)
 at=np.asarray(at);i=np.clip(np.searchsorted(x,at,side='right')-1,0,len(x)-2)
 t=sat((at-x[i])/h[i])[...,None];k=h[i][...,None]
 return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*s[i]*k+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*s[i+1]*k
def pair():return ((-1,'L'),(1,'R'))
parts={};charts=[]
grp='Fuselage';sheet='Body'
def use(group,atlas):
 global grp,sheet
 assert group in GROUPS and atlas in ATLAS_SIZE,(group,atlas)
 grp,sheet=group,atlas
def obj(name):
 if name not in parts:
  parts[name]={'group':grp,'name':name,'verts':[],'faces':[],'lookup':{},'pivot':None,'tags':[]}
 p=parts[name]
 assert p['group']==grp,(name,p['group'],grp)
 return p
def pivot(name,point):obj(name)['pivot']=list(point)
def chart(name,mat,size=(1,1),rule='',detail=1.,atlas=None,data=None):
 assert mat in SURFACES,mat
 m={'name':name,'id':len(charts),'sheet':atlas or sheet,'mat':mat,'size':list(map(float,size)),'rule':rule,'density':detail,'args':data or {}}
 charts.append(m);return m['id']
def register(p,points):
 a=np.asarray(points).reshape((-1,3));l=p['lookup'];v=p['verts'];out=[]
 for key,q in zip(map(tuple,np.round(a,7).tolist()),a.tolist()):
  j=l.get(key)
  if j is None:j=len(v);l[key]=j;v.append(q)
  out.append(j)
 return out
def addface(p,ix,uv,c,flip=False):
 if len(set(ix))!=len(ix):
  keep=[]
  for k,n in enumerate(ix):
   if n not in ix[:k]:keep.append(k)
  if len(keep)<3:return
  ix=[ix[k] for k in keep];uv=[uv[k] for k in keep]
 if flip:ix=ix[::-1];uv=uv[::-1]
 p['faces'].append([ix,uv,int(c)])
def grid(name,points,mat,*,hint=None,flip=False,uv=None,size=None,rule='',detail=1.,mask=None,cid=None,data=None):
 """A gridded UV patch. Set hint to an outward direction at patch center."""
 a=np.asarray(points,dtype=float);m,n,_=a.shape;p=obj(name)
 if size is None:
  size=(np.linalg.norm(np.diff(a,axis=1),axis=2).sum(axis=1).mean(),np.linalg.norm(np.diff(a,axis=0),axis=2).sum(axis=0).mean())
 if cid is None:cid=chart(name,mat,size,rule,detail,data=data)
 if uv is None:
  ls=np.linalg.norm(np.diff(a,axis=1),axis=2).mean(axis=0);lt=np.linalg.norm(np.diff(a,axis=0),axis=2).mean(axis=1)
  u=np.r_[0,ls.cumsum()/max(ls.sum(),1e-10)];v=np.r_[0,lt.cumsum()/max(lt.sum(),1e-10)]
  uv=np.stack(np.meshgrid(u,v),axis=-1)
 if hint is not None:
  i=(m-1)//2;j=(n-1)//2
  g=np.cross(a[i,j+1]-a[i,j],a[i+1,j]-a[i,j])
  flip=np.dot(g,hint)<0
 inds=np.asarray(register(p,a)).reshape(m,n).tolist()
 uvs=np.asarray(uv).tolist()
 for i in range(m-1):
  for j in range(n-1):
   if mask is not None and not mask[i,j]:continue
   ix=[inds[i][j],inds[i][j+1],inds[i+1][j+1],inds[i+1][j]]
   f=[uvs[i][j],uvs[i][j+1],uvs[i+1][j+1],uvs[i+1][j]]
   addface(p,ix,f,cid,flip)
 return cid
def cap(name,points,mat,hint=None,*,rule='',detail=1.,axes=None,fan=False):
 a=np.asarray(points,float)
 if np.linalg.norm(a[0]-a[-1])<1e-7:a=a[:-1]
 b=a-a.mean(axis=0);no=norm(np.cross(b,np.roll(b,-1,axis=0)).sum(axis=0))
 if axes is None:
  u=norm(b[np.argmax(np.linalg.norm(b,axis=1))]);v=norm(np.cross(no,u))
 else:u,v=axes
 q=np.stack((b@u,b@v),axis=-1);ext=q.max(axis=0)-q.min(axis=0);uv=(q-q.min(axis=0))/np.maximum(ext,1.e-9)
 p=obj(name);ids=register(p,a);cid=chart(name,mat,ext,rule,detail)
 flip=hint is not None and np.dot(no,hint)<0
 if not fan:
  addface(p,ids,uv.tolist(),cid,flip)
  return
 # For star-convex rings with collinear edge vertices, constrain the
 # tessellation rather than accepting the DCC's arbitrary fan of slivers.
 mid=register(p,[a.mean(axis=0)])[0];uv_mid=uv.mean(axis=0).tolist()
 for i in range(len(ids)):
  addface(p,[mid,ids[i-1],ids[i]],[uv_mid,uv[i-1].tolist(),uv[i].tolist()],cid,flip)
def basis(d,ref=None):
 z=norm(V(d));r=V(ref) if ref is not None else (X if abs(z[0])<.87 else Y)
 x=norm(r-z*np.dot(z,r));y=np.cross(z,x);return x,y,z
def ringpoints(center,axis,rad,N=24,ref=None,phase=0):
 x,y,z=basis(axis,ref);t=seq(0,tau,N)+phase
 return np.array(center)+rad*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y)
def lathe(name,center,axis,profile,mat,N=32,caps=False,phase=0,ref=None,rule='',detail=1.,flip=False):
 """Profile consists of axial distance and radius. Increasing axial distance gives outward normals."""
 x,y,z=basis(axis,ref);base=V(center);t=seq(0,tau,N)+phase
 rads=np.cos(t)[:,None]*x+np.sin(t)[:,None]*y
 a=np.array([base+z*d+r*rads for d,r in profile])
 grid(name,a,mat,flip=flip,rule=rule,detail=detail)
 if caps:
  cap(name,a[0],mat,-z,detail=detail,axes=(x,y))
  cap(name,a[-1],mat,z,detail=3.9 if rule=='dial' else detail,axes=(x,y),rule='dial_face' if rule=='dial' else '')
 return a
def rod(name,a,b,r,mat,N=16,r2=None,bevel=0,caps=True,detail=1.,phase=0,rule=''):
 a=V(a);b=V(b);d=b-a;L=np.linalg.norm(d);r2=r if r2 is None else r2
 if bevel:
  w=min(bevel,.4*min(r,r2),L*.32)
  profile=[(0,r-w),(.29*w,r-.29*w),(w,r),(L-w,r2),(L-.29*w,r2-.29*w),(L,r2-w)]
 else:profile=[(0,r),(L,r2)]
 return lathe(name,a,d,profile,mat,N,caps,phase=phase,detail=detail,rule=rule)
def ring(name,c,axis,R,r,mat,N=28,M=8,detail=.7,stretch=1.):
 # A closed profile, CCW in (radius,axial).
 return lathe(name,c,axis,[(stretch*r*sin(t),R+r*cos(t)) for t in seq(0,tau,M)],mat,N,detail=detail)
def oval(name,c,scale,mat,N=20,M=10,axes=None):
 if axes is None:axes=(X,Y,Z)
 u,v,w=axes;rx,ry,rz=scale
 a=np.array([[V(c)+u*rx*cos(t)*cos(p)+v*ry*sin(t)*cos(p)+w*rz*sin(p) for t in seq(0,tau,N)] for p in seq(-pi/2,pi/2,M)])
 grid(name,a,mat,hint=-u,detail=.9)
def hose(name,path,r,mat,N=10,steps=2,caps=True):
 a=np.asarray(path,float)
 if steps>1:
  s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
  a=sample(np.column_stack((s,a)),joined(*[seq(p,q,steps) for p,q in zip(s,s[1:])]))
 B=[];v=None
 for i,p in enumerate(a):
  u,v2,n=basis(a[min(len(a)-1,i+1)]-a[max(0,i-1)],v);v=u
  t=seq(0,tau,N)
  B.append(p+r*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v2))
 grid(name,B,mat,detail=.6)
 if caps:cap(name,B[0],mat,a[0]-a[1],detail=.55);cap(name,B[-1],mat,a[-1]-a[-2],detail=.55)
def solid(name,a,b,mat,rim=None,rule='',detail=1.,face2=None):
 a=V(a);b=V(b)
 d=b.mean(axis=0)-a.mean(axis=0);t=a-a.mean(axis=0)
 rev=np.dot(np.cross(t,np.roll(t,-1,axis=0)).sum(axis=0),d)<0
 grid(name,[np.vstack([a,a[0]]),np.vstack([b,b[0]])],rim or mat,flip=rev,detail=detail)
 cap(name,a,mat,-d,rule=rule,detail=detail);cap(name,b,face2 or mat,d,rule=rule,detail=detail)
def rounded(w,h,r=0,n=3):
 if not r:return np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
 r=min(w*.495,h*.495,r)
 return np.asarray([(sx*(w/2-r)+r*cos(t),sy*(h/2-r)+r*sin(t)) for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for t in seq(j*pi/2,(j+1)*pi/2,n)])
def slab(name,center,u,v,w,h,th,mat,r=0,n=3,bevel=0,rule='',detail=.9):
 """Plate with normal u cross v, optional bevel on both faces."""
 c=V(center);u=norm(V(u));v=norm(V(v));z=norm(np.cross(u,v));v=norm(np.cross(z,u))
 def section(at=0,cut=0):
  q=rounded(w-2*cut,h-2*cut,max(0,r-cut) if r else 0,n)
  return c+q[:,0,None]*u+q[:,1,None]*v+z*at
 b=min(bevel,.45*th,.36*w,.36*h,.78*r if r else 1)
 if not b:solid(name,section(-th/2),section(th/2),mat,rule=rule,detail=detail);return
 p=[section(-th/2,b),section(-th/2+b),section(th/2-b),section(th/2,b)]
 grid(name,[np.vstack((q,q[0])) for q in p],mat,detail=detail)
 cap(name,p[0],mat,-z,axes=(u,v),rule=rule,detail=detail);cap(name,p[-1],mat,z,axes=(u,v),rule=rule,detail=detail)
def box(name,c,d,mat,b=0):
 slab(name,c,X,Y,*d,mat,r=b*1.8,n=2,bevel=b)
def contour(name,points,dir,th,mat,**kw):
 h=norm(V(dir))*th/2;solid(name,V(points)-h,V(points)+h,mat,**kw)
def bolt(name,c,axis,r,mat='metal',N=6):
 c=V(c);d=norm(V(axis));rod(name,c-d*r*.1,c+d*r*.35,r,mat,N,bevel=r*.09,detail=.58)
def finalize():
 for p in parts.values():
  v=p.pop('lookup',None);used=sorted({j for f in p['faces'] for j in f[0]})
  if len(used)!=len(p['verts']):
   idx={a:i for i,a in enumerate(used)}
   for f in p['faces']:f[0]=[idx[j] for j in f[0]]
   p['verts']=[p['verts'][j] for j in used]
def bounds():
 pts=np.asarray([v for p in parts.values() for v in p['verts']])
 lo,hi=pts.min(0),pts.max(0)
 print('EXTENT',lo.round(5),hi.round(5),'BOX',(hi-lo).round(5))
 print('OBJECTS',len(parts),'CHARTS',len(charts),'POINTS',len(pts),'TRIS',sum(len(i)-2 for p in parts.values() for i,_,_ in p['faces']))
 return lo,hi
def emit(filename='mesh.json.gz'):
 def enc(q):
  if isinstance(q,np.ndarray):return q.tolist()
  if isinstance(q,np.generic):return q.item()
  raise TypeError(type(q))
 with gzip.open(CACHE/filename,'wt',encoding='utf-8',compresslevel=2) as f:
  json.dump({'parts':list(parts.values()),'charts':charts},f,ensure_ascii=False,default=enc,separators=(',',':'),allow_nan=False)
