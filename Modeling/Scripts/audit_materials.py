"""Verify the exported atlas bytes, embedded maps and surface-weighted UV stretch."""
import hashlib, json, io, collections
import numpy as np
from PIL import Image
from pack_glb import readglb
from settings import ATLAS_SIZE, BASE, CACHE

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

def decode(payload, size, mode):
    with Image.open(io.BytesIO(payload)) as im:
        assert im.format=='PNG' and im.size==(size,size) and im.mode==mode,(im.size,size,im.mode,mode)
        im.verify()
    with Image.open(io.BytesIO(payload)) as im:
        im.load()
        return np.asarray(im)

def external():
    result={}
    for key,size in ATLAS_SIZE.items():
        prefix='J8F_'+key+'_'
        table={}
        def channel(tag,mode):
            source=(BASE/'Textures'/key/(prefix+tag+'.png')).read_bytes()
            image=decode(source,size,mode)
            table[tag]={'sha256':digest(source),'mode':mode,'range':[int(image.min()),int(image.max())]}
            return image
        orm=channel('ORM','RGB')
        for i,tag in enumerate(('AO','Roughness','Metallic')):
            assert np.array_equal(orm[:,:,i],channel(tag,'L')),(key,tag)
        del orm
        channel('BaseColor','RGB')
        normal=channel('Normal','RGB')
        errors=[]
        for chunk in np.array_split(normal,16):
            xyz=(chunk.astype(np.float32)/255)*2-1
            errors.append(float(np.abs(np.linalg.norm(xyz,axis=-1)-1).max()))
        assert normal[:,:,2].min()>127
        del normal
        wire=decode((BASE/'UV'/(prefix+'UV.png')).read_bytes(),size,'RGBA')
        assert wire[:,:,3].min()==0 and wire[:,:,3].max()>0
        del wire
        item={'size':size,'ORM_matches_RGB':True,'normal_max_length_error':max(errors),'maps':table}
        result[key]=item
        print(key,'ORM, wireframe, PNG OK. max normal length error',round(max(errors),5),flush=True)
    return result

def weighted(values,weights,q):
    order=np.argsort(values)
    selected=np.searchsorted(np.cumsum(weights[order]),np.asarray(q)*weights.sum())
    return np.round(values[order[np.minimum(selected,len(order)-1)]],4).tolist()

def stats(rows):
    area,stretch=np.vstack(rows).T
    return dict(surface_m2=float(area.sum()),p50_p90_p95_p99=weighted(stretch,area,[.5,.90,.95,.99]),
                percent_area_above_2=round(100*float(np.sum(area[stretch>2])/area.sum()),4),
                percent_area_above_4=round(100*float(np.sum(area[stretch>4])/area.sum()),4))

def binary_analysis(file,ref,lod):
    doc,blob=readglb(file)
    assert len(doc['materials'])==9 and len(doc['images'])==27
    def view(k):
        v=doc['bufferViews'][k];start=v.get('byteOffset',0)
        return memoryview(blob)[start:start+v['byteLength']]
    def arr(k):
        a=doc['accessors'][k];stride={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        return np.frombuffer(view(a['bufferView']),offset=a.get('byteOffset',0),count=a['count']*stride,
                  dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(-1,stride)
    checked={}; groups=collections.defaultdict(list);parts=[]
    for m in doc['materials']:
        key=m['name'][4:];target=ATLAS_SIZE[key]
        if lod and key!='Glass':target//=4 if key in ('Cabin','Trim') else 2
        p=m['pbrMetallicRoughness'];assert m['occlusionTexture']['index']==p['metallicRoughnessTexture']['index']
        for tag,t in [('BaseColor',p['baseColorTexture']),('ORM',m['occlusionTexture']),('Normal',m['normalTexture'])]:
            entry=doc['images'][doc['textures'][t['index']]['source']]
            name='J8F_'+key+'_'+tag
            assert entry['name']==name and 'uri' not in entry
            raw=view(entry['bufferView'])
            decode(raw,target,'RGB')
            hh=digest(raw)
            if not lod:assert hh==ref[key]['maps'][tag]['sha256'],name
            checked[name]={'size':target,'sha256':hh}
    assert len(checked)==27
    for mesh in doc['meshes']:
        for pr in mesh['primitives']:
            key=doc['materials'][pr['material']]['name'][4:]
            indices=arr(pr['indices']).reshape(-1,3)
            pos=arr(pr['attributes']['POSITION'])[indices].astype(float)
            uv=arr(pr['attributes']['TEXCOORD_0'])[indices].astype(float)
            # Singular value ratio of d(position)/d(uv). A rotation or scale has ratio 1.
            dp=pos[:,1:]-pos[:,0:1]
            du=uv[:,1:]-uv[:,0:1]
            area=.5*np.linalg.norm(np.cross(dp[:,0],dp[:,1]),axis=1)
            sv=np.linalg.svd(np.linalg.solve(du,dp),compute_uv=False)
            ratio=sv[:,0]/sv[:,1]
            assert np.isfinite(ratio).all()
            rows=np.column_stack((area,ratio))
            groups[key].append(rows)
            parts.append((float(area[ratio>2].sum()),mesh.get('name')))
    results={k:stats(v) for k,v in groups.items()}
    results['all']=stats([v for group in groups.values() for v in group])
    print(file.name,len(checked),'maps verified, stretch',results['all'],flush=True)
    print('largest areas over 2x',sorted(parts,reverse=True)[:10],flush=True)
    return {'embedded_maps':checked,'uv_anisotropy':results}

if __name__=='__main__':
    ref=external()
    result={'external':ref,'metric':'UV anisotropy is the singular value ratio of the UV-to-surface Jacobian, weighted by triangle area. Area includes internal and occluded faces.'}
    for src,lod in [('J8F.glb',False),('J8F_LOD1.glb',True)]:
        result[src]=binary_analysis(BASE/'Exports'/src,ref,lod)
    (CACHE/'materials.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')

