"""Forge the v31 first-person kit. Dimensions in cm. X right, Y up, Z toward operator."""
from MeshKit import *
import math
black=(.024,.046,.071);rubber=(.064,.077,.093);graphite=(.11,.155,.209)
blue=(.047,.184,.254);ice=(.24,1.32,1.75);rust=(.57,.115,.049)
white=(.95,.922,.772);green=(.075,.422,.406);wine=(.255,.023,.037)
def save(name):
    for p in parts:p[:,:,:3]*=.01
    write(name);clear()
def rodline(path,r,c,n=8):
    for a,b in zip(path,path[1:]):rod(a,b,r,c,n=n)
def hull(stations,c,trim=None):
    # Cross sections (rearward Z, half width, height centre, half height, corner, horizontal shift).
    prev=None
    for i,(z,w,y,h,k,x) in enumerate(sorted(stations)):
        corners=[(x+u,y+v,z) for u,v in [(w-k,h),(-w+k,h),(-w,h-k),(-w,k-h),(k-w,-h),(w-k,-h),(w,k-h),(w,h-k)]]
        for j in range(8):
            if prev is not None:
                quad(prev[j-1],prev[j],corners[j],corners[j-1],trim if trim and j%2==0 else c)
            else:triangles([corners[j],corners[j-1],(x,y,z)],c)
            if i==len(stations)-1:triangles([corners[j-1],corners[j],(x,y,z)],c)
        prev=corners
def block(x,y,z,w,h,l,c,k=.21,edge=None):
    w*=.5;h*=.5;l*=.5
    cham=min(w,h)*k;b=min(.38,l*.25,cham*.67)
    hull([(z+s*d,w-a,y,h-a,cham,x) for s in [-1,1] for d,a in [(l,b),(l-b,0)]],c,edge)
def tube(z,z2,r,c,x=0,y=0,t=None,n=16):
    rod((x,y,z),(x,y,z2),r,c,t,n)
def pin(x,y,z,s,r=.59):
    for d,a,c in [(.12,r,black),(.23,r*.79,brass),(.26,r*.4,graphite)]:
        rod((x,y,z),(x+d*s,y,z),a,c,n=8)
def badge(x,y,z,r):
    for d,a,c in [(0,r,black),(.21,.88*r,brass),(.33,.68*r,blue),(.42,.48*r,ice)]:
        tube(z-.18,z+d,a,c,x,y,n=12)
def grip(z,y,trigger=False):
    rod((0,-4,z),(0,y-5.5,z+1.2),2.6,rubber,2.31,10)
    for j in range(6):
        rod((0,y+3.8-j*1.55,z+.46+j*.12),(0,y+3.4-j*1.55,z+.5+j*.12),2.44,iron,n=10)
    block(0,y-5.3,z+1.14,5.4,1.35,6.7,graphite,edge=brass)
    if trigger:
        rodline([(0,-6,z-9),(0,y+.12,z-7),(0,y-.28,z)],.53,brass)
        rodline([(0,-6,z-4),(0,-8.24,z-4.4),(0,-9.17,z-5.1)],.36,steel)
