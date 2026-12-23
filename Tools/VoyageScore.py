"""Original 24 kHz voyage beds, harmonic signals, water and mechanical cues."""
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parents[1]/'Content'/'Spire'
rng=np.random.default_rng(319)
sr=24000
def time(n):return np.arange(int(sr*n))/sr
def osc(hz):return np.sin(np.cumsum(hz)*2*np.pi/sr)
def wave(f,t):return np.sin(2*np.pi*f*t)
def soft(t):
    return np.sin(np.minimum(1,np.minimum(t,t[-1]-t)*4)*np.pi*.5)**2
def bed(t,rate):
    v=np.arange(0,len(t)+sr//rate,sr//rate)
    return np.interp(np.arange(len(t)),v,rng.normal(size=len(v)))
def render(name,t,sound,peak):
    data=sound*soft(t)
    data=data*peak/np.max(np.abs(data))
    assert np.all(np.isfinite(data)) and np.max(abs(data))<.95
    np.rint(data*32767).astype('<i2').tofile(out/(name+'.pcm'))
    print(name,len(t)/sr,'s',round(np.mean(data**2)**.5,4))
for idx,(name,notes) in enumerate([('PortBed',[0,7,10,14,19]),('CityBed',[0,3,7,14,22]),('RiftBed',[-12,0,1,7,12]),('GateBed',[-5,2,7,10,14])]):
    t=time(16);base=73.416
    a=.073*bed(t,23)+.021*bed(t,1500)
    for j,note in enumerate(notes):
        f=base*2**(note/12)
        a+=(.54+.36*wave((j+1)/16,t+j))*osc(f+.24*wave(.25,t+j))/(1+.45*j)
    for j in range(8):
        p=t-j*2
        f=base*2**(notes[(j*3+idx)%5]/12)*(1 if idx==2 else 2)
        a+=np.exp(-abs(p)*.68)*(p>0)*(.43*wave(f,p)+.23*wave(f*2.01,p)+.105*wave(f*3.87,p))
    if idx==3:a+=.65*np.exp(-5*(t%2))*osc(56+48*np.exp(-13*(t%2)))
    render(name,t,a,.61)
t=time(7.3)
f=54+68*np.sin(np.pi*(t/7.3)**.76)**2+3.1*wave(.56,t)+1.38*wave(4.1,t)
voice=(osc(f)+.51*osc(2.01*f)+.239*osc(3.003*f)+.15*osc(.51*f))*np.sin(np.pi*t/7.3)**.76
render('Whale',t,voice+.356*np.roll(voice,14242)+.044*bed(t,430),.89)
for name,n,rate in [('Keel',5,1.24),('Lock',6.4,2.48)]:
    t=time(n)
    a=osc(41+8*wave(.34,t))+.78*bed(t,90)+.14*bed(t,1700)
    a+=.33*osc(340+19*wave(.64,t)+4*bed(t,133))
    a+=np.exp(-13*(t*rate%1))*(3.2*osc(62+73*np.exp(-36*(t*rate%1)))+.98*bed(t,4390))
    render(name,t,a,.91)
t=time(5.8)
render('Waterfall',t,(bed(t,160)+.69*bed(t,1392)+.24*bed(t,7600))*np.sin(np.pi*t/5.8),.81)
t=time(4.9)
render('Submerge',t,(bed(t,112)+.49*bed(t,2102)+osc(82-10*t))*np.exp(-.57*t),.93)
