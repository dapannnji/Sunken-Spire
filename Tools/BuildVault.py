"""Generate the editable Sunken Spire first act in Blender, Z up and +Y forward.
blender -b --factory-startup --python-exit-code 1 --python Tools/BuildVault.py
"""
import bpy, math, random, runpy
from mathutils import Vector as V
from math import sin,cos,pi,sqrt,tau
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.resolution_x=1600
scene.render.resolution_y=1000
bpy.context.preferences.filepaths.save_version=0
rng=random.Random(1234)
def material(name,tint,metal=0,rough=.55):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*(min(1,x*x) for x in tint),1)
    m['pigment']=list(tint)
    m.metallic=metal;m.roughness=rough
    return m
stone=material("01 | Drowned limestone",(.344,.407,.449))
deep=material("02 | Black basalt",(.106,.154,.203))
slate=material("03 | Soapstone",(.213,.288,.341))
bone=material("04 | Salt marble",(.704,.675,.57))
bronze=material("05 | Aged bronze",(.643,.39,.204),.78,.38)
gold=material("06 | Chased gold",(.995,.723,.349),.88,.26)
jade=material("07 | Verdigris",(.084,.385,.394),.47)
aqua=material("08 | Lumen",(.21,1.07,1.28))
amber=material("09 | Fire", (1.52,.575,.19))
rust=material("10 | Cinnabar",(.526,.074,.109))
moss=material("11 | Kelps",(.121,.361,.233))
fern=material("12 | Eelgrass",(.307,.549,.281))
black=material("13 | Silhouette",(.042,.076,.092))
tiles=[material("Floor | "+str(i),(.323+i*.024,.393+i*.023,.421+i*.024)) for i in range(5)]
materials=list(bpy.data.materials)
src=[];faces=[];mids=[];smooth=[]
def flush(name,width=0):
    if not faces:return
    m=bpy.data.meshes.new(name)
    m.from_pydata(src,[],faces)
    for mat in materials:m.materials.append(mat)
    m.polygons.foreach_set('material_index',mids)
    m.polygons.foreach_set('use_smooth',smooth)
    m.update()
    ob=bpy.data.objects.new(name,m);collection.objects.link(ob)
    ob.location=(0,center,0)
    if width:
        b=ob.modifiers.new('Worn edges','BEVEL');b.width=width;b.segments=1;b.limit_method='ANGLE';b.angle_limit=.6
        b.harden_normals=True
    src.clear();faces.clear();mids.clear();smooth.clear()
    return ob
def face(points,c,s=False):
    i=len(src);src.extend(points);faces.append(tuple(range(i,len(src))))
    mids.append(materials.index(c));smooth.append(s)
def mesh(points,polys,c,s=False):
    i=len(src);src.extend(points)
    for f in polys:
        faces.append(tuple(i+j for j in f));mids.append(materials.index(c));smooth.append(s)
