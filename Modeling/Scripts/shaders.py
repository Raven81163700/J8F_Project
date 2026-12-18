"""glTF-compatible material graphs. Each texture set is independent."""
import bpy,os
from pathlib import Path
from settings import BASE,ATLAS_SIZE,CACHE
from studio import mat_plain,glaze
def atlas_material(key):
 if os.environ.get('J8_AO')=='1':return mat_plain('Bake / '+key,'CCCCCC',0,.5)
 m=bpy.data.materials.new('J8F_'+key);m.use_nodes=True
 m.diffuse_color={'Glass':(.23,.37,.43,.16),'Hotmetal':(.22,.20,.19,1),'Cabin':(.09,.12,.12,1),'Gear':(.26,.29,.31,1)}.get(key,(.48,.54,.58,1))
 tree=m.node_tree;nodes=tree.nodes;link=tree.links.new
 b=nodes.get('Principled BSDF');b.location=(330,270)
 out=nodes.get('Material Output');out.location=(710,280)
 def tex(s,y,data=True):
  loc=BASE/'Textures'/key/f'J8F_{key}_{s}.png'
  if not loc.exists():raise FileNotFoundError(str(loc))
  node=nodes.new('ShaderNodeTexImage');node.location=(-756,y);node.width=282
  node.image=bpy.data.images.load(str(loc),check_existing=True)
  node.label=key+'  /  '+s
  if data:node.image.colorspace_settings.name='Non-Color'
  return node
 c=tex('BaseColor',637,False);link(c.outputs['Color'],b.inputs['Base Color'])
 t=tex('ORM',297);split=nodes.new('ShaderNodeSeparateColor');split.location=(-357,265)
 link(t.outputs['Color'],split.inputs['Color'])
 link(split.outputs[1],b.inputs['Roughness']);link(split.outputs[2],b.inputs['Metallic'])
 nm=tex('Normal',-132)
 normal=nodes.new('ShaderNodeNormalMap');normal.location=(-220,-132);normal.uv_map='UVMap'
 link(nm.outputs['Color'],normal.inputs['Color']);link(normal.outputs['Normal'],b.inputs['Normal'])
 group=bpy.data.node_groups.get('glTF Material Output')
 if not group:
  group=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
  group.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
  group.nodes.new('NodeGroupInput')
 ao=nodes.new('ShaderNodeGroup');ao.node_tree=group;ao.location=(-50,527)
 link(split.outputs[0],ao.inputs['Occlusion'])
 if key=='Glass':glaze(m,b)
 nodes.active=c;return m
