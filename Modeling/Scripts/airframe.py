"""Primary lofts. Shape control points are artistic estimates, not measurements."""
from geom import *
# axial, half width, crown, keel, section power
SHELL=[
 [1.13,.026,2.192,2.140,2.0],[1.23,.065,2.230,2.104,2.0],[1.65,.255,2.428,1.922,2.0],
 [2.18,.417,2.608,1.771,2.0],[2.70,.505,2.705,1.691,2.0],[3.055,.538,2.753,1.662,2.0],
 [3.45,.572,2.816,1.609,2.0],[4.18,.624,2.921,1.54,2.0],[4.55,.644,2.974,1.522,2.0],
 [5.16,.664,3.028,1.50,2.0],[5.72,.677,3.048,1.484,2.0],[6.49,.686,3.056,1.47,2.0],
 [7.06,.691,3.066,1.456,2.02],[7.62,.696,3.066,1.449,2.04],[8.23,.738,3.065,1.438,2.1],
 [8.96,.871,3.067,1.432,2.16],[9.54,.984,3.068,1.435,2.23],[10.25,1.05,3.066,1.438,2.37],
 [11.48,1.088,3.058,1.452,2.58],[12.78,1.092,3.039,1.474,2.62],[14.6,1.092,3.012,1.505,2.66],
 [15.9,1.086,2.995,1.531,2.65],[16.88,1.083,2.98,1.567,2.62],[17.68,1.082,2.963,1.616,2.57],
 [18.1,1.081,2.954,1.672,2.54],[18.45,1.083,2.94,1.739,2.49],[18.63,1.083,2.932,1.759,2.46]]
def skin(s,theta,pad=0):
 s,t=np.broadcast_arrays(s,theta)
 w,h,l,n=np.moveaxis(sample(SHELL,s),-1,0)
 return np.stack((s,(w+pad)*signpow(np.sin(t),2/n),.5*(h+l)+(.5*(h-l)+pad)*signpow(np.cos(t),2/n)),axis=-1)
def shell_z(s,y=0,under=False):
 w,h,l,n=sample(SHELL,s)
 f=max(0,1-abs(y/w)**n)**(1/n)
 return (h+l)/2+(-1 if under else 1)*(h-l)*.5*f
def shell_y(s,z):
 w,h,l,n=sample(SHELL,s);return w*max(0,1-abs((2*z-h-l)/(h-l))**n)**(1/n)
def shell_normal(s,t):
 v=skin(s+.0002,t)-skin(s-.0002,t)
 if np.linalg.norm(v)<1e-6:v=X
 return norm(np.cross(v,skin(s,t+.0002)-skin(s,t-.0002)))
