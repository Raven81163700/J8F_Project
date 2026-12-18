"""Ground pose. Cosmetic mesh parts, lines, recesses and hardware; no rig/kinematics."""
from geom import *
from airframe import skin,shell_z
from surfaces import elev
def tire(c,side,ref,nose=False):
 # tire and rim details use separate slots on a shared UV atlas
 R,W=(.263,.072) if nose else (.425,.136)
 c=V(c);d=Y*side;N=64
 name='Tyre.'+ref
 profile=[(-.68,.56),(-.85,.59),(-.938,.65),(-.988,.724),(-1.,.79),(-.964,.855),(-.894,.916),(-.78,.964),(-.636,.985)]
 treads=[(-.507,.992),(-.441,.994),(-.422,.976),(-.363,.978),(-.349,.996),(-.172,.999),(-.054,1.0),(-.037,.983),(.037,.983),(.054,1.),(.172,.999),(.349,.996),(.363,.978),(.422,.976),(.441,.994),(.507,.992)]
 prof=profile+treads+[(-p,q) for p,q in profile[::-1]]
 ang=seq(0,tau,N)
 pts=np.array([c+d*x*W+(np.cos(ang)[:,None]*X-np.sin(ang)[:,None]*Z*side)*r*R for x,r in prof])
 pts[:,:,2]=np.maximum(0,pts[:,:,2])
 # contact patch is clamped only where the uncompressed tyre crosses the ground
 grid(name,pts,'rubber',rule='tire',detail=1.35,data={'nose':nose})
 pivot(name,c)
 for f in [-1,1]:
  for ax,rad in [(1.002,.778),(.93,.659)]:
   ring(name,c+f*ax*W*d,d,R*rad,R*.005,'tread',52,5,detail=.44)
  # Valve, ring and a shallow recessed disc. Stud count = visual approximation.
  n='Rim.'+ref;axis=f*d;col='hub' if not nose or f==1 else 'smoke'
  profile=[(-.028,.545),(.55,.562),(.72,.582),(.77,.583),(.82,.569),(.82,.519),(.785,.49),(.652,.47),(.592,.414),(.618,.385),(.726,.349),(.73,.265),(.886,.245),(.914,.219),(.914,.14),(.888,.135)]
  a=lathe(n,c,axis,[(x*W,y*R) for x,y in profile],col,N=48,rule='rim',detail=1.23)
  cap(n,a[-1],col,axis,axes=(X,Z))
  ring(n,c+axis*W*.826,axis,R*.541,R*.011,'nickel',44,6)
  ring(n,c+axis*W*.75,axis,R*.324,R*.009,'hubdark',40,5)
  ring(n,c+axis*W*.617,axis,R*.445,R*.011,'hubdark',40,5)
  rod(n,c+axis*.9*W,c+axis*1.07*W,R*.177,'hubdark',28,R*.135,bevel=.004)
  bolt(n,c+axis*W*1.074,axis,.064*R,'metal',8)
  if not nose or f==1:
   for t in seq(0,tau,10 if not nose else 8)[:-1]:
    radial=X*cos(t)+Z*sin(t)
    pos=c+axis*.742*W+radial*R*.296
    bolt('Studs.'+ref,pos,axis,.022*R,'nickel')
    if not nose and f==1:
     p=c+axis*.614*W+radial*R*.421
     rod('Studs.'+ref,p,p+.004*axis,.013,'hubdark',10)
   v=c+axis*.667*W+(X*.6+Z*.8)*R*.437
   rod('Studs.'+ref,v,v+axis*.026,R*.016,'brass',10)
   rod('Studs.'+ref,v+axis*.022,v+axis*.032,R*.017,'dark',10)
 pivot('Rim.'+ref,c);pivot('Studs.'+ref,c)
def collar(n,origin,bands):
 for lo,hi,r,mat in bands:
  rod(n,V(origin)+lo*Z,V(origin)+hi*Z,r,mat,24,bevel=min(.004,(hi-lo)*.2))
