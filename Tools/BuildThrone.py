"""The Drowned Observatory. Blender +Y faces the eclipse. One unit is one metre."""
import runpy
from pathlib import Path
lib=runpy.run_path(str(Path(__file__).with_name('BuildPassage.py')))
globals().update({n:f for n,f in lib.items() if not n.startswith('_')})
rng.seed(719)
def group(name,origin=(0,0,0)):
    begin(name)
    bpy.data.collections[name]['origin']=origin
def finish(name):
    ob=flush(name)
    ob.location=ob.users_collection[0]['origin']
def pillar(x,y,h,w):
    lathe(x,y,[(-23,w*1.22,w*1.22),(0,w,w),(.74*h,w*.89,w*.89),(h,w*.66,w*.66),(h+3*w,.02,.02)],deep,8)
    for z,r in [(h*.38,.97),(h*.74,.92),(h,.74)]:
        rod((x,y,z-w*.24),(x,y,z),w*r,bronze,8)
        rod((x,y,z),(x,y,z+.07*w),w*r,gold,8)
    rod((x,y-w,0),(x,y-w*.7,h),.083*w,jade,5,.35)
    rod((x,y-w*.74,h),(x,y,h+2.3*w),.041*w,amber,4,.14)
def polar(a,r,z):return (cos(a)*r,65+sin(a)*r,z)
group('Basilica')
# Elliptical tiled plinth covering every corner of the navigable rectangle.
for i in range(12):
    n=12*(i+1)
    for j in range(n):
        def pt(k,d,h):
            a=(k+j)*tau/n
            return (3.25*(d+i)*cos(a),65+2.58*(d+i)*sin(a),h)
        p=[pt(.003,.004,0),pt(.997,.004,0),pt(.997,.996,0),pt(.003,.996,0)]
        face(p[::-1],rng.choice(tiles) if i<10 else slate)
        if i==11:face([p[3],p[2],pt(.997,.996,-7),pt(.003,.996,-7)],deep)
# Dark subfloor below the joints between radial pavers
for j in range(100):
    def basepoint(k):return (39*cos(k*tau/100),65+30.96*sin(k*tau/100),-.04)
    face([(0,65,-.04),basepoint(j),basepoint(j+1)],deep)
for i in range(3):
    x=(i-1)*16
    for r,w,c in [(5.8,.12,deep),(5.63,.055,gold),(4.83,.072,bronze),(4.73,.022,aqua),(1.17,.14,bronze)]:
        circle(x,65,.001,r,w,c,False,64,5)
    for j in range(32):
        a=tau*j/32
        box(x+5.25*cos(a),65+5.25*sin(a),.023,.56 if j%4==0 else .23,.088,.032,gold,a)
for r,w,c in [(8,.093,gold),(8.7,.05,bronze),(20.6,.13,deep),(21,.09,gold),(21.3,.031,jade),(24,.19,bronze),(24.6,.044,aqua),(27,.13,gold)]:
    circle(0,65,.005,r,w,c,False,112,5)
for i in range(96):
    a=tau*i/96
    box(*polar(a,22.5,.015),2.1 if i%4==0 else .78,.121,.046,gold if i%4==0 else bronze,a)
    if i%4==0:
        for s in [-1,1]:
            tube([polar(a,9,.038),polar(a+s*.074,13,.038),polar(a,20,.038)],.052,bronze,4)
            tube([polar(a,20,.046),polar(a+s*.026,18,.046),polar(a,15,.046)],.028,gold,4)
    if i%3==0:
        x,y=38.8*cos(a),65+30.8*sin(a)
        box(x,y,-3,1.53,1.4,6.3,bronze,a)
        if abs(x)>18:
            rod((x,y,0),(x,y,1.55),.56,deep,7,.44)
            lantern(x,y,1.14,1.37,amber)
