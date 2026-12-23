"""Waterline. Run with Blender in background. Metres, +Y points along the route."""
from pathlib import Path
import runpy
lib=runpy.run_path(str(Path(__file__).with_name('BuildPassage.py')))
globals().update({k:v for k,v in lib.items() if not k.startswith('_')})
rng.seed(231223)
titles=[]
def layer(name):
    begin(name)
    titles.append(name)
def travertine(x,y,z,w,d,h):
    # A chipped ashlar or a small flake, fractured along its bedding plane.
    a=rng.random()*tau
    base=[(x+w*cos(a+t*1.2566)*rng.uniform(.7,1),y+d*sin(a+t*1.2566)*rng.uniform(.7,1),z) for t in range(5)]
    top=[(x+(xx-x)*.72,y+(yy-y)*.81,z+h*rng.uniform(.54,1)) for xx,yy,_ in base]
    for j in range(5):
        face([base[j-1],base[j],top[j],top[j-1]],slate if j%2 else deep)
    face(top,rng.choice([bone,stone,slate,bronze]))
def crack(x,y,a,r,n,z=.007):
    p=V((x,y,z))
    for j in range(n):
        a+=rng.uniform(-.81,.81)
        t=V((-sin(a),cos(a),0))*(.027*r*(1-j/n)+.003)
        q=p+V((cos(a),sin(a),0))*rng.uniform(.09,.42)*r
        face([p-t,q-t*.55,q+t*.55,p+t],black)
        if j in (1,4):
            u=q+V((cos(a+1),sin(a+1),0))*.41*r
            face([q-t,q+t,u],bronze if j==1 else deep)
        p=q
def amphora(x,y,k):
    r=.34
    lathe(x,y,[(.01,.21,.21),(.11,.18,.18),(.38,r,r),(.59,.31,.31),(.74,.14,.14),(.88,.12,.12),(.91,.16,.16)],rust if k==2 else jade,12)
    for z,w in [(.12,.2),(.38,.345),(.56,.331),(.91,.169)]:
        circle(x,y,z,w,.018,gold if z==.56 else bronze,False,12,4)
    for s in [-1,1]:tube([(x,y+s*.136,.82),(x,y+s*.37,.78),(x,y+s*.4,.63),(x,y+s*.31,.52)],.03,gold,5)
def window(s,y,k,m):
    # Inlaid side panels recount navigation, regrowth and eclipse.
    x=11.74*s
    lit=[aqua,amber,amber][k]
    def at(u,v,depth=0):return (x-s*depth,y+u,5.66+v)
    for j in range(9):
        u=(j-4)*.395
        box(s*11.96,y+u,5.43,.24,.376,5.02-.49*abs(u),deep if j%2 else slate)
        box(s*11.823,y+u,5.51,.052,.022,4.65-.43*abs(u),bronze)
    for r,w,c in [(1.62,.059,bronze),(1.52,.018,gold),(.78,.018,gold)]:
        tube([at(r*cos(a*tau/32),r*sin(a*tau/32),.02) for a in range(33)],w,c,4)
    for j in range(24):
        a=j*tau/24
        if (j+m*5)%17==0:continue
        r=2.07 if j%6==0 else 1.41 if j%2==0 else 1.23
        if k==1:r*=.86+.22*sin(3*a+m)
        face([at(.82*cos(a-.08),.82*sin(a-.08),.04),at(r*cos(a),r*sin(a),.04),at(.82*cos(a+.08),.82*sin(a+.08),.04)],gold if j%3==0 else jade if k!=2 else rust)
    if k==0:
        for h in (-1,1):
            face([at(0,1.39,.13),at(.33*h,0,.13),at(0,-1.39,.13)],bone if h<0 else gold)
        tube([at(-1.45,-.42,.15),at(-.57,-.27,.15),at(.76,.14,.15),at(1.56,.06,.15)],.026,lit,5)
    elif k==1:
        for a in [-1,0,1]:
            u=.51*a
            face([at(0,-.63,.12),at(u-.16,.01,.12),at(u,.89-.27*abs(a),.12),at(u+.16,.01,.12)],gold if a==0 else bone)
        rod(at(0,-1.73,.1),at(0,-.6,.1),.045,lit)
    else:
        rod(at(0,0,.06),at(0,0,.1),.662,black,24)
        tube([at(.66*cos(t*pi/18),.66*sin(t*pi/18),.11) for t in range(-6,16)],.044,lit,5)
    for j in (-1,1):
        x0=x-s*.14
        rod((x0,y+1.73*j,3.02),(x0,y+1.73*j,7.5),.042,gold)
        rod((x0,y+1.73*j,3.26),(x0,y+1.73*j,4.62),.049,lit)
for k,name in enumerate(['ChartRoom','Orchard','EmberHall']):
    layer(name)
    for s in [-1,1]:
        for m,dy in enumerate([-9,-3,3,9]):
            window(s,dy,k,m)
            if (m+k+s)%3!=1:amphora(s*11.37,dy-1.03,k)
            for j in range(7 if k==1 else 3):
                kelp_clump(s*11.58,dy+rng.uniform(-1.58,1.58),.01,6,.29,1.69 if k==1 else .74)
            for j in range(13):
                x=rng.uniform(9.49,11.55)
                t=rng.uniform(.08,.26)
                travertine(s*x,dy+rng.uniform(-1.98,1.98),.009,t,t*.86,.29 if x>11.26 else .032)
            for j in range(3):
                crack(s*rng.uniform(6.8,9.35),dy+rng.uniform(-1.49,1.48),rng.random()*tau,rng.uniform(.74,1.37),7)
        # Fragments of a tessellated frieze inset beside the main floor compass.
        for j in range(35):
            if (j+4*k)%11 in (3,5):continue
            y=-11.23+j*.66
            x=s*8.32
            for d in [-1,1]:
                face([(x,y-.286,.013),(x+s*d*.25,y,.013),(x,y+.286,.013)],bronze if d==1 else [jade,bone,rust][k])
        # Hanging votive chains outlining the overhead lintel.
        for j in range(7):
            x=s*(2.8+j*1.28)
            y=10.64
            h=7.39+.71*cos(.96*j+k)
            rod((x,y,h),(x,y,12.4),.022,bronze,4)
            rod((x,y,h-.52),(x,y,h),.008,gold,4,9)
            rod((x,y,h),(x,y,h+.22),.085,[aqua,gold,amber][k],5,.21)
    flush(name+' | astronomical mosaics and broken stone')
