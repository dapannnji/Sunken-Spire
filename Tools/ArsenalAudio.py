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
for i,name in enumerate(['AsterReport','CrucibleReport','LumenReport']):
    f=[82,53,114][i]
    k=[1,2.1,1.55][i]
    v=.56*hit(0,.017,0,0,2)+.6*hit(.002,.071*k,0,0,11)+.71*hit(.002,.066*k,f,260)
    v+=.26*hit(.015,.077*k,f*2.1,50)+.23*hit(.006,.064,365+i*71,764)+.62*click(.035*k,1+.17*i)
    if i==1:v+=.59*hit(.027,.105,0,0,21)+.32*hit(.081,.19,45,21)+click(.152,.6)*.56
    if i==2:v+=.31*hit(.002,.166,1066,2041)+.24*hit(.016,.139,537,330)
    for delay,g in [(.067,.128),(.113,.081),(.163,.06)]:v+=np.roll(v,int(delay*24000))*g
    write(name,v,.42*k)
write('Invert',hit(0,.16,0,0,14)*.32+hit(0,.145,635,-471)*.38+click(.093,.8)*.55+hit(.126,.122,1270,-350)*.15,.43)
write('Prime',click(0,.57)+click(.052,.88)*1.06+hit(.054,.061,159,302)*.56,.29)
write('Servo',click(0,.71)*.43+hit(.012,.11,0,0,9)*.19+hit(.021,.086,405,-210)*.22+click(.19,1.2)*.33,.35)
