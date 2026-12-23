"""Atlas, keeper of the lunar tide. All plates use local joint coordinates.
Coordinates in this file are lateral, height, and relief towards the viewer.
Run with Blender --background --factory-startup --python-exit-code 1 --python Tools/BuildRegent.py
"""
import runpy,struct
from pathlib import Path
lib=runpy.run_path(str(Path(__file__).with_name('BuildPassage.py')))
globals().update({n:f for n,f in lib.items() if not n.startswith('_')})
pearl=material("21 | Mother of pearl",(.83,.858,.805),.15,.26)
ash=material("22 | Glaucous shell",(.44,.583,.62),.3,.34)
ink=material("23 | Deep indigo",(.055,.093,.175),.56,.26)
enamel=material("24 | Abyss enamel",(.081,.257,.341),.46,.22)
verd=material("25 | Tidal green",(.103,.525,.503),.44,.27)
honey=material("26 | Electroformed brass",(.936,.581,.198),.83,.27)
edge=material("27 | Pale gilt",(.99,.805,.512),.9,.21)
opal=material("28 | Luminous opal",(.13,1.11,1.18),.06,.27)
fire=material("29 | Solar iris",(1.69,.58,.115),.06,.19)
materials.extend([pearl,ash,ink,enamel,verd,honey,edge,opal,fire])
def xyz(p):return (p[0],-p[2],p[1])
def new(name,pivot=(0,0,0)):
    begin(name)
    bpy.data.collections[name]['origin']=xyz(pivot)
def save(name):
    ob=flush(name)
    ob.location=ob.users_collection[0]['origin']
def wire(path,r,c,n=5):
    tube([xyz(p) for p in path],r,c,n)
def halo(x,h,d,r,w,c,n=32,a=0,span=tau):
    circle(x,-d,h,r,w,c,True,n,5,a,span)
def jewel(x,h,d,r,c):
    for radius,depth,m in [(1.15,0,ink),(1,.012,honey),(.76,.019,black)]:
        rod(xyz((x,h,d-.026)),xyz((x,h,d+depth)),r*radius,m,10)
    rod(xyz((x,h,d+.019)),xyz((x,h,d+.024+.57*r)),r*.63,c,8,.24)
def spline(row,u):
    p=[V(q) for q in row]
    a=1-u
    return p[0]*(a**3)+p[1]*(3*u*a*a)+p[2]*(3*u*u*a)+p[3]*(u**3)
def blade(p,w,c,d=.09,n=9,trim=honey,vein=None,taper=.01):
    # Convex lozenge section with two polished bevels and a closed underside.
    bands=[(-1,0),(-.87,.39),(-.48,.72),(0,1),(.48,.72),(.87,.39),(1,0),(.82,-.29),(-.82,-.29)]
    rows=[];rib=[]
    for i in range(n+1):
        u=i/n; ctr=spline(p,u)
        tangent=spline(p,min(u+.002,1))-spline(p,max(0,u-.002))
        normal=V((-tangent[1],tangent[0],0)).normalized()
        f=taper+(1-taper)*max(0,sin(pi*u))**.67
        rows.append([xyz(ctr+normal*(x*w*f)+V((0,0,z*d*f))) for x,z in bands])
        rib.append(ctr+V((0,0,d*f)))
    for j in range(len(bands)):
        m=trim if j in (0,5) else ink if j>=6 else c
        mesh([v for row in rows for v in (row[j],row[(j+1)%len(bands)])],
             [(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],m,True)
    face(rows[0],trim);face(rows[-1][::-1],trim)
    if vein:wire(rib,min(w*.073,.023),vein,5)
def panel(path,d,c,lip=.012,rim=honey):
    # Slightly domed inset following the polygon boundary.
    v=[V(q) for q in path];mid=sum(v,V((0,0,0)))/len(v)
    loops=[]
    for f,z in [(1,-.048),(1,0),(.91,.035),(.36,d*.89)]:
        loops.append([xyz(mid+(q-mid)*f+V((0,0,z))) for q in v])
    for j,m in enumerate((ink,rim,c)):
        count=len(v)
        mesh(loops[j]+loops[j+1],[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)],m,j==2)
    face(loops[3],c)
    if lip:wire(v+[v[0]],lip,rim)
