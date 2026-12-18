"""Generate all lossless, independently editable PBR textures.
Inputs are local UV coordinates, vector paths, and baked occlusion, never photographs.
"""
import os,sys,time,json,math
from pathlib import Path
import numpy as np,cv2
from settings import BASE,CACHE,ATLAS_SIZE,SURFACES
from unwrap import png
from art import color,arr8
import decoration
cv2.setNumThreads(4)
def noise(p,sx,sy=None):
 sy=sx if sy is None else sy
 m,n=max(2,round(p.h/sy)),max(2,round(p.w/sx))
 t=p.rng.standard_normal((m,n),dtype=np.float32)
 return cv2.resize(t,(p.w,p.h),interpolation=cv2.INTER_CUBIC)
def blur(a,s):return cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REPLICATE)
def weather(p):
 w,h=p.w,p.h
 k=p.kind;material=p.mat;hasPaint=material in ['paint','spine','wing','smoke','pale','whitish']
 if min(w,h)<4 or (w*h<287 and not k) or material=='glass':
  return p.rgb,p.rough,p.metal,p.relief,np.full((h,w),255,np.uint8)
 s=p.groove.astype(np.float32)/255.;d=p.dot.astype(np.float32)/255.
 joint=blur(s,.57);fast=blur(d,.505)
 relief=(p.relief.astype(np.float32)-127)*.005
 # A soft cavity signal alongside a narrow, recessed normal profile.
 groove=np.maximum(joint,fast)
 grime=blur(groove,2.88) if max(w,h)>45 else groove*.23
 depth=-.86*joint-.58*fast+relief
 brightness=(p.tone.astype(np.float32)-127.)*.99
 R=p.rough.astype(np.float32);M=p.metal.astype(np.float32)
 broad=noise(p,46);grain=noise(p,1.6);dust=noise(p,9.6)
 if hasPaint:
  haze=noise(p,158,129)
  brightness+=haze*2.63+broad*1.81+dust*1.04+grain*.61-6.4
  R+=haze*5.24+broad*4.14+dust*2.95+grain*2.12
  depth+=.013*grain+.042*dust+.024*broad
  if min(w,h)>100 and k in ('shell','wing','fin','tailplane','cowl','dorsal'):
   # Leeward staining below seams. Cowl u is circumferential.
   direction=0 if k=='cowl' else 1
   wear=blur(np.maximum(0,fast-.214)*np.maximum(broad+.45,0),.66)
   dim=wear.shape[direction];streak=wear.copy()
   for j in (2,4,8,16,32):
    q=np.roll(streak,j,axis=direction)
    if direction:q[:,:j]=0
    else:q[:j]=0
    streak=streak+.849*q
   streak=blur(streak,1.36)
   brightness-=np.minimum(19,streak*13.3);R+=np.minimum(23,streak*16.3)
   if k=='cowl':
    brightness-=np.clip((dust+1.85)*np.exp(-((np.arange(h,dtype=np.float32)[:,None]/h-.03)/.056)**2)*3.,0,17)
   grime*=np.maximum(.27,1+.22*grain+.43*dust)
   # sparse matte paint disturbance restricted to seams
   chips=np.clip((grain+.3*dust-1.54)*1.48,0,1)*np.clip(grime*3.4,0,1)
   brightness+=chips*13;R-=chips*22;M+=chips*48
 elif p.c['sheet']=='Hotmetal' and material not in ['void','black','carbon','inner']:
  t=np.linspace(0,1,h,dtype=np.float32)[:,None]
  if k=='petal':
   t=np.clip(t+noise(p,24,31)*.052,0,1)
   cols=np.array([[22,18,16],[11,10,9],[12,1,-8],[5,0,2],[-3,-5,4],[-10,-10,-8],[-25,-22,-18]],np.float32)
   q=t*5.999;lo=q.astype(int);b=(q-lo).astype(np.float32)[:,:,None]
   p.rgb=arr8(p.rgb+cols[lo]*(1.-b)+cols[lo+1]*b)
   R+=t*21.;M-=t*6
  elif k=='shroud':
   colorwave=np.sin(t*3.15+noise(p,85)*.48)
   p.rgb=arr8(p.rgb+colorwave[:,:,None]*np.array([7,2,-4],np.float32))
  brushed=noise(p,1.35,46)
  brightness+=3.6*broad+2.12*brushed+dust*1.76+grain*.94
  R+=7*broad+7*brushed+4*dust+3*grain
  depth+=.018*grain+.038*dust+.018*brushed
 elif material in ('rubber','tread'):
  brightness+=grain*.92+dust*1.29+broad*1.7
  R+=5.4*broad+grain*3.6;depth+=grain*.02
  if k=='tire':
   t=np.linspace(-1,1,h,dtype=np.float32)[:,None]
   mid=np.exp(-(t/.35)**4)
   brightness+=mid*(4.4+2.*noise(p,56,2));R-=mid*12.2
 elif k=='fabric':
  yy,xx=np.ogrid[0:h,0:w]
  weave=(((xx//2+yy//2)%2)*2-1).astype(np.float32)
  brightness+=1.4*weave+broad*1.17+grain*1.12
  depth+=weave*.027+grain*.024;R+=weave*3.
 elif k=='radome':
  brightness+=.43*grain+.47*dust;R+=2.73*broad+dust*1.5;depth+=.008*grain
 else:
  brightness+=broad*.93+dust*.62+grain*.56;R+=broad*3.8+grain*2.65;depth+=grain*.012
 # Weight seams more strongly than fasteners, leaving no hard black outlines
 brightness-=s*(103 if hasPaint else 37)+d*(95 if hasPaint else 30)+grime*89
 brightness-=p.wear.astype(np.float32)*.26
 R+=joint*32+fast*19+grime*50
 lum=p.rgb[:,:,1].astype(np.float32)
 rgb=arr8(p.rgb.astype(np.float32)+np.clip(lum/105,.20,1.)[:,:,None]*brightness[:,:,None]+.5)
 hmap=arr8(127.+depth*110.+.5)
 ao=arr8(255.-joint*54.-fast*32.-grime*76.)
 return rgb,arr8(R+.5),arr8(M+.5),hmap,ao
def compose(key,charts):
 start=time.time();N=ATLAS_SIZE[key]
 C=np.empty((N,N,3),np.uint8);C[:]=color('929DA3') if N>2048 else color('414B4F')
 R=np.full((N,N),128,np.uint8);M=np.zeros((N,N),np.uint8)
 F=np.full((N,N),127,np.uint8);ao=np.full((N,N),255,np.uint8)
 for c in charts:
  if c['sheet']!=key:continue
  x,y,w,h,rot=c['rect'];pad=c['pad']
  p=decoration.draw(c)
  channels=weather(p)
  for out,local in zip((C,R,M,F,ao),channels):
   if rot:local=np.rot90(local)
   out[y-pad:y+h+pad,x-pad:x+w+pad]=cv2.copyMakeBorder(local,pad,pad,pad,pad,cv2.BORDER_REPLICATE)
 del p,channels
 # The working image uses row = v. Normal Y is therefore positive toward the top of a PNG.
 normal=np.empty_like(C)
 for off in range(0,N,384):
  a=max(0,off-2);b=min(N,off+386)
  patch=F[a:b].astype(np.float32)/110.
  gx=cv2.Sobel(patch,cv2.CV_32F,1,0,ksize=3,scale=-1.62/8.)
  gy=cv2.Sobel(patch,cv2.CV_32F,0,1,ksize=3,scale=-1.62/8.)
  g=1./np.sqrt(gx*gx+gy*gy+1.)
  n=np.stack((gx*g,gy*g,g),axis=-1)
  normal[off:off+384]=arr8(128.+127.*n[off-a:off-a+384])
 del F,patch,gx,gy,n
 ao_image=CACHE/'AO'/(key+'.png')
 if key!='Glass':
  if not ao_image.exists():raise FileNotFoundError('Run bake.py in Blender first. Missing '+str(ao_image))
  a=cv2.imdecode(np.fromfile(ao_image,np.uint8),cv2.IMREAD_GRAYSCALE)
  if a.shape[0]!=N:a=cv2.resize(a,(N,N),interpolation=cv2.INTER_CUBIC)
  a=blur(a[::-1],1.05)
  # A touch of pigment collected at physical seams, independent of run-time AO.
  if key in ['Body','Fairing','Flight','Tail','Gear','Trim']:
   for j in range(0,N,512):
    occ=1.-a[j:j+512].astype(np.float32)/255.
    C[j:j+512]=arr8(C[j:j+512]*(1.-.147*occ[:,:,None])+.5)
  # A modest ambient floor retains legibility in closed cavities.
  strength=.77 if key not in ('Cabin','Hotmetal') else .69
  a=cv2.addWeighted(a,strength,a,0.,255.*(1-strength))
  ao=cv2.multiply(ao,a,scale=1./255.)
  del a
 dest=BASE/'Textures'/key
 # Slight quantization keeps lossless PBR maps compact without visible block artifacts.
 R=(R//2)*2
 orm=np.stack((ao,R,M),axis=-1)
 for suffix,data in [('BaseColor',C),('Metallic',M),('Roughness',R),('AO',ao),('Normal',normal),('ORM',orm)]:
  ar=data[::-1]
  if ar.ndim==3:ar=ar[:,:,::-1]
  png(dest/f'J8F_{key}_{suffix}.png',ar)
 print(key,N,'%.2fs'%(time.time()-start),flush=True)
def make(which=None):
 charts=json.loads((BASE/'UV'/'charts.json').read_text('utf8'))
 for key in which or ATLAS_SIZE:compose(key,charts)
if __name__=='__main__':make(sys.argv[1:])
