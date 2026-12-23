"""Build the Ebb arsenal and encounter meshes independently, using metres and +Y up."""
from pathlib import Path
import numpy as np
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1]/'Content'/'Spire'
dark=(.085,.114,.165); iron=(.205,.285,.36);steel=(.36,.46,.53)
brass=(.76,.455,.225);gold=(1,.77,.43);rim=(1.18,.942,.64)
bone=(.87,.836,.735);pearl=(1.,.953,.82);silk=(.32,.035,.075)
cold=(.24,1.15,1.56);ember=(1.68,.31,.105);opal=(.64,1.12,1.35)
parts=[]
def norm(a):
    return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def triangles(p,c,n=None):
    p=np.array(p,dtype='f').reshape(-1,3,3)
    if n is None:n=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None,:]
    parts.append(np.concatenate([p,np.broadcast_to(n,p.shape),np.broadcast_to(c,p.shape)],2))
def quad(a,b,c,d,col):
    triangles([[a,b,c],[c,d,a]],col)
def write(name,mirror=False):
    a=np.concatenate(parts)
    if mirror:
        a[:,:,[0,3]]*=-1
        a=a[:,[0,2,1],:]
    p=a[:,:,:3]
    valid=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-8
    assert np.isfinite(a).all()
    a=a[valid]
    print(name,len(a))
    a.astype('<f4').tofile(root/(name+'.spm'))
def clear():parts.clear()
def rod(a,b,r,c,t=None,n=10):
    a=np.array(a);b=np.array(b);k=norm(b-a)
    u=norm(np.cross(k,[1,0,0] if abs(k[0])<.85 else [0,1,0]))
    v=np.cross(k,u)
    q=np.arange(n)*2*pi/n
    w=np.outer(np.cos(q),u)+np.outer(np.sin(q),v)
    p=a+w*r
    d=b+w*(r if t is None else t)
    idx=np.arange(n);j=(idx+1)%n
    triangles(np.stack([p,p[j],d[j],d[j],d,p],1),c)
    triangles(np.stack([d,d[j],np.broadcast_to(b,d.shape),p[j],p,np.broadcast_to(a,p.shape)],1),c)
def orb(o,r,c,m=20,n=10):
    a,b=np.meshgrid(np.linspace(0,pi*2,m+1),np.linspace(-pi/2,pi/2,n+1))
    xyz=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],2).reshape(-1,3)
    i=np.arange((m+1)*n).reshape(n,m+1)[:,:-1].ravel()
    faces=np.stack([i,i+1,i+m+2,i+m+2,i+m+1,i],1).reshape(-1,3)
    triangles((xyz*r+o)[faces],c,norm(xyz/r)[faces])
def ring(o,r,w,col,n=60,l=6,start=0,span=pi*2):
    a,b=np.meshgrid(np.linspace(start,start+span,n+1),np.linspace(0,pi*2,l+1))
    normal=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],2).reshape(-1,3)
    xyz=np.stack([r*np.cos(a),r*np.sin(a),np.zeros_like(a)],2).reshape(-1,3)+w*normal+o
    i=np.arange((n+1)*l).reshape(l,n+1)[:,:-1].ravel()
    f=np.stack([i,i+1,i+n+2,i+n+2,i+n+1,i],1).reshape(-1,3)
    triangles(xyz[f],col,normal[f])
def panel(path,z,depth,col,edge=brass,cut=.115,rise=None):
    a=np.array(path,dtype=float)
    if np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))<0:a=a[::-1]
    mid=a.mean(axis=0)
    def layer(scale,h):return np.column_stack([mid+scale*(a-mid),np.full(len(a),h)])
    front=layer(1-cut,z)
    outer=layer(1,z-depth*.28)
    back=layer(.92,z-depth)
    center=np.array([*mid,z+(depth*.135 if rise is None else rise)])
    for i in range(len(a)):
        j=i-1
        triangles([front[j],front[i],center],col)
        quad(outer[j],outer[i],front[i],front[j],edge)
        quad(back[j],back[i],outer[i],outer[j],iron)
        triangles([back[i],back[j],[*mid,z-depth]],dark)
def blade(a,b,w,z,d,col,edge=brass):
    p=np.array(a);v=np.array(b)-p;u=norm(np.array([-v[1],v[0]]))*w
    panel([p-u*.36,p+v*.28-u,p+v,p+v*.37+u,p+u*.42],z,d,col,edge)
def pair(path,z,d,col,edge=brass,cut=.115):
    for s in (-1,1):panel([(s*x,y) for x,y in path],z,d,col,edge,cut)
def point(r,a):return np.array([r*cos(a),r*sin(a)])

sea=(.038,.29,.355); ink=(.055,.087,.138);jade=(.061,.5,.52);copper=(.86,.391,.133)
def band(o,r,w,col,a=0,b=2*pi,n=40):
    ring(o,r,w,col,n,6,a,b)
def line(path,w,c):
    for a,b in zip(path,path[1:]):rod(a,b,w,c,n=6)
