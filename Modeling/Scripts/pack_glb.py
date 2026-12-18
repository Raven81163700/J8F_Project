"""Embed already-authored atlas bytes in a Blender-produced glTF 2 binary container.
Keeps the original UVs, tangents and hierarchy, avoiding codec conversions in the full asset.
"""
import json,struct,sys,cv2,numpy as np
from settings import *
def readglb(p):
 b=Path(p).read_bytes()
 magic,ver,L,l,kind=struct.unpack('<4sIII4s',b[:20])
 assert magic==b'glTF' and ver==2 and len(b)==L and kind==b'JSON'
 doc=json.loads(b[20:20+l])
 n0,k0=struct.unpack('<I4s',b[20+l:28+l])
 assert k0==b'BIN\x00' and n0==L-l-28
 buf=bytearray(b[28+l:])
 return doc,buf
def pad(b,char=b'\0'):b.extend(char*(-len(b)%4))
def write(d,buf,path):
 pad(buf);d['buffers'][0]['byteLength']=len(buf)
 j=bytearray(json.dumps(d,ensure_ascii=False,separators=(',',':')).encode('utf8'));pad(j,b' ')
 with open(path,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON'));f.write(j)
  f.write(struct.pack('<I4s',len(buf),b'BIN\x00'));f.write(buf)
def optimize(key,name,raw):
 if key=='Glass':return raw
 pic=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
 n=max(256,pic.shape[0]//(2 if key not in ('Cabin','Trim') else 4))
 small=cv2.resize(pic,(n,n),interpolation=cv2.INTER_AREA)
 if name=='Normal':
  v=small.astype(np.float32)-128.
  v/=np.maximum(.001,np.linalg.norm(v,axis=-1,keepdims=True))
  small=np.clip(v*127+128,0,255).astype(np.uint8)
  small=((small.astype(np.uint16)+1)//2*2).clip(0,255).astype(np.uint8)
 if name=='ORM':
  small=(small//3)*3
 return cv2.imencode('.png',small,[cv2.IMWRITE_PNG_COMPRESSION,6])[1].tobytes()
def make(lod=False):
 path=BASE/'Exports'/('J8F_LOD1.glb' if lod else 'J8F.glb')
 d,b=readglb(CACHE/('lod1.glb' if lod else 'full.glb'))
 assert 'images' not in d
 d['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
 d['images']=[];d['textures']=[]
 def tex(key,name):
  file=BASE/'Textures'/key/('J8F_'+key+'_'+name+'.png');raw=file.read_bytes()
  if lod:raw=optimize(key,name,raw)
  assert raw[:8]==b'\x89PNG\r\n\x1a\n'
  pad(b);start=len(b);b.extend(raw)
  i=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(raw)})
  j=len(d['images']);d['images'].append({'name':file.stem,'mimeType':'image/png','bufferView':i})
  d['textures'].append({'source':j,'sampler':0})
  return j
 for m in d['materials']:
  key=m['name'].replace('J8F_','')
  c,r,n=[tex(key,tag) for tag in ('BaseColor','ORM','Normal')]
  al=.16 if key=='Glass' else 1.
  m['pbrMetallicRoughness']={'baseColorFactor':[1.,1.,1.,al],'baseColorTexture':{'index':c},'metallicRoughnessTexture':{'index':r},'metallicFactor':1.,'roughnessFactor':1.}
  m['occlusionTexture']={'index':r,'strength':.83}
  m['normalTexture']={'index':n}
  m['doubleSided']=True
  if key=='Glass':m['alphaMode']='BLEND'
 d['asset']['extras']={'description':'J-8F | Static visual study, unarmed. Interpretive cockpit. Metric units.','level':'LOD1' if lod else 'Full','sources':'Research/Sources/sources.csv'}
 write(d,b,path)
 print(path.name,path.stat().st_size,'bytes',len(d['meshes']),'meshes',len(d['images']),'embedded images')
if __name__=='__main__':make();make(True)
