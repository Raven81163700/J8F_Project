"""Wing and tail surface families, with separate trailing surfaces and local pivots."""
from geom import *
from airframe import shell_z,shell_y
def lead(y):return 9.46+1.703*(y-1.035)
def trail(y):return 16.484-.045*(y-1.035)/3.635
def hinge(y):
 return np.interp(y,[.95,3.265,3.275,4.389,4.67],[15.478,15.478,15.583,16.096,16.118])
def elev(s,y,top=1):
 u=sat((s-lead(y))/(trail(y)-lead(y)))
 f=sat((y-1.035)/3.635)
 z=2.196-.262*f+(1-f)*.018*np.sin(pi*u)
 # Lens profile with a fine rounded nose and a narrow blunt edge
 t=.263*(1-f)**1.15+.039
 shape=(np.sqrt(np.maximum(u,0))*(1-u)*2.6)**.884
 return z+top*(.0013+.5*t*shape+.004*(u**3))
def airfoil(name,side,yy,st,en,F,chartpair,uvbox,mat='wing',edge='smoke',n=24,endcaps=(True,True),close=(True,True)):
 yy=np.asarray(yy);a=np.asarray(st(yy));b=np.asarray(en(yy))
 u=(1-np.cos(seq(0,pi,n)))*.5
 xx=a[:,None]+(b-a)[:,None]*u
 if name.startswith('Mainplane'):
  # Align the topology with the four sides of the opening. Outboard, fade
  # these extra stations back into the standard cosine progression.
  t=smooth((yy-2.459)/.57)
  x1=mix(np.maximum(12.175,a+.073*(b-a)),xx[:,11],t)
  x2=mix(np.maximum(13.975,a+.57*(b-a)),xx[:,23],t)
  x2=np.minimum(x2,b-.025)
  for lo,hi,s0,s1 in [(0,11,a,x1),(11,23,x1,x2),(23,n,x2,b)]:
   xx[:,lo:hi+1]=s0[:,None]+(s1-s0)[:,None]*((u[lo:hi+1]-u[lo])/(u[hi]-u[lo]))
 y=np.broadcast_to(yy[:,None],xx.shape)
 p,q,w,h=uvbox;uv=np.stack(((xx-p)/w,(y-q)/h),-1)
 bands=[]
 for j,top in enumerate((1,-1)):
  zz=F(xx,y,top)
  pts=np.stack((xx,y*side,zz),axis=-1)
  mask=None
  if name.startswith('Mainplane') and top<0:
   # Insert actual inboard bay by selecting full quads and returning their rim.
   xm=(xx[1:,1:]+xx[:-1,:-1])*.5;ym=(y[1:,1:]+y[:-1,:-1])*.5
   mask=~((xm>12.175)&(xm<13.975)&(ym>1.15)&(ym<2.459))
   cut_well(pts,mask,side)
  grid(name,pts,mat,hint=Z*top,uv=uv,cid=chartpair[j],mask=mask)
  bands.append(pts)
 up,dn=bands
 for i,d,c in ((0,-1,0),(-1,1,1)):
  if endcaps[c]:
   grid(name,[dn[i],up[i]],edge,hint=Y*d*side,detail=.65)
  if close[c]:
   grid(name,np.stack((dn[:,i],up[:,i]),axis=1),edge if d>0 else mat,hint=d*X,detail=.65)
 return up,dn
def cut_well(a,mask,side):
 name='Wing well.'+('L' if side<0 else 'R')
 # Create boundary walls around the opening in the lower surface.
 b=a.copy();b[:,:,2]=elev(b[:,:,0],np.abs(b[:,:,1]),1)-.021
 grid(name,b,'well',hint=-Z,mask=~mask,rule='well',detail=.77)
 center=V([13.09,side*1.81,2.07])
 for i,j in zip(*np.where(~mask)):
  for di,dj,ix in [(0,-1,[(i,j),(i+1,j)]),(0,1,[(i,j+1),(i+1,j+1)]),(-1,0,[(i,j),(i,j+1)]),(1,0,[(i+1,j),(i+1,j+1)])]:
   if mask[i+di,j+dj]:
    u=[a[t] for t in ix];v=[b[t] for t in ix]
    grid(name,[u,v],'bay',hint=center-V(u[0]),detail=.5)
