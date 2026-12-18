"""Run in external Python 3.10+ with NumPy, OpenCV. No reference image needed."""
from geom import *
import airframe,surfaces,aft,undercarriage,cabin,trim,unwrap
def build():
 for mod in (airframe,surfaces,aft,undercarriage,cabin,trim):
  mod.build()
 finalize()
 lo,hi=bounds()
 assert np.allclose(lo,[0,-SPAN/2,0],atol=1e-5) and np.allclose(hi,[LENGTH,SPAN/2,HEIGHT],atol=1e-5)
 for p in parts.values():
  assert len(set(tuple(sorted(f[0])) for f in p['faces']))==len(p['faces']),p['name']
 unwrap.run();emit()
if __name__=='__main__':build()
