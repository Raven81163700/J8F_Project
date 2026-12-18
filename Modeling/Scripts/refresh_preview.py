"""Update embedded GLB, its projected ground shadow and gallery thumbnails."""
import base64,sys,json,os
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from settings import BASE as P
import silhouette as sil
V=P/'Viewer'

def model():
    src=P/'Exports'/'J8F_LOD1.glb'
    raw=src.read_bytes()
    with (V/'airframe.js').open('w',encoding='ascii') as out:
        out.write('window.j8Model=new Uint8Array('+str(len(raw))+');\n')
        out.write('(function(a){function w(o,s){const b=atob(s);for(let j=0;j<b.length;j++)a[o+j]=b.charCodeAt(j);}\n')
        for j in range(0,len(raw),384*1024):
            out.write('w(%d,"%s");\n'%(j,base64.b64encode(raw[j:j+384*1024]).decode('ascii')))
        out.write('})(window.j8Model);\n')

def ground():
    pos,tri=sil.flatten(P/'Exports'/'J8F_LOD1.glb')
    pp=pos[:,[0,1]].copy();pp[:,1]*=-1
    scale=64
    def mask(inverse):
        q=pp+pos[:,2,None]*np.array([.167,-.142])*inverse
        return sil.fill(q*scale+[896,512],tri,(1024,1792))
    def blur(ar,s):return cv2.GaussianBlur(ar,(0,0),s).astype('float32')/255
    y,x=np.ogrid[0:1024,0:1792]
    alpha=.235*blur(mask(1),48)+.120*blur(mask(.1),85)
    for cx,cy in [(-4.73,0.),(2.733,1.954),(2.733,-1.954)]:
        for v,k in [(.195,.5),(.63,.217)]:
            alpha+=k*np.exp(-1.45*(((x-896)/scale-cx)**2+((y-512)/scale-cy)**2*2)/v**2)
    im=np.zeros((1024,1792,4),np.uint8)
    im[:,:,:3]=[1,7,12];im[:,:,3]=(np.clip(alpha,0,.93)*255).astype('uint8')
    png=cv2.imencode('.png',im[:,:,[2,1,0,3]])[1].tobytes()
    (V/'ground.png').write_bytes(png)
    (V/'ground.js').write_text('window.j8Ground="data:image/png;base64,'+base64.b64encode(png).decode('ascii')+'";\n',encoding='ascii')

def thumbs():
    dest=V/'thumbs';dest.mkdir(exist_ok=True)
    for path in sorted((P/'Renders').glob('??_*.png')):
        p=dest/(path.stem+'.jpg')
        with Image.open(path) as im:
            im.thumbnail((568,358),Image.Resampling.LANCZOS)
            im.convert('RGB').save(p,quality=89,optimize=True,subsampling=0)

def textures():
    dest=V/'swatches';dest.mkdir(exist_ok=True)
    for path in sorted((P/'Textures').glob('*/*_BaseColor.png')):
        key=path.parent.name
        with Image.open(path) as im:
            im.thumbnail((512,512),Image.Resampling.LANCZOS)
            im.convert('RGB').save(dest/(key+'.jpg'),quality=88,optimize=True,subsampling=0)
        with Image.open(P/'UV'/('J8F_'+key+'_UV.png')) as im:
            alpha=im.getchannel('A').resize((640,640),Image.Resampling.LANCZOS)
            alpha=alpha.point(lambda i:min(i*3,255))
            uv=Image.new('RGB',alpha.size,(27,46,64))
            uv.paste((198,226,239),mask=alpha)
            uv.save(dest/(key+'_uv.png'),optimize=True)
if __name__=='__main__':
    opts={x.__name__:x for x in (model,ground,thumbs,textures)}
    if not (V/'three.js').exists():raise RuntimeError('Run against a project with an existing Viewer directory.')
    for name in sys.argv[1:] or opts:
        opts[name]()
        print('Updated',name,flush=True)

