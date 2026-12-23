"""Generate packed surface data and the spherical sky lookup for the UE shaders."""
from pathlib import Path
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parent
rng=np.random.default_rng(8801)
def noise(h,w,ny,nx):
    a=rng.normal(size=(ny,nx)).astype('f')
    def expand(a,n):
        t=np.arange(n,dtype='f')*len(a)/n
        i=t.astype(int)
        f=(t-i).astype('f')[:,None]
        return a[i]+(a[(i+1)%len(a)]-a[i])*f*f*(3-2*f)
    return expand(expand(a,h).T,w).T
def write(name,arr):
    Image.fromarray((255*np.clip(arr,0,1)+.5).astype('uint8')).save(out/(name+'.tga'))
def detail():
    n=1024
    a=sum(noise(n,n,2**k,2**k)*.73**(k-3) for k in range(3,11))
    brush=noise(n,n,n,12)*.55+noise(n,n,256,32)*.23
    patina=np.clip(.48+.12*a+.083*brush,0,1)
    # Etched filaments in rolled alloy. The two slope channels are linear.
    for _ in range(1400):
        x,y=rng.integers(0,n,2)
        length=rng.integers(2,78)
        t=np.arange(length)
        m=rng.normal(0,.13)
        patina[(y+(t*m).astype(int))%n,(x+t)%n]*=rng.uniform(.19,.85)
    dx,dy=[np.roll(patina,1,i)-np.roll(patina,-1,i) for i in (1,0)]
    write("T_Patina",np.stack([patina,.5+dx*1.15,.5+dy*1.15],axis=2))
def sky():
    h,w=1024,2048
    x,y=np.meshgrid(np.arange(w,dtype='f')/w,np.arange(h,dtype='f')/h)
    a=(x-.5)*np.pi*2
    b=(.5-y)*np.pi
    fb=sum(noise(h,w,2**k,2**(k+1))*.72**(k-2) for k in range(2,10))
    swirl=fb*.033+.13*np.sin(4*a+1.2*b)
    layer=np.exp(-abs(b-.11+swirl)*4.8)
    clouds=np.exp(-abs(b-.48+swirl*1.8)*6.3)*np.clip(.54+fb*.3,0,1)
    star=(rng.random((h,w))>.995)*rng.random((h,w))**3*np.clip(b*2,0,1)
    d=np.arccos(np.clip(np.sin(b)*np.sin(.71)+np.cos(b)*np.cos(.71)*np.cos(a-.13),-1,1))
    # Fresnel corona above the submerged city, with a dark planetary limb.
    alpha=np.arctan2(b-.71,a-.13)
    halo=np.exp(-abs(d-.235)*11)*(1+.135*fb+.05*np.cos(44*alpha))
    rim=np.exp(-abs(d-.235)*213)
    c=[]
    for i,(deep,mist,gas,shine) in enumerate(((.055,.34,.12,1.),(.105,.47,.36,.72),(.18,.48,.4,.43))):
        v=deep+mist*layer+gas*clouds+.018*fb+star
        v=np.where(d<.235,deep*.38+halo*.058,v+shine*.64*halo)
        v+=shine*rim
        v+=np.exp(-abs(b+.025)*11)*(.25,.2,.14)[i]
        v=np.where(b<-.11,v*np.exp((b+.11)*2),v)
        c.append(v)
    write("T_Zenith",np.stack(c,axis=2))
if __name__=='__main__':
    detail()
    sky()

