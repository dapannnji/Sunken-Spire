"""Create continuous expedition scenery out of the original temple mesh."""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]/'Content'/'Spire'
a=np.fromfile(root/'Temple.spm','<f4').reshape(-1,3,9)
# Assign complete connected surfaces to rooms, including bevels across cut planes.
vertices=a[:,:,:3].round(4)
owner={}
parent=list(range(len(a)))
def find(i):
    while i!=parent[i]:
        parent[i]=parent[parent[i]]
        i=parent[i]
    return i
for i,tri in enumerate(vertices):
    for v in tri:
        j=owner.setdefault(tuple(v),i)
        if i!=j:parent[find(j)]=find(i)
ids=np.array([find(i) for i in range(len(a))])
def center(k):
    low=np.full(len(a),1e4)
    high=-low
    np.minimum.at(low,ids,vertices[:,:,k].min(axis=1))
    np.maximum.at(high,ids,vertices[:,:,k].max(axis=1))
    return ((low+high)*.5)[ids]
z=-center(2)
x=np.abs(center(0))
y=center(1)
pieces=[]
def place(mask,anchor,origin,sx=1,sz=1,tint=(1,1,1)):
    b=a[mask].copy()
    if sx<0:b=b[:,[0,2,1],:].copy()
    b[:,:,0]*=sx
    b[:,:,2]=(b[:,:,2]+anchor)*sz-origin
    b[:,:,3]/=sx
    b[:,:,5]/=sz
    b[:,:,3:6]/=np.maximum(.001,np.linalg.norm(b[:,:,3:6],axis=2,keepdims=True))
    b[:,:,6:]*=tint
    pieces.append(b)
# The elevated sanctuary keeps its original coordinates.
place((z<45.42)&(x>24),0,0)
cube=np.fromfile(root/'Box.spm','<f4').reshape(-1,3,9)
def box(cx,cy,cz,w,h,d,tint):
    b=cube.copy()
    b[:,:,:3]*=[w,h,d]
    b[:,:,:3]+=[cx,cy,-cz]
    b[:,:,6:]*=tint
    pieces.append(b)
for i,color in enumerate([(0.73,1.1,1.19),(1.22,.83,.81),(.89,.88,1.2)]):
    center=-134.5+24*i
    place((z<=14.32)&(x<=24)&(z>=-6.5),4,center,1.5,1.2,color)
    for side in [-1,1]:
        for k in range(3+i):
            box(side*11.7,4,center-7+3*k,.075,8,.07,(1.4,1.1,.63))
        box(side*11.7,3,center+11,1,10,1.1,(.26,.36,.44))
        box(side*11.7,6.2,center+11,1.3,.14,1.4,(1.25,.94,.6))
        box(side*6,0.018,center+11.7,11.9,.036,.15,(1.22,1.04,.61))
    box(0,7,center+11.9,24,1,.6,(.29,.49,.56))
    box(0,6.46,center+11.8,23,.09,.7,(.83,1.31,1.38))
    base=-74.5+40*i
    # Retire the old centre crystal plinth and submerged bridge trim.
    mask=(z>14.32)&(z<45.42)&(x<=24)&~((x<3)&(z>39)&(y<4))
    if i==2:mask &= ~((x<4.7)&(z>15)&(z<33)&(y<2))
    place(mask,14,base,(-1 if i==1 else 1),1,color)
    box(0,-.28,base+1,7,.54,2.1,(.44,.54,.62))
    box(0,.012,base+1.82,6,.024,.16,(1.5,1.1,.51))
    box(0,-.41,base+22,10,.8,5,(.4,.51,.59))
    for side in [-1,1]:
        box(side*4.83,.012,base+22,.08,.024,5,(1.4,1.1,.53))
        for j in range(5):
            box(side*3.1,-1,base+26+j*3,.28,2,.28,(.3,.4,.49))
            box(side*3.1,.02,base+26+j*3,.32,.1,.32,(.76,1.3,1.4))