def wings():
 for sign,lr in pair():
  group='Left_Wing' if sign<0 else 'Right_Wing'
  use(group,'Flight')
  uvbox=(9.26,.95,7.26,3.72)
  main='Mainplane.'+lr
  uv=[chart(main,'wing',uvbox[2:],'wing',data={'side':sign,'face':f,'rect':uvbox}) for f in [1,-1]]
  Ys=[1.0,2.118,3.27,4.438,4.67]
  y0=joined(*[seq(a,b,n) for a,b,n in zip(Ys,Ys[1:],[12,12,16,5])],[1.15,2.459,3.265,3.275,4.389])
  airfoil(main,sign,y0,lead,lambda y:hinge(y)-.006,elev,uv,uvbox,n=36)
  # Discrete trailing panels, separated by narrow shadow gaps.
  for k,(a,b) in enumerate(zip(Ys,Ys[1:])):
   use('Control_Surfaces' if k!=3 else group,'Flight')
   name=['Flap · Inboard','Flap · Outboard','Aileron','Tip · Aft'][k]+'.'+lr
   ya=a+.006 if k>0 else a;yb=b-.006 if k!=3 else b
   ys=seq(ya,yb,12 if k<3 else 4)
   airfoil(name,sign,ys,lambda y:hinge(y)+.006,trail,elev,uv,uvbox,n=10,edge='darkpaint')
   pivot(name,(float(hinge(ya)),sign*ya,float(elev(hinge(ya),ya,0))))
  use(group,'Trim')
  # Planform ridges visible in the published overhead and trailing views
  for i,(y,h,end) in enumerate(((3.254,.118,15.653),(3.88,.109,15.993))):
   start=lead(y)+.026;ss=seq(start,end,19);z=elev(ss,y)
   m=np.minimum(1,np.minimum((ss-start)/.235,(end-ss)/.104)).clip(0,1)
   hts=h*(.15+.85*np.sin(.5*pi*m))*(1-.32*(ss-start)/(end-start))
   p=np.column_stack((ss,ss*0+sign*y,z-.009));q=p.copy();q[:,2]+=hts+.009
   name='Fence %02d.'%(i+1)+lr
   for k in [-1,1]:
    grid(name,[p+k*Y*.008,q+k*Y*.008],'paint',hint=k*Y)
   grid(name,[q-Y*.008,q+Y*.008],'pale',hint=Z)
   for j in (0,-1):cap(name,[p[j]-Y*.008,p[j]+Y*.008,q[j]+Y*.008,q[j]-Y*.008],'paint',X*(-1 if j==0 else 1))
  # Wing root fillet loft with smooth, near-tangent falloff
  use(group,'Fairing')
  for f in (1,-1):
   L=seq(9.395,16.30,50);R=seq(0,1,10)
   rings=[]
   for x in L:
    factor=float(smooth((x-9.395)/1.15)*smooth((16.3-x)/.8))
    yh=1.063+.19*max(0,(11.8-x)/2.41)
    rim=yh+.23*factor
    z0=elev(x,rim,f)-f*.003
    row=[]
    for t in R:
     y=mix(rim,yh-.079,t);z=z0+f*(.178*factor*(t**2.75))
     row.append([x,y*sign,z])
    rings.append(row)
   grid('Root fillet.'+lr,rings,'wing',hint=f*Z,rule='fillet',detail=.94)
  # Tip end cap and lamp
  use('External_Markers','Trim')
  y=4.638;z=elev(16.21,y,0)
  oval('Tip lens.'+lr,(16.259,y*sign,z),(.076,.032,.026),'lampred' if sign<0 else 'lampteal',20,10)
  use('Surface_Details','Trim')
  for i,y in enumerate([1.35,2.08,3.17,3.49,4.20]):
   x=hinge(y);z=elev(x,y,1)
   slab('Wing fairings.'+lr,(x,sign*y,z+.002),X,Y,.153 if i<3 else .106,.042,.021,'smoke',r=.019,n=3,bevel=.005)
  # Narrow wingtip termination, kept within stated span.
  rod('Tip edge.'+lr,(15.741,sign*4.653,1.936),(16.478,sign*4.653,1.93),.017,'smoke',16,r2=.012)
def hpfront(y):return 16.955+1.604*(y-.99)
def hprear(y):return 19.785+.785*(y-.99)
def hpelev(s,y,side):
 f=sat((y-.99)/2.17);u=sat((s-hpfront(y))/(hprear(y)-hpfront(y)))
 return 2.152-f*.148+side*(.002+(.094-.069*f)*np.sin(pi*u)**.73+.003*u)
def htail():
 for sign,lr in pair():
  use('Horizontal_Tail','Tail')
  box=(16.94,.99,4.57,2.17);name='Stabilator.'+lr
  ch=[chart(name,'wing',box[2:],'tailplane',data={'side':sign,'face':f,'rect':box}) for f in [1,-1]]
  airfoil(name,sign,seq(.99,3.16,26),hpfront,hprear,hpelev,ch,box,n=24)
  pivot(name,(18.55,sign*1.064,2.152))
  rod('Stabilator · Edge.'+lr,(20.325,sign*3.151,2.006),(21.504,sign*3.151,2.005),.018,'smoke',16,.012)
  use('Horizontal_Tail','Trim')
  rod('Stabilator · Root.'+lr,(18.51,sign*.919,2.154),(18.51,sign*1.183,2.154),.135,'darkpaint',32,bevel=.012)
  oval('Stabilator · Collar.'+lr,(18.50,sign*1.054,2.144),(.74,.098,.131),'smoke',32,16)
