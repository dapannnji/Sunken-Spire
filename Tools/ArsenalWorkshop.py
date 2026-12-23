"""Blender --background --factory-startup --python ArsenalWorkshop.py
Creates an editable mesh library. To export edited meshes, open Arsenal.blend and run
blender -b Arsenal.blend --python ArsenalWorkshop.py -- export
Display placement is ignored. Apply modifiers, rotation and scale for geometry changes.
"""
import bpy,sys,numpy as np
from pathlib import Path
folder=Path(__file__).resolve().parent
bundle=folder.parent/'Content'/'Spire'
groups={
 '01   /   Aster':{'AsterBody':(0,0,1.36),'AsterSlide':(0,0,1.36),'Azimuth':(0,-.14,1.51)},
 '02   /   Crucible':{'CrucibleBody':(0,0,.83),'CrucibleDrum':(0,0,.83),'BroadScope':(0,-.14,.98)},
 '03   /   Lumen':{'LumenBody':(0,0,.32),'LumenSlide':(0,0,.32),'NarrowScope':(0,-.14,.47)},
 '04   /   Hands':{name:(.58 if name.startswith('Pilot') else .29,0,1.3) for name in
   ['PilotPalm','PilotTrigger','PilotThumb','PilotFingers','CradlePalm','CradleThumb','CradleFingers']},
 '05   /   Hardware':{'Vambrace':(.44,0,1.03),'FluxCell':(.39,0,.79),'FluxLock':(.56,0,.79)},
 '06   /   Numerals':{'Dial'+str(i):(.22+i*.053,0,.57) for i in range(10)}}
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
        for name in members:
            if name not in ['NarrowScope','BroadScope','Azimuth']:export(name)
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
                    mat=bpy.data.materials.new('Arsenal %02d'%len(materials))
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
                space.region_3d.view_location=(.13,.19,.84)
                space.region_3d.view_distance=1.84
                space.region_3d.view_rotation=(.683013,.683013,.183013,.183013)
                space.region_3d.view_perspective='ORTHO'
    print('Arsenal meshes',len(bpy.data.objects),'materials',len(materials))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Arsenal.blend'),compress=True)
