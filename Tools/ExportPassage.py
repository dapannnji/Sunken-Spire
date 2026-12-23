"""Export the six level 2/3 collections of SunkenPassage.blend in the in-game format."""
from pathlib import Path
import bpy,struct
from mathutils import Vector
root=Path(__file__).resolve().parents[1]/'Content'/'Spire'
deps=bpy.context.evaluated_depsgraph_get()
pack=struct.Struct('<9f').pack
titles=globals().get("titles",('Skiff','Trench','Outbound','Inbound','Expedition','Viaduct'))
for title in titles:
    buf=bytearray()
    for ob in bpy.data.collections[title].all_objects:
        if ob.type!='MESH':continue
        ev=ob.evaluated_get(deps)
        mesh=ev.to_mesh()
        mat=ev.matrix_world.copy()
        mat.translation-=Vector(bpy.data.collections[title].get("origin",(0,0,0)))
        nm=mat.to_3x3().inverted().transposed()
        mesh.calc_loop_triangles()
        pos=[mat@v.co for v in mesh.vertices]
        normals=mesh.corner_normals
        for t in mesh.loop_triangles:
            if t.area<1e-8:continue
            rgb=mesh.materials[t.material_index]['pigment']
            for vert,loop in zip(t.vertices,t.loops):
                x,y,z=pos[vert]
                i,j,k=(nm@normals[loop].vector).normalized()
                if not .98<i*i+j*j+k*k<1.02:raise ValueError((title,ob.name,vert))
                buf.extend(pack(x,z,-y,i,k,-j,*rgb))
        ev.to_mesh_clear()
    assert len(buf)>0 and len(buf)%108==0
    (root/(title+'.spm')).write_bytes(buf)
    print('Passage export',title,len(buf)//108,'triangles')
