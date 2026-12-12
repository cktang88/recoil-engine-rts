"""Render portraits with Blender 4.3. Run blender -b -t 2 --factory-startup -P tools/portraits.py."""
from pathlib import Path
from struct import unpack_from
import sys

import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import PALETTE, ROOT


def linear(c):
    return (c / 255.0)**2.2


def finish(index, color):
    mat=bpy.data.materials.new(f'finish{index}')
    mat.use_nodes=True
    brdf=mat.node_tree.nodes.get('Principled BSDF')
    mix=color[3]/255
    rgb=tuple(linear(t*(1-mix)+s*mix) for t,s in zip(color,(3,93,228)))+(1.,)
    brdf.inputs['Base Color'].default_value=rgb
    brdf.inputs['Emission Color'].default_value=rgb
    brdf.inputs['Emission Strength'].default_value=color[4]/132
    brdf.inputs['Metallic'].default_value=color[5]/255
    brdf.inputs['Roughness'].default_value=color[6]/255
    brdf.inputs['Coat Weight'].default_value=.105
    tex=mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image=hull
    blend=mat.node_tree.nodes.new("ShaderNodeMixRGB")
    blend.inputs[2].default_value=(.025,.19,.345,1)
    link=mat.node_tree.links.new
    link(tex.outputs['Alpha'],blend.inputs[0])
    link(tex.outputs['Color'],blend.inputs[1])
    link(blend.outputs[0],brdf.inputs['Base Color'])
    return mat


def mesh(name):
    data=(ROOT/'objects3d'/f'{name}.s3o').read_bytes()
    verts,faces,indices,uv,normals=[],[],[],[],[]
    def piece(address, transform):
        n,nc,ch,nv,vs,_,_,ni,ix,_,x,y,z=unpack_from('<10i3f',data,address)
        label=data[n:data.index(b'\0',n)].decode()
        if label.startswith(("mid_", "far_")):
            return
        tr=transform @ Matrix.Translation((x,y,z))
        if label=='turret':
            tr=tr @ Matrix.Rotation(-.23 if name=="lance" else .04,4,'Y')
        if label=='pitch':
            tr=tr @ Matrix.Rotation({'lance':-.36,'breaker':-.16,'lynx':1.18}.get(name,-.07),4,'X')
        start=len(verts)
        for i in range(nv):
            v=unpack_from('<8f',data,vs+32*i)
            verts.append(tr @ Vector(v[:3]))
            uv.append(v[6:8])
            normals.append(tr.to_3x3() @ Vector(v[3:6]))
        for i in range(ni//3):
            tri=unpack_from('<3i',data,ix+12*i)
            faces.append(tuple(start+j for j in tri))
            indices.append(int(unpack_from('<f',data,vs+32*tri[0]+24)[0]*16))
        for i in range(nc):
            piece(unpack_from('<i',data,ch+i*4)[0],tr)
    piece(unpack_from('<i',data,36)[0],Matrix.Rotation(1.5707963,4,'X'))
    obj=bpy.data.meshes.new(name)
    obj.from_pydata(verts,[],faces)
    coords=obj.uv_layers.new(name="Hull")
    for i,loop in enumerate(obj.loops):
        coords.data[i].uv=uv[loop.vertex_index]
    for mat in palette:
        obj.materials.append(mat)
    for poly,index in zip(obj.polygons,indices):
        poly.material_index=index
        poly.use_smooth=True
    obj.normals_split_custom_set_from_vertices(normals)
    return bpy.data.objects.new(name,obj), verts


def lamp(loc, color, power, size):
    data=bpy.data.lights.new('studio','AREA')
    data.shape='DISK'
    data.color=color
    data.energy=power*1000
    data.size=size
    ob=bpy.data.objects.new('key',data)
    scene.collection.objects.link(ob)
    ob.location=loc
    ob.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()


bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=64
scene.cycles.max_bounces=4
scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=448
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - High Contrast'
scene.world=bpy.data.worlds.new('Hangar')
scene.world.color=(.2,.25,.33)

hull=bpy.data.images.load(str((ROOT/'unittextures/hull.png').resolve()))
hull.alpha_mode='CHANNEL_PACKED'
palette=[finish(i,c) for i,c in enumerate(PALETTE)]
camera=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
scene.collection.objects.link(camera)
scene.camera=camera
camera.data.type='ORTHO'
lamp((-6,-7,11),(1.,.89,.79),1.85,6)
lamp((6,3,6),(.25,.7,1.),2.5,4)
lamp((3,-4,1),(.51,.69,1.),.22,5)
lamp((-2,6,.9),(1.,.6,.33),1.6,3)

if __name__=='__main__':
    requested=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in requested or ('wisp', 'strider', 'bastion', 'lance', 'mite', 'kiln', 'needle', 'arc',
              'mender', 'aegis', 'tempest', 'titan',
              'pike', 'jackal', 'lynx', 'locust', 'anvil', 'harrow', 'breaker', 'warden', 'skate', 'osprey',
              'extractor', 'generator', 'factory'):
        obj,verts=mesh(name)
        scene.collection.objects.link(obj)
        direction=Vector((.96,-1.38,.59 if name=='strider' else .86))
        if name=="lance":
            direction=Vector((1.67,-1.14,.98))
        q=(-direction).to_track_quat('-Z','Y')
        projected=[q.inverted() @ v for v in verts]
        lo=Vector(min(v[i] for v in projected) for i in range(3))
        hi=Vector(max(v[i] for v in projected) for i in range(3))
        scale=5./max((hi-lo)[:2])
        obj.location=-(q @ ((lo+hi)*.5))*scale
        obj.scale=(scale,)*3
        camera.location=direction.normalized()*15.
        camera.rotation_euler=q.to_euler()
        camera.data.ortho_scale=5.27
        scene.render.filepath=str((ROOT/'ui'/f'{name}.png').resolve())
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj,do_unlink=True)