# The arena hangs over a deep drop. Nothing above its forward rim obscures Atlas.
from math import sin,cos,pi
basalt=(.113,.156,.246)
gold=(1.18,.76,.34)
aqua=(.12,1.1,1.38)
def rail(px,py,pz,w,h,d,a,color):
    b=cube.copy()
    b[:,:,:3]*=[w,h,d]
    for col in (0,3):
        xx=b[:,:,col].copy()
        zz=b[:,:,col+2].copy()
        b[:,:,col]=xx*cos(a)+zz*sin(a)
        b[:,:,col+2]=-xx*sin(a)+zz*cos(a)
    b[:,:,:3]+=[px,py,-pz]
    b[:,:,6:]*=color
    pieces.append(b)
def dial(px,pz,r,color,thick,n,skip=0):
    for k in range(n):
        if skip and k%skip==0:continue
        angle=k*2*pi/n
        rail(px+r*cos(angle),.032,pz+r*sin(angle),thick,.024,r*2*pi/n*1.009,angle,color)
box(0,-2.6,65.5,54,4.9,40,basalt)
for j in range(10):
    for i in range(14):
        p=(i-6.5)*54/14
        q=47.5+4*j
        c=((i*37+j*17)%7)/120
        box(p,-.096,q,54/14-.032,.19,3.973,(.23+c,.28+c,.36+c))
for r,thick,col in [(3,.2,gold),(4,.086,aqua),(11,.175,gold),(11.8,.06,aqua),(17,.29,basalt),(17.5,.095,gold)]:
    dial(0,65.5,r,col,thick,96)
for i in range(48):
    theta=i*pi/24
    rail(16.4*cos(theta),.04,65.5+16.4*sin(theta),2.25 if i%6==0 else .46,.032,.117,theta,gold if i%3 else aqua)
for px,pz in [(-19,56),(15,77),(-17,77),(19,55)]:
    dial(px,pz,2.82,gold,.105,32)
    dial(px,pz,3.35,aqua,.08,36,3)
for side in (-1,1):
    for j in range(5):
        q=48+j*8
        h=11+3.6*j
        box(side*29,h*.5-10,q,3.3,h+20,3.8,basalt)
        for v in (-1,1):
            box(side*27.3,h*.5,q+v*.89,.15,h,.12,gold)
        for height in [.65,h-2,h]:
            box(side*29,height,q,4,.4,4.6,gold if height==h else (.34,.43,.62))
        box(side*29,h*.47,q-2,1.55,h*.96,.16,(.55,.055,.115))
    for j in range(21):
        h=(j*13)%31+7
        x0=side*(40+3.2*j)
        q=81+((j*23)%54)
        box(x0,h-34,q,4.4,68,6,basalt)
        box(x0,h,q,5,.34,7,gold)
        box(x0,h-10,q-3.2,.15,20,.14,aqua)
    box(side*26.25,.051,65.5,.17,.1,40,aqua)
    box(side*26.72,.18,65.5,.54,.38,40,basalt)
    box(side*22,0,85.32,9,.24,.4,gold)
    for q in (50,65,80):
        box(side*25.7,.33,q,.4,.68,1.2,gold)
    for j in range(5):
        box(side*(4+j*5),.08,84.8,4.86,.14,.2,aqua)
# Optical conduits between the floor and the rim.
for k in (-2,-1,1,2):
    box(k*6,.014,65.5,.059,.021,39.8,(.51,.52,.57))
for j in range(31):
    box((j-15)*1.72,.04,84,.11,.06,.5 if j%5 else 1.5,gold)

b=np.concatenate(pieces)
print(b.shape,len(b)*108)
b.astype('<f4').tofile(root/'Expedition.spm')

# Crossing. Build a deck with a central inlaid astrolabe and a repeatable 68 m trench.
def export(name):
    np.concatenate(pieces).astype('<f4').tofile(root/(name+'.spm'))
    pieces.clear()