# Distinct receivers with common grip/sight sockets and an actual recessed cell port.
for i,name in enumerate(['AsterBody','CrucibleBody','LumenBody']):
    coat=[blue,wine,green][i]; trim=[brass,copper,gold][i]; lit=[ice,ember,cold][i]
    grip(10,-11.7,True)
    # Canted auxiliary grip, below and outboard of the thermal jacket.
    block(-2.7,-6.91,-26,8,3.31,7,iron,.48,brass)
    start=len(parts);grip(-26,-12.6)
    for a in parts[start:]:a[:,:,0]-=4.36
    hull([(-37,3.5,-1.6,3,1.5,0),(-30,5.55,-1.75,5.3,2.2,0),(-10,6,-1,6.2,2,0),(11,6,-1,6,2.6,0),(19,4.6,-.8,4.7,1.4,0)],black,iron)
    block(0,-6.7,-21,7,3.7,20,graphite,edge=brass)
    block(0,4.31,-4,7,2,34,steel)
    # Enamel saddle, inset service doors, plate seams.
    for s in [-1,1]:
        hull([(-27,1.23,.21,3,.86,s*5.59),(-19,1.89,.09,5.16,1.23,s*5.81),(3,1.87,.46,5.2,1.44,s*5),(13,1.27,.12,4.58,1.12,s*5.22),(17,1,.1,2,.81,s*4)],coat,trim)
        block(s*4.56,4.65,2,3.46,2.61,26,white if i!=1 else iron,.42,trim)
        block(s*3.47,5.62,2.5,.67,.61,24,lit)
        block(s*6.23,.65,9,1.4,5.63,10.8,graphite,.38,steel)
        for j in range(5):
            z=4.95+j*1.58
            rod((s*7,1.67,z),(s*7,-.74,z+.97),.44,black,n=6)
            rod((s*7.29,1.2,z+.09),(s*7.29,-.53,z+.81),.155,trim if j!=2 else lit,n=6)
        for j in range(3):
            x=s*(6.12+j*.14);z=-23+2.21*j
            rod((x,4.67,z),(x+s*1.14,-3.18,z+1.6),.48,white if i==2 else trim,n=6)
        for y,z in [(2.7,5),(-1.6,13),(2.4,-18),(-2,-16)]:pin(s*7.23,y,z,s)
        # Sight bridge with two brackets that touch the optic below its aperture.
        block(s*2.87,6.07,10.7,2.05,2.3,11,graphite)
        for z in [6.5,13.5]:
            rod((s*2.9,5.6,z),(s*5.27,8.54,z),.79,trim,n=8)
        for j in range(8):
            block(s*2.28,5.55,-9-j*2.34,2.5,1.3,1.22,graphite,.25,steel)
    # Central socket behind the rotating power cassette.
    rod((-4,-.95,-5),(-8.43,-.95,-5),4.93,iron,4.71,16)
    rod((-8.1,-.95,-5),(-8.75,-.95,-5),4.41,black,n=16)
    for j in range(6):
        a=j*pi/3
        pin(-8.37,-.95+4.53*cos(a),-5+4.53*sin(a),-1,.39)
    # Stock end with framed numeric counter recessed into the rear.
    hull([(13,5.12,-.45,4.62,1.87,0),(18,5.18,-.45,4.56,1.6,0),(20,4.8,-.6,4.1,1.12,0)],graphite,trim)
    block(0,-.46,20.04,8.46,6.8,.51,trim,.32)
    block(0,-.46,20.41,7.86,6.24,.57,black,.32)
    for s in [-1,1]:
        badge(s*3.59,2.53,20.26,.39)
        badge(s*3.59,-3.45,20.26,.39)
        block(s*4.54,-.56,20.11,.34,3.6,.4,lit)
    for j in range(5):block((j-2)*.72,-2.87,20.71,.44,.16,.21,trim)
    # Butt, suspension bars and a hook around the rear readout. Keep the trigger well open.
    block(0,5.83,12,7.57,1.68,10.74,graphite,.52,trim)
    block(0,6.29,12,3.3,1.12,9.55,coat,.32,gold)
    for s in [-1,1]:
        rod((s*4.41,4.14,11.5),(s*4.52,6.93,14.6),.81,trim,n=8)
        block(s*4.79,6.82,12,2.22,1.83,7.22,coat,.47,trim)
        badge(s*4.79,6.76,15.31,.79)
        block(s*5.4,-2.05,16.6,2.38,4.37,9.68,coat,.44,brass)
        rodline([(s*6.81,2.6,3),(s*7.51,2.56,12.97),(s*6.33,1.31,17.96),(s*5.87,.91,21.16)],.47,brass)
        badge(s*5.49,-1.79,21.22,1.03)
        rodline([(s*5.93,-3.56,13.1),(s*5.7,-4.81,21.26),(s*5.13,-6.7,24.42)],.71,steel)
        for j in range(3):
            rod((s*6.78,-3.35+j*.7,13.61),(s*6.33,-3.35+j*.67,19.45),.195,lit if j==2 else black,n=6)
        # Recessed embossing at the front of the fore-end.
        for j in range(6):
            rod((s*(6.11-.1*j),1.58,-28.76-1.65*j),(s*(6.33-.11*j),-.55,-29.86-1.65*j),.41,graphite,n=8)
    block(0,-6.18,22.61,10.9,3.62,6.57,ink,.62,trim)
    block(0,-6.62,25.83,9.06,1.96,1.18,iron,.51,trim)
    for j in range(9):
        block(j-4,-6.57,26.45,.55,1.22,.25,black if j!=4 else lit)
    for j in range(3):block(0,6.88,9.6+2.04*j,2.7,.35,.75,steel if j else lit)
    # Muzzle shroud.
    if i==0:
        for j in range(5):
            ring((0,15,12.7-1.46*j),8.42,.87,graphite if j%2==0 else brass,44,8)
        ring((0,15,13.5),7.97,.18,ice,48,6)
        tube(-22,-59.55,3.71,graphite,t=2.46,n=12)
        for j in range(8):
            tube(-32-2.29*j,-33.1-2.29*j,4.63-j*.132,iron if j%3 else trim,n=12)
        for s in [-1,1]:
            hull([(-52,1.1,.18,2.41,.83,s*3.28),(-38,1.66,.35,4.12,1.1,s*4.12),(-25,1.57,.15,3.41,1,s*5.3)],white,brass)
            rod((s*4.45,2.8,-29),(s*3.74,2.61,-51),.27,ice,n=6)
        tube(-51,-56,3.62,black,n=10);tube(-55,-56,3.66,gold,n=10)
    elif i==1:
        tube(-23,-48,7.15,graphite,t=6.43,n=12)
        for j in range(6):
            a=j*pi/3;x=5.34*cos(a);y=5.34*sin(a)
            tube(-44,-58.3,2.25,black,x,y,n=10)
            tube(-48,-52,2.5,rust,x,y,n=10)
            tube(-54,-55,2.26,ember,x,y,n=10)
        for z in [-28,-32,-46]:tube(z,z+1.25,8.5,copper,n=12)
    else:
        tube(-22,-85.7,3.32,black,t=1.6)
        for j in range(10):
            z=-33-3.64*j;tube(z,z-.72,3.63-j*.085,trim if j%3==0 else steel,n=12)
        for s in [-1,1]:
            hull([(-78,.65,.2,1.52,.41,s*2.04),(-63,1.12,.85,2.21,.7,s*3.29),(-31,1.56,.6,3.31,.94,s*4.68),(-23,1.6,.6,2.9,.78,s*5)],white,trim)
            rod((s*4.3,3.8,-31),(s*2.76,2.32,-69),.33,lit,n=8)
        tube(-77,-83,2.65,iron,t=2.25,n=8)
        tube(-80,-80.5,2.55,gold,n=8)
    save(name)
    for s in [-1,1]:
        if i==1:
            for j in range(3):
                a=j*pi/3+(0 if s<0 else pi)
                x=7.23*sin(a);y=7.23*cos(a)
                tube(-32,-45,1.7,rust,x,y,n=8)
                tube(-34,-43,1.1,ember,x*1.12,y*1.12,n=8)
                tube(-38,-39,1.84,iron,x,y,n=8)
        else:
            x=s*6.07
            block(x,3.98,-20.5,2.91,3.4,16.42,graphite,.45,trim)
            block(x,5.37,-20.5,2.4,1.12,14.26,coat,.28,trim)
            for j in range(6):
                block(x,6.04,-14.95-j*2.12,1.86,.35,1.23,lit if j==0 else steel)
    save(['AsterSlide','CrucibleDrum','LumenSlide'][i])

