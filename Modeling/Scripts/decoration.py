"""Finish on wings, fin and detail charts. Markings are redrawn as filled paths."""
import math,cv2
from math import pi,sin,cos,tau
import numpy as np
from art import Surface,arr8,colmix,color
from settings import SURFACES
def wing(p):
 side=p.args['side'];top=p.args['face'];p.rect=p.args['rect']
 def front(y):return 9.46+1.703*(y-1.035)
 def yy(s):return 1.035+(s-9.46)/1.703
 def back(y):return float(np.interp(y,[1,3.26,3.28,4.41,4.67],[15.478,15.478,15.58,16.096,16.12]))
 x=[9.25,10.382,11.553,12.257,13.451,14.377,15.485,16.535]
 y=[.95,1.326,2.119,2.831,3.272,3.879,4.438,4.695]
 p.patches(x,y)
 for j,s in enumerate(x[1:-2]):
  v=yy(s)-.211
  if v>1.17:p.seam((s,1.05),(s,v),132 if j in [1,4] else 100,1,5.5 if j%2==0 else 0,17)
 for v in (1.292,2.114,2.83,3.277,3.881,4.43):
  mid=front(v)+.266
  if top<0 and v<2.41:
   p.seam((mid,v),(12.141,v),107)
   mid=14.025
  p.seam((mid,v),(back(v)-.024,v),108 if v<3.27 else 139,1,-4.6,19)
 for i,t in enumerate((.073,.31)):
  p.seam((front(1.011)+t,1.011),(front(4.68)+t,4.68),136 if i else 98,1,-5.3 if i else 0,14)
 p.seam((10.433,1.329),(11.516,2.04),161,1,5.,17)
 p.seam((11.516,2.04),(14.64,3.864),114,1,4,17)
 for i,v in enumerate((1.818,2.438,3.243,3.879,4.417)):
  p.seam((front(v)-.017,v),(front(v)+.325,v),143,1)
 p.seam((15.446,1.015),(15.446,3.266),214,2,7,14)
 p.seam((15.596,3.27),(16.108,4.42),204,2,5,14)
 p.seam((16.358,1),(16.358,4.67),133,1,-4.1)
 for v in [2.118,3.27,4.438]:p.seam((back(v)-.01,v),(16.49,v),213,2,6)
 for v in (1.38,2.069,2.195,3.183,3.48,4.181):
  x=back(v);p.panel(x+.022,v,.197,.052,.01,161,112,False)
  p.rivet((x+.076,v),1.54,157);p.rivet((x-.038,v),1.29,164)
 for v in [1.549,2.661,3.113]:
  x=front(v)+.489
  p.line((x-.11,v),(x+.11,v+.131),122)
 for x,v,r in [(11.086,1.568,.063),(12.83,2.599,.057),(13.77,2.799,.087),(14.793,3.45,.066),(15.826,4.249,.052)]:
  p.circle(x,v,r,'A6B1BA',1.,8,152)
  if r>.071:p.circle(x,v,r*.55,None,1,0,121)
 for x,v,w,h in [(10.89,1.194,.37,.11),(11.976,1.755,.311,.168),(13.856,2.489,.247,.139),(14.191,1.727,.204,.227),(15.036,3.688,.243,.115)]:
  p.panel(x,v,w,h,.033,128,126,True)
 if top>0:
  for i,v in enumerate((3.254,3.88)):
   a=front(v);b=15.653 if i==0 else 15.993
   p.seam((a+.025,v),(b,v),208,2,5.8,12,True)
   p.line((a+.092,v-.015),(b,v-.015),108,2,'wear')
  for s in (10.793,12.035,13.981):p.dash(s,1.459,.126,.009,'697780',2)
  p.poly([(front(3.99),3.99),(front(4.339),4.339),(front(4.339)+.078,4.339),(front(4.168)+.194,4.168),(front(3.99)+.09,3.99)],'305643')
  p.stroke([(front(3.99),3.99),(front(4.168)+.194,4.168),(front(4.339)+.078,4.339)],170)
 else:
  p.panel(13.072,1.804,1.875,1.386,.066,185,119,True,2)
  p.panel(14.622,2.951,.209,.146,.018,144,129)
  p.poly([(front(3.98),3.98),(front(4.284),4.284),(front(4.284)+.092,4.284),(front(4.145)+.122,4.145)],'345B48')
 # Keep lettering upright when looking at the respective surface with nose up.
 p.enamel(14.763,2.15,1.808,(0,side*top),(-1,0))