def link(name,p,q,w,h,col):
 p=V(p);q=V(q);D=q-p
 ax=Y if abs(norm(D)[1])<.97 else Z
 slab(name,(p+q)*.5,D,np.cross(ax,D),np.linalg.norm(D)+w*.79,w,h,col,r=w*.399,n=3,bevel=min(h*.24,.004))
def knuckle(name,c,r,l,axis=Y,material='strut'):
 c=V(c);a=norm(V(axis));p=c-a*l*.5;q=c+a*l*.5
 rod(name,p,q,r,material,20,bevel=.003)
 for v,sign in [(p,-1),(q,1)]:
  rod(name,v-a*.001*sign,v+a*.004*sign,r*.678,'iron',16)
  bolt(name,v+a*.004*sign,a*sign,r*.454,'metal',6)
def door(name,c,U,Vv,w,h,th,mat='paint',recess='bay',short=False):
 U=norm(V(U));Vv=norm(V(Vv));axis=norm(np.cross(U,Vv));c=V(c)
 slab(name,c,U,Vv,w,h,th,mat,r=.014,bevel=.003,rule='door',detail=1.28)
 slab(name,c-axis*(.5*th+.002),U,Vv,w-.04,h-.04,.005,recess,r=.012,rule='inside',detail=1.10)
 n=2 if w<.58 else 4
 if short:n=1
 for k in range(n):
  p=c+U*(w-.068)*((k+.5)/n-.5)-axis*(.5*th+.006)
  slab(name,p,U,Vv,(w-.07)/n-.025,h-.074,.012,'well',r=min(.039,h*.24),bevel=.003,detail=.8)
  slab(name,p-.005*axis,U,Vv,(w-.07)/n-.043,h-.098,.008,'bay',r=min(.034,h*.185),bevel=.002,detail=.7)
 for k in [-1,1]:
  for i in [-1,1]:
   bolt(name,c+axis*(th*.5)+U*(w*.5-.027)*k+Vv*(h*.5-.022)*i,axis,.006,'nickel',8)
def forewell():
 # The opening shares the body loft's original coordinates.
 pts=joined(seq(3.055,7.58,math.ceil((7.58-3.055)/.079)),[5.19,6.859,5.72,6.49,5.16])
 xs=pts[(pts>=5.19)&(pts<=6.859)]
 phi=joined(seq(-pi,-.528,36),seq(.528,pi,36),[-pi+.437,pi-.437])
 phi=joined(np.where(phi<0,phi+tau,phi));phi=phi[np.abs(phi-pi)<.43701]
 name='Nose bay'
 for sign,lr in pair():
  r=skin(xs,sign*(pi-.437));s=r.copy();s[:,2]=1.828
  grid(name,[r,s],'bay',hint=-sign*Y,rule='well')
  a=skin(5.19 if sign<0 else 6.859,phi);b=a.copy();b[:,2]=1.828
  grid(name,[a,b],'well',hint=-sign*X)
  # Partially closed, narrow panels beside the strut.
  door('Fore door.'+lr,(5.975,sign*.399,1.443),X*sign,V((0,sign*.858,-.514)),1.494,.244,.023,'paint','strut')
  for i,x in enumerate([5.363,6.514]):
   rod('Fore door.'+lr,[x,sign*.288,1.537],[x,sign*.418,1.436],.014,'nickel',12)
   rod('Fore door.'+lr,[x-.042,sign*.305,1.516],[x+.042,sign*.305,1.516],.017,'metal',12)
  slab('Fore door.'+lr,(6.673,sign*.449,1.428),X,V((0,sign*.684,-.73)),.314,.165,.025,'smoke',r=.01)
  hose('Nose bay lines',[[5.251,.217*sign,1.719],[5.391,.259*sign,1.759],[6.63,.259*sign,1.759],[6.791,.216*sign,1.708]],.013,'metal',8,3)
 slab(name,(6.025,0,1.832),X,Y,1.681,.599,.028,'well',r=.012)
 for x in (5.25,5.52,6.381,6.705):
  slab(name,(x,0,1.792),Y,X,.539,.036,.061,'bay',r=.009,bevel=.004)