def finfront(z):
 return np.interp(z,[2.87,3.14,3.275,3.336,3.404,5.318,5.41],[14.83,14.963,15.027,15.062,15.356,19.296,19.42])
def finrear(z):return 19.698+.785*(z-3.04)
def rhinge(z):return 18.503+.815*(z-3.04)+.255*sat((3.53-z)/.21)**2
def finwidth(x,z):
 t=sat((x-finfront(z))/(finrear(z)-finfront(z)))
 f=sat((z-3)/2.41)
 return .008+(.156-.115*f)*np.sin(pi*t**.79)**.69+.009*t
def vtail():
 use('Vertical_Tail','Tail')
 box=(14.8,2.87,6.72,2.54)
 ids={side:chart('Fin','wing',box[2:],'fin',detail=1.11,data={'side':side,'rect':box}) for side in [-1,1]}
 for k,(name,z0,z1) in enumerate([('Fin',2.87,5.365),('Rudder',3.315,5.365),('Fin · Cap',5.365,5.41),('Fin · Root',2.87,3.302)]):
  use('Control_Surfaces' if k==1 else 'Vertical_Tail','Tail')
  z=joined(seq(z0,z1,[42,29,3,8][k]),[v for v in [3.14,3.275,3.302,3.315,3.336,3.404,3.53,5.318] if z0<v<z1])
  u=(1-np.cos(seq(0,pi,[32,12,32,12][k])))*.5
  a=finfront(z) if k in (0,2) else rhinge(z)+.007
  b=rhinge(z)-.007 if k==0 else (np.interp(z,[5.365,5.41],[21.52,21.448]) if k==2 else np.minimum(21.52,finrear(z)))
  x=a[:,None]+(b-a)[:,None]*u
  Zs=np.broadcast_to(z[:,None],x.shape)
  w=finwidth(x,Zs)
  uv=np.stack(((x-box[0])/box[2],(Zs-box[1])/box[3]),axis=-1)
  faces=[]
  for side,lr in pair():
   pts=np.stack((x,w*side,Zs),axis=-1);grid(name,pts,'wing',uv=uv,hint=side*Y,cid=ids[side]);faces.append(pts)
  A,B=faces
  for j,d in ((0,-1),(-1,1)):
   if not (k==2 and j==0) and not (k in (0,1) and j==-1):
    grid(name,[A[j],B[j]],'smoke',hint=Z*d,detail=.55)
   grid(name,[A[:,j],B[:,j]],'darkpaint' if (k==1 and j==0) or (k==0 and j==-1) else 'paint',hint=X*d,detail=.7)
  if k==1:pivot(name,(float(rhinge(3.33)),0,3.33))
 use('Vertical_Tail','Trim')
 for z in [3.685,4.53,5.179]:
  x=rhinge(z)
  rod('Rudder · Hinges',(x-.036,0,z-.042),(x+.036,0,z+.042),float(finwidth(x,z)+.009),'darkpaint',16,bevel=.005)
 # Tapered dorsal tail fairing.
 d=np.array([[15.02,.012,3.112],[15.45,.161,3.082],[16.46,.218,3.043],[18.78,.201,2.998],[19.36,.149,2.995],[19.66,.099,2.995],[19.828,.043,3.006]])
 a=seq(15.02,19.828,48);r,z=sample(d,a).T
 t=seq(0,tau,32);s,v=np.meshgrid(a,t)
 pts=np.stack((s,r[None,:]*np.sin(v),z[None,:]+r[None,:]*np.cos(v)),axis=-1)
 grid('Fin · Lower fairing',pts,'spine',rule='fillet')
 cap('Fin · Lower fairing',pts[:,-1],'darkpaint',X,axes=(Y,Z))
 use('External_Markers','Trim')
 oval('Tail lens',(19.831,0,3.006),(.039,.038,.038),'light',16,8)
 for side,lr in pair():
  for z,x in [(5.298,19.812),(5.305,21.177)]:
   y=finwidth(x,z)
   oval('Tail cap points.'+lr,(x,side*y,z),(.061,.02,.028),'metal',12,6)
def ventral():
 use('Fuselage','Tail')
 c=np.array([[15.51,0,1.516],[15.46,.284,1.44],[16.28,1.04,1.36],[17.46,1.038,1.395],[18.91,.367,1.66],[18.97,.1,1.74],[18.34,.013,1.681]])
 contour('Lower fin · Folded',c,Z,.062,'smoke',rim='darkpaint',rule='lowerfin')
 rod('Lower fin · Root',(15.44,0,1.52),(18.96,0,1.745),.069,'smoke',24,.041)
def build():
 wings();htail();vtail();ventral()