def fin(p):
 p.rect=p.args['rect'];side=p.args['side']
 def le(z):return 15.356+(z-3.404)*2.059
 def rear(z):return 19.698+.785*(z-3.04)
 def hinge(z):return 18.503+.815*(z-3.04)
 p.patches([14.61,15.856,16.756,17.81,18.343,19.623,20.327,21.57],[2.82,3.328,3.731,4.203,4.924,5.223,5.39,5.421])
 for i,z in enumerate((3.297,3.709,4.171,4.987,5.238,5.351)):
  p.seam((max(14.864,le(z)),z),(rear(z),z),142 if i!=3 else 113,1,5 if i!=1 else 0,16)
 for i,x in enumerate((15.856,16.756,17.81,18.343,19.598)):
  mx=(x-15.356)/2.059+3.387
  p.seam((x,3.118 if x<18.5 else 4.39),(x,min(5.322,mx)),119,1,4.5,18)
 for d in [.068,.276,.406]:
  p.seam((le(3.392)+d,3.392),(le(5.323)+d,5.323),127,1,5 if d==.276 else 0,16)
 p.poly([(le(3.414)-.08,3.414),(le(4.986)-.072,4.986),(le(4.986)+.181,4.986),(le(3.414)+.185,3.414)],'28543C')
 p.seam((le(3.414)+.177,3.414),(le(4.986)+.177,4.986),141)
 p.seam((hinge(3.523),3.523),(hinge(5.365),5.365),222,2,6,17,True)
 p.stroke([(18.863,3.314),(18.847,3.377),(18.861,3.452),(hinge(3.523),3.523)],201,2)
 p.seam((rear(3.324)-.069,3.324),(rear(5.357)-.069,5.357),164,1,4)
 for z in [3.69,4.53,5.18]:
  x=hinge(z)
  p.panel(x,z,.145,.13,.018,163,119,True)
 for z in [3.542,3.783,4.026,4.276,4.76,5.011]:
  p.seam((hinge(z)+.034,z),(rear(z)-.065,z),87)
 p.panel(16.333,3.472,.286,.143,.017,133,118,True)
 p.panel(18.636,4.802,.293,.18,.024,120,124,True)
 for x in (19.748,20.174,20.664,21.178):p.circle(x,5.295,.032,None,.79,0,165)
 p.dash(18.67,3.484,.137,.008,'6B777D',2)
 p.enamel(18.155,4.055,1.747,(-side,0),(0,1))
def tail(p):
 p.rect=p.args['rect']
 p.patches([16.935,17.938,18.587,19.471,20.202,20.74,21.54],[.97,1.375,2.147,2.989,3.171])
 def f(y):return 16.955+1.604*(y-.99)
 def a(y):return 19.785+.785*(y-.99)
 for y in [1.182,1.457,2.147,2.977]:p.seam((f(y),y),(a(y),y),121,1,5 if y<1.3 or y>2.9 else 0,17)
 for off in (.104,.328):p.seam((f(.99)+off,.99),(f(3.17)+off,3.17),140,1,-5 if off>.15 else 0,15)
 for off in (.055,.42):p.seam((a(.99)-off,.99),(a(3.17)-off,3.17),127,1,-4.4)
 for x in [18.51,19.643,20.435]:
  p.seam((x, max(1.08,.99+(x-19.785)/.785)),(x,.99+(x-16.955)/1.604),103,1)
 p.panel(18.88,1.686,.251,.121,.024,148,122)
 p.circle(19.907,2.378,.051,None,1,5,123)
def fairings(p):
 kind=p.kind
 if kind=='cowl':
  # UV follows circumference then length of the intake shell.
  p.rect=(0,7.545,1,5.975)
  p.patches([0,.231,.313,.58,.78,.93,1],[7.53,7.879,8.283,8.664,9.25,9.813,10.69,11.793,12.369,13.55])
  for i,s in enumerate([7.588,7.787,8.213,8.619,9.303,9.646,10.421,11.30,12.185,13.079]):
   p.seam((0,s),(1,s),151 if i<3 else 106,1,6 if i not in (2,6) else 0,18,i==1)
  for u in [.015,.099,.169,.22,.315,.504,.714,.819,.858,.936,.99]:
   p.seam((u,7.559),(u,13.52),101 if u>.84 else 86,1,5 if u in [.858,.22,.99] else 0,17)
  for t,x in [(.862,8.19),(.908,9.016),(.83,9.815),(.11,8.551),(.943,10.674),(.966,8.384)]:
   p.panel(t,x,.06,.37,.012,153,126,False)
  for v in np.linspace(.06,.965,38):
   p.rivet((v,7.65),1.42,153)
  p.seam((.751,9.07),(.882,9.554),127,1,3.6)
  for u,s,c in [(.97,8.489,'7D4440'),(.853,8.382,'56616A')]:
   p.line((u,s-.061),(u,s+.061),c,2,'rgb')
   p.line((u+.005,s-.041),(u+.005,s+.054),c,1,'rgb')
  p.row((.884,7.695),(.884,9.201),14,.91,127)
 elif kind=='dorsal':
  for x in (.016,.064,.097,.164,.287,.376,.502,.694,.872,.954):
   p.seam((x*p.W,0),(x*p.W,p.H),138,1,4,15)
  for y in (.085,.236,.68,.916):
   p.seam((0,y*p.H),(p.W,y*p.H),112,1,4,16)
  for x in (.21,.377,.609,.809):
   p.panel(x*p.W,.5*p.H,.316,.18,.027,143,124,True)
 elif kind=='tunnel':
  fade=np.linspace(0,1,p.h)[:,None,None]**.65
  p.rgb=arr8(p.rgb*(.75-.69*fade))
 elif kind=='radome':
  for v in [.087,.255,.409,.59,.745,.91]:
   p.seam((.096*p.W,p.H*v),(p.W,p.H*v),53,1)
  p.seam((p.W*.986,0),(p.W*.986,p.H),155,1)
  p.row((p.W*.956,0),(p.W*.956,p.H),16,.83,94)
  p.rough[:]=84
 elif kind=='plate':
  p.rect=(0,0,1,1)
  # UV projection of the hand-shaped plate; recover the source plane for graphic lines.
  p.rough[:]=127
  def plate(x,z):return (.4438643*x-.4409322*z-1.8224596,-.4556465*x-.4581469*z+4.9451096)
  for j,x in enumerate([6.963,7.284,7.366,7.481]):
   p.seam(plate(x,1.649),plate(x,2.929),132 if j in [1,2] else 91,1,4.9 if j!=1 else 0,13)
  for z in [1.734,2.824]:p.row(plate(6.939,z),plate(7.522,z),14,.97,134)
  for x in np.linspace(7.384,7.457,6):p.row(plate(x,1.778),plate(x,2.783),6.9,.71,136)
  for z in [1.838,2.068,2.269,2.502,2.734]:
   p.line(plate(7.37,z),plate(7.497,z),106,2)
 elif kind=='fillet':
  if p.W>p.H:p.seam((0,p.H*.801),(p.W,p.H*.801),98,1,5,18)
  else:p.seam((p.W*.812,0),(p.W*.812,p.H),89,1,5,19)
 elif kind=='lip':
  p.line((0,p.H*.66),(p.W,p.H*.66),76)