def box(x,y,z,w,d,h,c,a=0):
    p=[(x+(u*w*cos(a)-v*d*sin(a))*.5,y+(u*w*sin(a)+v*d*cos(a))*.5,z+t*h*.5)
       for t in [-1,1] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh(p,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def rod(p,q,r,c,n=6,end=None):
    p,q=V(p),V(q)
    direction=(q-p).normalized()
    i=direction.cross(V((0,0,1)) if abs(direction.z)<.91 else V((0,1,0))).normalized()
    j=direction.cross(i)
    offsets=[cos(k*tau/n)*i+sin(k*tau/n)*j for k in range(n)]
    poly=[(a,(a+1)%n,n+(a+1)%n,n+a) for a in range(n)]
    poly.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
    mesh([p+r*b for b in offsets]+[q+(r if end is None else end)*b for b in offsets],poly,c)
def tube(path,r,c,n=5):
    verts=[];quads=[];basis=None
    for i,p in enumerate(path):
        d=(V(path[min(len(path)-1,i+1)])-V(path[max(0,i-1)])).normalized()
        if basis is None:basis=d.cross(V((0,0,1)) if abs(d.z)<.93 else V((0,1,0))).normalized()
        else:basis=(basis-d*d.dot(basis)).normalized()
        second=d.cross(basis)
        for j in range(n):
            a=tau*j/n
            verts.append(V(p)+r*(basis*cos(a)+second*sin(a)))
            if i:
                k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                quads.append((k,l,l+n,k+n))
    mesh(verts,quads,c,True)
def circle(x,y,z,r,w,c,vertical=False,m=44,n=5,a=0,span=tau):
    path=[]
    for j in range(m+1):
        t=a+span*j/m
        path.append((x+r*cos(t),y if vertical else y+r*sin(t),z+r*sin(t) if vertical else z))
    tube(path,w,c,n)
def lathe(x,y,rings,c,n=16,flute=0):
    # Each ring contains height, transverse radius, depth and optional drift.
    coords=[];polys=[]
    for i,row in enumerate(rings):
        h,w,d,*offset=row
        for j in range(n):
            a=tau*j/n;f=1+flute*(cos(7*a+.31*h)+.47*sin(4*a-h))
            coords.append((x+w*f*cos(a),y+d*f*sin(a)+(offset[0] if offset else 0),h))
            if i:
                k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                polys.append((k,l,l+n,k+n))
    mesh(coords,polys,c,True)
def seer(s,broken):
    x=s*7.59
    y=10.14
    # Robed, hooded guardians resting on corbels over the flood line.
    box(x,y+.55,6.28,3.04,2.62,.51,deep)
    for i in range(3):box(x,y+.48,6.63+.126*i,3.44-i*.22,2.65-i*.195,.118,gold if i==1 else stone)
    lathe(x,y,[(6.87,1.54,.92),(7.18,1.35,.84),(8.55,.86,.58),(9.41,1.07,.72),(10.33,1.34,.75),(10.77,1.09,.71),(11.02,.36,.46)],bone,36,.092)
    for j in range(-5,6):
        a=j*.225
        pts=[(x+sin(a)*w,y-cos(a)*d,h) for h,w,d in [(6.96,1.52,1.02),(7.66,1.23,.892),(8.53,.975,.69),(9.66,1.17,.78),(10.51,1.33,.81)]]
        tube(pts,.042 if j%2 else .069,bronze if j%2==0 else stone,5)
    lathe(x,y,[(10.35,.8,.84),(10.84,.97,.957),(11.07,.93,.965),(11.48,.832,.93),(11.96,.75,.81),(12.41,.372,.64),(12.72,.055,.18)],slate,22,.052)
    lathe(x,y-.83,[(10.59,.04,.09),(10.98,.34,.26),(11.48,.64,.34),(11.92,.46,.25),(12.13,.04,.037)],black,18)
    for j in (-1,1):
        tube([(x+j*h,y-.99+v,z) for h,v,z in [(.68,-.02,10.3),(.74,-.11,11.35),(.56,-.14,11.94),(0,-.22,12.43)]],.118,gold)
        rod((x+j*.035,y-1.23,11.265),(x+j*.48,y-1.161,11.435),.044,aqua,6,.008)
        if not(broken and j==s):
            tube([(x+j*1.03,y,10.23),(x+j*1.32,y-.48,9.64),(x+j*1.18,y-.77,8.87),(x+j*.52,y-1.18,9.34)],.355,stone,9)
            rod((x+j*.569,y-1.15,9.27),(x+j*.387,y-1.3,9.46),.275,gold,9)
            for k in range(4):
                rod((x+j*.465,y-1.24-.071*k,9.36),(x+j*.291,y-1.42-.075*k,9.86-.07*k),.064,bone,6,.035)
        for k in range(3):
            rod((x+j*.66,y+.33,10.1),(x+j*(1.66+k*.41),y+.48,12.28-k*.718),.296,bronze,7,.012)
    rod((x,y-1.27,10.92),(x,y-1.28,11.81),.088,gold,6,.011)
    for r,w,c in [(1.724,.095,gold),(1.93,.05,bronze),(1.612,.035,aqua)]:
        circle(x,y+.56,11.4,r,w,c,True,30,5,.21 if broken else 0,4.36 if broken else tau)
    for j in range(17 if not broken else 11):
        t=pi*j/16
        rod((x+1.68*cos(t),y+.56,11.4+1.68*sin(t)),(x+2.46*cos(t),y+.56,11.4+2.46*sin(t)),.109,gold,4,.006)
    for z0,z1,r1,r2 in [(8.96,9.49,.01,.287),(9.49,10.04,.287,.01)]:
        rod((x,y-1.62,z0),(x,y-1.62,z1),r1,aqua,6,r2)
def hanging(x,y,z,length,k):
    phase=rng.random()*tau
    path=[]
    for j in range(11):
        t=j*.1
        p=V((x+.31*t*sin(phase+7*t),y+.34*t*cos(phase+5*t),z-t*length))
        path.append(p)
        if j<1:continue
        for s in [-1,1]:
            a=phase+j*1.1+s*1.4
            size=rng.uniform(.23,.59)*(1.2-t*.62)*(1.29 if k==1 else 1)
            d=V((cos(a),sin(a),-.94))*size
            w=V((-sin(a),cos(a),.06))*size*.26
            m=p+d*.53+V((0,0,size*.16))
            face([p,m-w,p+d,m+w],rng.choice([moss,moss,fern,jade]))
    tube(path,.024,slate if k==2 else moss,3)
def vault(k):
    shade=[jade,stone,rust][k]
    lit=[aqua,amber,amber][k]
    # Broad bands of beveled tile frame a continuous, collision-free floor.
    for i in range(12):
        for j in range(12):
            x=i*2-11;y=j*2-11
            box(x,y,-.095,1.979,1.98,.19,rng.choice(tiles))
    flush('01 | Saltworn pavers',.016)
    box(0,0,-.27,24.36,24,.39,black)
    for s in (-1,1):
        for x,w,c in [(2.12,.035,bronze),(2.23,.024,gold),(9,.43,deep),(8.8,.055,bronze),(9.23,.05,gold),(10.94,.07,lit)]:
            box(s*x,0,.006,w,23.997,.012,c)
        for i in range(18):box(s*9.01,-11.45+1.34*i,.017,.294,.085,.013,gold if i%3==0 else stone,-s*pi*.21)
    for i in range(80):
        a=tau*i/80
        r=5.47
        if i%5==0:box(r*cos(a),r*sin(a),.018,.75,.127,.029,gold,a)
        else:box(r*cos(a),r*sin(a),.018,.31,.082,.026,bronze,a)
    for r,w,c in [(2.93,.035,bronze),(3.14,.021,shade),(5.19,.052,bronze),(5.73,.053,gold),(5.96,.089,deep),(6.06,.024,shade)]:
        circle(0,0,.009,r,w,c,False,64,4)
    for i in range(8):
        a=i*pi/4
        q=V((cos(a),sin(a),0));u=V((-sin(a),cos(a),0))
        def pt(r,x,h):return q*r+u*x+V((0,0,h))
        for j in (-1,1):
            face([pt(.48,0,.016),pt(3.35,j*.318,.017),pt(5.1 if i%2==0 else 4.38,0,.017),pt(3.35,0,.018)],gold if j==1 else bronze)
    flush('02 | Meridian compass')
    for s in (-1,1):
        for idx in range(1 if k else 0,5):
            y=-12+idx*6
            x=s*12.61
            box(x,y,6.62,1.784,1.835,14.86,deep)
            for z,w,h,c in [(.51,2.22,1.08,slate),(1.09,2.43,.13,bronze),(1.36,2.16,.39,stone),(7.91,2.21,.32,bronze),(8.27,2.6,.42,stone),(8.61,2.57,.105,gold),(9.23,2.34,1.09,deep),(12.28,2.73,.371,gold)]:
                box(x,y,z,w,w,h,c)
            for t in (-1,1):
                box(s*11.579,y+t*.579,4.7,.272,.326,6.24,stone)
                box(s*11.399,y+t*.576,4.83,.119,.126,5.904,bronze)
            box(s*11.678,y,4.699,.234,.704,6.29,shade)
            box(s*11.53,y,4.69,.091,.077,5.97,lit if idx%2==1 else gold)
        for i in range(4):
            y=-9+i*6
            for x,z,d,h,c in [(12.79,.78,2,1.56,deep),(12.04,1.54,.86,.23,bronze),(13.5,11.22,2.65,3.86,slate)]:
                box(s*x,y,z,d,5.82,h,c)
            for j in range(6):
                box(s*12.127,y-1.79+.72*j,2.24,.31,.25,1.28,stone)
            box(s*12.15,y,2.98,.54,4.43,.256,bronze)
            # Recessed lancets, with stepped inner gold borders and open sky beyond.
            for t in (-1,1):
                for x,w,c in [(12.12,.34,stone),(11.786,.093,bronze),(11.728,.044,gold),(12.281,.049,lit)]:
                    path=[(s*x,y+t*(2.31-.13*f-2.18*f**2),6.29+4.78*f-.63*f*f) for f in [a/12 for a in range(13)]]
                    tube(path,w,c,6)
                rod((s*12.02,y+t*1.92,2.9),(s*12.02,y+t*1.92,8.4),.129,gold,7)
            for j in range(3):
                h=9+6*rng.random()
                box(s*(18+j*2.12),y-1.92+j*1.94,h*.5-2,1.42,1.45,h+4,slate)
                box(s*(18+j*2.12),y-1.92+j*1.94,h,.51,1.63,.18,gold)
        # Far colonnade visible through the arcades, away from the combat space.
        for j in range(7):
            h=rng.uniform(6,27)
            box(s*(34+rng.random()*13),j*4.9-13,h-24,3.7,3.8,48,deep)
    flush('03 | Arcade and buttresses')
    # Doorway spans the full playable width. Nothing solid below 6 m.
    if k==0:
        box(0,-12.65,5.73,24.4,1.18,13.4,deep)
        for i in range(13):box(i*1.93-11.58,-12.013,4.72,.242,.231,9.5,bronze)
        for r,c in [(5.34,gold),(4.86,jade),(3.41,bronze)]:
            circle(0,-11.936,5.79,r,.097,c,True,48)
    box(0,12.11,8.94,23.66,1.17,6.14,deep)
    for z,d,h,c in [(5.925,1.52,.241,bronze),(6.13,1.58,.085,gold),(6.43,1.53,.493,stone),(6.78,1.67,.124,shade),(11.92,1.52,.31,bronze)]:
        box(0,12,z,23.91,d,h,c)
    for j in range(17):
        box((j-8)*1.36,11.434,9.43,1.309,.29,5.04,slate if j%2 else deep)
        box((j-8)*1.36,11.25,9.39,.073,.13,4.98,bronze)
    for s in (-1,1):
        for i in range(3):
            x=s*(10.94+i*.373)
            tube([(x,10.83,6.11),(x,10.91,8.68),(s*(8.98+.32*i),10.98,11.26),(s*5.25,10.95,13.5+i*.48),(s*.036,10.92,14.41+i*.48)],.16 if i!=1 else .057,stone if i==0 else gold,6)
        for h,w,d,c in [(1.12,.162,.465,bronze),(.36,.444,.847,deep),(.78,.062,.637,gold)]:
            box(s*6.6,7.2,.017,w,d,.024,c)
        for r,w,c in [(1.29,.061,bronze),(1.51,.026,gold)]:
            circle(s*6.6,7.2,.012,r,w,c,False,28)
    flush('04 | Gate and sockets')
    if k==0:
        seer(-1,False);seer(1,True)
    if k==1:
        # Flooded observatory: split circular tracks with hanging pendulums.
        for s in (-1,1):
            for j in range(3):
                x=s*(5.83+j*1.99)
                h=6.48+rng.random()*2.414
                rod((x,9.47,13.33),(x,9.47,h),.036,bronze)
                circle(x,9.47,h,.709,.069,gold,True,26)
                rod((x,9.47,h-.71),(x,9.47,h),.01,amber,5,.297)
                rod((x,9.47,h),(x,9.47,h+.71),.297,amber,5,.01)
    if k==2:
        for side in (-1,1):
            for j in range(3):
                x=side*(5.68+1.972*j)
                top=13.86-.218*j
                for p in range(10):
                    u=p*.1;v=u+.1
                    def banner(t,b):
                        return (x+1.78*(t-.5),9.19+.155*cos(15*t)-b*.39,top-b*(6.9-.74*j+1.22*(1-abs(t*2-1))))
                    face([banner(u,1),banner(v,1),banner(v,0),banner(u,0)],rust if p not in (0,9) else bronze)
                for v,w,r in [(10.19,.073,1.219),(9.12,.045,.74)]:
                    rod((x,8.57,v-r),(x,8.57,v+r),w,gold,5)
                circle(x,8.57,10.1,.595,.047,gold,True,20)
    # Solar relief with a distinct silhouette and colour in each room.
    cx=0;cy=10.34;cz=9.55;r=[2.46,3.065,3.23][k]
    for rad,w,c in [(1.03,.154,bronze),(.931,.057,gold),(.847,.063,lit),(.72,.103,shade)]:
        circle(cx,cy,cz,r*rad,w,c,True,56,6)
    for j in range(40):
        a=j*tau/40;w=r*(1.38 if j%5==0 else 1.161)
        rod((r*.97*cos(a),cy,cz+r*.97*sin(a)),(w*cos(a),cy,cz+w*sin(a)),.097,gold,4,.01)
    if k==2:
        rod((0,cy+.37,cz),(0,cy-.27,cz),r*.71,black,48)
        circle(0,cy-.32,cz,r*.707,.062,amber,True,50)
    for i in range(k+1):
        x=(i-k*.5)*.754
        rod((x,cy-.48,cz-1.41),(x,cy-.48,cz),.002,gold,5,.31)
        rod((x,cy-.48,cz),(x,cy-.48,cz+1.41),.31,lit,5,.002)
    flush('05 | Guardians and tide seals')
    # Segmented dome above the entablature. Missing voussoirs open up real holes.
    sectors=24
    def roof(a,t):
        scale=12.64/max(abs(sin(a)),abs(cos(a)))
        r=scale*(1-t)+4.18*t
        return (cos(a)*r,sin(a)*r,11.73+6.23*sin(1.397*t)+k*.487*t)
    for j in range(sectors):
        a=j*tau/sectors
        for step in range(5):
            gap=((j in [2,3,4,10,18,19,20] and step>=2) if k==0 else
                 (j in [1,2,3,4,5,9,12,13,14,17,18,19,20,21] and step>=(j%3)) if k==1 else (j%4==1 and step>=1))
            if gap or (step==4 and (j+k)%5==0):continue
            b=a+tau/sectors-.003
            t=step*.2
            face([roof(a,t),roof(a,t+.197),roof(b,t+.197),roof(b,t)],deep if step%2 else slate)
        path=[roof(a,j/12) for j in range(13)]
        tube(path,.19 if j%3==0 else .111,stone if j%3==0 else bronze,6)
        tube([(x,y,z-.19) for x,y,z in path],.05,lit if j%3==0 else gold,4)
    ztop=roof(0,1)[2]
    for r,h,w,c in [(4.18,ztop,.301,bronze),(4.09,ztop-.36,.046,lit),(4.42,ztop-.34,.083,gold),(3.77,ztop+.19,.124,shade)]:
        circle(0,0,h,r,w,c,False,64,6)
    for i in range(14):
        a=tau*i/14
        x,y=4.21*cos(a),4.21*sin(a)
        d=ztop-rng.uniform(1.74,4.76)
        rod((x,y,ztop),(x,y,d),.035,bronze,5)
        rod((x,y,d),(x,y,d-.95),.154,lit,5,.003)
    flush('06 | Broken coffered vault')
    for i in range([42,75,25][k]):
        if i%3==0:
            a=rng.uniform(0,tau)
            x,y=4.21*cos(a),4.21*sin(a)
            hanging(x,y,ztop-.13,rng.uniform(2,7),k)
        elif i%3==1:
            x=rng.choice([-1,1])*rng.uniform(3.3,11)
            hanging(x,11.132,7.02,rng.uniform(1,3.36),k)
        else:
            hanging(rng.choice([-1,1])*11.57,rng.uniform(-10,10),8.36,rng.uniform(1.86,5.1),k)
    flush('07 | Hanging marine garden')
    for s in [-1,1]:
        for i in range(103):
            x=s*rng.uniform(10.12,11.67);y=rng.uniform(-11.64,11.42)
            r=rng.uniform(.059,.38)
            h=r*.27 if abs(x)<11.26 else r*1.49
            points=[(x+r*f*cos(a),y+r*.83*f*sin(a),-.019) for a,f in [(j*1.2566,rng.uniform(.73,1.16)) for j in range(5)]]
            top=(x+r*.18,y+r*.214,h)
            mesh(points+[top],[(j,(j+1)%5,5) for j in range(5)],rng.choice([slate,deep,stone,bone]))
        for i in range(31):
            x=s*rng.uniform(11.34,11.67);y=rng.uniform(-11,11)
            for j in range(5):
                tip=V((x+rng.uniform(-.216,.216),y+rng.uniform(-.437,.437),rng.uniform(.27,.96)))
                p=V((x,y,.01));mid=(tip+p)*.5+V((-.071*s,0,.139))
                w=V((.05*cos(j),.09*sin(j),.046))
                face([p,mid-w,tip,mid+w],rng.choice([moss,jade,fern]))
    flush('08 | Flotsam')
for k,name in enumerate(['Court','RelayVault','SunVault']):
    center=-134.5+k*24
    collection=bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    vault(k)
    cam=bpy.data.cameras.new(name+' lens')
    cam.lens=16
    obj=bpy.data.objects.new(name+' | Sightline',cam)
    collection.objects.link(obj);obj.location=(0,center-9.45,1.65)
    obj.rotation_euler=(V((0,center+7.46,6.22))-obj.location).to_track_quat('-Z','Y').to_euler()
    if k==0:scene.camera=obj
    for s in [-1,1]:
        light=bpy.data.lights.new('Lumen','POINT');light.energy=3700;light.shadow_soft_size=3
        light.color=(.4,.72,1) if s<0 else (1,.548,.23)
        obj=bpy.data.objects.new('Preview | Lumen',light);collection.objects.link(obj)
        obj.location=(s*6,center+4,6)
# Beam cards use explicit corner UVs and are instanced by the game in each room.
collection=bpy.data.collections.new('LightVeil');scene.collection.children.link(collection)
center=0
for x,y,h,dx,dy,w in [(-11.72,-3,8.75,7.4,4.72,1.68),(-11.7,3,9.06,7.65,3,1.53),(11.64,3.3,8.64,-6.8,4,1.29),(2.75,1.6,17.84,-6.4,3.15,2.02),(-.42,-.42,17.5,-6.78,2.33,1.45)]:
    for a in [.42,2.01]:
        p=V((x,y,h));q=p+V((dx,dy,.05-h));u=V((cos(a)*w,sin(a)*w,0))
        face([p-u,p+u,q+u*1.59,q-u*1.59],aqua)
beam=flush('09 | Light volume proxies')
uv=beam.data.uv_layers.new(name='Beam')
for poly in beam.data.polygons:
    for i,xy in zip(poly.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=xy
beam.hide_render=True;beam.display_type='WIRE'
scene.world=bpy.data.worlds.new('Blue hour');scene.world.color=(.087,.159,.24)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.shading.color_type='MATERIAL';space.shading.show_cavity=True
            space.overlay.show_overlays=False
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'SunkenHalls.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportVault.py'),run_name='__main__')