# Bridge and closing gateway
box(0,30,-.51,12,21,.95,deep)
for s in [-1,1]:
    box(s*5.9,30,0,.24,21,.21,gold)
    pillar(s*13,37,27,3.6)
    pillar(s*17.6,37,18,1.4)
    for j in range(3):
        box(s*(10+j*.88),37,11,.68,2.66,24,stone if j==1 else bronze)
    for j in range(5):
        x=s*(40+j*3.3); y=47+13*j
        pillar(x,y,[20,39,30,52,18][j],2.35)
        if j:
            tube([(x-s*3.3,y-13,13),(x-s*2,y-7,9),(x,y,16)],.147,gold,5)
    # Water flows from a recessed bronze spillway. Both terraces share a sill profile.
    for side,y,top,width in [(40,70,13.58,27.5),(55,98,61.08,23.7)]:
        box(s*(side+4.2),y,(top-14)*.5,7.4,width+2,top+14,deep)
        box(s*(side+.85),y,top+.68,3.8,width+2,.84,stone)
        box(s*(side-.83),y,top+.42,.94,width+2,.29,gold)
        box(s*(side+.67),y,top-.62,1.34,width+.4,.37,bronze)
        for j in range(-7,8):
            yf=y+j*width/15
            box(s*(side+.53),yf,top+.57,3.12,.36,1.74,bronze)
            box(s*(side-1.14),yf,top+.62,.21,.17,.89,aqua if j%3==0 else gold)
        for sign in (-1,1):
            yf=y+sign*width*.5
            pillar(s*(side+.3),yf,top+2.7,1.91)
            lantern(s*(side-1.53),yf,top+1.09,2.4,amber)
    # altar under the giant's hand
    for r,z,c in [(7,-2,deep),(6.9,-1.1,bronze),(6.32,-.58,gold),(6.1,-.4,slate)]:
        rod((s*20,91,z-1.45),(s*20,91,z),r,c,10)
arch_x(37,-10,10,21,8,1.1,stone,gold,32,7)
arch_x(36.2,-10,10,20,8,.32,bronze,amber,32,5)
finish('01 | Astrolabe court, moorings and return gate')
# Terraced city and stratified spires beyond the breach.
for i in range(66):
    a=i*3.8832
    x=(1 if i%2 else -1)*rng.uniform(69,172)
    y=rng.uniform(-25,205)
    h=rng.uniform(10,68)
    w=rng.uniform(2,7)
    lathe(x,y,[(-34,w*1.46,w),(h-2,w,w),(h,w*.7,w*.7),(h+w*3,.01,.01)],slate if i%3 else deep,7,.086)
    rod((x,y,h-2),(x,y,h),w*1.09,bronze,7)
    for j in range(2):
        rod((x,y-w,h-9-j*6),(x,y-w,h-5-j*6),w*.077,amber,4)
for s in [-1,1]:
    for j in range(8):
        x=s*(29+j*7.5)
        pillar(x,153,15+30*sin(j*.48)**2,2.7)
        arch_x(153,min(x,x+s*7.5),max(x,x+s*7.5),9,4,.7,bronze,None,10,4)
    for z in [-8,5,10]:
        box(s*51,154,z,54,7,2,stone)
finish('02 | The drowned city')
group('Watcher',(53,101,0))
# Hollow votive statues carrying a vertical staff, mirrored across the chasm.
for z,r,c in [(-7,15,deep),(0,13,stone),(3,12,bronze),(5,11,deep)]:
    rod((0,0,z-6),(0,0,z),r,c,12)
lathe(0,0,[(5,12,8),(19,9,6),(46,6.5,5),(54,6,5),(69,12,7),(72,10,6),(76,4,4)],slate,26,.067)
for j in range(-6,7):
    tube([(j*1.72,-4,6),(j*1.34,-6,24),(j*.85,-5.56,50),(j*1.83,-6.44,69)],.5 if j%3 else .93,bronze if j%3==0 else deep,5)
for z,w in [(6,13),(48,7.67),(52,7.46),(69,13),(74,8)]:
    rod((0,0,z-1.7),(0,0,z),w,bronze,12)
    rod((0,0,z),(0,0,z+.31),w+.1,gold,12)
