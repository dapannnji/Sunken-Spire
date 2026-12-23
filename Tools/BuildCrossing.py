"""The long voyage. Blender +Y is travel, +X starboard, Z is metres above deck."""
import runpy
from pathlib import Path
lib=runpy.run_path(str(Path(__file__).with_name("BuildPassage.py")))
globals().update({n:f for n,f in lib.items() if not n.startswith('_')})
rng.seed(319)
def group(name,at=(0,0,0)):
    begin(name)
    bpy.data.collections[name]['origin']=at
# Compose each collection in local space. Rod and tube helpers already transform their points.
def flush(name):
    ob=lib['flush'](name)
    ob.location=ob.users_collection[0]['origin']
    return ob
def spindle(x,y,h,w,tilt=0,tone=slate):
    # Salt encrusted towers, often listing into the channel.
    a=(x,y,-7);b=(x+tilt,y,h)
    rod(a,b,w,tone,8,.72)
    for z,r,c in [(-1,1.09,bronze),(.21,1,stone),(h*.67,.889,bronze),(h-.67,.85,stone),(h,.89,gold)]:
        xx=x+tilt*(z+7)/(h+7)
        rod((xx,y,z-.32),(xx,y,z),r*w,c,8)
    for s in [-1,1]:
        tube([(x+s*.56*w,y-w*.76,-1),(x+tilt+s*.41*w,y-w*.578,h)],.132,bronze,4)
    rod(b,(x+tilt*1.32,y,h+w*2.6),w*.72,deep,8,.012)
    rod((x+tilt,y,h+.14),(x+tilt*1.19,y,h+w*1.87),w*.079,aqua,5,.035)
def chain(start,end,n):
    for i in range(n):
        x,y,z=V(start).lerp(V(end),i/n)
        d=(V(end)-V(start)).normalized()
        u=d.cross(V((0,1,0))).normalized()
        if i%2:u=d.cross(u)
        tube([V((x,y,z))+2.17*cos(k*tau/12)*d+.93*sin(k*tau/12)*u for k in range(13)],.318,bronze if i%3 else gold,5)
def skiff(x,y,z,h):
    for s in [-1,1]:
        path=[(x+s*w,y+dy,z+t) for dy,w,t in [(-9,.2,1.9),(-6,2.29,1),(-1,2.84,.4),(4,2.32,-.59),(8,.05,-.39)]]
        for p,q in zip(path,path[1:]):
            face([p,q,(x,q[1],q[2]-3),(x,p[1],p[2]-3)],slate)
        tube(path,.15,gold,5)
        rod((x,y,z),(x+s*1.9,y-3,z+3),.21,bronze)
    rod((x,y,z-2),(x+1.65,y,z+h),.216,deep,7,.45)
    face([(x+1.65,y,z+h-.4),(x+.59,y,z+1.27),(x-3,y,z+1.6),(x-2,y,z+h*.56)],rust)
group('Harbour')
for s in [-1,1]:
    for i in range(5):
        y=9+i*15
        x=s*(18+2*sin(i))
        box(x,y,-1.53,8,12,3.12,deep)
        box(x,y,.06,8.45,12.49,.37,stone)
        box(x,y,.34,8.5,12.53,.15,bronze)
        spindle(x+s*3,y,9+(i*7)%18,2.36,s*(i%3))
        for sign in [-1,1]:
            lantern(x-s*3.62,y+sign*4.42,.44,2.16,amber)
            box(x-s*3.38,y+sign*4.42,-.4,.14,1.2,1.75,aqua)
        if i%2==1:
            skiff(s*13.56,y+2,-1,7.2)
        if i<4:arch_y(s*23,y,y+15,7,7,.94,stone)
    for j in range(8):
        x=s*(33+rng.randrange(8,19));y=-8+j*13
        box(x,y,2,8,8,rng.uniform(17,52),deep)
    spindle(17*s,57,29,4,0,stone)
    chain((s*16,56,29),(s*12.6,34,-3),11)
    for i in range(6):
        box(16*s,54.1,6+i*2.6,1.93,.41,1.8,rust if i%2 else bronze)
