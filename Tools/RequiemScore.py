"""Twelve seconds, mono 24 kHz. Markers follow the death pose and water crossing."""
from pathlib import Path
import numpy as np
rate=24000
rng=np.random.default_rng(5029)
t=np.arange(12*rate)/rate
def noise(hz):
    a=np.arange(12*hz+1)/hz
    return np.interp(t,a,rng.standard_normal(len(a)))
def pitch(f):
    return np.sin(np.cumsum(np.broadcast_to(f,t.shape))*(2*np.pi/rate))
def strike(at,attack,decay):
    x=np.maximum(t-at,0)
    return (1-np.exp(-x/attack))*np.exp(-x/decay)
def step(a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
s=np.zeros_like(t)
# Open fifths buckle downwards as the giant braces against the two piers.
for j,f in enumerate([55,82.407,110,164.81,220.5]):
    s+=.17*pitch(f*(1-.061*step(1.3,3.88))+.14*np.sin(t*2+j))*step(0,.65+j*.12)*(1-step(3.43,3.98))
for at in (.02,1.91,2.21,4.11,5.27,7.75):
    x=np.maximum(t-at,0)
    s+=strike(at,.006,.58)*(.63*pitch(42+85*np.exp(-9*x))+.26*noise(230)+.09*noise(940))
for i in range(11):
    s+=.06*strike(2.46+i*.102,.2,.78)*pitch((445+75*i)*(1+.23*step(2.4,4.09)))
s+=strike(4.09,.003,.47)*(.42*noise(2600)+.11*noise(11000))
for j in range(39):
    s+=.071*strike(4.12+rng.random()*1.03,.002,.42)*pitch(rng.uniform(820,4480))
for i,f in enumerate([440,659.25,880,987.77,1318.51]):
    s+=.102*pitch(f+.14*np.sin(t*2))*strike(4.18+i*.1,.026,2.62)
s+=strike(7.52,.37,1.45)*(.43*noise(127)+.26*noise(801)+.09*noise(4301))
for at,f in [(7.96,110),(8.36,164.81),(8.98,220),(9.43,329.63),(10.32,493.88)]:
    s+=.19*strike(at,.21,1.54)*(pitch(f)+.26*pitch(f*2.003))
for delay in (.13,.255,.384):
    n=round(delay*rate)
    s[n:]+=.145*s[:-n].copy()
s=np.tanh(s*.83)*step(0,.032)*(1-step(10.75,11.99))
assert np.isfinite(s).all() and len(s)==288000
np.rint(s*30000).astype('<i2').tofile(Path(__file__).resolve().parents[1]/'Content/Spire/Requiem.pcm')
print(len(s),np.max(np.abs(s)),np.sqrt(np.mean(s*s)))
