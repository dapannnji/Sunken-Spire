"""Blender 5.3. Local -Y faces the player. Wing origins are the two servo pivots."""
import sys, runpy, struct
from pathlib import Path
from math import sin,cos,tau,pi
import bpy
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import BuildPassage as b
from BuildPassage import begin,flush,rod,box,tube,circle,lathe,mesh,deep,black,slate,gold,amber,bronze,aqua,bone,rust
from mathutils import Vector
titles=[]
def group(name,x,y):
    titles.append(name)
    begin(name)
    b.collection['origin']=(x,y,0)
def finish(name):
    ob=flush(name)
    ob.location=b.collection['origin']
def blade(path,depth,c):
    # Raised centre spine, two chamfers, tapered tip.
    vs=[];fs=[]
    for i,(x,y,z,w) in enumerate(path):
        dx=path[min(i+1,len(path)-1)][0]-path[max(0,i-1)][0]
        dz=path[min(i+1,len(path)-1)][2]-path[max(0,i-1)][2]
        norm=(dx*dx+dz*dz)**.5
        for u,v in ((-1,0),(-.62,-.65),(0,-1),(.62,-.65),(1,0),(0,.8)):
            vs.append((x+u*w*dz/norm,y+v*min(depth,w),z-u*w*dx/norm))
        if i:
            for k in range(6):
                a=(i-1)*6+k;d=(i-1)*6+(k+1)%6
                fs.append((a,d,d+6,a+6))
    fs.extend([tuple(reversed(range(6))),tuple(range(len(vs)-6,len(vs)))])
    mesh(vs,fs,c)
def turbine(x,z,r,y,tint):
    rod((x,y+.53*r,z),(x,y,z),r,black,16,.85)
    circle(x,y,z,r*.86,r*.09,gold,True,24,5)
    circle(x,y-.016,z,r*.63,r*.088,tint,True,24,5)
    rod((x,y,z),(x,y-.055,z),r*.48,bronze,10,.66)
def core(i,name):
    group(name,i*5,0)
    tint=[amber,aqua,aqua][i]
    rod((0,.59,0),(0,-.26,0),.33,deep,16,1.55)
    turbine(0,0,.46,-.43,tint)
    for k in range(12):
        a=k*tau/12
        u,v=cos(a),sin(a)
        rod((.34*u,-.32,.34*v),(.46*u,.16,.46*v),.085,bronze if k%3 else gold,6,.7)
        rod((.41*u,-.38,.41*v),(.46*u,-.5,.46*v),.046,tint if k%3==0 else bone,5,.27)
    for s in (-1,1):
        rod((s*.34,.06,0),(s*.61,.06,0),.2,bronze,12,.72)
        if i==0:
            # Paired mandibles under a swept carapace.
            blade([(s*.12,.29,.32,.13),(s*.32,-.04,.31,.21),(s*.4,-.51,.21,.11),(s*.24,-.8,.08,.008)],.115,rust)
            blade([(s*.32,.16,-.22,.14),(s*.35,-.44,-.3,.083),(s*.19,-.91,-.27,.009)],.07,gold)
            for n in range(3):
                blade([(s*(.12+n*.085),.1,.26,.07),(s*(.29+n*.097),.35,.59-n*.078,.081),(s*(.42+n*.14),.95,.91-n*.12,.006)],.086,gold if n==0 else slate)
        if i==1:
            for n in (-1,1):
                blade([(s*.08,.24,n*.43,.09),(s*.34,-.14,n*.49,.16),(s*.56,-.42,n*.32,.145),(s*.5,-.6,n*.11,.01)],.13,bone)
            turbine(s*.53,-.36,.144,-.4,amber)
            box(s*.23,.02,.55,.37,.54,.16,bronze)
            rod((s*.26,-.09,.53),(s*.33,.01,.83),.12,gold,5,.1)
        if i==2:
            for j in range(3):
                x=s*(.074+.145*j)
                tube([(x,.04,-.23),(1.22*x,-.06,-.52),(1.55*x,.22,-.79),(1.95*x,.49,-1.33+j*.15)],.029,bronze,6)
                rod((1.95*x,.49,-1.33+j*.15),(2*x,.54,-1.5+j*.15),.061,aqua,6,.08)
    if i==2:
        lathe(0,0,[(.22,.68,.38),(.31,.71,.46),(.46,.59,.43),(.61,.4,.31),(.73,.05,.08)],bone,20,.047)
        for h,r in ((.23,.706),(.33,.68),(.57,.48)):
            circle(0,0,h,r,.021,gold if h!=.33 else aqua,False,32,5)
        circle(0,.15,.18,.81,.027,gold,True,42,5)
        for j in range(9):
            a=j*pi/8
            rod((.8*cos(a),.15,.18+.8*sin(a)),(.98*cos(a),.15,.18+.98*sin(a)),.044,aqua,5,.28)
    finish(name+' | housing')
def arm(i,name,s):
    group(name,i*5+s*.52,.15)
    turbine(0,0,.158,0,amber if i==0 else aqua)
    if i==0:
        for n in range(4):
            h=.31-.23*n
            path=[(0,0,0,.083),(s*.39,.01,h,.164),(s*.78,.31,h*1.3,.115),(s*(1.41-.12*n),.98,h*1.81+.14,.006)]
            blade(path,.092,rust if n==1 else deep)
            tube([(x,y-.072,z+w*.46) for x,y,z,w in path],.019,gold,5)
            rod((s*.42,-.08,h),(s*.73,.21,h*1.31),.028,amber,5,.5)
    elif i==1:
        for j in range(3):
            x=s*(.12+.21*j)
            z=.82-.15*j
            blade([(x,-.22,-z,.014),(x,-.31,-.32,.121),(x,-.34,.34,.12),(x,-.08,z,.018)],.097,bone if j!=1 else deep)
            tube([(x,-.26,-z),(x,-.423,-.31),(x,-.45,.35),(x,-.1,z)],.026,gold if j!=1 else aqua,5)
        turbine(s*.32,0,.19,-.48,amber)
        for z in (-.27,.27):rod((0,0,0),(s*.5,-.25,z),.066,bronze)
    else:
        for n in range(4):
            x=s*(.32+.17*n)
            z=.37-.29*n
            blade([(0,0,0,.074),(x,.11,z,.111),(x*1.26,.39,z-.32,.072),(x*1.1,.68,z-.97,.008)],.069,bone if n%2 else slate)
            tube([(0,-.02,0),(x,.01,z),(x*1.26,.31,z-.32),(x*1.1,.68,z-.97)],.021,gold,5)
            rod((x*1.1,.68,z-.97),(x*1.1,.73,z-1.15),.063,aqua,6,.18)
    finish(name+' | articulated')
for i,name in enumerate(('Harrier','Bastion','Cantor')):
    core(i,name)
    for s in (-1,1):arm(i,name+('R' if s>0 else 'L'),s)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'Sentinels.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportPassage.py'),init_globals={'titles':titles})
for name in titles:
    path=root/'Content'/'Spire'/(name+'.spm')
    # Cavity mask at the socket, with a soft underside gradient.
    values=bytearray()
    for x,h,z,nx,nh,nz,*rgb in struct.iter_unpack('<9f',path.read_bytes()):
        values.append(round(255*min(1,max(.42,.66+.23*nh+.28*(x*x+h*h+z*z)**.5))))
    path.with_suffix('.ao').write_bytes(values)