arch_x(57,-16,16,17,12,1.09,stone)
arch_x(56.6,-16,16,15.72,12,.215,gold)
for r,w,c in [(4.6,.38,bronze),(4.12,.105,amber),(3.37,.127,gold)]:
    circle(0,56.16,21,r,w,c,True,35)
rod((0,56,15.1),(0,56,24.9),1.12,amber,6,.012)
flush('01 | Abandoned harbour and chain winches')
group('LostCity')
for s in [-1,1]:
    for i in range(9):
        y=79+i*13.2
        x=s*(18.9+rng.random()*8.1)
        h=rng.uniform(13,43)
        spindle(x,y,h,3.76,s*rng.uniform(-2,8),stone if i%3 else jade)
        for j in range(3):
            box(x+s*(6+j*7),y-4,h*.41,6.39,5.24,h+sin(j+i)*16,slate if j==0 else deep)
        if i%3:
            arch_y(s*18.2,y-12,y,12.2,6.85,.86,stone)
            for j in range(4):
                hanging(s*17.9,y-j*2.9,15.25,6+rng.random()*5)
    for y in (91,173):
        box(s*18.5,y,13.1,9.8,8.39,1.06,stone)
        box(s*18.4,y,12.6,10.1,8.88,.29,bronze)
    for i in range(7):
        box(s*(35+6*i),rng.uniform(95,182),11,6,8,38+18*sin(i),deep)
flush('02 | The lopsided bell towers')
# Wreck spanning the lane. Port side is submerged. The broken keel is a
# permanent 23 m opening at sea level, wider than the full collision envelope.
def hull(x,a,scale=1):
    y=134+.145*x
    d=9.4*scale*cos(a);h=12.7*scale*sin(a)
    return (x,y+d,9.45+.156*x+h)