FRONT=4.48;REAR=6.44;CUT=.528
def rim_z(x):return float(skin(x,CUT)[2])
def rim_y(x):return float(skin(x,CUT)[1])
def body():
 use('Nose','Body')
 name='Nose · Graphite'
 a=seq(1.13,3.055,36);b=seq(-pi,pi,80)
 s,t=np.meshgrid(a,b);uv=np.stack(((s-a[0])/(a[-1]-a[0]),.5+t/tau),axis=-1)
 grid(name,skin(s,t),'cone',uv=uv,rule='radome',detail=1.1)
 cap(name,skin(a[0],b),'cone',-X,axes=(Y,Z));cap(name,skin(a[-1],b),'cone',X,axes=(Y,Z))
 for l,q,r,t,m in [(0,.49,.008,.011,'nickel'),(.49,.69,.011,.014,'metal'),(.69,1.08,.014,.022,'nickel'),(1.08,1.17,.022,.035,'iron')]:
  p=rod('Nose · Filament',(l,0,2.166),(q,0,2.166),r,m,20,t,caps=False)
  if l==0:cap('Nose · Filament',p[0],m,-X,axes=(Y,Z))
  if q==1.17:cap('Nose · Filament',p[-1],m,X,axes=(Y,Z))
 use('Fuselage','Body')
 # A single UV strip per longitudinal section, lower seam, actual cockpit void.
 angles=joined(seq(-pi,-CUT,36),seq(-CUT,CUT,20),seq(CUT,pi,36),[-pi+.437,pi-.437])
 for i,(n,u,v,dx) in enumerate([('Forebody',3.055,7.58,.079),('Centre',7.58,14.52,.121),('Aftbody',14.52,18.63,.092)]):
  a=joined(seq(u,v,math.ceil((v-u)/dx)),[l[0] for l in SHELL if u<l[0]<v],([FRONT,REAR,5.19,6.859] if i==0 else []))
  s,t=np.meshgrid(a,angles);pts=skin(s,t)
  mids=(s[1:,1:]+s[:-1,:-1])*.5;mt=(t[1:,1:]+t[:-1,:-1])*.5
  mask=~((mids>FRONT)&(mids<REAR)&(np.abs(mt)<CUT-1e-6))
  mask&=~((mids>5.19)&(mids<6.859)&(np.abs(mt)>pi-.437))
  uv=np.stack(((s-u)/(v-u),t/tau+.5),axis=-1)
  grid(n,pts,'paint',uv=uv,mask=mask,rule='shell',data={'start':u,'end':v},detail=1.1)
  if i==0:
   cap(n,pts[:,0],'paint',-X,axes=(Y,Z),detail=.35)
   coaming(a[(a>=FRONT)&(a<=REAR)],angles[np.abs(angles)<=CUT+1.e-6])
   use('Fuselage','Body')
  if i==2:cap(n,pts[:,-1],'inner',X,axes=(Y,Z),detail=.55)
 # spine: skirt meets the body along two tangent rails
 use('Fuselage','Fairing')
 a=joined(seq(6.33,9.10,23),seq(9.1,15.8,38))
 b=seq(-pi/2,pi/2,30);pr=[[6.33,.386,3.413],[6.68,.394,3.414],[7.18,.375,3.37],[8,.302,3.318],[9.6,.227,3.272],[12.9,.21,3.233],[14.6,.22,3.212],[15.8,.245,3.18]]
 w,h=sample(pr,a).T
 low=np.array([shell_z(s,u)-.013 for s,u in zip(a,w)])
 s,v=np.meshgrid(a,b)
 pts=np.stack((s,w[None,:]*np.sin(v),low[None,:]+(h-low)[None,:]*np.clip(np.cos(v),0,1)**1.19),axis=-1)
 grid('Dorsal spine',pts,'spine',hint=Z,rule='dorsal',uv=np.stack(((s-a[0])/(a[-1]-a[0]),v/pi+.5),-1))
 cap('Dorsal spine',pts[:,0],'rubber',-X,axes=(Y,Z));cap('Dorsal spine',pts[:,-1],'spine',X,axes=(Y,Z))
def coaming(xs,ts):
 use('Cockpit','Cabin')
 front=skin(xs[0],ts);back=skin(xs[-1],ts)
 p=np.vstack((front[:-1],skin(xs[:-1],ts[-1]),back[:0:-1],skin(xs[::-1],ts[0])))
 center=V([(FRONT+REAR)*.5,0,2.54])
 # Flare the base of the insert just enough to contain both side consoles.
 A=p.copy();A[:,2]=2.36;A[:,1]*=1.086;A[:,0]=center[0]+(A[:,0]-center[0])*.94
 grid('Cockpit · Tub',[A,p],'panel',hint=-X)
 cap('Cockpit · Tub',A,'dark',Z,axes=(X,Y),fan=True)
 for side,lr in pair():
  pts=skin(xs,side*CUT)
  hose('Sill.'+lr,pts[4:-2]-Z*.018,.019,'seal',10,1)
def canprofile(s):
 t=sample([[4.275,.073,2.945],[4.395,.272,2.989],[4.61,.344,3.106],[4.95,.37,3.294],[5.187,.39,3.418],[5.36,.40,3.448],[5.78,.409,3.464],[6.05,.403,3.458],[6.35,.392,3.425],[6.46,.387,3.414]],s)
 base=sample([[4.275,2.919],[4.395,2.885],[4.61,2.858],[5.187,2.887],[5.36,2.902],[6.46,2.933]],s)[...,0]
 return t[...,0],t[...,1],base
