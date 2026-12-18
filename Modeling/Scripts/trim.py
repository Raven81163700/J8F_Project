"""Small visible forms, inferred as shallow relief, never as internal mechanisms."""
from geom import *
from airframe import skin,shell_normal,shell_z,ductwall,canopy_pt
from surfaces import elev,finwidth
def tile(n,x,a,w,h,m,dp=.006,border=None,rad=.021,detail=1.,rule=''):
 p=skin(x,a)
 coeff=np.linalg.norm(skin(x,a+.01)-skin(x,a-.01))/.02
 length=max(.22,min(1.33,coeff))
 q=rounded(w,h,rad,4)
 s=x+q[:,0];t=a+q[:,1]/length
 ring1=skin(s,t,.0001);ring2=skin(s,t,dp)
 # The top uses a concentric rounded patch to continue the curvature.
 grid(n,[np.vstack((ring1,ring1[0])),np.vstack((ring2,ring2[0]))],border or 'seam',detail=detail*.76)
 rows=seq(-.5,.5,12);tt=seq(-.5,.5,9)
 ss,th=np.meshgrid(x+rows*w,a+tt*h/length)
 z=rad
 if z>0:
  dx=np.maximum(0,np.abs(ss-x)-w/2+z)
  limit=np.sqrt(np.maximum(0,z*z-dx*dx))+h/2-z
  th=a+(th-a)*limit/(h*.5)
 grid(n,skin(ss,th,dp),m,hint=shell_normal(x,a),detail=detail,rule=rule)
def exterior():
 use('Antennas','Trim')
 for n,x,height,r,base,col in [('Dorsal blade · Forward',7.985,.292,.126,3.309,'darkpaint'),('Dorsal blade · Rear',12.71,.249,.152,3.205,'pale')]:
  c=[(x-.54*r,0,base),(x-.39*r,0,base+height-.006),(x+.38*r,0,base+height),(x+.53*r,0,base+.024)]
  contour(n,c,Y,.023,col,rim=col)
  slab(n,(x,0,base+.014),X,Y,r*1.46,.079,.039,'smoke',r=.031,n=5,bevel=.007)
 name='Dorsal light'
 rod(name,(8.633,0,3.269),(8.633,0,3.331),.069,'iron',24,.062,bevel=.005)
 oval(name,(8.633,0,3.337),(.066,.059,.051),'lampred',20,10)
 use('Surface_Details','Trim')
 for side,lr in pair():
  # low-relief fairing at the trailing edge of the intake shell.
  s=seq(10.347,11.457,25)
  path=np.stack((s,ductwall(s)*side,2.497+.032*(s-10.347)),axis=1)
  r=np.sin(seq(.017,pi-.02,25))**.712
  t=seq(-pi/2,pi/2,12)
  pts=np.array([p+np.cos(t)[:,None]*Y*side*rr*.069+np.sin(t)[:,None]*Z*.079*rr-Y*side*.009 for p,rr in zip(path,r)])
  grid('Flank blister.'+lr,pts,'paint',hint=Y*side,detail=1.02)
  # fine surface nibs confined to a few photographed discontinuities
  for j,(s,a) in enumerate([(3.768,.058),(4.043,.15)]):
   p=skin(s,side*a,.004)
   oval('Nose top fittings.'+lr,p,(.044 if j else .061,.018 if j else .028,.024 if j else .038),'smoke' if j else 'metal',12,7)
  n='Cockpit · Outer details.'+lr
  for i,s in enumerate([4.714,5.033,5.376,5.975,6.261]):
   p=canopy_pt(s,side*1.525,.019)
   bolt(n,p,side*Y,.0066,'metal',8)
  hose(n,canopy_pt(seq(5.302,6.311,13),side*1.633,.015),.0044,'smoke',7,1)
  # narrow raised hatch and seam on the rear shell
  tile('Tail cover.'+lr,17.75,side*1.197,.461,.168,'smoke',.012,'iron',.033,rule='access')
  tile('Tail cover.'+lr,17.738,side*1.197,.372,.11,'paint',.021,'darkpaint',.027,rule='access')
  tile('Tail cover.'+lr,16.786,side*1.789,.198,.085,'darkpaint',.007,'seam',.024,rule='access')
  # A few raised panels below the fuselage. Tiny remaining points are in the normal map.
  for j,(s,a,w,h) in enumerate([(6.873,2.373,.263,.179),(7.456,2.823,.431,.141),(12.944,2.802,.484,.267),(14.762,2.683,.269,.198),(15.894,2.414,.591,.196)]):
   tile('Belly raised panels.'+lr,s,side*a,w,h,'smoke' if j==1 else 'paint',.007,'seam',.022,rule='access')
  # Sparse relief on the visible side plates
  x=7.306;y=side*(.713+(x-6.92)*.034+.022)
  for z in np.linspace(1.733,2.824,12):bolt('Plate studs.'+lr,[x,y,z],side*Y,.005,'metal',8)
  for s in (8.832,9.137):
   for z in (2.084,2.28,2.476):
    bolt('Plate studs.'+lr,[s,side*(ductwall(s)+.001),z],side*Y,.005,'metal',8)
  # slim fairing strip near fin foot
  for z in (3.247,):
   x=18.804;w=float(finwidth(x,z))
   oval('Tail foot.'+lr,(x,side*(w+.006),z),(.211,.041,.026),'smoke',14,6)
 # rings at the visible joint and warm tip
 use('Nose','Trim')
 a=seq(-pi,pi,96)
 p=skin(3.045,a,.0024);q=skin(3.06,a,.0024)
 grid('Nose · Joint',np.stack((p,q),axis=1),'iron',hint=Z)
 for s,r,w in [(1.147,.034,.042),(.711,.016,.041),(.476,.013,.017)]:
  rod('Nose · Couplings',(s-w*.5,0,2.166),(s+w*.5,0,2.166),r,'metal',18)
def build():exterior()