def flip(p,s):return [(s*x,y,z) for x,y,z in p]
# The brow is vaulted over the eyes. A dark continuous recess separates both slit pupils.
new('TideHelm',(0,2.04,.07))
panel([(0,-.94,.64),(-.51,-.31,.48),(-.62,.63,.45),(-.33,1.34,.35),(0,1.69,.44),(.33,1.34,.35),(.62,.63,.45),(.51,-.31,.48)],.15,ink,.018,bronze)
for s in (-1,1):
    def mir(p):return flip(p,s)
    panel(mir([(.035,.24,.754),(.17,.95,.68),(.52,1.34,.39),(.51,.76,.51),(.80,.91,.30),(.57,.45,.57),(.22,.31,.741)]),.105,pearl,.012,edge)
    blade(mir([(.043,.21,.8),(.31,.33,.928),(.56,.48,.71),(.97,.94,.28)]),.077,ink,.069,11,edge,honey)
    panel(mir([(.078,.086,.769),(.24,.053,.787),(.463,.165,.708),(.563,.338,.646),(.297,.235,.777)]),.053,black,.018,bronze)
    blade(mir([(.085,.119,.846),(.21,.085,.904),(.36,.185,.873),(.508,.287,.73)]),.041,fire,.019,11,fire)
    wire(mir([(.276,.092,.914),(.276,.246,.914)]),.014,black,6)
    panel(mir([(.064,-.033,.785),(.324,.009,.731),(.586,.247,.535),(.548,-.219,.564),(.147,-.73,.69)]),.081,enamel,.011,edge)
    for j in range(4):
        blade(mir([(.094+.074*j,-.29+.106*j,.811),(.21+.14*j,-.18+.085*j,.815),(.49+.102*j,.012+.132*j,.612),(.58+.197*j,.42+.14*j,.196)]),.054+.01*j,pearl if j%2==0 else ash,.045,9,bronze)
    for j in range(4):
        x=.12+j*.079
        wire(mir([(x,-.32+.083*j,.805),(x+.036,-.54+.05*j,.799),(x+.03,-.84+.06*j,.657)]),.017,edge)
    for j in range(3):
        blade(mir([(.32+.119*j,-.184,.54),(.37+.20*j,-.62,.56),(.11+.42*j,-.825,.71),(.18+.23*j,-1.18+.088*j,.63)]),.066,ink,.046,9,honey,verd)
    for j in range(5):jewel(s*(.46+.091*j),.54+.092*j,.71-.077*j,.043-.004*j,opal)
blade([(0,-.98,.64),(0,-.28,1.01),(0,.36,.846),(0,1.73,.518)],.093,pearl,.144,18,edge,honey)
for r,c in [(.229,honey),(.175,ink),(.145,edge)]:halo(0,.86,.866,r,.021,c)
jewel(0,.86,.87,.13,opal)
save("01 | The navigator's mask")
# Astronomical tide clock with a split crescent, a star and swept nautilus spines.
new('MoonComb',(0,2.06,.15))
for r,w,c in [(1.24,.072,bronze),(1.31,.023,edge),(1.48,.038,gold),(1.51,.019,verd)]:
    halo(0,1.01,-.11,r,w,c,76,-.272,pi+.544)
for j in range(31):
    a=pi*j/30
    def radial(r):return (r*cos(a),1.01+r*sin(a),-.084)
    wire([radial(1.22),radial(1.58 if j%5==0 else 1.43)],.021,edge)
    if j%5==0:jewel(*radial(1.55),.074,opal)
for s in (-1,1):
    for j in range(6):
        a=j/5
        blade(flip([(.34,.48-a*.42,.026),(.87+.49*a,1.53-a*.8,.166),(1.02+1.6*a,1.76-a*.40,-.02),(.72+2.09*a,3.04-1.43*a,-.247)],s),
              .145-.048*a,pearl if j in (0,5) else enamel,.114,13,honey,edge)
    blade(flip([(.13,.79,.36),(.52,1.54,.528),(.14,2.09,.472),(.32,2.82,.21)],s),.118,ink,.114,14,honey,edge)
    for j in range(4):
        blade(flip([(.35,.08-.163*j,.08),(.94,.21-.14*j,.24),(1.46,.71-.21*j,.12),(2.85-.17*j,1.03-.218*j,-.34)],s),.101,enamel,.08,10,bronze,edge)
