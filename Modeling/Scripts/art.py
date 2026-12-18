"""Procedural panel artwork in metric chart coordinates. No photographic pixels used.
Line weights and fastener rhythms are estimates for viewing distance, not engineering data.
"""
import numpy as np,cv2,math
from math import sin,cos,pi,tau
from settings import *
def color(s):
 if isinstance(s,str):return tuple(int(s[i:i+2],16) for i in [0,2,4])
 return tuple(int(k) for k in s)
def arr8(a):return np.clip(a,0,255).astype(np.uint8)
def colmix(a,b,f):return tuple(int(k) for k in np.array(color(a))*(1-f)+np.array(color(b))*f)
class Surface:
 def __init__(self,c):
  self.c=c;self.mat=c['mat'];self.kind=c['rule'];self.args=c['args'];self.id=c['id']
  self.rng=np.random.default_rng(8282+self.id*101)
  x,y,w,h,rot=c['rect'];self.h,self.w=(w,h) if rot else (h,w);w,h=self.w,self.h
  self.W,self.H=c['size']
  self.rect=(0.,0.,self.W,self.H)
  self.base,met,rough=SURFACES[self.mat]
  self.rgb=np.empty((h,w,3),np.uint8);self.rgb[:]=color(self.base)
  self.groove=np.zeros((h,w),np.uint8)
  self.dot=np.zeros((h,w),np.uint8)
  self.wear=np.zeros((h,w),np.uint8)
  self.relief=np.full((h,w),127,np.uint8)
  self.tone=np.full((h,w),127,np.uint8)
  self.rough=np.full((h,w),round(255*rough),np.uint8)
  self.metal=np.full((h,w),round(255*met),np.uint8)
 def xy(self,p):
  x,y,w,h=self.rect
  return ((p[0]-x)*(self.w-1)/w,(p[1]-y)*(self.h-1)/h)
 def pts(self,path):
  return np.round(np.array([self.xy(p) for p in path])*8).astype(np.int32)
 def poly(self,path,c,field='rgb'):
  obj=getattr(self,field)
  cv2.fillPoly(obj,[self.pts(path)],color(c) if field=='rgb' else int(c),lineType=cv2.LINE_AA,shift=3)
 def stroke(self,path,level=154,width=1,field='groove',close=False):
  obj=getattr(self,field);v=color(level) if field=='rgb' else int(level)
  cv2.polylines(obj,[self.pts(path)],close,v,max(1,round(width)),cv2.LINE_AA,shift=3)
 def line(self,a,b,*args,**kw):self.stroke([a,b],*args,**kw)
 def rivet(self,p,r=1.05,f=122):
  x,y=self.xy(p)
  if x<-3 or y<-3 or x>self.w+3 or y>self.h+3:return
  cv2.circle(self.dot,(round(x*8),round(y*8)),max(3,round(r*8)),int(f),-1,lineType=cv2.LINE_AA,shift=3)
 def row(self,a,b,spacing=16.,r=.85,f=111,offset=0.):
  x1,y1=self.xy(a);x2,y2=self.xy(b);l=math.hypot(x2-x1,y2-y1)
  if l<2:return
  steps=max(1,round(l/spacing));dx=-(y2-y1)*offset/l;dy=(x2-x1)*offset/l
  for i in range(steps):
   t=(i+.5)/steps
   x=x1+(x2-x1)*t+dx;y=y1+(y2-y1)*t+dy
   if x<0 or y<0 or x>self.w-1 or y>self.h-1:continue
   cv2.circle(self.dot,(round(x*8),round(y*8)),max(3,round(r*8)),int(f*self.rng.uniform(.74,1.06)),-1,lineType=cv2.LINE_AA,shift=3)
 def seam(self,a,b,k=136,width=1,fasten=0,spacing=17.5,double=False):
  self.line(a,b,k,width)
  if fasten:
   self.row(a,b,spacing,1 if width==1 else 1.29,128 if width==1 else 146,fasten)
   if double:self.row(a,b,spacing,.9,107,-fasten)
 def rectpath(self,x,y,w,h,r=0):
  if not r:return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
  r=min(w/2,h/2,r)
  return [(x+dx*(w/2-r)+r*cos(t),y+dy*(h/2-r)+r*sin(t)) for j,(dx,dy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(j*pi/2,(j+1)*pi/2,7)]
 def panel(self,x,y,w,h,r=.018,lev=142,fill=128,riv=True,width=1):
  p=self.rectpath(x,y,w,h,r);self.poly(p,fill,'tone');self.stroke(p,lev,width,close=True)
  # narrow edge highlight and a fine second line on the broadest covers
  if abs(fill-127)>3:self.poly(p,int(self.rough[0,0])+min(13,abs(fill-127)),'rough')
  if riv:
   dx=w*.5;dy=h*.5;ix=min(.015,dx*.2);iy=min(.017,dy*.21)
   for tx in (-1,1):
    self.row((x-dx+ix,y+tx*(dy-iy)),(x+dx-ix,y+tx*(dy-iy)),24,1.24,158)
    self.row((x+tx*(dx-ix),y-dy+2*iy),(x+tx*(dx-ix),y+dy-2*iy),25,1.12,146)
 def circle(self,x,y,r,c=None,ratio=1.,dots=0,lev=136,width=1):
  p=[(x+r*cos(t),y+ratio*r*sin(t)) for t in np.linspace(0,tau,49)]
  if c is not None:self.poly(p,c)
  self.stroke(p,lev,width,close=True)
  if dots:
   for i in range(dots):
    t=tau*(i+.5)/dots;self.rivet((x+.78*r*cos(t),y+.78*ratio*r*sin(t)),1.24,168)
 def patches(self,xx,yy):
  for a,b in zip(xx,xx[1:]):
   for v,w in zip(yy,yy[1:]):
    q=[(a,v),(b,v),(b,w),(a,w)]
    self.poly(q,self.rng.integers(122,132),'tone')
    self.poly(q,int(self.rough[0,0])+self.rng.integers(-9,10),'rough')
 def dash(self,x,y,l,h,c='814038',count=3):
  # abstract paint dashes only, not invented text
  for j in range(count):
   w=l*self.rng.uniform(.66,1.)
   self.poly(self.rectpath(x-l*.5+w*.5,y-j*h*1.85,w,h),c)
 def enamel(self,x,y,width,ex=(1,0),ey=(0,1)):
  """Original vector construction of the visible bar and star."""
  def pos(a,b):return (x+width*(a*ex[0]+b*ey[0]),y+width*(a*ex[1]+b*ey[1]))
  def mark(points,c):self.poly([pos(a,b) for a,b in points],c)
  red='B21715';gold='F8B238'
  for sign in (-1,1):
   for a,b,h,c in [(.122,.5,.083,gold),(.134,.489,.070,red)]:
    mark([(sign*(a+.095),h),(sign*b,h),(sign*b,-h),(sign*a,-h),(sign*a,-.014)],c)
  def star(r,c):
   p=[]
   for i in range(10):
    rad=r*(1. if i%2==0 else .397);ang=pi/2+i*pi/5
    p.append((rad*cos(ang),rad*sin(ang)))
   mark(p,c)
  star(.217,gold);star(.184,red)
  # 八一
  for ps in [[(-.052,.016),(-.041,.016),(-.044,-.006),(-.057,-.026),(-.067,-.021),(-.055,-.004)],
             [(-.034,.026),(-.022,.029),(-.016,.004),(-.002,-.015),(-.011,-.025),(-.024,-.006)],
             [(.004,-.004),(.064,.006),(.066,-.005),(.005,-.015)]]:mark(ps,gold)
 def shell(self):
  A=self.args['start'];B=self.args['end']
  self.rect=(A,-pi,B-A,tau)
  # Coordinates here are chart-space artwork, not a panel survey.
  if A<4:
   xx=[A,3.511,4.186,4.52,5.166,6.003,6.47,6.911,B]
   yy=[-pi,-2.711,-2.29,-1.556,-.89,-.492,0,.492,.89,1.556,2.29,2.711,pi]
  elif A<9:
   xx=[A,8.206,8.941,9.545,10.513,11.19,12.227,13.441,14.06,B]
   yy=[-pi,-2.77,-2.237,-1.696,-1.301,-.845,-.42,.42,.845,1.301,1.696,2.237,2.77,pi]
  else:
   xx=[A,15.191,15.994,16.503,16.92,17.43,18.036,B]
   yy=[-pi,-2.786,-2.17,-1.704,-1.104,-.675,-.274,.274,.675,1.104,1.704,2.17,2.786,pi]
  self.patches(xx,yy)
  for i,s in enumerate(xx):
   if i in (0,len(xx)-1):
    self.seam((s,-pi),(s,pi),181,2,6.3 if i==0 else -6.3,16);continue
   if A<4 and i in [3,5]:continue
   self.seam((s,-pi),(s,pi),139 if i%2 else 108,1,5.4 if i%3 else 0,18,i%4==0)
  for side in [-1,1]:
   def sy(t):return side*t
   z=([.49,.915,1.575,2.29,2.72] if A<4 else ([.414,.84,1.29,1.69,2.22,2.77] if A<10 else [.274,.67,1.10,1.71,2.17,2.786]))
   for j,t in enumerate(z):
    if A<4 and j==2:
     self.seam((3.055,sy(t)),(4.186,sy(t)),95)
     self.seam((6.47,sy(t)),(B,sy(t)),94)
    else:
     self.seam((A,sy(t)),(B,sy(t)),102 if j%2==0 else 78,1,(-5*side if j in (0,3,4) else 0),19)
   if A<4:
    self.panel(4.019,sy(1.286),.208,.231,.024,150,121,True)
    self.panel(4.634,sy(1.986),.743,.554,.032,128,130,True)
    self.panel(5.819,sy(1.58),1.178,1.16,.057,111,127,True)
    self.panel(6.709,sy(1.516),.281,.859,.019,151,124,True)
    self.line((4.39,sy(.646)),(6.39,sy(.646)),123)
    self.row((4.644,sy(.703)),(6.349,sy(.703)),16,1.32,159)
    self.seam((3.476,sy(1.591)),(3.61,sy(2.085)),139)
    for s,q,r in [(3.326,.55,.034),(4.046,1.286,.043),(4.811,1.977,.063),(5.318,2.413,.035),(6.737,2.388,.045)]:
     self.circle(s,sy(q),r,'95A1AB',1.36,5 if r>.04 else 0,154)
    self.panel(6.13,sy(.767),.179,.084,.02,158,114,False)
    self.poly(self.rectpath(6.138,sy(.77),.112,.026,.006),'576169')
    self.dash(5.201,sy(.831),.112,.006,'8F4D45',2);self.dash(6.148,sy(.866),.144,.006,'8F4D45',2)
    self.dash(4.027,sy(1.789),.077,.006,'596873',3)
    for x in (3.58,4.156,5.134,6.515,6.881):
     self.row((x,sy(.926)),(x,sy(2.27)),17,1.12,137)
    for i in range(5):
     self.rivet((3.67+i*.046,sy(2.725)),2.3,156)
   elif A<9:
    for x in [8.117,9.045,10.819,12.921,13.747]:
     self.panel(x,sy(.581),.298,.228,.031,139,122,True)
    for x in [10.091,11.725,13.185,14.26]:
     self.circle(x,sy(.608),.083,'A7B4BC',1,8,152)
     self.circle(x,sy(.608),.052,None,1,0,91)
    for x in [8.559,10.022,11.736,13.681]:
     self.panel(x,sy(2.48),.524,.369,.047,140,125,True)
    for base in [8.217,12.124,13.842]:
     for k in range(6):
      s=base+k*.057
      self.poly(self.rectpath(s,sy(2.937),.024,.106,.012),'3A454D')
      self.line((s+.012,sy(2.902)),(s+.012,sy(2.97)),184,1,'relief')
    for x in [8.688,9.341,10.333,11.928,12.564,13.384]:
     self.circle(x,sy(2.819),.031,'5E696D',1.06,0,181)
    self.panel(10.928,sy(2.973),.452,.25,.041,143,121,True)
    self.panel(13.02,sy(3.022),1.221,.176,.024,148,129,True)
   else:
    for x,w in [(14.855,.571),(15.57,.594),(16.743,.238),(17.735,.391),(18.338,.46)]:
     self.panel(x,sy(1.428),w,.362,.024,148,122 if x>17 else 126,True)
    for x,w in [(15.641,.354),(16.322,.272),(17.225,.304),(18.368,.323)]:
     self.panel(x,sy(.815),w,.258,.043,143,131,True)
    self.panel(16.004,sy(2.005),.731,.265,.044,155,120,True)
    for x in (15.347,16.77,17.829):self.circle(x,sy(2.503),.061,'818E95',1.2,7,159)
    for i in range(6):
     self.line((16.66+i*.051,sy(1.375)),(16.61+i*.051,sy(1.499)),179,2)
    self.seam((17.455,sy(.29)),(17.68,sy(.66)),101)
    self.seam((17.68,sy(.66)),(18.62,sy(.66)),101)
    for x in (17.44,17.99,18.59):self.row((x,-pi),(x,pi),14,1.21,152)
    for x in [15.02,16.223,17.793]:self.dash(x,sy(1.08),.113,.005,'6C7374',2)
  if A<4:
   self.panel(3.901,0,.37,.546,.021,178,121,True)
   self.poly(self.rectpath(3.901,0,.343,.506,.018),'264B39')
   self.poly(self.rectpath(3.901,0,.343,.506,.018),147,'rough')
   self.seam((5.19,pi-.45),(6.859,pi-.45),168,2)
   self.seam((5.19,-pi+.45),(6.859,-pi+.45),168,2)
  if A>12:
   # subdued warm/cold tonal drift toward tail band
   a=np.arange(self.w,dtype=np.float32)/(self.w-1)
   f=np.clip((a-.75)*4.,0,1)[None,:,None]
   self.rgb=arr8(self.rgb*(1-f*.37)+np.array([135,134,132],np.float32)*f*.37)
   self.metal=arr8(self.metal+f[:,:,0]*79)
