import json,gzip,collections,sys
from pathlib import Path
import numpy as np,shapely as sh
from settings import CACHE as P
db=json.load(gzip.open(P/'mesh.json.gz'));ch=db['charts']
f=collections.defaultdict(list); g=collections.defaultdict(list)
for p in db['parts']:
 for ids,uv,j in p['faces']:
  f[j].append(sh.Polygon(uv))
  g[j].append(p['name'])
print('Patches',len(f),flush=True)
over=collections.defaultdict(list);invalid=[]
for j,a in f.items():
 if len(a)==1:
  if not a[0].is_valid:invalid.append((j,ch[j]['name']))
  continue
 aa=np.asarray(a)
 ok=sh.is_valid(aa)
 if not np.all(ok):
  invalid.append((j,ch[j]['name']));aa=sh.make_valid(aa)
 i,k=sh.STRtree(aa).query(aa)
 mask=i<k;i=i[mask];k=k[mask]
 # Check positive-area intersection, exclude edge sharing.
 r=sh.relate_pattern(aa[i],aa[k],"2********")
 if np.any(r):
  i=i[r];k=k[r]
  area=sh.area(sh.intersection(aa[i],aa[k]))
  for l in np.nonzero(area>1.e-11)[0]:over[j].append((g[j][i[l]],int(i[l]),int(k[l]),float(area[l])))
print('Invalid',invalid[:20],'len',len(invalid),flush=True)
print('Overlap',[(j,len(v),v[:1]) for j,v in over.items()][:24],flush=True)
out={'atlas_count':len(set(c['sheet'] for c in ch)),'packed_regions':len(ch),'faces':sum(map(len,f.values())),'invalid':invalid,'overlaps':dict(over)}
(P/'scan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