def smaller(p):
 w,h=p.W,p.H;rule=p.kind
 if rule in ('door','access','inside'):
  if min(p.w,p.h)<16:return
  p.panel(w*.5,h*.5,w*.92,h*.855,min(w,h)*.079,104,125,True)
  if max(w,h)>.62:
   for v in [.22,.78]:
    p.row((v*w,.106*h),(v*w,h*.894),11,1,116)
   p.panel(w*.425,h*.484,w*.357,h*.67,min(w,h)*.062,83,122,False)
 elif rule=='tire':
  for y in [.079,.111,.163,.834,.888,.922]:p.line((0,y*h),(w,y*h),136,1)
  p.rough[:]=201
 elif rule=='fabric':
  p.rect=(0,0,1,1)
  if min(p.w,p.h)>17:
   for y in [.066,.934]:
    p.row((.03,y),(.97,y),4,.67,122)
    for x in np.arange(.05,.947,5/p.w):
     p.line((x,y),(x+2.8/p.w,y),155,1,'tone')
   for x in [.043,.957]:p.line((x,.05),(x,.95),88)
 elif rule=='dial_face':
  # Decorative tick marks only. No numbers, units or operational indications.
  p.rect=(0,0,1,1)
  for j in range(32):
   t=j*tau/32.
   def radial(r):return (.5+r*cos(t),.5+r*sin(t))
   p.line(radial(.311 if j%4==0 else .364),radial(.412),'C6D0C6' if j%4==0 else '8E9BA0',2 if j%4==0 else 1,'rgb')
  p.circle(.5,.5,.065,'B5B6A4',lev=39)
  p.circle(.5,.5,.034,'24333B',lev=24)
 elif rule=='canrail':
  p.row((0,.62*h),(w,.62*h),26,.99,151)
 elif rule=='canarch':
  for s in [.148,.847]:p.row((w*s,0),(w*s,h),21,.88,132)
 elif rule=='petal':
  for x in (.044,.183,.809,.947):p.seam((w*x,0),(w*x,h),146,1)
  p.line((0,h*.186),(w,h*.186),93,1)
  for x in (.262,.738):p.rivet((w*x,h*.243),1.44,196)
 elif rule=='shroud':
  if h>w and w>.035:
   for i in range(7):
    y=(i+.5)/7*h
    p.seam((0,y),(w,y),134,1,4,11)
   for t in [.084,.91]:p.seam((w*t,0),(w*t,h),144,1,4,11)
 elif rule in ('casing','throat'):
  for k in range(24):
   p.seam((w*k/24.,0),(w*k/24.,h),163,1)
  for v in (.122,.357,.544,.629,.839):
   p.seam((0,h*v),(w,h*v),113,1,5,11)
 elif rule=='well':
  if w>.31:p.seam((.013*w,.137*h),(.978*w,.137*h),91)
 elif rule=='display':
  p.rgb[:]=color('112427')
  p.panel(.5*w,.5*h,.92*w,.934*h,.003,72,122,False)
def draw(c):
 p=Surface(c)
 if p.kind=='shell':p.shell()
 elif p.kind=='wing':wing(p)
 elif p.kind=='fin':fin(p)
 elif p.kind=='tailplane':tail(p)
 elif p.kind in ['dorsal','plate','lip','fillet','cowl','radome','tunnel']:fairings(p)
 elif p.kind:smaller(p)
 return p