for s in [-1,1]:
    rod((s*11,0,68),(s*13,-6,54),4,stone,9,.68)
    rod((s*13,-6,54),(s*2,-12,59+s*2),3.2,stone,8,.76)
    rod((s*2,-12,59+s*2),(0,-13,58+s*2),2.7,bronze,8)
    for j in range(5):
        rod((s*(6+j),2,68),(s*(10+j*2),1,92-j*4),1.47,bronze,6,.014)
lathe(0,0,[(73,5,5),(81,7,7,-2),(87,5,4,-1),(95,.03,.1)],deep,12)
for s in [-1,1]:
    face([(0,-10,72),(s*6,-8,82),(s*4,-6,89),(0,-10,85)],bone)
    tube([(s*.32,-10.3,79),(s*4.9,-8.82,81.44)],.245,amber,5)
    rod((s*4,-5,82),(s*8,-4,102),1.18,gold,6,.04)
rod((0,-13,5),(0,-13,79),.86,bronze,10)
for r,c in [(5,bronze),(3.66,gold),(2.6,aqua)]:circle(0,-13,79,r,.24,c,True,36,5)
for r,c in [(16,bronze),(17,gold),(15.2,amber)]:circle(0,3,80,r,.28,c,True,52,5)
finish('03 | Keeper of the names')
group('Meridian',(0,162,89))
for r,w,c in [(39,.49,gold),(41,1.37,deep),(42.5,.18,amber),(47,.44,bronze),(51,.36,gold)]:
    circle(0,0,0,r,w,c,True,112,6)
for j in range(96):
    a=j*tau/96
    def spoke(r,d=0):return (r*cos(a+d),0,r*sin(a+d))
    rod(spoke(43),spoke(46 if j%4 else 54),.38,bronze,4,.35)
    if j%4==0:
        for s in [-1,1]:
            tube([spoke(41),spoke(48,s*.063),spoke(60 if j%8 else 68)],.33,gold,4)
        rod(spoke(48),spoke(56),.37,amber,5,.035)
finish('04 | Counter-rotating orrery')
group('CrownGate',(0,37,0))
for j in range(8):
    x=1.32*j+.65
    h=27.4-.047*x*x
    box(x,0,h*.5-1,1.29,1.34,h+2,deep if j%2 else slate)
    box(x+.57,.74,h*.5,.09,.16,h,bronze)
    box(x,.79,h*.5,.064,.1,13 if j%2 else 19,jade)
for r,c in [(8.74,gold),(8.2,bronze),(6.83,amber),(5.66,bronze)]:
    circle(0,1,11,r,.17,c,True,48,5,-pi/2,pi)
box(.17,1,12,.32,.24,30,gold)
finish('05 | The two leaves')
group('Reliquary',(0,104,39))
# Articulated diadem, split cheek plates, amber eyelids and pearl filigree.
for s in [-1,1]:
    for j in range(5):
        x=s*(.18+.066*j); y=-.52-.025*j
        face([(x,y,.29+j*.082),(s*.067,y-.071,-.77+j*.13),(s*(.34+j*.075),y,.03+j*.055)],bronze if j%2 else slate)
        tube([(x,y-.024,.29+j*.082),(s*.067,y-.08,-.77+j*.13)],.012,gold,5)
    for j in range(3):
        z=.18+j*.31
        tube([(s*.068,-.67,z),(s*.27,-.69,z+.045),(s*.43,-.64,z+.20)],.032,black,6)
        tube([(s*.08,-.711,z),(s*.27,-.714,z+.045),(s*.403,-.68,z+.173)],.018,amber,5)
    for j in range(8):
        tube([(s*.24,-.53,.45),(s*(.43+.094*j),-.55,.56+j*.043),(s*(.62+j*.162),-.48,2.58-j*.22)],.029,bronze,5)
    tube([(0,-.66,.49),(s*.41,-.65,1.1),(s*.07,-.51,1.75)],.024,gold)
    for j in range(3):
        tube([(s*.34,-.62,-.27),(s*(.41+.055*j),-.62,-.57),(s*(.37+.074*j),-.43,-1.09-j*.11)],.019,bronze)
