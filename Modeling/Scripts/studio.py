"""Static product photography rig. Cameras are independent of exported content."""
import bpy, math, os
import numpy as np
from mathutils import Vector,Matrix
from settings import *
def tone(r):
 v=r/255;return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
def rgb(hexcode):return tuple(tone(int(hexcode[i:i+2],16)) for i in (0,2,4))+(1,)
def shift(p):return Vector((p[0]-SHIFT,p[1],p[2]))
def mat_plain(name,base,metal,rough,glass=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(base)
 b=m.node_tree.nodes.get("Principled BSDF");b.inputs['Base Color'].default_value=rgb(base)
 b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 if glass:glaze(m,b)
 return m
def glaze(m,b):
 b.inputs['IOR'].default_value=1.46
 b.inputs['Alpha'].default_value=.125
 b.inputs['Coat Weight'].default_value=.44
 b.inputs['Coat Roughness'].default_value=.085
 m.diffuse_color=(.25,.46,.52,.21)
 if hasattr(m,'surface_render_method'):m.surface_render_method='BLENDED'
 if hasattr(m,'use_transparency_overlap'):m.use_transparency_overlap=True
 if hasattr(m,'use_transparent_shadow'):m.use_transparent_shadow=True
def linked(c,name,block):
 o=bpy.data.objects.new(name,block);c.objects.link(o);return o
def collection(name,parent):
 c=bpy.data.collections.new(name);parent.children.link(c);return c
def area(c,name,p,aim,power,wh,col):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE'
 data.size=wh[0];data.size_y=wh[1];data.color=col
 o=linked(c,name,data);o.location=p;o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 return o
def make_studio(s):
 c=collection('STUDIO  |  excluded from interchange',s.collection)
 w=bpy.data.worlds.new('Hangar · Skylight');s.world=w;w.use_nodes=True;b=w.node_tree.nodes.get('Background')
 b.inputs['Color'].default_value=(.66,.764,.924,1);b.inputs['Strength'].default_value=.345
 # Keep the camera backdrop independent from the colour of the light on the model.
 nt=w.node_tree;camera_bg=nt.nodes.new('ShaderNodeBackground')
 camera_bg.name='Backdrop';camera_bg.location=(-320,-100)
 camera_bg.inputs[0].default_value=(.115,.151,.194,1)
 mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(40,60)
 lp=nt.nodes.new('ShaderNodeLightPath');lp.location=(-650,280)
 b.location=(-320,110);out=nt.nodes.get('World Output');out.location=(290,60)
 nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(b.outputs[0],mix.inputs[1])
 nt.links.new(camera_bg.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
 area(c,'Key · overhead silk',(-5.8,-7.4,13.2),(0,0,1.8),2010,(11.4,4.4),(1.,.943,.85))
 area(c,'Window · port',(-9,-10,5.1),(-5,0,2.2),825,(8,3.1),(.79,.889,1))
 area(c,'Rim · long strip',(2.6,8.7,7.2),(2,0,2.5),2270,(14.5,1.84),(.805,.904,1.0))
 area(c,'Edge · tail',(12.3,-4.2,8.5),(6.2,0,2.55),1250,(4.2,6.5),(1.,.847,.677))
 area(c,'Roof · reflection',(-.5,.9,15),(0,0,0),866,(19.,1.8),(1.,1.,1.))
 mesh=bpy.data.meshes.new('Seamless ground');mesh.from_pydata([(-200,-200,-.003),(200,-200,-.003),(200,200,-.003),(-200,200,-.003)],[],[(0,1,2,3)])
 floor=linked(c,'Floor · satin grey',mesh);floor.data.materials.append(mat_plain('Studio / slate','364653',.145,.52))
 floor.display_type='WIRE';floor.hide_select=True
 s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.018
 s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transparent_max_bounces=12
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=20
 s.render.resolution_percentage=100;s.render.film_transparent=False;s.render.use_persistent_data=True
 s.view_settings.view_transform='AgX'
 for look in ('AgX - Medium High Contrast','AgX - Medium High Contrast Punchy','AgX - Medium High Contrast'):
  try:s.view_settings.look=look;break
  except:pass
 s.view_settings.exposure=-.52
 return c,floor
# name, offset from target toward camera, W,H, optional local target (s,y,z), optional width, lens
VIEWS=[
 ('01_Front',(-1,0,0),3200,2100,None,0,0),
 ('02_Rear',(1,0,0),3200,2100,None,0,0),
 ('03_Left',(0,-1,0),4200,1640,None,0,0),
 ('04_Right',(0,1,0),4200,1640,None,0,0),
 ('05_Top',(0,0,1),4000,2048,None,0,0),
 ('06_Bottom',(0,0,-1),4000,2048,None,0,0),
 ('07_Port_45',(-1,-1,.496),3600,2025,None,0,65),
 ('08_Aft_45',(1,1,.515),3600,2025,None,0,65),
 ('09_Canopy',(-.64,-1,.48),2880,1800,(5.43,0,3.083),3.54,75),
 ('10_Gear',(-.93,-.645,-.117),2880,1800,(13.43,-2.023,1.022),3.95,74),
 ('11_Intake',(-1,-.66,.265),2880,1800,(7.69,-.909,2.346),3.16,78),
 ('12_Exhaust',(1,-.338,.323),2880,1800,(19.042,0,2.396),3.878,77),
 ('13_Quarter',(-.53,-1,.493),4200,2184,None,0,83),
 ('14_Above',(-.41,.48,1),3600,2700,None,0,84),
 ('15_Nose_gear',(-.7,.77,-.04),2520,1890,(5.969,.012,1.011),3.09,71),
 ('16_Fin',(.38,-1,.217),3000,1800,(18.443,0,3.677),7.87,76),
 ('17_Interior',(.798,-.401,.988),2880,1920,(5.383,0,2.763),1.804,73),
 ('18_Wing',(.278,-.661,1),3200,2080,(13.481,-2.801,2.142),7.18,80),
 ('19_Profile',(-.245,-1,.121),4200,1876,None,0,110),
 ('20_Nose',(-.30,.895,.21),3440,1935,(4.52,.213,2.278),10.20,87),
 ('21_Seat',(-.455,-.751,.765),2560,1920,(5.83,0,2.933),1.595,73)]
def make_cameras(s,pts):
 c=collection('CAMERAS  |  Inspection',s.collection);cams={};pts=np.array(pts);pts[:,0]-=SHIFT
 for name,d,W,H,ctr,span,lens in VIEWS:
  data=bpy.data.cameras.new(name);cam=linked(c,name,data);v=Vector(d).normalized();rot=(-v).to_track_quat('-Z','Y').to_matrix()
  if name=='05_Top':rot=Matrix.Identity(3)
  if name=='06_Bottom':rot=Matrix(((1,0,0),(0,-1,0),(0,0,-1)))
  cam.rotation_euler=rot.to_euler()
  if ctr is None:
   q=pts@np.array(rot);low=q.min(0);high=q.max(0);center=(low+high)*.5
   need=max(high[0]-low[0],(high[1]-low[1])*W/H)
   if not lens:
    span=need*1.101;distance=42
   else:
    # recenter under perspective for accurate, symmetric margins
    distance=need*1.17*lens/36
    for _ in range(6):
     pp=(q[:,:2]-center[:2])/(distance-(q[:,2]-center[2]))[:,None]*distance
     a=pp.min(0);b=pp.max(0);center[:2]+=(a+b)*.45
     target=max(b[0]-a[0],(b[1]-a[1])*W/H)*1.142*lens/36
     distance=.46*distance+.54*target
   aim=rot@Vector(center.tolist())
  else:aim=shift(ctr);distance=span*lens/36
  if lens:data.type='PERSP';data.lens=lens;data.sensor_width=36
  else:data.type='ORTHO';data.ortho_scale=span
  cam.location=aim+v*distance;data.clip_start=.015;data.clip_end=1000
  cam['resolution_x']=W;cam['resolution_y']=H;cams[name]=cam
 s.camera=cams['13_Quarter'];s.render.resolution_x=4200;s.render.resolution_y=2184
 return cams
def setup_gpu(s):
 if os.environ.get("J8_DEVICE")=="CPU":s.cycles.device='CPU';return
 try:
  p=bpy.context.preferences.addons['cycles'].preferences
  for mode in ['OPTIX','CUDA','METAL','HIP','ONEAPI']:
   try:
    p.compute_device_type=mode;p.get_devices()
    arr=[d for d in p.devices if d.type==mode]
    if not arr:continue
    for dev in p.devices:dev.use=dev.type==mode
    s.cycles.device='GPU';print('CYCLES',mode,arr[0].name,flush=True);return
   except Exception:continue
 except Exception as e:print(e)
 s.cycles.device='CPU'
def render_views(s,sel,path,scale=1.,samples=40):
 setup_gpu(s);path=Path(path);path.mkdir(exist_ok=True,parents=True)
 s.cycles.samples=samples;s.cycles.adaptive_threshold=.017 if samples>20 else .045
 floor=bpy.data.objects['Floor · satin grey'];bg=s.world.node_tree.nodes.get('Background')
 for name,*_ in VIEWS:
  ix=int(name[:2])
  if ix not in sel:continue
  cam=bpy.data.objects[name];s.camera=cam;floor.hide_render=ix in (1,2,3,4,5,6)
  bg.inputs['Color'].default_value=(.635,.72,.786,1) if floor.hide_render else (.66,.764,.924,1)
  if ix==6:bg.inputs['Strength'].default_value=1.05
  else:bg.inputs['Strength'].default_value=.48 if floor.hide_render else .345
  s.view_settings.exposure={1:-.36,2:-.38,3:-.45,4:-.38,5:-.92,6:.22,9:-.57,10:.68,12:-.08,14:-.78,15:.54,16:-.53,17:.7,18:-.79,19:-.37,20:-.43,21:.35}.get(ix,-.52)
  backdrop=s.world.node_tree.nodes.get('Backdrop')
  if backdrop:
   backdrop.inputs[1].default_value=(.91 if floor.hide_render else 1.28 if ix in (10,15) else .13)*2**(-s.view_settings.exposure)
  hidden=[]
  if ix in (17,21):
   for ob in s.objects:
    if ob.type=='MESH' and ob.get('module') and (ob.get('module')!='Cockpit' or ob.name=='Cabin · Inner bows') and not ob.hide_render:
     ob.hide_render=True;hidden.append(ob)
  s.render.resolution_x=int(cam['resolution_x']*scale);s.render.resolution_y=int(cam['resolution_y']*scale)
  s.render.filepath=str(path/(name+'.png'))
  print('RENDER',name,flush=True);bpy.ops.render.render(write_still=True)
  for ob in hidden:ob.hide_render=False
 floor.hide_render=False
