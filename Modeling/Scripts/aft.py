"""Sculpted tail surround and purely visual dark recesses. No functional internals."""
from geom import *
from airframe import skin
LAST=18.63
def shellend():
 use('Engine_Exterior','Hotmetal')
 for side,lr in pair():
  # Ease the single body loft into two scalloped rims.
  ph=seq(0,pi,64)
  src=skin(LAST,side*ph)
  th=ph-pi/2
  terminal=th*1.19+.31*np.sin(th*2)
  y=(.514+.536*np.cos(terminal));y-=y[0]*np.exp(-np.minimum(ph,pi-ph)*6.5)
  y=np.maximum(y,0)
  z=2.325-.535*np.sin(terminal)
  z+=.109*np.exp(-ph*5.2)-.028*np.exp(-(pi-ph)*4.)
  end=np.column_stack((19.17+.28*np.maximum(np.cos(ph),0)**7-.16*np.maximum(-np.cos(ph),0)**3-.117*np.sin(ph)**3,side*y,z))
  def sec(t,thick=0):
   fillet=t*t*(2-t)
   a=mix(src,end,fillet)
   a[:,0]=mix(src[:,0],end[:,0],t)
   a[:,1]+=side*np.sin(ph)*.012*np.sin(t*pi)
   a[:,2]+=np.cos(ph)*.017*np.sin(t*pi)
   a[:,1]-=side*thick*np.sin(ph);a[:,2]-=thick*np.cos(ph)
   return a
  # correct the central valley using a continuous transition.
  for j,(start,finish,mat) in enumerate([(0,.26,'belly'),(.26,.81,'heated'),(.81,1.,'iron')]):
   p=[sec(t) for t in seq(start,finish,7)]
   grid('Shroud %d.'%(j+1)+lr,np.swapaxes(p,0,1),mat,flip=side<0,rule='shroud',detail=1.08,data={'layer':j})
  p=sec(1.);q=sec(1.,.021);q[:,0]-=.004
  grid('Shroud · Return.'+lr,[p,q],'iron',hint=X)
  grid('Shroud · Return.'+lr,[q,sec(.4,.047)],'inner',hint=-side*Y)
  # Edge following the body and a dark gasket at the seam
  a=skin(18.600,side*ph,.0035);b=skin(18.616,side*ph,.0035)
  grid('Shroud · Band.'+lr,[a,b],'nickel',hint=side*Y)
  # Swept side cutbacks and paired fairings. Kept separate from nozzles.
  v=[(18.71,2.53),(19.059,2.509),(19.256,2.223),(19.505,1.887),(19.489,1.806),(18.987,1.899),(18.72,2.002)]
  pts=[[x,side*(1.062-.235*max(0,2.285-z)-.048*(x-18.71)),z] for x,z in v]
  contour('Shroud · Cheek.'+lr,pts,Y,.023,'blueiron',rim='metal',rule='shroud',detail=1.18)
 # Upper and lower web, visible between the two dark openings.
 for sign in [-1,1]:
  u=2.325
  spaces=[(.036,.013),(.14,.025),(.234,.066),(.328,.12),(.422,.224),(.485,.274)]
  p=[]
  for dz,w in spaces:
   z=u+sign*dz
   a=19.504-.37*dz
   p.append([(a-.065,-w,z),(a-.021,-w*.68,z),(a,0,z),(a-.021,w*.68,z),(a-.065,w,z)])
  grid('Aft bridge',p,'heated' if sign==1 else 'iron',hint=X,rule='shroud')
  for side,lr in pair():
   edge=[q[0 if side<0 else -1] for q in p]
   hose('Aft bridge',edge,.009,'nickel',8,1)
  q=np.array([[19.525,0,u+sign*.108],[19.436,-.144,u+sign*.388],[19.417,.144,u+sign*.388]])
  q[:,0]=[19.504-.37*abs(z-u)+.008 for x,y,z in q]
  contour('Aft bridge · Shadow',q,X,.009,'inner')
 rod('Aft bridge',(19.12,0,2.325),(19.512,0,2.325),.046,'iron',20,.033)
def exhaust(side,lr):
 use('Engine_Exterior','Hotmetal')
 center=V((18.65,side*.523,2.326))
 def radial(d,a,r):return center+X*d+r*(Y*cos(a)+Z*sin(a))
 # Dark inner face, concentric liner and staggered metal facets
 name='Outlet · Liner.'+lr
 lathe(name,center,X,[(0,.434),(.06,.433),(.31,.449),(.553,.435),(.7,.411)],'carbon',72,flip=True,rule='throat',detail=.77)
 cap(name,ringpoints(center+X*.002,X,.436,72),'void',X,axes=(Y,Z),rule='baffle')
 for j,(d,r) in enumerate([(.099,.433),(.21,.44),(.372,.44),(.563,.428)]):
  ring(name,center+X*d,X,r,.008,'inner' if j!=3 else 'iron',64,6,detail=.48)
 N=24;phi=tau/N
 # appearance counts only, no implication for real parts
 for j in range(N):
  a=phi*j+.021
  p=[radial(d,a,r) for d,r in [(.059,.425),(.364,.43),(.64,.412)]]
  hose(name,p,.0051,'inner',5,1,False)
 lathe('Outlet · Sleeve.'+lr,center,X,[(.004,.526),(.276,.508),(.416,.49),(.693,.432),(.724,.427),(.728,.415),(.702,.408)],'iron',96,rule='casing')
 ring('Outlet · Bead.'+lr,center+X*.342,X,.505,.008,'nickel',72,6)
 ring('Outlet · Bead.'+lr,center+X*.72,X,.425,.005,'metal',72,6)
 colors=('blueiron','heated','iron','burnt','heated','blueiron','heated','iron')
 for j in range(N):
  a=phi*j
  rows=[(.336,.508),(.35,.512),(.377,.51),(.44,.493),(.64,.459),(.719,.441),(.73,.436)]
  ar=seq(-.48,.48,6);da=.0035*(j%3-1)
  pp=[]
  for i,(d,r) in enumerate(rows):
   pp.append([radial(d+da-(.009 if i==6 and abs(t)>.34 else 0),a+phi*t,r+(.004 if .12<abs(t)<.38 else 0)) for t in ar])
  n='Outlet · Plates.'+lr
  grid(n,pp,colors[j%8],rule='petal',detail=1.12,data={'j':j})
  grid(n,[pp[-1],[radial(.724+da,a+phi*t,.421) for t in ar]],'metal',hint=X,detail=.6)
  for k in [0,-1]:
   edge=V(pp)[:,k];line=edge.copy()
   line[:,1:]=center[1:]+(line[:,1:]-center[1:])*.973
   grid(n,[edge,line],'iron',flip=k!=0,detail=.6)
  if j%2==0:
   pos=radial(.411,a,.501)
   bolt('Outlet · Buttons.'+lr,pos,Y*cos(a)+Z*sin(a),.009,'nickel',8)
  p=[radial(d,a+phi*.5,r) for d,r in [(.346,.511),(.47,.493),(.66,.453),(.713,.439)]]
  hose('Outlet · Ribs.'+lr,p,.0053,'iron',5,1,False)
def build():
 shellend()
 for side,lr in pair():exhaust(side,lr)