pieces.clear()
box(0,-1.05,6.4,17.1,1.75,13.4,basalt)
for i in range(-4,5):
    for j in range(7):box(i*1.87,-.13,j*1.9+.72,1.84,.255,1.866,(.22,.33,.42))
for side in (-1,1):
    box(side*8.44,.12,6.4,.32,.34,13.35,gold)
    for i in range(5):
        box(side*8.45,.68,3.04*i+.37,.35,1.39,.52,basalt)
        box(side*8.45,1.41,3.04*i+.37,.32,.2,.42,aqua)
    box(side*8.43,1,6.42,.18,.12,12.3,gold)
    box(side*2.6,.016,6.4,.062,.024,13,aqua)
    box(side*7.9,.016,6.4,.09,.024,13,aqua)
    for i in range(12):rail(side*5,.023,1+i,.1,.035,1.22,side*1.1,gold)
for r,c in [(2.65,aqua),(2.89,gold),(4.32,gold)]:dial(0,6.5,r,c,.086,60)
# The bow is readable even when the player turns sideways to dodge.
for i in range(8):
    z0=1.45+1.47*i
    for s in (-1,1):
        rail(.365*s,.049,z0,.098,.022,.906,s*.962,gold)
        rail(.365*s,.048,z0-.23,.045,.022,.906,s*.962,aqua)
for s in (-1,1):
    box(s*2.27,.051,11.94,.13,.07,2.2,aqua)
    box(s*2.40,.055,12.59,.065,.062,.96,gold)
export('Skiff')
for side in (-1,1):
    for i in range(16):
        q=i*4.25
        h=(i*13)%20+9
        k=side*(21.5+4*sin(q*.5))
        box(k,h-27,q,3.9,54,4,basalt)
        box(k,h,q,4.1,.38,4.14,gold)
        box(k-2*side,h-18,q,.14,36,.12,aqua if i%3 else gold)
        box(k-1.9*side,h-14,q+1.27,.3,25,.54,(.56,.09,.16))
        box(k+side*12,1,q,6,80,4,(.16,.24,.43))
        box(side*11,-5,q,.2,.3,4.22,aqua)
    for i in range(3):
        box(side*14,1,i*22.67,1.5,45,1.8,(.25,.3,.42))
        box(side*13.2,1,i*22.67,.08,41,.11,gold)
        z0=i*68/3
        # Recessed plinths, water marks and illuminated slots below the viaduct.
        for height,width,col in [(-1.94,4.1,basalt),(-1.31,3.8,gold),(-1.05,3.56,basalt),(-.76,3.28,aqua),(-.42,3.04,basalt)]:
            box(side*14,height,z0,width,.16 if col!=basalt else .65,width,col)
        for j in [-1,1]:
            box(side*13.13,3.2,z0+j*.71,.21,7.7,.18,gold)
        box(side*13.08,2,z0,.19,3.8,.46,aqua if side<0 else (1.7,.44,.16))
        for j in range(3):
            box(side*14,4.13+j*.42,z0,2.32-j*.23,.14,2.6-j*.29,gold)
        for j in range(7):
            box(side*15.5,-.79,z0+1.57+j*68/21,1.1,2.97,3.18,basalt)
            box(side*14.91,.56,z0+1.57+j*68/21,.15,.1,3.01,gold)
for q in [0,34]:
    for radius,col in [(13.8,gold),(14.3,basalt),(15.3,aqua)]:
        b=np.fromfile(root/'Ring.spm','<f4').reshape(-1,3,9)
        b[:,:,:3]*=radius
        b[:,:,1]+=3
        b[:,:,2]-=q
        b[:,:,6:]*=col
        pieces.append(b)
box(0,-19,34,60,2,68,(.06,.29,.38))
export('Trench')
# Character and environment detail pass needs the untrimmed base mesh above.
import runpy
runpy.run_path(str(Path(__file__).with_name('Forge.py')),init_globals={'fresh_expedition':True})