def nose():
 x=6.03;c=V((x,0,.253));tire(c,1,'Nose',True)
 n='Front leg';p=(x-.053,0,0)
 collar(n,p,[(.541,1.151,.047,'chrome'),(.544,.598,.065,'iron'),(.587,.634,.059,'nickel'),(.966,1.013,.069,'dark'),(.999,1.085,.084,'metal'),(1.071,1.649,.078,'strut'),(1.147,1.235,.098,'smoke'),(1.429,1.481,.103,'metal'),(1.51,1.72,.106,'strut')])
 knuckle(n,[x-.053,0,1.68],.082,.339)
 rod(n,[x,-.128,.253],[x,.128,.253],.044,'iron',22,bevel=.003)
 for side,lr in pair():
  a,b,d=[V(v) for v in [(x,.105*side,.26),(x-.052,.098*side,.52),(x-.053,.044*side,.583)]]
  link(n,a,b,.071,.034,'strut');link(n,b,d,.076,.048,'metal')
  bolt(n,a+side*Y*.023,side*Y,.027,'nickel')
  hose('Front leg · Lines',[[x-.104,.056*side,1.563],[x-.131,.087*side,1.172],[x-.157,.079*side,.941],[x-.145,.078*side,.782],[x-.081,.08*side,.604],[x-.081,.103*side,.434],[x-.025,.128*side,.283]],.0078,'dark',8,3)
 for i,z in enumerate([.619,.834,1.076]):
  q=[[x-.016,0,.619],[x+.165,0,.834],[x-.014,0,1.076]][i]
  knuckle('Front link pins',q,.032,.145)
  if i:
   for side,lr in pair():
    a=pr+side*Y*.046;b=V(q)+side*Y*.046
    link('Front torque link',a,b,.039,.024,'metal')
  pr=V(q)
 b=V((6.621,0,1.723));q=V((6.018,0,1.057));rod('Front brace',b,q,.032,'chrome',18)
 rod('Front brace',b,mix(b,q,.61),.045,'bay',18,bevel=.005)
 knuckle('Front brace',b,.059,.154)
 forewell()