blade([(0,1.12,.31),(0,1.58,.32),(0,2.26,.461),(0,3.42,.07)],.16,pearl,.097,16,honey,opal)
jewel(0,2.34,.495,.196,opal)
save('02 | Meridian diadem')
new('RibMantle')
for s in (-1,1):
    for j in range(4):
        y=1.11+j*.133
        blade(flip([(.18+.11*j,y,1.055),(.79,y+.045,.987),(1.35+.097*j,.86+j*.195,.938),(1.99+.16*j,1.5+.186*j,.331)],s),
              .124,pearl if j in (0,3) else enamel,.094,11,bronze,honey)
    for j in range(6):
        f=j/5
        blade(flip([(1.08-.029*j,.41-.242*j,1.078),(1.48-.12*f,.65-.25*j,1.27),(1.71,.44-.23*j,1.035),(2.33-.74*f,.86-.26*j,.25)],s),
              .122,ash if j%3==0 else enamel,.077,9,bronze,edge if j%2==0 else verd)
    for j in range(7):
        y=-1.19-j*.358
        blade(flip([(.02,y-.304,.997-j*.053),(.54,y-.065,1.14-j*.065),(.94-.046*j,y,.911-j*.065),(1.5-.104*j,y+.54,.29)],s),
              .141-j*.006,pearl if j in (0,4) else enamel,.091,10,bronze,honey)
    for i in range(6):
        a=-1.06+i*.424
        jewel(s*1.18*cos(a),1.18*sin(a),1.171,.047,opal)
for i in range(6):
    jewel(0,-1.48-.36*i,1.08-.057*i,.124-.01*i,opal if i%2==0 else verd)
save('03 | Pearl collar and ventral scales')
new('ConchGuard',(2.09,.72,-.01))
for j in range(5):
    a=j/4
    blade([(-.64+.096*j,.45-.25*j,.55),(.05,.98-.24*j,1.42),(.87,1.13-.255*j,1.33),(1.91-.082*j,.53-.28*j,.32)],
          .166,pearl if j in (0,4) else ink,.108,14,honey,edge if j%2==0 else verd)
for j in range(4):
    blade([(-.43+.23*j,.63,.41),(.39+.29*j,1.13,.81),(.58+.42*j,1.41,.573),(.36+.615*j,2.17-.272*j,-.16)],
          .174,ash if j%2 else enamel,.115,10,honey,edge)
for r,w,c in [(.529,.063,bronze),(.449,.04,edge),(.39,.051,ink),(.338,.03,honey)]:
    halo(.527,.372,1.138,r,w,c)
spiral=[]
for j in range(42):
    a=j*.222;r=.043+.031*a
    spiral.append((.527+cos(a)*r,.372+sin(a)*r,1.195+.016*sin(a)))
    if j%5==0:wire([spiral[-1],(.527+cos(a)*(r+.152),.372+sin(a)*(r+.152),1.138)],.023,bronze)
wire(spiral,.034,edge)
jewel(.527,.372,1.215,.112,opal)
for j in range(3):
    r=.52-.055*j;h=-.87-j*.297
    circle(0,0,h,r,.041,bronze,False,22,5)
    blade([(-r,h+.14,0),(-r*.63,h-.21,.738),(.58*r,h-.21,.738),(r,h+.14,0)],.135,enamel,.083,10,honey)
save('04 | Nautilus pauldron')
new('DeepBracer',(2.09,-1.11,0))
for j in range(4):
    h=-.18-j*.324;w=.53-j*.043
    circle(0,0,h,w,.036,honey if j%3==0 else bronze,False,24,5)
    for s in [-1,1]:
        blade(flip([(.006,h-.28,w+.093),(.22,h-.14,w+.148),(w,h-.1,w*.84),(w+.024,h+.294,-.13)],s),.153,pearl if j==0 else enamel,.086,9,honey,edge)