for s in [-1,1]:
    segments=[s*q for q in [11.8,14,19,25,32,41,49,57,65]]
    for i,(x,x2) in enumerate(zip(segments,segments[1:])):
        for j in range(20):
            a=j*tau/20;b=a+tau/20
            if (i==0 and j%4) or (i in (1,2) and j in (6,14,15)) or (i*17+j*5)%29==17:continue
            face([hull(x,a),hull(x2,a),hull(x2,b),hull(x,b)], [deep,slate,stone,slate,deep][(i+j//3)%5])
        tube([hull(x,a*tau/28,1.019) for a in range(29)],.266,bronze if i%2 else gold,6)
        for j in [4,7,9,11,14]:
            tube([hull(x,j*tau/20,1.032),hull(x2,j*tau/20,1.032)],.142,bronze,5)
        for j in range(3):
            d=x+(x2-x)*(.2+.32*j)
            tube([hull(d-.34,2.95,1.02),hull(d+.34,2.95,1.02)],.26,amber if (i+j)%3 else black)
    for i in range(8):
        k=s*(12.36+i*1.35)
        rod(hull(k,2.53),hull(k+s*1.44,1.74,1.39),.45,bronze,5,.09)
    for j in range(5 if s==1 else 0):
        a=1.19+j*.32
        tube([hull(q,a,1.034) for q in [-14,-9,0,8,15]],.37,slate if j%2 else bronze,6)

    for j in range(11):
        x=s*(12+j*.93)
        hanging(x,124+.145*x,13.1+.156*x,rng.uniform(2,7))
    chain((s*17,129,16),(s*12,112,-2.2),8)
# Split upper deck, glass observation bridge and swept prow.
for k in range(4):
    a=1.1+.36*k
    for x in [-14,-7,0,7]:
        face([hull(x,a),hull(x+7,a),hull(x+7,a+.36),hull(x,a+.36)],slate if k%2 else deep)
for a in [2.5,2.72]:
    tube([hull(q,a) for q in [-16,-8,0,8,16]],.38,gold)
for x in range(-15,31,3):
    z=21.76+.156*x
    box(x,132+x*.145,z,3.01,8.6,3.52,deep)
    box(x,127.66+x*.145,z+.06,2.82,.21,1.28,amber if x%4 else jade)
    box(x,132+x*.145,z+1.84,3.22,9.16,.46,bronze)
for x in (6,13):
    y=132+.145*x
    rod((x,y,20),(x-6,y,47),.53,bronze,7,.26)
    rod((x-9,y,36),(x+3,y,37.72),.29,gold,6)
    face([(x-9,y,36),(x-3.46,y,36.7),(x-.95,y,27),(x-4.18,y,28),(x-6.7,y,26.5)],rust)
    tube([(x-5.6,y,46),(x-11,y-1,34),(x-22,y-1,24)],.123,bronze,5)
for r,w,m in [(3.38,.29,bronze),(2.96,.114,aqua),(2.37,.137,gold)]:
    circle(0,124,18.1,r,w,m,True,36,5)
for i in range(3):rod(((i-1)*1.03,123.88,16.82),((i-1)*1.03,123.88,19.44),.223,aqua,5)
flush('03 | Expedition wreck, fractured hull and signal lanterns')
group('DeepRift')
for s in [-1,1]:
    for i in range(23):
        x=s*rng.uniform(31 if i<8 else 47,71);y=188+i*6.24
        h=rng.uniform(6,48)
        rod((x,y,-26),(x+s*rng.uniform(1,12),y,h),rng.uniform(6,15),deep if i%3 else black,7,.19)
        for j in range(3):
            off=s*(3.6*j+1.4)
            rod((x+off,y,-5),(x+off+1.2*s,y,h*.52),2.54,jade if i%4==0 else slate,5,.08)
        for j in range(4):
            x1=s*(21+rng.uniform(0,7));y1=y+j*1.24
            rod((x1,y1,-5),(x1+1,y1+.43,rng.random()*3.4),.28,jade,5,.15)
    for y in (197,315):
        spindle(s*18,y,14,3.58,6*s,deep)
        for n in range(3):
            circle(0,y+n,1,19.3+.62*n,.39 if n!=1 else .098,bronze if n!=1 else aqua,True,22,6,.13 if s==1 else pi-.84,.7)
flush('04 | Basalt abyss')
group('KingsReach')
for s in [-1,1]:
    for i in range(7):
        y=325+i*14.6
        spindle(21*s,y,16+3*i,3.67,0,slate)
        if i!=4: arch_y(21*s,y-14.6,y,11,8,.66,bronze)
        for j in range(4):
            box(s*(31+j*7),y,5,5,6,32+j*8,deep)
        if i<4:
            rod((s*20,y,17),(s*13,y,17),.22,gold,5)
            face([(s*14,y,17),(s*18,y,17),(s*18,y,6),(s*16,y,4),(s*14,y,6)],rust)
            circle(s*16,y-.19,12,1.25,.11,gold,True,16)
    box(s*22,391,19,12,9,47,deep)
    for j in range(4):
        box(s*(16.5+j*2.7),385.8,17,1.18,1.6,39,bronze if j%2 else stone)
        box(s*(16.5+j*2.7),384.9,21,.16,.33,24,amber)
    rod((s*20,391,40),(s*21,391,67),4.2,slate,8,.05)
for y,w,c in [(391,1.43,stone),(389,.47,gold),(388,.17,amber)]:
    arch_x(y,-17,17,31,14,w,c)
for r,w,c in [(5,.6,gold),(4.4,.165,amber),(3.67,.27,bronze)]:circle(0,387,40,r,w,c,True)
flush('05 | The sunken threshold')
group('FloodDoor',(0,391,0))
box(8.18,0,13.43,16.36,2.4,34.4,deep)
for i in range(7):
    x=i*2.35+.94
    box(x,-1.31,14,2.24,.38,32.88,slate if i%2 else jade)
    box(x-1,-1.59,14,.113,.25,32.82,bronze)
for r,w,m in [(14.42,.52,bronze),(13.64,.139,gold),(11.85,.26,amber),(10.95,.29,bronze),(6.76,.28,gold),(5.91,.096,aqua)]:
    circle(0,-1.88,10,r,w,m,True,36,6,-pi/2,pi)
for j in range(25):
    a=pi*j/24-pi/2
    rod((7.18*cos(a),-1.89,10+7.18*sin(a)),(10.48*cos(a),-1.89,10+10.48*sin(a)),.23,gold if j%3 else amber,4,.44)
box(.33,-1.86,13,.36,.48,34,amber)
flush('06 | Portcullis leaf, mirrored by UE')
group('Cascade',(-14.4,91,0))
for j in range(11):
    y=(j-5)*.69
    dx=.42*sin(j*4.51)
    for k in range(9):
        f=k/9;g=(k+1)/9
        def water(t,side):
            return (dx+2.34*t+.47*sin(t*pi),y+side*.392*(1+.29*t),13.68-16.14*t)
        face([water(f,-1),water(f,1),water(g,1),water(g,-1)],aqua)
flush('07 | Falling water')
# Long-finned, plated filter feeder. Elliptic cross sections and a flexible tail.
group('Sounder',(0,272,2))
scale=material("14 | Cobalt scales",(.083,.204,.295),.34,.36)
belly=material("15 | Nacre",(.426,.635,.625),.19,.44)
materials.extend([scale,belly])
spine=[(-39,.16,.21,1.65),(-36,1.36,1,1.03),(-32,1.04,1.08,.6),(-26,1.61,1.66,.32),(-20,2.65,2.37,.36),(-14,3.93,3.34,.5),(-8,5.75,4.37,.35),(-1,7.34,5.34,.07),(5,8.22,5.85,0),(10,7.99,5.67,.16),(14,7.43,5.19,.47),(18,6.12,4.4,.42),(21,4.7,3.42,.27),(23,3.09,2.39,.12),(24.41,1.36,1.19,.09),(24.82,.04,.04,0)]
def shell(i,a,inflate=1):
    x,w,h,o=spine[i]
    return (x,w*cos(a)*inflate,h*sin(a)*inflate+o)
for j in range(40):
    a=j*tau/40;b=(j+1)*tau/40
    verts=[shell(i,t) for i in range(len(spine)) for t in (a,b)]
    mat=belly if sin((a+b)/2)<-.32 else (scale if j%7 else jade)
    mesh(verts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(spine)-1)],mat,True)
for side in [-1,1]:
    def surface(i,a,scale=1):
        return shell(i,a if side==1 else pi-a,scale)
    for i in range(4):
        tube([surface(j,-.247-.149*i,1.012) for j in range(3+i,16)],.091,slate if i else aqua,5)
    for i in range(6,11):
        tube([surface(i,.14+.151*j,1.026) for j in range(10)],.174,slate,6)
        tube([surface(i,.19+.143*j,1.054) for j in range(6)],.064,aqua,4)
    for j in range(3):
        tube([surface(k,.4+j*.26+.093*sin(k*1.47),1.03) for k in range(2,15)],.058,aqua,4)
    for i in range(18):
        f=i*.35+4
        a=int(f);v=V(surface(a,.041,1.037)).lerp(V(surface(a+1,.041,1.037)),f-a)
        rod(v,v+V((0,.173*side,0)),.11 if i%3 else .216,aqua,7)
    for i in range(3):
        x,y,z=surface(12-i,.17,1.031)
        rod((x,y,z),(x,y+.34*side,z),.94-i*.153,black,19)
        rod((x,y+.315*side,z),(x,y+.465*side,z),.49-i*.095,amber,12)
    # Pectorals and flukes have a raised leading edge and a feathered trailing edge.
    for fin in (0,1):
        rows=[(8,-6,4,.07),(5,-9,8,.47),(-1,-13,13,1.64),(-10,-17,18,3.83),(-18,-18.4,20,5.67)] if not fin else [(-29,-38,.21,.76),(-31,-39,4,1.21),(-35,-41,9,2.12),(-41,-42,13,4.43)]
        def finpoint(i,t):
            x1,x2,y,z=rows[i]
            return (x1+(x2-x1)*t,y*side,z+sin(t*pi)*1.06-.65*t)
        for j in range(8):
            for i in range(len(rows)-1):
                face([finpoint(i,j/8),finpoint(i+1,j/8),finpoint(i+1,(j+1)/8),finpoint(i,(j+1)/8)],jade if j==1 else scale,True)
        for j in [0,.24,.86]:
            tube([finpoint(i,j) for i in range(len(rows))],.15 if j==0 else .09,belly if j==0 else aqua)
    for k in range(3):
        tube([(22,side*2.53,-.72),(25,side*(4+k),-1.14),(27,side*(5+k*1.1),-2.31),(24,side*(7+k*1.67),-3.13)],.091,aqua,5)
for i in range(5,12):
    x,_,h,o=spine[i]
    rise=7.76-abs(i-8)*1.88
    for side in [-1,1]:
        face([(x+1.56,side*.23,h+o-.34),(x-1.56,side*.24,h+o-.54),(x-rise,0,h+o+rise),(x-.05,side*.13,h+o+rise*.39)],scale)
    rod((x+.21,0,h+o+.07),(x-rise,0,h+o+rise),.19,jade,6,.046)
    rod((x-.38,0,h+o+.51),(x-rise,0,h+o+rise),.093,aqua,5,.21)
flush('08 | Sounder, 67 metre deep-sea migrant')
# A distant apparition at the head of the canal. One piece, unlit dissolving silhouette.
group('Omen',(0,451,0))
def plate(coords,depth,c):
    pts=[(x,depth,z) for x,z in coords]
    face(pts,c)
plate([(-54,-13),(-47,10),(-21,18),(-15,30),(0,36),(15,30),(21,18),(47,10),(54,-13)],0,black)
plate([(-17,25),(-7,12),(0,9),(7,12),(17,25),(11,36),(0,41),(-11,36)],-1,slate)
for s in (-1,1):
    for i in range(5):
        x=s*(10+i*6)
        plate([(x,12),(x+s*(9+i),44-i*4),(x+s*10,18),(x+s*9,-3)],1,deep)
    for i in range(4):
        x=s*(2+i*3.7)
        plate([(x,27-i),(x+s*(1+i*2),54-i*4.2),(x+s*4,31-i)],-2,deep)
    plate([(s*.73,24),(s*11,26.89),(s*7.8,24.32),(s*2.78,23.26)],-3,amber)
    tube([(s*.93,-3.4,27),(s*10,-3.4,29.5),(s*17,-2.5,35.3)],.32,bronze)
flush('09 | The warning')
for ob in bpy.data.collections['Sounder'].objects:
    for poly in ob.data.polygons:poly.use_smooth=True
scene.world=bpy.data.worlds.new('Below twilight');scene.world.color=(.075,.178,.275)
for y,z,d in [(13,3,59),(71,5,132),(222,4,272),(330,5,391)]:
    camera=bpy.data.cameras.new(str(y)+'m');camera.lens=18
    ob=bpy.data.objects.new(camera.name,camera);scene.collection.objects.link(ob)
    ob.location=(0,y,z);ob.rotation_euler=(V((0,d,12))-ob.location).to_track_quat('-Z','Y').to_euler()
    if y==71:scene.camera=ob
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
            space.shading.color_type='MATERIAL';space.shading.show_cavity=True
            space.overlay.show_overlays=False
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'Crossing.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportCrossing.py'),run_name='__main__')
