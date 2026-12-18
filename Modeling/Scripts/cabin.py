"""Interpretive cockpit insert. Intentionally generic instruments and static controls.
No functional system layout is represented.
"""
from geom import *
def belt(name,path,width,col):
 a=V(path);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 a=sample(np.column_stack((t,a)),seq(0,t[-1],32))
 # A lap strap takes its width across the seat, the shoulder webbing
 # across the backrest. Avoid edge-on paper strips on the lap.
 transverse=X if col=='cord' else Y
 l=a[:,None,:]+np.linspace(-width*.5,width*.5,5)[None,:,None]*transverse
 if col=='cord':l[:,1:-1,2]+=.0018
 else:l[:,1:-1,0]-=.002
 grid(name,l,col,hint=-X+Z,rule='fabric',detail=1.3)
 for h in [0,-1]:hose(name,l[:,h],.0015,'hook',5,1,False)
def seat():
 name='Seat · Shell'
 slab(name,(5.789,0,2.474),X,Y,.522,.465,.143,'seat',r=.048,bevel=.012)
 u=norm(V((.152,0,1)))
 slab(name,(6.013,0,2.829),Y,u,.47,.83,.086,'seat',r=.07,bevel=.012)
 for sign,lr in pair():
  y=.218*sign
  q=[(5.542,y,2.468),(5.512,y,2.565),(5.564,y,2.614),(5.874,y,2.646),(5.998,y,3.035),(6.116,y,3.137),(6.061,y,2.469)]
  contour('Seat · Side rails.'+lr,q,Y,.026,'console')
  for x,z in [(5.575,2.562),(5.805,2.534),(5.996,2.879),(6.064,3.058)]:
   bolt(name,[x,sign*.237,z],sign*Y,.014,'nickel',8)
  rod('Seat · Side rails.'+lr,(6.042,y*.873,2.41),(6.197,y*.873,3.209),.026,'metal',16)
  rod('Seat · Side rails.'+lr,(6.124,y*.873,2.805),(6.213,y*.873,3.232),.033,'iron',16)
  rod('Seat · Side rails.'+lr,(6.189,y*.873,3.125),(6.22,y*.873,3.258),.022,'nickel',16)
  hose('Seat · Side rails.'+lr,[(5.625,y,2.601),(5.555,y,2.635),(5.576,y,2.684),(5.676,y,2.679),(5.724,y,2.616)],.011,'hook',8,3)
 n='Seat · Cushions'
 slab(n,(5.76,0,2.564),X,Y,.465,.416,.109,'cushion',r=.054,n=5,bevel=.032,rule='fabric')
 for j in range(5):
  z=2.639+j*.097
  slab(n,(5.86+.15*(z-2.6),0,z),Y,u,.365-.008*j,.107,.119,'cloth',r=.039,n=5,bevel=.026,rule='fabric')
 for sign,lr in pair():
  slab(n,(5.909,.182*sign,2.868),Y,u,.056,.485,.137,'cushion',r=.026,n=4,bevel=.015,rule='fabric')
 n='Seat · Headrest'
 slab(n,(6.086,0,3.206),Y,u,.343,.255,.176,'dark',r=.052,n=4,bevel=.021)
 slab(n,(5.985,0,3.229),Y,u,.285,.184,.088,'seat',r=.048,n=5,bevel=.021,rule='fabric')
 slab(n,(5.998,0,3.309),Y,u,.265,.024,.089,'cushion',r=.011,bevel=.006)
 for sign,lr in pair():
  slab(n,(6.024,sign*.172,3.214),X,Z,.141,.195,.042,'seat',r=.023,n=4,bevel=.01)
  slab(n,(5.959,sign*.165,3.217),X,Z,.065,.138,.053,'hook',r=.016,n=3,bevel=.009)
  slab(n,(6.049,sign*.196,3.228),X,Z,.062,.047,.004,'cloth',r=.003)
  bolt(n,[6.055,sign*.197,3.283],sign*Y,.011,'nickel',8)
  w='Harness.'+lr
  belt(w,[(6.05,sign*.109,3.136),(5.908,sign*.112,3.099),(5.854,sign*.119,3.042),(5.789,sign*.124,2.772),(5.735,sign*.099,2.657),(5.679,sign*.065,2.628),(5.648,sign*.02,2.626)],.051,'belt')
  slab(w,(5.787,sign*.124,2.852),Y,u,.062,.057,.009,'buck',r=.008,bevel=.003)
  slab(w,(5.782,sign*.124,2.852),Y,u,.046,.023,.008,'cloth',r=.003)
  belt(w,[(5.694,sign*.225,2.585),(5.681,sign*.153,2.646),(5.664,sign*.093,2.638),(5.648,sign*.016,2.633)],.038,'cord')
 rod('Harness · Clasp',(5.654,0,2.619),(5.654,0,2.646),.038,'buck',20,bevel=.004)
 rod('Harness · Clasp',(5.654,0,2.645),(5.654,0,2.655),.027,'metal',18,bevel=.003)
 slab('Harness · Clasp',(5.654,0,2.656),X,Y,.014,.04,.006,'dark',r=.003)