def canopy_pt(s,a,pad=0):
 s,a=np.broadcast_arrays(s,a);w,h,b=canprofile(s)
 return np.stack((s,(w+pad)*np.sin(a),b+(h-b+pad)*np.cos(a)),axis=-1)
def canopy():
 for name,a,b,n in [('Windshield',4.275,5.228,22),('Canopy',5.228,6.438,30)]:
  use('Canopy','Glass')
  u=seq(a,b,n);v=seq(-pi/2,pi/2,42)
  s,t=np.meshgrid(u,v)
  for pad in [0,-.010]:
   grid(name+' · Glazing',canopy_pt(s,t,pad),'glass',flip=pad<0,detail=1.)
  for k in [0,-1]:
   p1=canopy_pt(s[:,k],t[:,k],0);p2=canopy_pt(s[:,k],t[:,k],-.01)
   grid(name+' · Glazing',[p1,p2],'glass',hint=X if k==-1 else -X)
  for k in [0,-1]:
   grid(name+' · Glazing',[canopy_pt(s[k],t[k],0),canopy_pt(s[k],t[k],-.01)],'glass',hint=-Z)
  use('Canopy','Trim')
  for side,lr in pair():
   s,t=np.meshgrid(u,side*seq(1.38,1.66,5))
   grid(name+' · Rail.'+lr,canopy_pt(s,t,.014),'paint',hint=Y*side,rule='canrail')
   hose(name+' · Gasket.'+lr,canopy_pt(u[2:-1] if a==4.275 else u[:-1],side*1.385,.011),.009,'seal',8,1)
   p=canopy_pt(u,side*1.66,.014)
   q=p.copy();q[:,1]*=.90;q[:,2]-=.008
   grid(name+' · Rail.'+lr,[p,q],'smoke',hint=-Z)
  pivot(name+' · Glazing',(b,0,2.92))
 for k,(s0,w,tilt) in enumerate([(4.352,.102,0),(5.233,.123,.112),(6.366,.120,-.05)]):
  name=('Windshield · Foot','Windshield · Arch','Canopy · Aft bow')[k]
  uu,vv=np.meshgrid(seq(-w/2,w/2,6),seq(-pi/2,pi/2,52))
  ss=uu+s0+(1-np.cos(vv))*tilt
  pts=canopy_pt(ss,vv,.019-.005*(uu/(w/2))**4)
  grid(name,pts,'paint',hint=Z,rule='canarch')
  for j in (0,-1):
   p=pts[:,j]
   # The gasket ends under the lower frame, not below it on the skin.
   hose(name+' · Rubber',p[3:-3],.007,'seal',8,1)
   grid(name,[p,canopy_pt(ss[:,j],vv[:,j],-.029)],'darkpaint',hint=X*(1 if j==-1 else -1))
  grid(name,canopy_pt(ss,vv,-.03),'dark',hint=-Z)
 for side,lr in pair():
  s=seq(4.376,5.223,30);t=side*sample([[4.376,.94],[4.50,.636],[4.73,.528],[5.12,.492],[5.223,.5]],s)[:,0]
  hose('Windshield · Post.'+lr,canopy_pt(s,t,.004),.024,'paint',12,1)
  hose('Windshield · Liner.'+lr,canopy_pt(s[1:],t[1:]-side*.062,.005),.007,'seal',8,1)
 # small opaque apron joins the glass to the upper forebody
 for side,lr in pair():
  u=seq(4.275,4.77,21);a=canopy_pt(u,side*1.53,.015)
  b=a.copy();b[:,1]+=side*.096;b[:,2]=[shell_z(x,y)-.003 for x,y,z in b]
  grid('Windshield · Apron.'+lr,[a,b],'paint',hint=Z)
# Each duct is a set of rounded rectangular loops. Positive side is reflected for port.
DUCT=[
 [7.545,.772,1.242,1.668,2.902,.124],
 [7.65,.770,1.253,1.662,2.912,.133],
 [7.99,.755,1.267,1.653,2.927,.152],
 [8.56,.703,1.265,1.64,2.938,.177],
 [9.28,.615,1.224,1.644,2.93,.197],
 [10.25,.566,1.150,1.654,2.913,.245],
 [11.45,.548,1.075,1.691,2.866,.26],
 [12.74,.553,.99,1.724,2.805,.212],
 [13.52,.564,.929,1.753,2.738,.178]]