for r,c in [(.18,bronze),(.129,gold),(.097,aqua)]:circle(0,-.68,1.12,r,.018,c,True,20,5)
rod((0,-.68,1.66),(0,-.74,-.87),.044,gold,5,.065)
finish('06 | Pearl veil and six eyes')
group('Quill',(18,127,29))
for j in range(11):
    a=.82-.147*j
    d=7.63+.56*sin(.81*j)-.118*j
    def feather(f,w,y):
        return (d*f*cos(a)-w*sin(a),y+f*f*.68,d*f*sin(a)+w*cos(a)+1.27*sin(f*2.38))
    for i in range(6):
        def edge(k,s):
            f=k/6
            return feather(f,s*(.34+.055*j)*sin(pi*f)**.66,-.084 if not s else .035)
        for s in [-1,1]:
            face([edge(i,0),edge(i,s),edge(i+1,s),edge(i+1,0)],deep if s<0 else slate)
        rod(edge(i,0),edge(i+1,0),.043,bronze,5)
    tube([feather(i/8,0,-.136) for i in range(3,9)],.013,amber if j%3 else aqua,4)
finish('07 | Flight feathers')
group('Votive',(26,85,14))
# Inlaid metal ridge and hollow sun at the guard. The existing blade points down local Z.
for s in (-1,1):
    edge=[(s*x,.01,z) for x,z in [(.35,-.79),(.87,-1.22),(.98,-1.86),(.95,-2.56),(.88,-3.38),(.74,-4.2),(.55,-4.94),(0,-5.69)]]
    for j in range(len(edge)-1):
        a,b=edge[j:j+2]
        d=(0,.29,a[2]);e=(0,.29,b[2])
        face([a,b,e,d],slate if s>0 else deep)
        face([(a[0],-.01,a[2]),(b[0],-.01,b[2]),(0,-.29,b[2]),(0,-.29,a[2])],slate)
    tube(edge,.048,gold)
    for side in (-1,1):
        tube([(s*.73,.12*side,-1.46),(s*.38,.29*side,-2.06),(s*.28,.29*side,-3.53),(0,.18*side,-5.43)],.036,amber,5)
        for i in range(7):
            z=-1.27-.45*i
            tube([(0,side*.31,z),(s*(.34-.018*i),side*.31,z-.14),(0,side*.31,z-.31)],.018,gold,4)
    tube([(0,0,-.61),(s*1.15,0,-.41),(s*1.54,0,.28)],.065,gold,6)
for r,c in [(.46,gold),(.37,aqua)]:circle(0,0,-.63,r,.046,c,True,24,5)
finish('09 | Votive edge')
group('Shoal',(0,65,0))
for j in range(78):
    x=rng.choice([-1,1])*rng.uniform(34,112);y=rng.uniform(41,167);z=rng.uniform(6,94)
    w=rng.uniform(.48,3.8)
    lathe(x,y,[(z-w*2,.08,.16),(z,w,w*.8),(z+w*.36,w*.79,w)],deep,6,.25)
    rod((x,y,z),(x,y,z+.17*w),w,bronze,6)
finish('08 | Drifting masonry')
scene.world=bpy.data.worlds.new('Totality');scene.world.color=(.04,.074,.124)
for y,z in [(45,2),(18,32),(79,6)]:
    c=bpy.data.cameras.new('Aperture');c.lens=16
    ob=bpy.data.objects.new(c.name,c);scene.collection.objects.link(ob)
    ob.location=(0,y,z);ob.rotation_euler=(V((0,105,32))-ob.location).to_track_quat('-Z','Y').to_euler()
    if y==45:scene.camera=ob
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA'
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.overlay.show_overlays=False
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'Throne.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportThrone.py'),run_name='__main__')