# Segmented pressure gloves, articulated around the vertical handle.
def finger(path,r,knuckle=False):
    for j,(a,b) in enumerate(zip(path,path[1:])):
        w=r*(1-j*.055)
        a=np.array(a);b=np.array(b);d=b-a
        rod(a,b,w,rubber,w*.95,10)
        orb(a,(w,w*.97,w),graphite,10,6)
        rod(a+d*.16,a+d*.79,w*1.045,steel if j>1 else blue,n=8)
        rod(a+d*.18,a+d*.29,w*1.08,brass,n=8)
        if j<=1:
            v=norm(np.cross([0,1,0],d))
            rod(a+d*.14+v*w*.89,a+d*.81+v*w*.89,w*.36,white if knuckle else iron,w*.31,8)
    orb(path[-1],(r*.8,r*.78,r*.81),rubber,10,6)
for hand in [0,1]:
    def emit(name):
        if hand:
            for a in parts:
                a[:,:,[0,3]]*=-1
                a[:]=a[:,[0,2,1],:]
        save(('Pilot' if hand else 'Cradle')+name)
    orb((-3.72,-.34,1.1),(2.32,4.34,3.97),rubber)
    orb((-4.37,-.05,1.52),(2.07,3.94,3.54),blue)
    orb((-3.22,.03,3.91),(2.93,3.47,2.46),rubber)
    # Wrist guard, layered knuckle covers and dorsal indicator.
    rod((-3.6,-.42,1.96),(-4.55,-.73,5.95),3.46,graphite,3.67,12)
    for z in (4.59,5.55):
        tube(z,z+.45,3.71,brass if z<5 else rubber,-4.45,-.68,n=12)
    for j in range(4):
        y=2.84-j*1.87
        orb((-5.49,y,-.32),(1.13,1.045,1.53),bone,10,6)
        rod((-6.14,y,.27),(-6.42,y,2.98),.46,iron,.32,8)
        pin(-6.58,y,-.42,-1,.48)
    for s in [-1,1]:
        rod((-5.8,s*1.82,1.54),(-6.6,s*1.41,4.28),.49,gold,.29,8)
    for r,c,x in [(1.68,ink,-6.63),(1.37,brass,-6.91),(1.14,blue,-7.05),(.73,ice,-7.16)]:
        rod((-5.48,0,2.52),(x,0,2.52),r,c,n=12)
    emit('Palm')
    for j in range(4):
        y=2.99-1.91*j
        if hand and j==0:continue
        r=1.045-.05*j
        end=1.48-.49*j
        finger([(-4.95,y,-.39),(-3.32,y+.04,-2.35),(-.38,y,-3.68),(2.17,y-.09,-2.74),(3.21,y-.21,-.45),(2.88,y-.26,end)],r,True)
    emit('Fingers')
    finger([(-4.34,.41,2.92),(-2.54,2.47,4.54),(-.22,3.66,4.13),(2.11,4.04,3.21),(3.21,3.87,1.87)],1.3,True)
    emit('Thumb')
    if hand:
        finger([(-4.83,2.82,-.35),(-3.84,3.27,-2.62),(-2.68,3.37,-4.69),(-.21,3.05,-5.32),(1.1,2.83,-4.33)],1.02,True)
        emit('Trigger')