def ductloop(side,row,inset=0,shift=0,n=8):
 x,l,r,a,b,rad=row
 q=rounded(r-l-2*inset,b-a-2*inset,rad-inset,n);q=np.vstack((q,q[0]))
 return np.stack((np.full(len(q),x+shift),side*((r+l)/2+q[:,0]),(a+b)/2+q[:,1]),axis=1)
def ductwall(x):
 return sample(DUCT,x)[...,1]
def intakes():
 for side,lr in pair():
  use('Air_Intakes','Fairing')
  s=joined(seq(7.545,8.56,18),seq(8.56,10.25,16),seq(10.25,13.52,20))
  loops=np.array([ductloop(side,row) for row in np.column_stack((s,sample(DUCT,s)))])
  t=np.linspace(0,1,loops.shape[1]);r=np.linalg.norm(np.diff(loops[2],axis=0),axis=1)
  t=np.r_[0,r.cumsum()/r.sum()]
  uv=np.stack(np.meshgrid(t,(s-s[0])/(s[-1]-s[0])),-1)
  grid('Intake · Cowl.'+lr,loops,'paint',flip=side<0,uv=uv,rule='cowl',data={'side':side},detail=1.24)
  cap('Intake · Cowl.'+lr,loops[-1],'smoke',X,axes=(Y,Z),detail=.5)
  # lip turns inward, inner liner deliberately terminates in shadow
  lip=[ductloop(side,DUCT[0],v,ds) for ds,v in [(0,0),(-.018,.003),(-.029,.011),(-.033,.021),(-.032,.031),(-.024,.042),(-.01,.05),(.018,.055)]]
  grid('Intake · Rolled rim.'+lr,lip,'pale',flip=side>0,rule='lip',detail=1.5)
  rings=[lip[-1]]+[ductloop(side,DUCT[0],m,dx) for dx,m in [(.09,.056),(.34,.064),(.72,.079),(.97,.088)]]
  grid('Intake · Liner.'+lr,rings,'well',flip=side>0,rule='tunnel',detail=.75)
  cap('Intake · Liner.'+lr,rings[-1],'void',-X,axes=(Y,Z))
  # Standoff, softly stepped forward edge, and narrow metal trim
  q=[(6.92,1.745),(6.92,2.794),(6.947,2.86),(7.366,2.902),(7.52,2.941),(7.93,2.907),(7.988,1.64),(7.507,1.63),(7.409,1.67),(6.96,1.689)]
  h=np.asarray([[x,side*(.713+(x-6.92)*.034),z] for x,z in q])
  contour('Intake · Splitter.'+lr,h,Y,.043,'paint',rim='smoke',rule='plate',detail=1.44)
  hose('Intake · Splitter.'+lr,h[:3]+Y*side*.017,.014,'smoke',8,1)
  for z in (1.92,2.263,2.615):
   slab('Intake · Spacers.'+lr,(7.82,side*.754,z),X,Y,.425,.105,.014,'darkpaint',r=.006)
  for z in (1.846,2.267,2.66):
   slab('Intake · Liner.'+lr,(7.79,side*.865,z),X,Y,.304,.116,.012,'iron')
  # dark inset on the outer wall
  def window(x,z,w,h,pad,th,mat):
   u=np.array(rounded(w,h,.011,3))+[x,z]
   a=np.array([[a0,side*(ductwall(a0)+pad),a1] for a0,a1 in u])
   solid('Intake · Side recess.'+lr,a,a+Y*side*th,mat)
  window(8.985,2.278,.257,.397,.001,.005,'smoke')
  window(8.985,2.278,.219,.358,.006,.004,'dark')
  window(8.968,2.278,.164,.331,.010,.002,'black')
  window(9.059,2.278,.031,.331,.010,.005,'seam')
def build():
 body();canopy();intakes()
