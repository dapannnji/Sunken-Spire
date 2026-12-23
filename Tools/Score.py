"""Render original mono PCM cues. Only the regeneration step requires NumPy."""
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parents[1]/'Content'/'Spire'
s=24000
rng=np.random.default_rng(314151)

def save(name,a):
    assert np.isfinite(a).all()
    peak=np.max(abs(a))
    print(name,len(a)/s,round(peak,3))
    if peak>.94:a=a*(.94/peak)
    assert np.max(abs(a))<1
    np.rint(a*32767).astype('<i2').tofile(out/(name+'.pcm'))

def event(track,start,length,midi,gain,kind):
    t=np.arange(round(length*s))/s
    w=2*np.pi*440*2**((midi-69)/12)
    if kind=='air':
        env=np.sin(np.pi*t/length)**2
        a=(np.sin(w*t+.3*np.sin(t*1.7))+.6*np.sin(w*t*1.003)+.21*np.sin(w*t*2.002)+.09*np.sin(w*t*3))*env
    elif kind=='bell':
        a=sum(np.sin(w*t*n)*gain2*np.exp(-t*k) for n,gain2,k in [(1,1,1.6),(2.007,.25,2.1),(4.08,.16,3.9),(6.34,.07,6)])
        a*=1-np.exp(-t*130)
    elif kind=='beat':
        a=np.sin(w*t+25*(1-np.exp(-22*t)))*np.exp(-t*9)
        a+=rng.normal(size=len(t))*.21*np.exp(-t*64)
    elif kind=='fall':
        a=np.sin(w*t+39*(1-np.exp(-29*t)))*np.exp(-t*17)
        a+=.32*np.sin(2.03*w*t+52*(1-np.exp(-32*t)))*np.exp(-t*24)
        a+=rng.normal(size=len(t))*.21*np.exp(-t*91)
    else:
        a=rng.normal(size=len(t))
        a=np.convolve(a,np.ones(18)/5,'same')*np.sin(np.pi*t/length)**2
    a*=np.minimum(1,np.minimum(t*600,(length-t)*50))
    ids=(round(start*s)+np.arange(len(t)))%len(track)
    np.add.at(track,ids,a*gain)

for boss in (False,True):
    a=np.zeros(s*32)
    for i,chord in enumerate([(38,45,53,64),(34,41,50,57),(36,43,52,62),(33,40,55,62)]):
        for j,n in enumerate(chord):
            event(a,i*8+j*.33,11,n,.043 if j<2 else .02,'air')
        for j,n in enumerate((chord[2],chord[3],chord[1],chord[2]+12)):
            event(a,i*8+[.5,2,3.5,6][j],4,n+12,.042,'bell')
        if boss:
            for j in (0,1.5,2,3.5,4,5.5,6,7.5):
                event(a,i*8+j,.5,31,.23,'beat')
                event(a,i*8+j,.7,chord[0]+12,.065,'bell')
            event(a,i*8+7,1.3,30,.04,'wind')
    save('Descent' if not boss else 'Breaker',a+.32*np.roll(a,int(.375*s))+.18*np.roll(a,int(.75*s)))
for name,length,events in [
 ('Pulse',.33,[(0,40,.55,'fall'),(.015,33,.23,'beat'),(.032,80,.11,'bell')]),
 ('Contact',.34,[(0,41,.5,'fall'),(.02,35,.28,'beat'),(.04,85,.16,'bell')]),
 ('Shatter',.65,[(0,32,.49,'beat'),(0,51,.41,'fall'),(.03,85,.19,'bell'),(.07,92,.17,'bell'),(.13,78,.12,'bell')]),
 ('Reject',.26,[(0,52,.32,'fall'),(.02,44,.21,'bell')]),
 ('Arrival',5.5,[(0,26,.16,'air'),(0,33,.13,'air'),(0,43,.084,'air'),(.25,26,.36,'beat'),(2.75,28,.32,'beat'),(3.95,30,.38,'beat'),(4,62,.15,'bell')]),
 ('Resonance',.44,[(0,38,.47,'fall'),(.01,31,.37,'beat'),(.028,77,.15,'bell')]),
 ('Quake',1.1,[(0,24,.52,'beat'),(.04,29,.32,'fall'),(.08,39,.21,'wind')]),
 ('Sync',1.2,[(0,78,.23,'bell'),(.085,85,.17,'bell')]),
 ('Hurt',.5,[(0,28,.41,'beat'),(0,40,.2,'wind')]),
 ('Sever',1.6,[(0,29,.41,'beat'),(.04,44,.16,'wind'),(.05,57,.22,'bell'),(.17,76,.19,'bell')]),
 ('Release',4,[(i*.16,n,.2,'bell') for i,n in enumerate([50,57,65,76,81])]),
 ('Lift',.35,[(0,50,.16,'wind'),(.01,44,.18,'beat')]),
 ('Dash',.42,[(0,60,.27,'wind'),(0,36,.19,'fall')]),
 ('Alarm',.82,[(0,64,.17,'bell'),(.2,65,.18,'bell')])]:
    a=np.zeros(round(length*s))
    for start,n,g,k in events:event(a,start,length-start,n,g,k)
    save(name,a)