def fascia():
 # Generic unlit dials without legends or real-world data.
 name='Instrument hood'
 slab(name,(4.821,0,2.813),X,Y,.46,.551,.255,'console',r=.053,bevel=.022)
 hood=np.array([[[4.587+u*.542,y,2.932+.116*max(0,sin((y+.294)*pi/.588))**.66+.022*u] for y in seq(-.294,.294,32)] for u in seq(0,1,9)])
 grid(name,hood,'dark',hint=Z,rule='fabric')
 grid(name,hood-Z*.015,'seal',hint=-Z)
 hose(name,hood[-1],.012,'seal',8,1)
 slab('Dashboard',(5.049,0,2.798),Y,Z,.538,.39,.04,'console',r=.038,bevel=.007)
 slab('Dashboard',(5.072,0,2.849),Y,Z,.526,.28,.017,'face',r=.025,bevel=.005)
 for i,y in enumerate([-.182,.182]):
  n='Dark display.'+str(i+1);z=2.857
  slab(n,(5.086,y,z),Y,Z,.143,.161,.025,'seat',r=.009,bevel=.005)
  slab(n,(5.099,y,z),Y,Z,.116,.117,.006,'screen',r=.006,bevel=.002,rule='display')
  for k in [-1,0,1]:
   slab(n,(5.105,y+.032*k,z-.068),Y,Z,.015,.009,.011,'darkpaint',r=.002)
  for k in [-1,1]:bolt(n,(5.099,y+.061*k,z+.072),X,.003,'nickel')
 for j in range(2):
  for i in range(3):
   p=V([5.081,(i-1)*.066,2.815+.08*j]);n='Gauge bezels';r=.029
   rod(n,p,p+X*.016,r,'darkpaint',24,bevel=.003)
   rod(n,p+X*.015,p+X*.019,r*.869,'face',24,rule='dial')
   ring(n,p+X*.019,X,r*.904,.0026,'iron',24,5)
   a=(i+2*j)*1.32
   rod(n,p+X*.019,p+X*.019+(Y*cos(a)+Z*sin(a))*.019,.0012,'mark',6)
 for i,y in enumerate(np.linspace(-.19,.19,9)):
  n='Lower fascia'
  p=V([5.072,y,2.72])
  rod(n,p,p+X*.016,.013,'dark',12,bevel=.002)
  rod(n,p+X*.014,p+X*.024,.008,'buck' if i%3==0 else 'metal',10)
 # lower pedal silhouettes
 for sign,lr in pair():
  n='Footrest.'+lr
  slab(n,(5.033,sign*.117,2.482),Y,norm(V([-.38,0,1])),.132,.146,.028,'iron',r=.015,bevel=.005)
  for i in range(4):
   z=2.444+i*.028
   slab(n,(5.048-(z-2.482)*.38,sign*.117,z),Y,Z,.107,.008,.008,'seal',r=.002)
  rod(n,(4.955,sign*.117,2.394),(5.022,sign*.117,2.478),.016,'metal',12)
def lining():
 for sign,lr in pair():
  # retain a readable break between the ledge and the sill
  n='Side console.'+lr
  slab(n,(5.593,sign*.264,2.585),X,Y,1.052,.121,.24,'console',r=.021,bevel=.012)
  for i in range(3):
   x=5.261+i*.284
   slab(n,(x,sign*.264,2.712),X,Y,.265,.109,.018,'panel',r=.009,bevel=.003)
   for j in range(5):
    rod(n,(x-.099+.047*j,sign*.277,2.72),(x-.099+.047*j,sign*.277,2.738),.012,'seat' if (i+j)%3 else 'metal',10)
    slab(n,(x-.099+.047*j,sign*.234,2.725),X,Y,.017,.022,.009,'buck' if j%2 else 'dark',r=.003,n=1)
  hose('Cabin · Cables.'+lr,[(5.042,sign*.247,2.783),(5.361,sign*.298,2.795),(5.685,sign*.304,2.783),(5.824,sign*.296,2.879),(6.118,sign*.28,2.995)],.009,'tread',9,3)
  slab('Cabin · Sill.'+lr,(5.493,sign*.313,2.886),X,Y,1.774,.054,.039,'panel',r=.017,bevel=.005)
  for x in np.linspace(4.713,6.305,8):
   bolt('Cabin · Sill.'+lr,[x,sign*.311,2.905],Z,.006,'alloy',8)
  # internal canopy hoops
  from airframe import canopy_pt
  for x in [5.265,6.354]:
   pts=canopy_pt(x,sign*seq(.008,1.56,19),-.038)
   hose('Cabin · Inner bows',pts,.011,'dark',9,1)
  slab('Rear deck',(6.293,sign*.134,2.994),X,Y,.258,.252,.089,'panel',r=.022,bevel=.011)
  for i in range(3):slab('Rear deck',(6.295+i*.029,sign*.137,3.043),X,Y,.012,.17,.011,'seal',r=.004)
 n='Control column'
 rod(n,(5.391,0,2.373),(5.369,0,2.594),.024,'metal',18)
 for i in range(5):
  rod(n,(5.391,0,2.39+i*.018),(5.391,0,2.405+i*.018),.066-i*.007,'seal',18,bevel=.004)
 hose(n,[(5.369,0,2.58),(5.382,0,2.632),(5.433,0,2.709),(5.424,0,2.758)],.025,'tread',14,3)
 slab(n,(5.424,0,2.761),Y,Z,.086,.062,.065,'dark',r=.017,bevel=.011)
 rod(n,(5.453,-.017,2.773),(5.461,-.017,2.773),.011,'red',14)
def build():
 use('Cockpit','Cabin');seat();fascia();lining()
