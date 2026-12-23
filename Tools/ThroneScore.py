"""Sample-accurate score for the 20 s throne sequence. All tones synthesized locally."""
import numpy as np
from pathlib import Path
sr=24000
rng=np.random.default_rng(319)
t=np.arange(sr*20)/sr
def osc(freq):
    return np.sin(2*np.pi/sr*np.cumsum(freq+0*t))
def noise(rate):
    x=np.linspace(0,20,20*rate+1)
    return np.interp(t,x,rng.normal(size=x.shape))
def fade(a,b):
    q=np.clip((t-a)/(b-a),0,1)
    return q*q*(3-2*q)
def hit(at,w,decay):
    p=np.maximum(0,t-at)
    return (1-np.exp(-p/w))*np.exp(-p/decay)
low=noise(80);air=noise(3400);sand=noise(12000)
s=.067*low+.013*air
s+=fade(0,.44)*(1-fade(2.56,2.78))*(.23*osc(49+noise(5)*1.4)+.042*air+.072*np.tanh(9*osc(133+noise(7)*6)))
for a in np.arange(.28,2.61,.247):
    s+=hit(a,.002,.057)*(.35*air+.64*osc(162))
for a in [2.66,9.07,9.48,12,16.25,18.22]:
    s+=hit(a,.005,.81)*(1.78*osc(44+112*np.exp(-np.maximum(0,t-a)*20))+.66*low)
    s+=hit(a,.002,.25)*(.61*sand+.83*air)
    for f in [116.54,174.61,349.22,525,811]:
        s+=.084*hit(a,.003,2.1)*osc(f)
for a in [4.43,5.63,6.66,7.55,8.38]:
    s+=(hit(a,.013,.138)+.66*hit(a+.22,.018,.1))*(.93*osc(52)+.46*low)
s+=hit(6.01,.19,2.6)*(.58*osc(65.41+3*osc(.62))+.28*osc(98.1+noise(7)))
s+=fade(9.65,14.7)*(1-fade(15,15.95))*(.34*low+.091*air+.25*osc(39+4*t)+.2*osc(77+5*t))
for a in [15.89,16.26,17.65]:
    s+=hit(a,.16,.68)*(.87*noise(420)+.24*air+.18*sand)
for i,n in enumerate([-12,0,7,12,15,19,24,26,31]):
    hz=73.416*2**(n/12)
    for j in range(3):
        f=hz*(1+.003*(j-1)+.0026*osc(4.1+.21*j)+.00084*noise(6))
        chord=sum(osc(f*k)*(.57+.82*np.exp(-((hz*k-770)/200)**2))/k for k in range(1,6))
        s+=chord*(.079+.081*(i<4))*(fade(10.6+.43*i,15.37)*.36+fade(15.98+.05*i,16.72))
s+=hit(17.61,.004,1.67)*sum(.14*osc(f) for f in [880,1763,2451,3520])
for offset in [.152,.314,.518,.717]:
    d=int(offset*sr)
    s[d:]+=.107*s[:-d].copy()
s=np.tanh(s*.91)*fade(0,.07)*(1-fade(19.41,20))
assert len(s)==480000 and np.isfinite(s).all()
np.rint(s*30700).astype('<i2').tofile(Path(__file__).resolve().parents[1]/'Content/Spire/Coronation.pcm')
print('Coronation',s.size/sr,'s peak',np.max(abs(s)))
