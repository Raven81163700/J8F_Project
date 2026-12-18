"""Create a seamless viewing orbit in a separate background session from J8F.blend.
The airframe stays still. Per-frame files enable interruption and resume without updating the master.
"""
import bpy,os,math,json,sys
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import BASE,CACHE
from studio import setup_gpu
COUNT=int(os.environ.get('J8_FRAMES','720'))
FPS=30
WIDTH=int(os.environ.get('J8_WIDTH','1920'))
SAMPLES=int(os.environ.get('J8_SAMPLES','32'))
OUT=Path(os.environ.get('J8_DEST',str(CACHE/'Turntable')))
OUT.mkdir(exist_ok=True,parents=True)

def vertices(s):
    s.view_layers[0].update()
    points=[]
    for o in s.objects:
        if o.type=='MESH' and o.get('module'):
            v=np.empty(len(o.data.vertices)*3,np.float32)
            o.data.vertices.foreach_get('co',v)
            points.append(v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world.translation))
    return np.vstack(points)

def basis(t):
    yaw=math.radians(-118)-t
    elev=21+5*math.cos(t+.45)+16*math.exp(3*(math.cos(t-2.63)-1))-9*math.exp(3*(math.cos(t-1.03)-1))-6*math.exp(5*(math.cos(t-4.39)-1))
    e=math.radians(elev)
    back=np.array([math.cos(e)*math.cos(yaw),math.cos(e)*math.sin(yaw),math.sin(e)])
    right=np.array([-math.sin(yaw),math.cos(yaw),0.])
    up=np.cross(back,right)
    return np.array([right,up,back]).T

def path(s,cam):
    # Exact horizontal and vertical perspective fits. A circular Gaussian filter on
    # the camera path prevents rapid framing changes at a switch of silhouette extremum.
    pts=vertices(s)-[0,0,2.50]
    a=cam.data.sensor_width/(2*cam.data.lens)
    hx=a*.870;hy=a*(9/16)*.845
    ts=np.arange(180)*(2*math.pi/180);key=[]
    for t in ts:
        m=basis(t)
        x,y,z=(pts@m).T
        L=np.min(x-z*hx);R=np.max(x+z*hx)
        B=np.min(y-z*hy);T=np.max(y+z*hy)
        key.append([(L+R)/2,(T+B)/2,max((R-L)/(2*hx),(T-B)/(2*hy))])
    key=np.array(key)
    poses=[];distances=[]
    for t in 2*np.pi*np.arange(COUNT)/COUNT:
        weight=np.exp((np.cos(ts-t)-1)/math.radians(6.0)**2);weight/=weight.sum()
        center=weight@key
        mat=basis(t)
        location=mat@center+np.array([0,0,2.50])
        target=location-mat[:,2]*center[2]
        x,y,z=(pts@mat).T;depth=center[2]-z
        bounds=[np.max(np.abs((x-center[0])/depth))/a,np.max(np.abs((y-center[1])/depth))/(a*9/16)]
        assert max(bounds)<.972, (t,bounds)
        poses.append([location.tolist(),target.tolist(),[float(v) for v in bounds]])
    return poses

def run():
    if not bpy.app.background:raise RuntimeError('Use background rendering.')
    s=bpy.context.scene
    s.render.engine='CYCLES';s.render.resolution_x=WIDTH;s.render.resolution_y=round(WIDTH*9/16)
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8';s.render.image_settings.compression=15
    s.render.use_persistent_data=True;s.render.fps=FPS
    s.render.film_transparent=False
    s.cycles.samples=SAMPLES;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.024
    s.cycles.use_adaptive_sampling=True;s.cycles.use_animated_seed=False;s.cycles.seed=2
    s.view_settings.exposure=-.5
    bg=s.world.node_tree.nodes.get('Backdrop');bg.inputs[1].default_value=.175
    cam=bpy.data.objects['13_Quarter'];s.camera=cam
    cam.data.lens=84;cam.data.sensor_width=36
    frames=path(s,cam)
    (OUT/'poses.json').write_text(json.dumps(dict(fps=FPS,count=COUNT,width=WIDTH,samples=SAMPLES,poses=frames)),encoding='utf8')
    setup_gpu(s)
    print('START',s.cycles.device,COUNT,WIDTH,SAMPLES,'Max horizontal and vertical extents',np.max([p[2] for p in frames],axis=0),flush=True)
    selection=os.environ.get('J8_TURNTABLE_TEST')
    if selection:ids=[int(x) for x in selection.split(',')]
    else:ids=list(range(COUNT))
    for k in ids:
        output=OUT/f'view_{k:04d}.png'
        if os.environ.get('J8_RESUME')=='1' and output.is_file():continue
        location,target,bounds=frames[k]
        cam.location=Vector(location)
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(output)
        print('ORBIT',k+1,'/',COUNT,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':run()