# Radio call, departure, false distress, the answering chord.
for name,length,notes in [
 ("Rollcall",11,[62,69,64,0,62,69,64,0,57,62,69]),
 ("Lifeboat",11,[62,69,64,0,52,57,53,0,45,50,52]),
 ("Echo",8,[62,69,63,0,38,45,52,0]),
 ("Home",13,[62,69,64,0,74,0,66,69,74,78,81,0,0]),
 ("Names",5,[74,76,78,81,86])]:
    a=np.zeros(s*length)
    for j,n in enumerate(notes):
        if n:
            event(a,j,min(length-j,2.5),n,.14 if j!=4 else .2,'bell')
            event(a,j,min(length-j,3.),n-24,.062,'air')
    if name=="Lifeboat":
        event(a,7.06,2.76,28,.34,'beat')
        event(a,7.14,2.86,40,.094,'wind')
    if name=="Home":
        for n in (38,45,54,62):event(a,4,9,n,.053,'air')
    save(name,a)

# Surface transients and environmental voices. All tails end at zero.
for name,length,events in [
 ('Marble',.23,[(0,36,.19,'beat'),(.009,72,.14,'fall'),(.054,56,.08,'wind')]),
 ('GlassWalk',.38,[(0,39,.16,'beat'),(.018,84,.095,'bell'),(.047,91,.049,'bell')]),
 ('Hull',.34,[(0,33,.20,'beat'),(.02,49,.19,'fall'),(.062,59,.083,'bell')]),
 ('Land',.51,[(0,30,.47,'beat'),(.025,39,.21,'fall'),(.064,44,.11,'wind')]),
 ('Sentinel',.44,[(0,58,.34,'fall'),(.014,72,.17,'bell'),(.046,47,.15,'wind')]),
 ('Launch',2.4,[(0,26,.34,'beat'),(.13,38,.19,'bell'),(.14,32,.13,'air'),(.26,53,.11,'wind')]),
 ('Mooring',1.6,[(0,28,.32,'beat'),(.14,48,.13,'wind'),(.93,37,.29,'fall'),(1.21,33,.3,'beat'),(1.26,57,.17,'bell')]),
 ('Depth',1.52,[(0,26,.52,'beat'),(.057,34,.24,'fall'),(.09,29,.13,'air'),(.3,31,.11,'wind')]),
 ('Fracture',.85,[(0,30,.29,'beat'),(.008,92,.23,'bell'),(.056,86,.19,'bell'),(.12,68,.18,'fall')]),
 ('Restore',.86,[(0,62,.12,'bell'),(.11,69,.105,'bell'),(.22,76,.068,'bell')]),
 ('Infuse',1.2,[(0,44,.16,'fall'),(.11,57,.13,'air'),(.42,81,.115,'bell'),(.57,88,.084,'bell'),(.78,40,.29,'fall'),(.94,69,.12,'bell')]),
 ('CoreBell',.38,[(0,81,.15,'bell'),(.02,93,.075,'bell'),(.05,57,.13,'beat')])]:
    a=np.zeros(round(length*s))
    for start,n,g,k in events:event(a,start,length-start,n,g,k)
    save(name,a)
# Periodic eight-second motor. Integer cycles make the ends join.
t=np.arange(s*8)/s
p=2*np.pi*t
a=(.112*np.sin(49*p+1.5*np.sin(.625*p))+.06*np.sin(98*p)+.031*np.sin(147.25*p))*(1+.16*np.sin(2.5*p))
for j in range(8):event(a,j,.91,37,.034,'wind')
save('Turbine',a)
# This rhythm follows both of the 32-second harmonic beds.
a=np.zeros(32*s)
for i,key in enumerate((38,34,36,33)):
    for k in range(16):
        offset=i*8+k*.5
        event(a,offset,.61,key+12,.092 if k%4==0 else .047,'bell')
        if k%4 in (0,3):event(a,offset,.46,34,.18,'beat')
        if k%4==2:event(a,offset,.21,64,.061,'wind')
        if k%2:event(a,offset+.25,.35,50,.072,'fall')
save('Tension',a)
