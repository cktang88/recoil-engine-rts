"""Render a single orthographic scale comparison, using the actual S3O assets.

blender -b --factory-startup -P tools/lineup.py -- /tmp/Fleet.png
"""
from pathlib import Path
from math import radians
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from portraits import mesh, scene, camera, ROOT

order = [
    ('mite', 'Raider'), ('wisp', 'Skirmisher'), ('mender', 'Repair drone'),
    ('lynx', 'Raider mech'), ('locust', 'Shock spider'), ('jackal', 'Thermal car'),
    ('pike', 'Pursuit tank'), ('skate', 'Missile hover'), ('warden', 'Flak carrier'),
    ('needle', 'Sharpshooter'), ('kiln', 'Riot walker'), ('lance', 'Siege crawler'),
    ('strider', 'Line mech'), ('arc', 'EMP gunship'), ('bastion', 'Assault walker'),
    ('anvil', 'Assault tank'), ('harrow', 'Riot spider'), ('osprey', 'Gunship'), ('breaker', 'Barrage gun'),
    ('tempest', 'Rocket carrier'), ('aegis', 'Defense radar'), ('titan', 'Breakthrough mech'),
]
items = []
total = 0
for name, role in order:
    obj, verts = mesh(name)
    scene.collection.objects.link(obj)
    # Turn the whole formation slightly toward the right. The only other
    # transform is translation, so the size relationship stays exact.
    yaw = radians(32)
    obj.rotation_euler.z = yaw
    points = [Matrix.Rotation(yaw, 3, 'Z') @ v for v in verts]
    lo = min(p.x for p in points)
    hi = max(p.x for p in points)
    width = max(40, hi-lo) + 9
    center = total+width/2
    items.append((obj,center,role))
    obj.location.x = center-(hi+lo)/2
    if name in ('arc','osprey'):
        obj.location.z = 31
    total += width

for obj,_,_ in items:
    obj.location.x -= total/2
for light in scene.objects:
    if light.type=='LIGHT':
        if light.location.z < 1.0:
            light.data.energy *= .08
        light.location *= 55
        light.data.energy *= 55**2
        light.data.size *= 55

# The end platforms face away from the main softbox. Extend the key
# horizontally so the far end receives a readable three-quarter light.
fill=bpy.data.lights.new('apron','AREA')
fill.shape='RECTANGLE'
fill.color=(1.,.92,.82)
fill.energy=3350000
fill.size=total
fill.size_y=200
obj=bpy.data.objects.new('apron',fill)
scene.collection.objects.link(obj)
obj.location=(340,-395,246)
obj.rotation_euler=Vector((-.35,1,-.57)).to_track_quat('-Z','Y').to_euler()
scene.world.color=(.12,.16,.19)
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.render.resolution_x=6600
scene.render.resolution_y=round(196*scene.render.resolution_x/(total+25))
scene.render.film_transparent=False
scene.render.image_settings.color_mode='RGB'
direction=Vector((0,-1,.355)).normalized()
camera.location=Vector((0,0,47))+direction*920
camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
camera.data.clip_end=2000
camera.data.ortho_scale=total+25

bpy.ops.mesh.primitive_plane_add(size=2500,location=(0,0,-.32))
floor=bpy.data.materials.new('Slate')
floor.use_nodes=True
bsdf=floor.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value=(.017,.031,.048,1)
bsdf.inputs['Roughness'].default_value=.92
bsdf.inputs['Specular IOR Level'].default_value=0
bsdf.inputs['Metallic'].default_value=0
bpy.context.object.data.materials.append(floor)

def luminous(color):
    mat=bpy.data.materials.new('Ink')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    ink=nodes.new('ShaderNodeEmission')
    ink.inputs['Color'].default_value=(*color,1)
    mat.node_tree.links.new(ink.outputs[0],nodes.get('Material Output').inputs[0])
    return mat

white=luminous((2.25,2.58,2.95))
aqua=luminous((.06,1.34,2.05))
font=bpy.data.fonts.load(str((ROOT/'ui/Rajdhani-Bold.ttf').resolve()))

def label(body,x,y,size,ink,align='CENTER'):
    text=bpy.data.curves.new('type','FONT')
    text.font=font
    text.body=body
    text.align_x=align
    text.size=size
    text.materials.append(ink)
    tag=bpy.data.objects.new(body,text)
    scene.collection.objects.link(tag)
    tag.parent=camera
    tag.location=(x,y,-10)
    tag.visible_shadow=False
    tag.visible_diffuse=False
    tag.visible_glossy=False

label('CALDERA COMMAND',-total/2,64,22,white,'LEFT')
label('V A N G U A R D     /     2 2   C L A S S E S',-total/2+210,68,8.8,aqua,'LEFT')
label('FLEET   AT   COMMON   SCALE',-total/2+210,57,7.5,white,'LEFT')
for obj,center,role in items:
    label(obj.name.upper(),center-total/2,-73,10.8,white)
    label(role,center-total/2,-83,7.5,aqua)
scene.render.filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve())
bpy.ops.render.render(write_still=True)