layer('Jetty')
for s in (-1,1):
    for j in range(6):
        y=-74+j*4.2
        for k in range(5):
            travertine(s*rng.uniform(5.52,7.14),y+rng.uniform(-.9,1.7),.013,.18,.13,.049)
        crack(s*6.8,y,pi if s>0 else 0,1.15,8)
        x=s*7.78
        if j%2==0:
            for a in range(3):
                kelp_clump(x,y+.48*a,.0,8,.24,1.66)
        rod((x,y,-1),(x,y,1.05),.25,slate,8,.75)
        rod((x,y,.91),(x,y,1.03),.24,gold,8)
        if j<5:tube([(x,y,1),(x,y+1,.67),(x,y+2.1,.46),(x,y+3.2,.67),(x,y+4.2,1)],.047,bronze,5)
flush('04 | tidal slip')
def city(s,y,w,h,x):
    # Broken terraces with open belfries on the skyline.
    rod((x,y,-11),(x,y,h*.62),w*1.3,deep,7,.81)
    rod((x,y,h*.62),(x,y,h*.84),w*.88,slate,7,.92)
    for z,d in [(.35,1.18),(.61,1.11),(.84,.96),(.99,.76)]:
        rod((x,y,z*h-.47),(x,y,z*h),w*d,bronze,7)
    for j in range(5):
        a=tau*j/5
        u=x+.62*w*cos(a);v=y+.62*w*sin(a)
        rod((u,v,h*.84),(u,v,h),.178*w,deep,4,.52)
    rod((x,y,h*.98),(x,y,h+w*2.28),w*.8,deep,7,.014)
    rod((x,y,h*.87),(x,y,h*.97),.125*w,amber if s==1 else aqua,5,.28)
    for j in (-1,1):
        box(x+j*.38*w,y-.92*w,h*.485,.061*w,.09*w,2.43,amber if j==s else bronze)
for k,name in enumerate(['ReefArc','CitySpurs']):
    layer(name)
    start=k*197
    for s in [-1,1]:
        for j in range(13):
            y=start+j*19+4*s
            h=rng.uniform(16,49)
            x=s*rng.uniform(49,75)
            city(s,y,3.33+rng.random()*3,h,x)
            rod((s*37,y,-8),(s*37,y,13),2.07,deep,6,.67)
            if j<12 and j%4!=1:
                arch_y(s*37,y,y+19,8.5,6.9,.82,slate,bronze,9,4)
        # A drowned leviathan's ribs sweep up beyond the shipping channel.
        for j in range(11):
            y=177+105*k+j*4.94+1.1*s
            r=(8.45+3.3*sin(j*.37))*(.83 if s<0 else 1)
            def rib(t):return (s*(13.1+r*(1-sin(t))),y+2.26*t, -3+r*1.38*(1-cos(t)))
            for i in range(6):
                if (j+2*s)%8==2 and i>3:continue
                t=i*.391
                rod(rib(t),rib(t+.391),.85-.102*i,stone if k else bone,6,.81 if i<5 else .03)
            if j%4==0:
                a=rib(1.55)
                tube([a,(a[0]+s*.7,a[1],a[2]-3),(a[0],a[1]+1,-2)],.088,bronze,5)
            for a in range(3):
                travertine(s*(12.5+a*3),y,-5,1.64,2.16,rng.uniform(4,6.7))
    flush(name+' | sunken district')
layer('Sanctum')
for s in (-1,1):
    for j in range(12):
        x=s*(6.8+j*4.25)
        y=138+12*cos(j*1.81)
        city(s,y,2.4+.17*j,17+3*sin(j*.79)+2.84*j,x)
    for j in range(12):
        y=45+3.49*j
        x=(33.9-abs(y-65)*.249)*s
        for i in range(4):
            travertine(x+s*rng.uniform(-.47,1.34),y+rng.uniform(-1.2,1.2),-.17,.68,.73,rng.uniform(.44,1.18))
        if j%3==1:
            rod((x,y,-6),(x,y,1.64),.53,slate,7,.72)
            rod((x,y,1.43),(x,y,1.67),.46,bronze,7)
            rod((x,y,1.63),(x,y,2.65),.26,amber,6,.03)
    for j in range(25):
        crack(s*rng.uniform(4,25),rng.uniform(49,81),rng.random()*tau,1.69,8,.018)
    if s<0:continue
    # One central fan, symmetric across the meridian.
    for j in range(16):
        a=(j-7.5)*.091
        def blade(r,b,z):return (s*r*sin(b),65+r*.77*cos(b),z)
        for d in (-1,1):
            face([blade(14,a,.024),blade(23,a+d*.034,.026),blade(28.7,a,.024)],bronze if d==1 else deep)
        tube([blade(19,a,.035),blade(23,a,.035),blade(27,a,.035)],.018,gold,4)
flush('07 | broken nave and city lights')
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'Relics.blend'),compress=True)
runpy.run_path(str(root/'Tools'/'ExportPassage.py'),init_globals={'titles':titles})
