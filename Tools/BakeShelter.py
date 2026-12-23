"""Offline short-range visibility for each exported environment corner. Run in Blender."""
import math, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'Content'/'Spire'
def bake(name,reach):
    data=np.fromfile(root/(name+'.spm'),dtype='<f4').reshape(-1,9)
    points=data[:,:3].tolist()
    tree=BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)],all_triangles=True)
    unique,index=np.unique(np.round(data[:,:6],4),return_inverse=True,axis=0)
    index=index.ravel()
    dirs=[]
    for i in range(12):
        a=i*2.399963; t=(i+.55)/12
        dirs.append((math.sqrt(t)*math.cos(a),math.sqrt(t)*math.sin(a),math.sqrt(1-t)))
    result=bytearray()
    for x,y,z,i,j,k in unique.tolist():
        n=Vector((i,j,k)).normalized()
        s=n.cross(Vector((0,1,0) if abs(j)<.86 else (1,0,0))).normalized()
        t=n.cross(s)
        # Slight clearance prevents coplanar seams and floor inlays from self-shadowing.
        o=Vector((x,y,z))+n*min(.039,.029*reach)
        shade=0
        for a,b,c in dirs:
            dist=tree.ray_cast(o,s*a+t*b+n*c,reach)[3]
            if dist is not None:
                shade+=(1-dist/reach)**1.5
        result.append(round(255*(1-.86*min(1.,shade/10.5))))
    mask=np.frombuffer(result,dtype=np.uint8)[index]
    assert len(mask)==len(data) and mask.max()>210 and mask.min()<199
    (root/(name+'.ao')).write_bytes(mask.tobytes())
    print(name,len(unique),len(mask),mask.min(),mask.max(),flush=True)
for n,r in [('Court',2.4),('RelayVault',2.4),('SunVault',2.4),('Outbound',2.3),('Inbound',2.3),('Skiff',1.16),('Harbour',5),('LostCity',5),('DeepRift',6),('KingsReach',5),('Basilica',4.2),('Watcher',4.6)]:
    bake(n,r)
