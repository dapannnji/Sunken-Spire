"""Blender 5.3. A monumental articulated gauntlet, breakable buttresses and impact inlay."""
from pathlib import Path
import runpy
lib=runpy.run_path(str(Path(__file__).with_name('BuildPassage.py')))
globals().update({key:f for key,f in lib.items() if not key.startswith('_')})
titles=[]
def group(key,offset):
    titles.append(key)
    begin(key)
    bpy.data.collections[key]['origin']=offset
def finish(name,bevel=0):
    ob=flush(name,bevel)
    ob.location=ob.users_collection[0]['origin']
def cylinder(x,y,z,h,r,c,n=12,end=1):
    rod((x,y,z),(x,y,z+h),r,c,n,end)
def link(p,q,w):
    u=V(p);v=V(q)
    rod(u,v,w*.89,deep,9,.89)
    for f,g,c,r in [(.05,.14,gold,1),(.16,.68,slate,1.09),(.69,.78,bronze,.96),(.81,.88,amber,.85)]:
        rod(u.lerp(v,f),u.lerp(v,g),w*r,c,8,.94)
    rod(u+V((0,0,w)),v+V((0,0,w*.74)),.046,gold,5,.58)
# The local origin is on the floor at the centre of the telegraph.
group('Covenant',(0,0,0))
lathe(0,.49,[(.06,.16,.14),(.14,1.41,1.39),(.49,1.92,1.84),(1.17,1.86,1.54),(1.64,1.31,1.22),(1.81,.15,.13)],deep,18)
for s in (-1,1):
    for j in range(4):
        y=-.72+.57*j
        rod((s*1.67,y,.61),(s*.39,y+.11,1.54),.326,bronze if j%2 else bone,6,.87)
        rod((s*1.86,y,.72),(s*.39,y+.11,1.81),.052,gold,5)
    tube([(s*1.61,-.85,.21),(s*1.94,.36,.41),(s*1.45,1.92,.56),(s*1.36,2.27,1.22)],.105,gold,6)
    tube([(s*1.6,-.73,.12),(s*1.86,.36,.23),(s*1.44,1.88,.37)],.053,amber,5)
for h,r,c in [(1.57,1.17,bronze),(1.66,.96,gold),(1.69,.88,amber),(1.7,.68,black)]:
    cylinder(0,.03,h,.125,r,c,16,.95)
for i in range(12):
    a=i*tau/12
    rod((.37*cos(a),.03+.37*sin(a),1.86),(.81*cos(a),.03+.81*sin(a),1.85),.064,gold,4,.32)
cylinder(0,.03,1.78,.57,.385,amber,8,.02)
# Opposed thumb and articulated knuckles.
link((-1.39,1.09,.83),(-2.52,.29,.51),.54)
link((-2.52,.29,.51),(-2.77,-.99,.4),.43)
rod((-2.77,-.99,.4),(-2.39,-1.72,.09),.34,gold,6,.02)
for x in [-1.32,-.44,.44,1.32]:
    rod((x-.44,-.89,.69),(x+.44,-.89,.69),.49,bronze,9)
    rod((x-.31,-.89,.69),(x+.31,-.89,.69),.535,deep,9)
# Openwork cuff tapers into a crown of light.
for h,r,c in [(.37,1.21,slate),(.66,1.32,bronze),(1.14,1.47,gold),(1.44,1.45,deep),(1.72,1.58,amber),(1.86,1.61,bronze)]:
    cylinder(0,2.13,h,.32,r,c,12,.94)
for j in range(12):
    a=tau*j/12
    x=1.36*cos(a);y=1.36*sin(a)
    rod((x,2.13+y,2),(x*1.23,2.13+y*1.23,3.87+.44*(j%2)),.27,slate if j%2 else gold,5,.035)
    rod((x*.79,2.13+y*.79,2),(x*.82,2.13+y*.82,3.44),.052,amber,5,.24)
finish('01 | Oath of the drowned')
group('Knuckle',(0,-5,0))
link((0,0,0),(0,-1.21,-.15),.445)
link((0,-1.21,-.15),(0,-2.14,-.29),.354)
rod((0,-2.07,-.29),(0,-2.89,-.612),.326,gold,6,.022)
rod((0,-2.08,-.03),(0,-2.87,-.59),.068,amber,5,.068)
finish('02 | Segmented finger')
group('BellPlinth',(9,0,0))
for z,h,r,c in [(-18,17,4,deep),(-1,1,3.69,slate),(0,.21,3.71,gold),(.21,.78,3.28,bronze),(.99,3.9,2.86,deep),(4.89,.42,3.14,stone),(5.31,.27,3.3,gold),(5.58,.42,3.06,slate)]:
    cylinder(0,0,z,h,r,c,8)
for i in range(8):
    a=i*tau/8
    rod((3*cos(a),3*sin(a),.95),(2.71*cos(a),2.71*sin(a),5.3),.32,bronze,6)
finish('03 | Flooded pier')
group('BellFinial',(9,0,6))
cylinder(0,0,0,9.5,2.29,deep,8,.61)
for z,r,c in [(0,2.85,bronze),(.35,2.59,stone),(.83,2.53,gold),(8.14,1.97,bronze),(8.62,2.18,gold),(9,1.94,slate),(14,1.92,bronze),(14.45,1.86,gold)]:
    cylinder(0,0,z,.37,r,c,8)
for i in range(8):
    a=i*tau/8
    x=cos(a);y=sin(a)
    rod((x*2.32,y*2.32,.96),(x*1.7,y*1.7,8.61),.29,stone,6,.57)
    rod((x*2.61,y*2.61,1.11),(x*1.86,y*1.86,8.37),.073,gold,4)
    rod((x*1.62,y*1.62,9.29),(x*1.36,y*1.36,14.11),.27,bronze,6,.55)
    rod((x*1.79,y*1.79,14.5),(x*2.02,y*2.02,18.12),.28,gold,5,.03)
cylinder(0,0,9.14,3.81,.43,amber,5,.28)
cylinder(0,0,14.81,8,1.5,slate,8,.011)
finish('04 | Hollow bell tower')
group('Riven',(0,7,0))
for s in (-1,1):
    p=[(-.73,.16,-.76),(.51,.24,-.6),(.85,.09,.42),(-.25,.33,.83)]
    tip=(.14,-.42 if s<0 else .7,.02)
    for j in range(4):face([p[j-1],p[j],tip][::s],stone if j%2==0 else deep)
    if s>0:tube([p[0],p[1],p[2]],.069,bronze,5)
finish('05 | Split basalt')
group('ShockSeal',(0,-11,0))
rng.seed(1469)
for i in range(17):
    a=tau*i/17
    q=V((.18*cos(a),.18*sin(a),0))
    for j in range(5):
        a+=rng.uniform(-.33,.33)
        p=q;q=p+V((cos(a),sin(a),0))*rng.uniform(.54,.91)
        d=V((-sin(a),cos(a),0))*(.097-j*.016)
        face([p+d,q+d*.71,q-d*.71,p-d],amber if j<2 else rust)
        if j in (1,3):face([p-d,p+d,q+d*8],gold)
finish('06 | Impact fractures')
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'Requiem.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportPassage.py'),init_globals={'titles':titles})
