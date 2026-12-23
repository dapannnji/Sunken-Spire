"""Deterministic 24 kHz mono first-person audio layers."""
from MeshKit import root
import numpy as np
rng=np.random.default_rng(310)
t=np.arange(24000)/24000
def hit(at,d,base,bend=0,noise=0):
    u=np.maximum(t-at,0)
    env=(1-np.exp(-u*4400))*np.exp(-u/d)
    f=base*u+bend*.025*(1-np.exp(-u/.025))
    tone=np.sin(6.283185307*f)
    n=rng.normal(0,1,len(t))
    n=np.convolve(n,np.ones(noise)/noise**.5,'same') if noise else tone
    return env*n
def click(t0,k):
    return hit(t0,.022,0,0,3)*.38+hit(t0,.043,1364*k,715)*.18+hit(t0,.036,370*k,176)*.38
def write(name,v,d):
    v=v[:int(24000*d)]
    v-=v.mean()
    v=np.tanh(v*1.34)
    v[-360:]*=np.linspace(1,0,360)
    assert np.isfinite(v).all() and max(abs(v))>.2
    (v*29000).astype('<i2').tofile(root/(name+'.pcm'))

write("Gaunt",.71*hit(0,.065,65,140)+.25*hit(.012,.077,0,0,16)+.39*click(.024,.54),.32)
write("Clang",.77*click(0,.76)+.43*hit(.012,.092,595,309)+.24*hit(.042,.12,1272,0)+.62*click(.08,1.3),.47)
write("SeverAir",.58*hit(.05,.096,0,0,14)+.24*hit(.088,.112,0,0,4)+.34*hit(.035,.116,61,226)+.39*click(.072,.91),.48)
write("WarnSteel",.24*hit(0,.205,1040,-513)+.39*hit(.01,.266,520,-247)+.64*click(.012,1.6)+.46*click(.163,1.17),.58)
