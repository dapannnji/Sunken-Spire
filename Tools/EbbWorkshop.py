"""Blender --background --factory-startup --python EbbWorkshop.py
Creates an editable mesh library. To export edited meshes, open Ebb.blend and run
blender -b Ebb.blend --python EbbWorkshop.py -- export
Display placement is ignored. Apply modifiers, rotation and scale for geometry changes.
"""
import bpy,sys,numpy as np
from pathlib import Path
folder=Path(__file__).resolve().parent
bundle=folder.parent/'Content'/'Spire'
groups={
 '01   /   Seals':{'Seaglass':(-4,0,2),'ReliquaryRing':(-4,0,2),'Bolide':(-1.5,0,2)},
 '02   /   Regent':{'SunSail':(7,0,3),'LaceWing':(7,-.49,3),'SilkEdge':(7,-.57,3),
 'SolCrown':(3,0,8),'Pauldron':(6,0,8),'Tabard':(3,0,4),'CrestGuard':(3,0,8)},
 '03   /   Hilt':{'BeaconBlade':(-2,0,5),'Clasp':(-2,0,5)},
 '04   /   Arsenal':{'Broadside':(-4,0,.2),'BroadScope':(-4,-.14,.35),'Needle':(-3,0,.2),'NarrowScope':(-3,-.14,.35)}}
def export(name):
    mesh=bpy.data.objects[name].data
    mesh.calc_loop_triangles()
    out=[]
    for tri in mesh.loop_triangles:
        rgb=mesh.materials[tri.material_index].get('linear_rgb')
        for idx in tri.vertices:
            v=mesh.vertices[idx]
            x,y,z=v.co
            a,b,c=v.normal if tri.use_smooth else tri.normal
            out.append([x,z,-y,a,c,-b,*rgb])
    assert out and np.isfinite(out).all()
    np.asarray(out,'<f4').tofile(bundle/(name+'.spm'))
if sys.argv[-1]=='export':
    for members in groups.values():
        for name in members:export(name)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials={}
    for group,members in groups.items():
        col=bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(col)
        for name,pos in members.items():
            vertices=[];faces=[];lookup={};colors=[];slots={}
            raw=np.fromfile(bundle/(name+'.spm'),'<f4').reshape(-1,3,9)
            for tri in raw:
                face=[]
                for x,y,z in tri[:,:3]:
                    key=(float(x),float(-z),float(y))
                    if key not in lookup:lookup[key]=len(vertices);vertices.append(key)
                    face.append(lookup[key])
                faces.append(tuple(face))
                rgb=tuple(float(c) for c in tri[0,6:])
                if rgb not in materials:
                    mat=bpy.data.materials.new('Ebb %02d'%len(materials))
                    mat['linear_rgb']=rgb
                    mat.diffuse_color=(*[min(c,1)**1.6 for c in rgb],1)
                    mat.metallic=.72 if rgb[0]>.5 else .41
                    mat.roughness=.29
                    materials[rgb]=mat
                colors.append(slots.setdefault(rgb,len(slots)))
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(vertices,[],faces);mesh.update()
            for rgb in slots:mesh.materials.append(materials[rgb])
            mesh.polygons.foreach_set('material_index',np.array(colors,np.int32))
            ob=bpy.data.objects.new(name,mesh)
            col.objects.link(ob);ob.location=pos
            assert len(mesh.polygons)==len(raw)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='MATERIAL'
                space.region_3d.view_location=(3,0,4.8)
                space.region_3d.view_distance=17
                space.region_3d.view_rotation=(.707107,.707107,0,0)
                space.region_3d.view_perspective='ORTHO'
    print('Ebb meshes',len(bpy.data.objects),'materials',len(materials))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Ebb.blend'),compress=True)
