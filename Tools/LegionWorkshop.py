"""Blender --background --factory-startup --python LegionWorkshop.py
Creates an editable mesh library. To export edited meshes, open Legion.blend and run
blender -b Legion.blend --python LegionWorkshop.py -- export
Display placement is ignored. Apply modifiers, rotation and scale for geometry changes.
"""
import bpy,sys,numpy as np
from pathlib import Path
folder=Path(__file__).resolve().parent
bundle=folder.parent/'Content'/'Spire'
groups={'Parts':dict.fromkeys(["PhalanxHull","RacerHull","PhalanxHelm","RacerHelm","LegGirdle","Cuisse","Greave","Sabaton","Mantlet","Rerebrace","Cestus","Falx","Targe","DuelKnife","ShieldWake","HunterArray","SpindleArray","ScoutArray","TowerArray"],(0,0,0))}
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
            export(name)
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
                    mat=bpy.data.materials.new('Legion %02d'%len(materials))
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
    from mathutils import Matrix,Vector
    col.hide_viewport=True
    col.hide_render=True
    scene=bpy.context.scene
    scene.render.fps=20
    scene.frame_start=1
    scene.frame_end=100
    rows=np.loadtxt(folder/'LegionPoses.csv',delimiter=',')
    assert rows.shape==(3400,16)
    parents=[None,0,1,0,3,4,0,6,7,11,9,1,10,15,13,1,14]
    order=[0,1,2,3,4,5,6,7,8,11,9,10,12,15,13,14,16]
    names='Pelvis Chest Head Thigh.R Shin.R Foot.R Thigh.L Shin.L Foot.L UpperArm.R Gauntlet.R Shoulder.R Blade UpperArm.L Gauntlet.L Shoulder.L Offhand'.split()
    for index,label in enumerate(['Vanguard','Phalanx']):
        meshes=['LegGirdle','PhalanxHull' if index else 'RacerHull','PhalanxHelm' if index else 'RacerHelm']+['Cuisse','Greave','Sabaton']*2+['Rerebrace','Cestus','Mantlet','Falx','Rerebrace','Cestus','Mantlet','Targe' if index else 'DuelKnife']
        poses=[{} for _ in range(100)]
        scale={}
        for row in rows[rows[:,0]==index]:
            f,j=map(int,row[1:3])
            scale[j]=row[3]
            mat=Matrix(row[7:].reshape(3,3).T.tolist()).to_4x4()
            mat.translation=Vector(row[4:7])
            poses[f][j]=mat
        bpy.ops.object.armature_add(enter_editmode=True)
        arm=bpy.context.object
        arm.name=label
        arm.data.display_type='STICK'
        bones=arm.data.edit_bones
        bones.remove(bones[0])
        for j in order:
            m=poses[0][j]
            b=bones.new(names[j])
            if parents[j]!=None:b.parent=bones[names[parents[j]]]
            b.head=m.translation
            b.tail=b.head+m.to_3x3().col[1]*.15
            b.align_roll(m.to_3x3().col[2])
        bpy.ops.object.mode_set(mode='OBJECT')
        parts=[]
        rest={}
        for j,name in enumerate(names):
            bone=arm.data.bones[name]
            ob=bpy.data.objects.new(label+' '+name,bpy.data.objects[meshes[j]].data)
            scene.collection.objects.link(ob)
            ob.parent=arm
            ob.parent_type='BONE'
            ob.parent_bone=name
            ob.location=(0,-bone.length,0)
            ob.scale=(scale[j],)*3
            parts.append(ob)
            rest[j]=bone.matrix_local.inverted()@(bone.parent.matrix_local if bone.parent else Matrix.Identity(4))
        prev={}
        for f,world in enumerate(poses):
            for j in order:
                b=arm.pose.bones[names[j]]
                m=rest[j]@(world[parents[j]].inverted()@world[j] if parents[j]!=None else world[j])
                q=m.to_quaternion()
                if j in prev:q.make_compatible(prev[j])
                prev[j]=q
                b.rotation_quaternion=q
                b.location=m.translation
                b.keyframe_insert('location',frame=f+1)
                b.keyframe_insert('rotation_quaternion',frame=f+1)
        arm.animation_data.action.name=label+' | Advance and strike'
        arm.location.x=1.75 if index else -1.75
        for f in [0,18,44,69,78,82,99]:
            scene.frame_set(f+1)
            for j,ob in enumerate(parts):
                expected=arm.matrix_world@poses[f][j]@Matrix.Scale(float(scale[j]),4)
                delta=max(abs(a-b) for r,s in zip(expected,ob.matrix_world) for a,b in zip(r,s))
                assert delta<.0002,(label,f,j,delta)
    scene.frame_set(48)
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='MATERIAL'
                space.region_3d.view_location=(0,4,1.1)
                space.region_3d.view_distance=5
                space.region_3d.view_rotation=(.7071,.7071,0,0)
                space.region_3d.view_perspective='ORTHO'
    print('PASS 2 armatures, 34 joints, 200 frames, 238 attachment checks')
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Legion.blend'),compress=True)
