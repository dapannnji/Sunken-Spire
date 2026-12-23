"""Independent close-up parts and Foley for the Meridian. Run with Python and NumPy."""
from pathlib import Path
from math import sin, cos, pi
import numpy as np
root=Path(__file__).resolve().parents[1]/"Content"/"Spire"
night=(.055,.104,.155)
steel=(.21,.31,.395)
teal=(.038,.32,.39)
gold=(1,.746,.383)
bronze=(.64,.355,.124)
pearl=(.93,.89,.78)
ice=(.32,1.15,1.53)
white=(.72,1.22,1.55)
hot=(1.65,.56,.16)
pieces=[]
# Centimetres in the receiver's modelling frame, +z towards the player.
def face(a,b,c,color):
    v=np.array([a,b,c],float)*.01
    n=np.cross(v[1]-v[0],v[2]-v[0])
    size=np.linalg.norm(n)
    if size>1e-9:
        pieces.append(np.column_stack((v,np.tile(n/size,(3,1)),np.tile(color,(3,1)))))
def quad(a,b,c,d,color):
    face(a,b,c,color)
    face(c,d,a,color)
def save(name):
    mesh=np.array(pieces,dtype="<f4")
    assert np.isfinite(mesh).all() and len(mesh)<6000
    mesh.tofile(root/(name+".spm"))
    print(name,len(mesh))
    pieces.clear()
def polar(r,t,z):
    return (r*cos(t),r*sin(t),z)
def arc(r,R,z,h,color,t=0,span=2*pi,n=64):
    # Profile is a turned bezel with a bevel on both visible edges.
    k=min((R-r)*.22,h*.44)
    profile=[(r,z-h),(R,z-h),(R,z-k),(R-k,z),(r+k,z),(r,z-k)]
    def rail(a):
        return [polar(x,a,y) for x,y in profile]
    p=rail(t)
    for i in range(n):
        q=rail(t+span*(i+1)/n)
        for j in range(6):
            quad(p[j-1],q[j-1],q[j],p[j],color if j!=1 else night)
        p=q
    if span<2*pi:
        for a in (t,t+span):
            p=rail(a)
            for j in range(1,len(p)-1):face(p[0],p[j],p[j+1],bronze)
def plate(path,z,h,color,edge=gold):
    pts=np.array(path,float)
    if np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))<0:pts=pts[::-1]
    mid=pts.mean(0)
    for j,p in enumerate(pts):
        a=pts[j-1]
        b=mid+(p-mid)*.83
        c=mid+(a-mid)*.83
        face((*c,z),(*b,z),(*mid,z+.055),color)
        quad((*a,z-.16),(*p,z-.16),(*b,z),(*c,z),edge)
        quad((*a,z-h),(*p,z-h),(*p,z-.16),(*a,z-.16),night)
# Astrolabe. Leave a clear 14.4 cm central opening; index marks are outside the existing optic.
arc(8.85,10.19,1.22,2.1,night)
arc(9.97,10.29,1.36,.35,gold)
arc(9.12,9.28,1.44,.25,bronze)
for i in range(12):
    a=i*pi/6
    arc(9.44,9.82,1.36,.23,ice if i%3==0 else teal,a+.045,.437,7)
    if i%3==0:
        plate([polar(r,b,0)[:2] for r,b in [(8.8,a),(10.18,a-.105),(11.35,a),(10.18,a+.105)]],1.74,.92,gold,bronze)
        plate([polar(r,b,0)[:2] for r,b in [(9.52,a),(10.2,a-.05),(10.88,a),(10.2,a+.05)]],1.91,.39,ice,teal)
    else:
        arc(9.1,10.14,1.6,.45,pearl,a-.026,.052,2)
save("Azimuth")
# Port and starboard shutters travel separately. Stepped ceramic scales sit over a dark spine.
for side,name in [(-1,"PortVane"),(1,"StarVane")]:
    for z0,z1,w in [(-56,-39,6.4),(-40,-22,7.3),(-23,-5,8.4),(-6,9,8.9),(10,20,8.4)]:
        for j,(low,high,c) in enumerate([(-2.5,3.45,night),(3.45,4.1,gold),(4.1,6.35,pearl),(6.35,6.68,teal),(6.68,6.97,gold)]):
            def pt(y,z):
                return (side*(w-max(0,y-3.45)*.9),y,z)
            quad(pt(low,z0),pt(high,z0+1),pt(high,z1),pt(low,z1-1),c)
            quad(pt(high,z1),pt(low,z1-1),(side*3,low,z1-1),(side*3,high,z1),bronze)
        for i in range(5):
            z=z0+2+(z1-z0-5)*i/5
            x=side*(w+.07)
            quad((x,-1,z),(x,2.78,z+1.5),(x,2.78,z+2.26),(x,-1,z+.76),ice if i==0 else steel)
        quad((side*3.9,7,z0+1),(side*4.63,7,z0+1),(side*4.63,7,z1-1),(side*3.9,7,z1-1),night)
    save(name)
# Removable induction cartridge, coaxial rings and a faceted sapphire window.
arc(2.68,4.63,.45,1.83,steel,n=40)
arc(4.42,4.76,.72,.57,gold,n=40)
arc(2.36,2.95,.88,.68,bronze,n=40)
arc(2.29,2.48,1.02,.19,ice,n=36)
for i in range(8):
    a=i*pi/4
    arc(3.17,4.22,.83,.51,pearl if i%2 else teal,a+.06,.66,5)
    arc(3.39,4.14,1.04,.34,gold,a-.042,.084,2)
    arc(4.02,4.98,.27,1.35,bronze,a-.12,.24,3)
save("Inductor")
# A short asymmetric, tapered plume along the barrel.
for i in range(9):
    a=i*2*pi/9
    b=polar(2.3,a,0)
    c=polar(2.3,a+.43,0)
    tip=polar(3.2+2.8*(i%2),a+.12,-(13+i%3*4))
    peak=polar(3.4,a+.21,-5)
    for x,y in [(b,c),(c,tip),(tip,b)]:face(x,y,peak,white if i%2 else hot)
    face((0,0,0),b,(0,0,-27),ice)
save("SunJet")

# Generated mono 24 kHz one-shots. Keep the mechanical tail below the impact confirmation.
rng=np.random.default_rng(319)
def cue(name,span,events):
    t=np.arange(int(span*24000))/24000
    mix=np.zeros_like(t)
    for start,low,drop,duration,volume,grit in events:
        q=np.maximum(0,t-start)
        phase=2*pi*(low*q+drop*.018*(1-np.exp(-q/.018)))
        noise=np.diff(rng.standard_normal(len(t)+1))
        env=(1-np.exp(-q/.0008))*np.exp(-q/duration)
        mix+=env*volume*(np.sin(phase)+.21*np.sin(2.37*phase)+grit*noise)
    mix=np.tanh(mix)*np.minimum(1,(span-t)*100)
    (mix*27000).astype("<i2").tofile(root/(name+".pcm"))
cue("Breech",.28,[(0,72,171,.056,1.14,.08),(.004,427,832,.024,.4,.52),(.037,732,410,.009,.28,.5),(.086,1134,85,.012,.21,.3)])
cue("Unseat",.28,[(0,420,730,.027,.72,.5),(.06,180,290,.07,.42,.19),(.092,1420,230,.034,.18,.24)])
cue("Latch",.36,[(0,187,510,.05,.87,.29),(.035,860,370,.022,.54,.36),(.079,1190,20,.105,.21,.035)])
cue("Reserve",.15,[(0,1550,240,.042,.32,.03),(.029,1990,130,.032,.2,.06)])
