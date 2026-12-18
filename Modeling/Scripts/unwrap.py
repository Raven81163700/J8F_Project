"""UV1 chart packing, vector wireframe and read-back statistics.
One non-overlapping atlas per material. UV seams are deliberate around cutbacks.
"""
import json,gzip,math,time,os
from pathlib import Path
import numpy as np
import cv2
from settings import *
from geom import parts,charts
def placement(ch,N,d,pad):
 # Guillotine packing in integer texels. Stable sort and generous dilation.
 items=[]
 for ch0 in ch:
  x,y=ch0['size'];f=ch0['density']
  a=max(5,round(x*d*f))+2*pad;b=max(5,round(y*d*f))+2*pad
  items.append((max(a,b),a*b,a,b,ch0['id']))
 items.sort(reverse=True)
 free=[(0,0,N,N)];out={}
 for m,A,w,h,idx in items:
  best=None
  for j,(x,y,r,s) in enumerate(free):
   if max(r,s)<m or r*s<A:continue
   if w<=r and h<=s:
    v=(r*s-A,min(r-w,s-h),abs(r-w-(s-h)),j,False)
    if best is None or v<best:best=v
   if h<=r and w<=s:
    v=(r*s-A,min(r-h,s-w),abs(r-h-(s-w)),j,True)
    if best is None or v<best:best=v
  if best is None:return None
  _,_,_,j,rot=best
  if rot:w,h=h,w
  x,y,r,s=free.pop(j);out[idx]=(x+pad,y+pad,w-2*pad,h-2*pad,rot)
  if (r-w)*h>(s-h)*w:
   more=[(x+w,y,r-w,s),(x,y+h,w,s-h)]
  else:more=[(x+w,y,r-w,h),(x,y+h,r,s-h)]
  for e in more:
   if min(e[2:])>=5+2*pad:free.append(e)
 return out
def pack():
 res={}
 for key,N in ATLAS_SIZE.items():
  ch=[c for c in charts if c['sheet']==key]
  if not ch:continue
  pad=9 if N>=4096 else 6 if N>=2048 else 4
  target=N/np.sqrt(sum(np.prod(c['size'])*c['density']**2 for c in ch))
  lo=0;hi=target;arr=None
  for _ in range(11):
   d=.5*(lo+hi);r=placement(ch,N,d,pad)
   if r is not None:arr=r;lo=d
   else:hi=d
  if arr is None:raise ValueError(key)
  occ=0;coverage=np.zeros((N,N),np.uint8)
  for c in ch:
   x,y,w,h,rot=arr[c['id']]
   assert not coverage[y-pad:y+h+pad,x-pad:x+w+pad].any()
   coverage[y-pad:y+h+pad,x-pad:x+w+pad]=1
   c['rect']=[x,y,w,h,rot];c['pad']=pad
   c['uvbox']=[(x+.5)/N,(y+.5)/N,(w-1)/N,(h-1)/N,rot];occ+=w*h
  res[key]={'size':N,'rectangles':len(ch),'density':round(lo,3),'padding_pixels':pad,'rect_fill':round(occ/N**2,4)}
  print(key,res[key],flush=True)
 return res
def png(path,arr):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 cv2.imencode('.png',arr,[cv2.IMWRITE_PNG_COMPRESSION,4])[1].tofile(p)
def layouts(stats):
 draw={k:[] for k in stats}
 totals={k:0. for k in stats};flips={k:0 for k in stats};bad=[]
 for p in parts.values():
  for ids,uv,ix in p['faces']:
   c=charts[ix];k=c['sheet'];x,y,w,h,rot=c['rect'];N=ATLAS_SIZE[k]
   if rot:corners=[(x+.5+v*(w-1),N-y-.5-(1-u)*(h-1)) for u,v in uv]
   else:corners=[(x+.5+u*(w-1),N-y-.5-v*(h-1)) for u,v in uv]
   area=.5*sum(u*corners[i-1][1]-v*corners[i-1][0] for i,(u,v) in enumerate(corners))
   if abs(area)<1e-10:bad.append((k,ix,p['name']))
   if area<0:flips[k]+=1
   for a,b in corners:
    if a<x-1.e-4 or a>x+w+.0001 or b<N-y-h-.0001 or b>N-y+.0001:bad.append((k,ix,p['name'],'bounds'))
   totals[k]+=abs(area)
   draw[k].append(np.round(np.array(corners)*4).astype(np.int32))
 for k,N in ATLAS_SIZE.items():
  if not draw.get(k):continue
  im=np.zeros((N,N),np.uint8)
  cv2.polylines(im,draw[k],True,255,1,cv2.LINE_AA,shift=2)
  # black wire on an otherwise transparent canvas
  out=np.zeros((N,N,4),np.uint8);out[:,:,3]=im
  png(BASE/'UV'/('J8F_'+k+'_UV.png'),out)
  stats[k].update({'faces':len(draw[k]),'area_fraction':round(totals[k]/N**2,5),'reversed_patches_faces':flips[k]})
  del out,im
 print('UV bounds/zero errors',len(bad),bad[:12],flush=True)
 if bad:raise ValueError(bad[:12])
 (BASE/'UV'/'statistics.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
def run():
 stats=pack();layouts(stats)
 (BASE/'UV'/'charts.json').write_text(json.dumps(charts,ensure_ascii=False,indent=1,default=float),encoding='utf-8')