blade([(0,-1.48,.372),(0,-1.21,.653),(0,-.23,.744),(0,.75,.752)],.091,ink,.074,12,edge,opal)
jewel(0,-.43,.791,.156,opal)
save('05 | Tide vambrace')
new('HandSeal',(2.09,-2.59,0))
for s in [-1,1]:
    for j in range(3):
        blade(flip([(.011,-.775+.146*j,.384),(.213,-.61+.158*j,.483),(.435,-.58+.15*j,.468),(.54,-.49+.224*j,.23)],s),.083,enamel if j!=1 else pearl,.039,9,bronze,honey)
for r,c in [(.244,ink),(.219,honey),(.185,edge),(.135,verd)]:halo(0,-.29,.481,r,.023,c,24)
for j in range(8):
    a=tau*j/8
    wire([(0,-.29,.511),(.21*cos(a),-.29+.21*sin(a),.501)],.013,edge)
jewel(0,-.29,.523,.11,opal)
save('06 | Signet of the watch')
new('GiltDigits',(2.09,-3.21,0))
for x in [-.36,-.12,.12,.36]:
    blade([(x,.027,.169),(x,-.13,.314),(x*1.07,-.285,.294),(x*1.11,-.456,.258)],.103,ash,.044,7,honey,edge)
    jewel(x,-.09,.306,.055,verd)
save('07 | Knuckle scutes')
new('Pinion',(2.13,1.18,-.86))
for j in range(10):
    a=.816-.147*j
    length=7.63+.56*sin(.81*j)-.118*j
    def feather(f,w,d):
        return (length*f*cos(a)-w*sin(a),length*f*sin(a)+w*cos(a)+1.27*sin(f*2.38),d-.68*f*f)
    blade([feather(0,0,.24),feather(.26,0,.35),feather(.64,0,.41),feather(1,0,.21)],.135,ash if j%3==0 else enamel,.073,10,honey,edge)
    for k in range(4):
        f=.38+.121*k
        blade([feather(f,.01,.24),feather(f+.06,.02,.29),feather(f+.111,.34,.24),feather(f+.17,.54,.19)],.069,verd if k==1 else bronze,.04,6,honey)
    jewel(*feather(.31,0,.496),.103,opal if j%3==0 else honey)
save('08 | Flight coverts')
# Separate reference objects keep the eight export collections in a readable neutral pose.
ref=bpy.data.collections.new('00 | Display only - original body and mirrors')
scene.collection.children.link(ref)
for n,pos in [('Mask',(0,2.04,.07)),('Warden',(0,0,0)),('Arm1',(2.09,.72,0)),('Gauntlet',(2.09,-1.11,0)),('Palm',(2.09,-2.59,0)),('Digits',(2.09,-3.21,0)),('Claws',(2.09,-3.64,0)),('Quill',(2.13,1.18,-.86)),('Heart',(0,-.1,.98))]:
    buf=(root/'Content/Spire'/(n+'.spm')).read_bytes()
    points=[xyz(p) for p in struct.iter_unpack('<fff24x',buf)]
    m=bpy.data.meshes.new(n);m.from_pydata(points,[],[(i,i+1,i+2) for i in range(0,len(points),3)])
    m.materials.append(fire if n=='Heart' else ink if n in ('Warden','Quill') else slate)
    ob=bpy.data.objects.new(n,m);ref.objects.link(ob);ob.location=xyz(pos);ob.hide_select=True
for ob in list(scene.objects):
    if ob.location.x>1:
        other=ob.copy();other.location.x*=-1;other.scale.x=-1;other.hide_select=True;ref.objects.link(other)
scene.world=bpy.data.worlds.new('Hadal');scene.world.color=(.03,.061,.1)
cam=bpy.data.cameras.new('Audience');cam.lens=48
eye=bpy.data.objects.new('Audience',cam);ref.objects.link(eye)
eye.location=(1.08,-18.4,1);eye.rotation_euler=(V((0,0,1))-eye.location).to_track_quat('-Z','Y').to_euler()
scene.camera=eye
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA'
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.overlay.show_overlays=False
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'Regent.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportRegent.py'),run_name='__main__')