# Tapered forearm along local rear axis. Wrist socket at zero.
# Overlapping vambrace scales, woven under-sleeve, a cuff-mounted gyroscope.
tube(-1.21,32,3.5,rubber,t=5.76,n=14)
for j in range(19):
    z=.85+j*1.57
    tube(z,z+.71,3.85+.115*j,graphite if j%3 else ink,t=4.27+.12*j,n=14)
for z in [1.3,2.7,6.2,16,23]:
    tube(z,z+1.21,4.51+.084*z,brass if z==2.7 or z==16 else ink,n=16)
for j in range(4):
    z=4.41+j*5.68;w=4.86+j*.46
    hull([(z,w-.54,.15,w-.2,2.41,0),(z+1.81,w+.31,.11,w+.31,2.8,0),(z+6,w,.14,w-.21,2.88,0)],blue if j!=1 else bone,steel if j!=1 else brass)
    for s in [-1,1]:
        rod((s*(w-2.19),w+.29,z+1.74),(s*(w-.52),w-1.31,z+4.81),.45,gold,.36,8)
        rod((s*(w-.31),w-1.51,z+4.81),(s*(w+.64),.33,z+5.51),.45,brass,.41,8)
        rod((s*(w-.08),w-1.91,z+3.76),(s*(w+.53),.41,z+4.2),.27,ink,.22,8)
        pin(s*w,.35,z+3.11,s,.74)
    block(0,w+.28,z+3.22,3.52,.85,5.19,ink,.39,brass)
    for k in range(3):block(0,w+.78,z+1.89+1.29*k,2.22,.31,.81,ice if k==0 else steel)
for c,h,r in [(graphite,6.47,3.71),(brass,6.91,3.38),(ink,7.01,2.81),(green,7.19,2.32),(ice,7.32,1.81),(blue,7.4,1.41),(gold,7.51,.89)]:
    rod((0,4.1,10.16),(0,h,10.16),r,c,n=24)
for i in range(12):
    a=i*pi/6
    rod((2.49*cos(a),7.04,10.16+2.49*sin(a)),(2.49*cos(a),7.21,10.16+2.49*sin(a)),.141,ice if i%3 else gold,n=6)
save('Vambrace')
# A cartridge with a keyed stem, an exposed luminous chamber and rotating locking collar.
rod((0,-5.57,0),(0,5.79,0),2.6,green,n=12)
for j in range(8):
    a=j*pi/4;x=2.53*cos(a);z=2.53*sin(a)
    rod((x,-4.98,z),(x,4.89,z),.32,brass if j%2 else ice,n=6)
for y,r,c in [(-5.9,3.27,ink),(-5.14,3.39,gold),(-4.51,3.23,iron),(4.2,3.18,iron),(4.91,3.39,gold),(5.45,3.26,ink)]:
    rod((0,y,0),(0,y+.61,0),r,c,n=14)
for s in [-1,1]:
    for y,r,c in [(5.86,2.45,steel),(6.03,2.05,ink),(6.24,1.33,ice)]:
        rod((0,s*5.21,0),(0,s*y,0),r,c,n=12)
save('FluxCell')
for s in [-1,1]:
    block(s*3.13,0,0,1.21,6.26,1.86,brass,.45,iron)
    for j in [-1,0,1]:block(s*3.83,1.32*j,0,.37,.51,1.49,opal)
save('FluxLock')
for d,indices in enumerate(['012345','12','01346','01236','1256','02356','023456','012','0123456','012356']):
    for j in map(int,indices):
        x,y=[(0,1.62),(1,.81),(1,-.81),(0,-1.62),(-1,-.81),(-1,.81),(0,0)][j]
        vert=j in [1,2,4,5]
        block(x,y,0,.26 if vert else 1.79,1.35 if vert else .26,.18,ice,.56)
    save('Dial'+str(d))