def mainlegs(sign,lr):
 x=13.493;y=1.954*sign;center=V((x,y,.409))
 tire(center,sign,'Main.'+lr)
 y0=sign*2.181;n='Main leg.'+lr
 p=V((x-.024,y0,0));q=V((x,y0,.409))
 rod(n,(x,y+sign*.068,.409),(x,y0+.09*sign,.409),.069,'iron',24,bevel=.006)
 knuckle(n,q,.102,.196,material='bay')
 collar(n,p,[(.405,.664,.087,'bay'),(.50,.535,.102,'metal'),(.591,.638,.099,'darkpaint'),(.63,1.157,.069,'chrome'),(.691,.73,.074,'iron'),(.979,1.021,.084,'seal'),(1.008,1.119,.107,'strut'),(1.106,1.513,.091,'strut'),(1.231,1.296,.109,'bay'),(1.452,1.947,.106,'strut'),(1.643,1.683,.119,'metal'),(1.822,1.904,.121,'bay'),(1.906,2.108,.123,'metal')])
 knuckle(n,p+Z*2.039,.119,.352,X,material='strut')
 # parallel rods and collars; routing is decorative
 a=V((x-.155,y0-.014*sign,.63));b=a+1.291*Z
 rod(n,a,b,.031,'iron',16);rod(n,a+.129*Z,a+.415*Z,.038,'nickel',16)
 for h in (.613,1.075,1.619,1.877):
  slab(n,[x-.1,y0,h],X,Y,.203,.089,.035,'bay',r=.024,bevel=.005)
  bolt(n,[x-.165,y0+sign*.041,h],sign*Y,.012,'chrome')
 for i in [0,1]:
  dy=sign*(.046+i*.034)
  path=V([[x-.169,y0+dy,2.045],[x-.201,y0+dy,1.826],[x-.195,y0+dy,1.254],[x-.191,y0+dy,1.065],[x-.226-i*.034,y0+dy,.948],[x-.264-i*.034,y0+dy,.727],[x-.191-i*.034,y0+dy,.614],[x-.062,y0+dy,.485],[x-.012,y0-sign*.054,.468]])
  hose('Main flex.'+lr,path,.012 if i==0 else .008,'tread' if i==0 else 'iron',10,3)
  for v in [path[1],path[3]]:
   rod('Main flex.'+lr,v-.021*Z,v+.021*Z,.016,'nickel',8)
 # scissor silhouette
 nn='Scissors.'+lr
 points=[p+.058*X+.564*Z,p+.251*X+.804*Z,p+.064*X+1.073*Z]
 for i,c in enumerate(points):
  knuckle(nn,c,.043,.164,material='bay')
  if i:
   for sd in (-1,1):
    a=points[i-1]+sd*Y*.053;b=c+sd*Y*.053
    link(nn,a,b,.062,.024,'strut')
    link(nn,mix(a,b,.226)+sd*Y*.011,mix(a,b,.781)+sd*Y*.011,.026,.005,'darkpaint')
 # angled transverse support, exposed door leaf and short hinge arm
 nn='Cross brace.'+lr
 a=p+Z*1.751;b=V((12.713,sign*1.355,2.076));m=mix(a,b,.58)
 rod(nn,a,b,.036,'chrome',18)
 rod(nn,a,m,.052,'bay',20,bevel=.006)
 rod(nn,m-.026*norm(b-a),m+.019*norm(b-a),.061,'metal',16)
 knuckle(nn,b,.059,.173,material='bay')
 a=V((13.552,sign*2.327,1.305))
 # door normal faces outboard. Lower corner curls outward in the front view.
 door('Main door.'+lr,a,-X*sign,V((0,-sign*.046,1)),.391,1.047,.032,'paint','bay')
 c=V((13.552,sign*2.514,.656))
 door('Main door · Lip.'+lr,c,-X*sign,V((0,-sign*.78,.63)),.38,.414,.027,'paint','bay',short=True)
 for level in [1.123,1.703]:
  rod('Main door.'+lr,p+level*Z,[13.51,sign*(2.293-.046*(level-1.305)),level],.021,'metal',14)
 a=p+Z*.479;b=V((13.55,sign*2.49,.645))
 rod('Door stays.'+lr,a,b,.017,'nickel',14)
 for offset in (-.117,.117):
  rod('Door stays.'+lr,p+.582*Z+X*offset,b+X*offset,.011,'metal',10)
 # inboard half of bay door and catching highlights beneath the wing
 n='Inner door.'+lr
 door(n,(12.987,sign*1.347,1.803),X*sign,V((.0,.47*sign,-.88)),1.151,.54,.032,'paint','bay')
 for ix in (-1,1):
  rod(n,[12.987+ix*.389,sign*1.442,1.658],[12.987+ix*.376,sign*1.759,2.063],.014,'nickel',10)
 for xx in [12.427,12.625,12.931,13.826]:
  slab('Well crossmembers.'+lr,(xx,sign*1.701,elev(xx,2.19,1)-.057),Y,X,.898,.059,.041,'bay',r=.009,bevel=.004)
 for i in range(2):
  path=[[12.349,sign*(1.543+i*.039),2.108],[12.582,sign*(1.662+i*.048),2.114],[13.26,sign*(1.701+i*.039),2.07],[13.571,sign*(1.971+i*.039),2.061]]
  hose('Well plumbing.'+lr,path,.013,'iron' if i else 'nickel',10,3)
def build():
 use('Landing_Gear','Gear');nose()
 for side,lr in pair():mainlegs(side,lr)
