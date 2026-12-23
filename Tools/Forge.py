"""Offline geometry for the Astral Court. Mesh space is +Y up, +Z toward the player."""
if not globals().get('fresh_expedition'):
    raise SystemExit('Run Tools/Expand.py to rebuild all meshes from their sources.')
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
# Cubic swept relief. Section rails hold the bevel and the inlaid stripe separately.
def relief(curve,width,high,patina=bone,trim=gold,inlay=brass,n=16,s=1):
    path=np.asarray(curve,float)
    t=np.linspace(0,1,n+1)[:,None]
    a=1-t
    rail=a**3*path[0]+3*t*a*a*path[1]+3*t*t*a*path[2]+t**3*path[3]
    tangent=norm(a*a*(path[1]-path[0])+2*a*t*(path[2]-path[1])+t*t*(path[3]-path[2]))
    lateral=norm(np.cross(tangent,[0,0,1]))
    base=norm(np.cross(lateral,tangent))
    k=(.014+np.sin(pi*t)**.56)*(1.34-.72*t)
    section=np.array([(-1,0),(-.89,.45),(-.74,.63),(-.18,.98),(-.09,.92),(.09,.92),(.18,.98),(.74,.63),(.89,.45),(1,0)])
    geom=rail[:,None,:]+k[:,None,:]*(lateral[:,None,:]*section[None,:,0:1]*width+base[:,None,:]*section[None,:,1:]*high)
    grad=norm(np.cross(np.gradient(geom,axis=1),np.gradient(geom,axis=0)))
    geom[:,:,0]*=s
    grad[:,:,0]*=s
    for j,c in enumerate([brass,trim,patina,trim,inlay,trim,patina,trim,brass]):
        def faces(A):
            B=np.stack([A[:-1,j],A[:-1,j+1],A[1:,j+1],A[:-1,j],A[1:,j+1],A[1:,j]],1).reshape(-1,3,3)
            return B if s>0 else B[:,::-1,:]
        triangles(faces(geom),c,faces(grad))
def collar(x,y,z,r,col,n=20):
    ring((x,y,z),r,.064*r,col,n,5)
    ring((x,y,z),r*.765,.043*r,brass,n,5)
    for j in range(4):
        a=j*pi/2
        blade([x,y]+point(r*.64,a),[x,y]+point(r*1.18,a),r*.113,z+.035,r*.24,gold,rim)
# Convex enamel shells with continuous tangent normals. Bands pick out the
# gilded shoulder and rolled edge; the dark footing sits below the outer lip.
jade=(.073,.254,.294)
wine=(.539,.066,.123)
def shell(x,y,z,w,h,depth,angle,c,side=1,n=32):
    radii=[.001,.26,.48,.68,.8,.832,.864,.91,.954,.978,1.,.993,.93]
    height=[1,.983,.927,.817,.69,.632,.68,.593,.47,.4,.29,.156,0]
    shades=[c,c,c,c,brass,dark,gold,c,c,rim,brass,iron]
    a,t=np.meshgrid(np.linspace(0,2*pi,n+1),np.array(radii))
    u=t*np.cos(a)*w*(1+.15*t*np.sin(a));v=t*np.sin(a)*h
    p=np.stack([side*(x+u*cos(angle)-v*sin(angle)),y+u*sin(angle)+v*cos(angle),
                z+depth*np.array(height)[:,None]*np.ones_like(t)],axis=2)
    normal=norm(np.cross(np.gradient(p,axis=0),np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)))*side
    normal[:,0]=normal[:,-1]=norm(normal[:,0]+normal[:,-1])
    normal[0]=[0,0,1]
    for i,col in enumerate(shades):
        def loops(arr):
            a,b=arr[i,:-1],arr[i+1,:-1]
            d,e=arr[i,1:],arr[i+1,1:]
            faces=np.stack([a,b,e,e,d,a],1).reshape(-1,3,3)
            return faces if side==1 else faces[:,::-1]
        triangles(loops(p),col,loops(normal))
def decorate_mask():
    for s in (-1,1):
        relief([(.04,.14,1.036),(.32,.15,1.125),(.93,.66,.945),(1.14,1.54,.25)],.175,.104,bone,rim,brass,21,s)
        relief([(.19,.32,1.11),(.41,.58,1.089),(.39,.98,.93),(.83,1.27,.51)],.104,.075,steel,gold,cold,18,s)
        relief([(.1,.112,1.079),(.42,.107,1.096),(.86,.214,1.07),(1.38,.91,.48)],.074,.089,gold,rim,dark,18,s)
        relief([(.125,-.14,1.022),(.63,-.33,1.07),(.94,.12,1.06),(1.15,.25,.78)],.066,.06,iron,gold,cold,14,s)
        relief([(.146,-1.22,.878),(.23,-.5,1.088),(.82,-.28,1.01),(.98,.075,.85)],.127,.069,bone,rim,iron,19,s)
        for j in range(3):
            relief([(.49+j*.13,.39-j*.18,.62),(.82+j*.15,1.45-j*.34,.72),(1.58+j*.16,1.55-j*.36,.08),(1.25+j*.56,2.87-j*.54,-.23)],.134,.119,iron if j%2 else brass,rim,opal if j==0 else dark,16,s)
        collar(s*.995,.039,.55,.198,brass)
        for j in range(4):
            x=.57+.117*j; y=-.41-.14*j
            rod((s*x,y,.566),(s*(x+.07),y-.72+j*.105,.56),.019,brass,n=6)
            orb((s*(x+.07),y-.73+j*.105,.56),(.047,.084,.047),gold,8,4)
        # Lacquered cheek guards, raked visor and swept-back outer antlers.
        shell(.513,-.42,.916,.22,.525,.175,-.64,jade,s,24)
        for j in range(3):
            relief([(.28+.063*j,-.69+.093*j,1.043),(.46,-.43+j*.08,1.143),(.66,-.46+.08*j,1.116),(.895,-.124+j*.08,.974)],.024,.029,brass,rim,gold,10,s)
        relief([(.087,.012,1.141),(.287,-.08,1.165),(.68,.071,1.136),(.832,.209,.92)],.062,.049,dark,gold,cold,18,s)
        relief([(.122,.015,1.203),(.312,-.033,1.197),(.473,.052,1.193),(.655,.107,1.105)],.023,.024,cold,opal,cold,12,s)
        relief([(.46,.7,.86),(1.92,.77,.22),(2.52,1.89,-.17),(1.72,3.14,-.52)],.194,.138,jade,gold,brass,25,s)
        relief([(.61,.77,.862),(2.064,1.058,.46),(2.006,2.01,-.037),(1.72,3.14,-.52)],.054,.066,rim,brass,dark,22,s)
        for j in range(4):
            a=.36+.218*j
            x=1.131+.337*j
            relief([(x,a,.62-j*.124),(x+.42,a+.032,.35),(x+.5,a+.4,.14),(x+.745,a+.64,.06)],.077,.072,brass if j%2 else jade,gold,cold if j==0 else iron,12,s)
    shell(0,.538,1.135,.204,.53,.115,0,jade,n=24)
    collar(0,.571,1.265,.122,rim)
    orb((0,.571,1.284),(.061,.082,.052),cold,12,6)
def cuirass():
    for s in (-1,1):
        relief([(.57,1.19,1.128),(1.43,1.7,1.28),(2.15,1.18,1.4),(2.78,2.05,.55)],.215,.235,bone,gold,iron,20,s)
        for j in range(3):
            relief([(1.14,-.33+.275*j,1.075),(1.35,.29+.27*j,1.27),(2.26,.12+.41*j,1.34),(2.68,.91+.34*j,.47)],.164,.14,steel if j<2 else brass,rim,cold if j==1 else dark,19,s)
        for j in range(5):
            y=-1.44-j*.436
            relief([(.09,y-.11,1.11-j*.067),(.42,y+.074,1.211-j*.067),(1.25-j*.13,y+.087,1.12-j*.067),(1.97-j*.142,y+1.05,1.-j*.064)],.11,.094,iron if j%2 else bone,brass,gold,12,s)
        for j in range(3):
            a=.18+j*.153
            rod((s*(1.73+j*.145),.91,1.18),(s*(1.91+j*.097),1.08,1.12),.039,rim,n=6)
        for j in range(3):
            shell(1.586+j*.19,.09+j*.378,1.112,.264,.678,.18+j*.041,-1.16,jade if j!=2 else bone,s,22)
        for j in range(5):
            height=-1.12-j*.444
            relief([(.18,height-.21,1.143-j*.067),(.91,height-.528,1.17-j*.06),(1.84-j*.15,height+.287,1.2-j*.055),(2.04-j*.12,height+.88,.76)],.171,.144,jade if j%2==0 else iron,brass,gold,16,s)
def pauldron():
    for j in range(4):
        relief([(-.46+j*.15,.62,1.02),(.28+j*.23,1.83-j*.15,.89),(1.43+j*.13,.82-j*.37,1.02),(1.71+j*.04,.65-j*.47,.18)],.155,.235,bone if j%2 else brass,gold,iron,17)
    shell(.395,.175,.915,1.093,.871,.352,-.39,jade)
    shell(.36,.26,1.193,.545,.545,.156,0,iron)
    collar(.36,.26,1.349,.441,rim)
    orb((.36,.26,1.351),(.22,.22,.112),cold,20,10)
    for j in range(12):
        a=j*pi/6
        blade([.36,.26]+point(.35,a),[.36,.26]+point(.477,a+.12),.042,1.386,.1,brass,rim)
    for j in range(3):
        relief([(.28,.12-j*.193,1.1),(.93,.113-.183*j,1.417),(1.19,.19-.34*j,1.105),(1.94,.47-.5*j,.27)],.105,.144,bone if j==0 else jade,gold,brass,16)
    for j in range(3):
        relief([(-.42,-.3-j*.15,.38),(.218,-.42-j*.25,.82),(.87,-.13-j*.32,.57),(1.24,-.42-j*.36,.08)],.115,.087,iron,gold,steel,12)
def scout():
    for s in [-1,1]:
        relief([(.035,.24,.545),(.315,.48,.657),(.564,.124,.49),(.77,.684,.155)],.083,.085,pearl,gold,brass,11,s)
        relief([(.09,-.54,.386),(.46,-.38,.472),(.51,-.075,.403),(.64,.403,.27)],.085,.082,steel,rim,ember,12,s)
        for i in range(4):
            a=.33*i
            blade((s*(.406*cos(a)),-.41*sin(a)),(s*(.559*cos(a-.075)),-.559*sin(a-.075)),.042,.467,.077,brass,rim)
        shell(.452,-.082,.412,.139,.293,.127,-.34,jade,s,16)
        relief([(.173,-.23,.566),(.44,-.36,.65),(.71,.028,.373),(.65,.395,.2)],.071,.085,jade,brass,gold,12,s)
        relief([(.205,-.29,.492),(.35,-.53,.576),(.62,-.48,.31),(.517,-.89,.144)],.066,.045,iron,rim,cold,11,s)
    shell(0,0,.448,.31,.31,.153,0,dark,n=28)
    ring((0,0,.59),.202,.014,gold,28,5)
    ring((0,0,.529),.314,.019,brass,24,5)
    for j in range(8):
        ring((0,0,.54),.328,.018,ember,4,4,j*pi*.25,.42)
# Oryx-like skull visage. Pale plates over a dark cranium, six cold eyes and a fanged maw.
orb((0,.07,0),(.84,1.03,.74),iron,28,16)
rod((0,-1.6,0),(0,-.35,0),.46,dark,.68,18)
panel([(-.68,.62),(0,1.12),(.68,.62),(.86,.08),(.64,-.48),(.34,-.78),(0,-1.16),(-.34,-.78),(-.64,-.48),(-.86,.08)],.78,.52,dark,iron,.08)
pair([(.03,.62),(.14,1.04),(.56,.92),(.86,.52),(.70,.2),(.34,.31),(.05,.24)],.94,.34,bone,gold,.08)
pair([(.05,.3),(.36,.34),(.70,.23),(.90,.02),(.72,-.16),(.42,-.16),(.08,-.08)],1.0,.28,bone,brass,.09)
pair([(.08,-.5),(.42,-.5),(.86,-.34),(.78,-.72),(.42,-1.04),(.06,-1.04)],.96,.26,bone,gold,.08)
for s in (-1,1):
    relief([(.04,.46,1.0),(.28,.62,1.12),(.72,.58,1.08),(1.02,.34,.82)],.11,.1,bone,rim,gold,18,s)
    relief([(.06,.12,1.04),(.32,.2,1.11),(.6,.12,1.08),(.82,-.06,.9)],.075,.07,iron,gold,steel,16,s)
    # Six eyes: two large slanted sockets, two smaller above and two below.
    orb((s*.47,.2,1.02),(.235,.105,.075),dark,16,8)
    orb((s*.47,.2,1.065),(.165,.063,.045),cold,16,8)
    orb((s*.28,.66,.93),(.105,.052,.05),dark,12,6)
    orb((s*.28,.66,.962),(.068,.03,.026),cold,10,5)
    orb((s*.56,-.24,.95),(.1,.05,.05),dark,12,6)
    orb((s*.56,-.24,.982),(.064,.028,.024),cold,10,5)
    # Cheekbones, temple fins and long cheek tendrils.
    relief([(.14,-.16,1.02),(.4,-.3,1.14),(.8,-.3,1.02),(1.06,-.04,.66)],.12,.1,bone,gold,iron,16,s)
    relief([(.2,-.62,.98),(.48,-.7,1.08),(.86,-.55,.95),(1.1,-.32,.6)],.1,.08,steel,gold,bone,16,s)
    relief([(.72,.34,.32),(1.0,.66,.2),(1.3,1.0,.05),(1.58,1.36,-.15)],.13,.11,iron,gold,bone,16,s)
    relief([(.74,.06,.24),(1.02,.16,.1),(1.3,.16,-.05),(1.58,.04,-.25)],.1,.09,bone,gold,dark,14,s)
    relief([(.34,-1.0,.62),(.4,-1.36,.52),(.52,-1.72,.3),(.44,-2.14,0)],.075,.065,iron,brass,dark,14,s)
    panel([(s*.04,-.32),(s*.2,-.3),(s*.16,-.62),(s*.03,-.82)],1.0,.18,dark,iron,.06)
blade((0,-.38),(0,.16),.1,1.05,.14,steel,bone)
# Open maw: dark throat, cold ember deep inside, long fangs above and below.
panel([(-.36,-.4),(0,-.5),(.36,-.4),(.3,-.94),(0,-1.2),(-.3,-.94)],.9,.36,dark,bone,.07)
orb((0,-.8,.62),(.16,.24,.04),cold,14,7)
for j in range(5):
    x=(j-2)*.135
    blade((x,-.42),(x*.82,-.72-.09*(j==2)),.045,1.02-j*.06,.09,bone,gold)
for j in range(4):
    x=(j-1.5)*.15
    blade((x,-1.04),(x*.85,-.78),.04,1.0,.08,bone,brass)
blade((0,-1.12),(0,-1.72),.085,1.0,.16,bone,gold)
relief([(0,.4,1.1),(.03,.8,1.08),(.02,1.2,.88),(0,1.6,.5)],.06,.06,bone,gold,cold,14)
write('Mask');clear()
# Oryx-like chitin colossus: dark carapace, exposed rib cage, flared collar and tattered mantle.
orb((0,.08,-.27),(2.5,1.72,1.0),dark,32,18)
rod((0,-3.7,-.52),(0,.35,-.82),.85,dark,1.27,24)
for j in range(7):
    y=-.82-j*.42;w=1.94-.15*j
    pair([(.012,y-.38),(.62*w,y-.06),(w,y+.4),(.98*w,y-.16),(.44*w,y-.73),(.018,y-.96)],1.02-j*.06,.36,dark if j%2 else iron,bone if j%2 else gold)
    blade((0,y-.78),(0,y-.32),.14,1.13-j*.062,.12,bone,gold)
for s in (-1,1):
    # Rib cage sweeping out from the sternum.
    for j in range(5):
        yy=1.22-j*.6
        relief([(.08,yy,1.18-j*.05),(.58,yy+.1,1.34-j*.05),(1.36,yy-.1,1.28-j*.05),(2.14-j*.12,yy-.6,.78)],.105,.1,bone if j%2==0 else steel,gold,dark,16,s)
    # Massive bone-plated shoulders with swept horns.
    for j in range(3):
        relief([(.5+j*.1,.95,1.0),(1.44+j*.12,1.66,1.16),(2.24+j*.1,1.42,.98),(2.86+j*.06,2.02-j*.28,.3)],.18,.2,[iron,bone,iron][j],gold,bone if j==1 else dark,20,s)
    relief([(1.32,1.42,1.02),(1.86,2.12,.74),(2.36,2.56,.4),(3.0,3.02,0.)],.15,.15,bone,gold,brass,22,s)
    relief([(1.56,.98,1.12),(2.12,1.56,.92),(2.64,1.86,.58),(3.2,2.2,.14)],.13,.14,iron,gold,cold,20,s)
    # Flared collar blades behind the neck.
    for j in range(4):
        x0=.24+j*.18
        relief([(x0,.9,-.42),(x0+.36,1.54,-.66),(x0+.72,2.26,-.46),(x0+.52,2.98-j*.16,-.12)],.175,.165,iron if j%2 else dark,gold,bone if j==1 else iron,18,s)
    # Tattered mantle strips with bone spines at the frayed tips.
    for j in range(5):
        x=1.1+j*.17
        blade((s*x,-.35-j*.1),(s*(x+.5+j*.09),-4.5+j*.38),.24,.14-j*.06,.52,silk if j%2==0 else dark,dark)
        blade((s*(x+.05+j*.05),-4.05+j*.35),(s*(x+.52+j*.1),-4.98+j*.35),.065,.1-j*.04,.11,bone,gold)
    # Hanging throat tendrils from the collar.
    for j in range(3):
        relief([(.38+j*.24,1.05,.94),(.5+j*.25,.62,.92),(.58+j*.25,.14,.8),(.5+j*.22,-.42,.55)],.07,.06,iron,brass,dark,14,s)
# Set the cuirass behind the core, including at steep playback angles.
for part in parts:part[:,:,2]-=.41
write('Warden');clear()
# Angular motion and colour are handled by the umbra material.
orb((0,0,0),(.995,.995,.995),(1.,1.,1.),64,32)
write('Heart');clear()
# An independently turning escapement around the core.
for i in range(12):
    a=i*pi/6
    ring((0,0,0),1.13,.043,gold,10,6,a,.39)
    blade(point(1.16,a),point(.936,a+.07),.07,.09,.17,brass,rim)
    if i%3==0:orb((*point(1.125,a),.093),(.065,.065,.04),cold,10,5)
write('Orrery');clear()
# Oryx's crown: paired sweeping horns and a jagged central crest rooted in the skull.
for s in (-1,1):
    relief([(.72,.5,.02),(1.42,.98,-.08),(2.3,1.9,.02),(3.05,3.48,-.12)],.34,.32,iron,gold,cold,30,s)
    relief([(.8,.58,.2),(1.46,1.05,.16),(2.26,1.94,.22),(2.92,3.28,.1)],.1,.1,bone,rim,gold,28,s)
    relief([(.98,.16,0),(1.72,.3,-.16),(2.62,.92,-.12),(3.42,2.06,-.28)],.27,.25,iron,gold,bone,26,s)
    relief([(.52,.86,.16),(.96,1.52,.06),(1.36,2.2,-.06),(1.3,2.95,-.22)],.18,.18,bone,brass,iron,24,s)
    relief([(.36,1.05,-.12),(.62,1.62,-.3),(.82,2.26,-.4),(.7,2.86,-.52)],.13,.13,iron,gold,cold,20,s)
    for j in range(3):
        blade((s*(.9+j*.12),.55+j*.16),(s*(1.42+j*.34),1.4+j*.32),.055,.16-.06*j,.16,bone,gold)
    collar(s*.78,.44,.14,.19,brass)
relief([(0,.82,.14),(.16,1.42,.08),(.14,2.28,0),(0,3.25,-.16)],.24,.28,bone,gold,iron,24)
for s in (-1,1):
    relief([(.2,.92,.08),(.42,1.45,0),(.62,2.1,-.1),(.55,2.82,-.26)],.16,.18,iron,gold,bone,22,s)
write('Crown');clear()
# Armatures and articulated elbow joints. Right side authored, left reflected.
orb((0,0,0),(.91,.89,.9),iron,22,12)
rod((0,-1.86,0),(0,.05,0),.44,dark,.65,16)
for i in range(4):
    y=-.5-i*.34
    rod((0,y-.18,0),(0,y+.08,0),.56-.02*i,brass if i==3 else steel,.605-.02*i,18)
    rod((0,y+.06,0),(0,y+.116,0),.611-.02*i,gold,n=18)
panel([(-.81,.21),(-.29,.93),(.48,1.18),(1.18,.91),(1.48,.1),(1.11,-.43),(.04,-.81),(-.49,-.47)],.81,1.29,bone,gold)
panel([(-.47,.31),(.51,1.04),(1.033,.79),(1.26,.21),(.36,-.43)],1.02,.39,brass,rim)
for i in range(3):
    blade((.62+i*.16,-.12-i*.18),(1.46+i*.29,1.65-i*.44),.19,.31-.22*i,.64,iron,gold)
ring((.36,.26,1.05),.36,.053,iron,28)
orb((.36,.26,1.055),(.25,.25,.12),cold,12,8)
pauldron()
write('Arm1');write('Arm0',True);clear()
orb((0,0,0),(.51,.51,.49),iron)
rod((0,-1.56,0),(0,-.11,0),.45,brass,.63,16)
for y,r,c in [(-.35,.69,gold),(-.48,.72,dark),(-.53,.73,cold),(-1.42,.51,gold),(-1.51,.51,iron)]:
    rod((0,y-.069,0),(0,y,0),r,c,n=16)
panel([(-.58,-.29),(0,.16),(.61,-.16),(.48,-1.32),(.06,-1.68),(-.38,-1.22)],.68,.43,bone,gold)
blade((0,-1.49),(0,-.12),.18,.787,.19,iron,brass)
blade((0,-1.22),(0,-.46),.043,.846,.084,cold,opal)
for s in [-1,1]:
    relief([(.07,-1.48,.61),(.54,-1.25,.87),(.35,-.21,.69),(.78,.17,.18)],.121,.085,brass,gold,opal,16,s)
    for j in range(4):
        y=-.56-j*.19
        relief([(.15,y-.179,.702),(.23,y-.029,.78),(.54,y,.63),(.623,y+.35,.31)],.069,.048,steel,rim,brass,8,s)
write('Gauntlet');clear()
# Local bind origins at the wrist, metacarpal row and first finger joints.
orb((0,-.292,0),(.56,.492,.334),iron,22,10)
rod((0,.18,0),(0,-.36,0),.365,brass,.46,16)
for s in [-1,1]:
    panel([(s*.05,.101),(s*.49,-.22),(s*.49,-.579),(s*.03,-.68)],.34,.18,bone,gold)
rod((-.33,-.153,0),(-.714,-.494,.12),.194,gold,.135)
rod((-.714,-.494,.12),(-.821,-.83,.31),.129,bone,.026)
collar(0,-.301,.399,.203,brass)
orb((0,-.301,.395),(.096,.11,.052),cold,10,5)
write('Palm');clear()
for j in range(4):
    x=(j-1.5)*.271
    rod((x,0,0),(x*1.16,-.432,0),.141,bone,.113,10)
    orb((x,0,0),(.149,.175,.141),iron,12,6)
    blade((x,.112),(x*1.16,-.411),.095,.156,.079,gold,rim)
write('Digits');clear()
for j in range(4):
    x=(j-1.5)*.271
    y=-.375+.069*abs(j-1.5)
    orb((x*1.16,0,0),(.123,.141,.127),dark,12,6)
    rod((x*1.16,0,0),(x*1.44,y,-.04),.129,brass,.096,10)
    rod((x*1.44,y,-.04),(x*1.55,y-.315,.106),.102,steel,.005,10)
    blade((x*1.16,.057),(x*1.45,y),.067,.116,.127,bone,gold)
write('Claws');clear()
# Tattered Oryx fan: dark membranes stretched over long bone spars with torn tips.
fan_angles=[1.5-.152*i for i in range(9)]
fan_spans=[8.4,7.7,7.9,6.7,7.05,5.7,5.95,4.7,5.1]
for i,h in enumerate(fan_spans):
    a=fan_angles[i];q=point(1,a);v=point(1,a+pi/2);z=-i*.11
    def wing(p):return [q*x+v*y for x,y in p]
    panel(wing([(.36,-.12),(h*.42,-.24),(h*.8,-.17),(h+.36,.015),(h*.76,.18),(h*.42,.22),(.36,.13)]),z+.02,.3,iron if i%3 else brass,bone,.08)
    blade(q*.62,q*(h+.1),.058,z+.236,.075,bone,gold)
    blade(q*(h*.55),q*(h*.98),.026,z+.262,.05,cold,opal)
    for j in range(3):
        r=h*(.42+j*.17)
        blade(q*r-v*(.13+j*.03),q*r-v*(.38+j*.05)-q*.06,.03,z+.1,.06,bone if j!=1 else brass,gold)
    relief([(*point(.5,a),z+.12),(*point(h*.35,a+.05),z+.12),(*point(h*.7,a+.02),z+.05),(*point(h+.3,a),z-.05)],.115,.13,bone if i%2 else iron,gold,iron if i%2 else bone,14)
for i in range(8):
    a0,a1=fan_angles[i],fan_angles[i+1];h0,h1=fan_spans[i],fan_spans[i+1]
    z=-i*.11-.1;m=(a0+a1)*.5
    panel([point(.7,a0),point(.7,a1),point(h1*.96,a1),point((h0+h1)*(.34+.08*sin(i*2.3)),m),point(h0*.96,a0)],z,.22,dark,iron,.06)
    if i%2==0:
        panel([point(.95,a0),point(.95,a1),point(h1*.5-.35,a1),point((h0+h1)*.27,m),point(h0*.52-.3,a0)],z+.14,.12,iron,jade,.08)
write('Fan');clear()
# Willbreaker: Oryx's jagged obsidian greatsword, grip at the origin and blade toward -Y.
rod((0,.62,.06),(0,-.6,.06),.15,dark,.2,14)
for j in range(5):
    rod((0,.5-j*.24,.06),(0,.54-j*.24,.06),.18 if j%2 else .165,brass,n=14)
orb((0,.78,.06),(.26,.3,.22),brass,16,8)
orb((0,.98,.06),(.15,.19,.12),cold,12,6)
for s in (-1,1):
    relief([(s*.08,-.6,.14),(s*.64,-.72,.2),(s*1.3,-1.04,.18),(s*1.86,-1.52,.06)],.16,.15,iron,gold,bone,18,s)
    relief([(s*.1,-.48,.14),(s*.5,-.26,.22),(s*1.0,.04,.2),(s*1.5,.4,.06)],.12,.1,bone,gold,dark,16,s)
panel([(-.44,-.74),(-.6,-1.44),(-.48,-1.8),(-.76,-2.5),(-.5,-2.85),(-.7,-3.4),(-.34,-3.75),(-.4,-4.35),(0,-5.45),(.32,-4.25),(.28,-3.77),(.6,-3.35),(.38,-2.9),(.68,-2.4),(.42,-1.94),(.58,-1.48),(.44,-.74)],.14,.34,dark,steel,.07)
panel([(-.27,-.88),(-.39,-1.52),(-.23,-1.98),(-.41,-2.62),(-.19,-3.02),(-.25,-3.62),(0,-4.55),(.17,-3.62),(.11,-3.05),(.31,-2.56),(.13,-1.97),(.27,-1.52),(.25,-.88)],.3,.14,steel,bone,.07)
for s in (-1,1):
    relief([(s*.5,-.82,.15),(s*.66,-1.58,.15),(s*.58,-2.42,.14),(s*.4,-3.28,.12),(s*.18,-3.96,.1),(0,-4.62,.06)],.08,.095,bone,gold,cold,22,s)
blade((0,-1.0),(0,-4.6),.052,.36,.08,cold,opal)
relief([(0,-1.06,.32),(.09,-2.0,.34),(.05,-3.2,.28),(0,-4.4,.2)],.055,.04,dark,gold,cold,16)
write('Willbreaker');clear()
# Scout, marshal, folding fins and targeting iris.
orb((0,0,-.04),(.58,.51,.58),iron,16,9)
for s in [-1,1]:
    rod((s*.26,.04,0),(s*.56,.04,0),.25,brass,.17,10)
    blade((s*.13,.06),(s*.47,.73),.132,-.1,.21,bone,gold)
    blade((s*.29,-.08),(s*.39,-.71),.128,.18,.27,brass,gold)
    for i in range(3):
        blade((s*.27,-.18-i*.08),(s*(.59+.036*i),-.17-.146*i),.05,.31,.12,steel,gold)
ring((0,0,.36),.405,.091,dark,24,6)
ring((0,0,.46),.379,.033,gold,28)
orb((0,0,.45),(.315,.31,.166),dark,16,8)
orb((0,0,.54),(.185,.169,.111),ember,14,6)
pair([(.012,.28),(.22,.521),(.66,.34),(.51,.13),(.19,.239)],.483,.44,bone,rim)
pair([(.086,-.31),(.48,-.166),(.36,-.44),(.08,-.63)],.395,.29,brass,gold)
blade((0,.19),(0,.74),.124,.57,.27,brass,rim)
blade((0,-.28),(0,-.79),.109,.464,.23,bone,gold)
scout()
write('Drone')
for i in range(9):
    a=pi*(.073+.107*i)
    blade(point(.55,a),point(1.24 if i%2==0 else .92,a),.114,-.16,.205,brass if i%2 else bone,gold)
ring((0,0,-.31),.916,.036,gold,38)
ring((0,0,-.3),.852,.017,ember,38)
pair([(.42,.02),(.66,.39),(.94,.22),(.87,-.27),(.56,-.67)],.335,.6,silk,rim)
# Deep red mantle, separate curved blades and a raised ceremonial crest.
for side in (-1,1):
    shell(.742,-.138,.364,.227,.526,.165,-.27,wine,side,22)
    for j in range(4):
        offset=.156*j
        relief([(.39,.003-offset,.46),(.864,.122-offset,.561),(1.151,.192-offset*1.53,.27),(1.32+.077*j,.65-.44*j,-.062)],.108,.089,wine if j%2==0 else jade,gold,rim,15,side)
    relief([(.31,-.26,.53),(.662,-.464,.62),(.94,-.48,.143),(.77,-1.36,-.133)],.133,.083,wine,brass,gold,16,side)
    relief([(.078,.36,.623),(.16,1.019,.318),(.974,1.04,.07),(.73,1.47,-.25)],.11,.077,jade,rim,gold,16,side)
shell(0,.64,.383,.158,.535,.242,0,wine,n=22)
orb((0,.657,.637),(.071,.151,.038),cold,12,6)
write('Marshal');clear()
for i in range(3):
    a=i*2*pi/3
    ring((0,0,0),.236,.023,ember,8,4,a,1.54)
    blade(point(.33,a),point(.172,a),.043,.02,.047,rim,gold)
orb((0,0,.052),(.098,.098,.066),dark,18,8)
ring((0,0,.096),.075,.013,ember,22,4)
orb((0,0,.123),(.03,.072,.021),opal,12,6)
for i in range(9):
    a=i*pi*2/9
    blade(point(.128,a),point(.21,a+.44),.031,.061,.036,brass,rim)
write('Iris');clear()
panel([(-.13,.15),(.16,.56),(.44,.53),(.38,-.21),(.17,-.45),(-.1,-.16)],.113,.316,dark,gold)
for i in range(3):
    x=.18*i
    blade((x,-.16+i*.103),(.49+x,.94-.145*i),.156,.14-.08*i,.228,bone if i!=1 else brass,gold)
    blade((x+.074,-.05+i*.11),(.44+x,.815-.136*i),.032,.191-.08*i,.056,ember,rim)
    blade((x+.025,.06),(.19+x,-.91+.175*i),.11,.12-.08*i,.193,iron,gold)
orb((.062,.01,.128),(.153,.161,.056),brass,10,6)
orb((.062,.01,.17),(.088,.09,.049),cold,10,6)
for j in range(3):
    d=j*.17
    relief([(.03+d,-.15+j*.1,.155),(.47+d,.21,.31),(.27+d,.62-j*.119,.219),(.49+d,.98-j*.14,.144)],.073,.058,iron,gold,ember,9)
for j in range(2):
    relief([(.11,-.11,.06),(.35,-.25,.18),(.56+j*.21,-.55,.029),(.48+j*.36,-.93+.17*j,-.24)],.079,.051,jade if j==0 else bone,brass,gold,11)
write('WingR');write('Wing',True);clear()
# Low vertex count sphere. The equirectangular projection lives in the material UV buffer.
orb((0,0,0),(145,145,145),(.85,.85,.85),96,48)
write('Sky');clear()

# Tight tessellation in the illuminated channel, coarse cells near the horizon.
u,v=np.meshgrid(np.linspace(-1,1,81),np.linspace(-1,1,145))
sea=np.stack([27*u+162*u**3,0*u,73*v+148*v**3],2).reshape(-1,3)
k=np.arange(144*81).reshape(-1,81)[:,:-1].ravel()
triangles(sea[np.stack([k,k+81,k+1,k+1,k+81,k+82],axis=1)],cold)
write('Tide');clear()

# Gothic rib vaults, split standards and the inlaid calibration rings.
parts.append(np.fromfile(root/'Expedition.spm','<f4').reshape(-1,3,9))
def lancet(x,y,z,w,h):
    def stem(xf,yf,xt,yt,r,c):
        rod((x+xf*w,y+yf*h,-z),(x+xt*w,y+yt*h,-z),w*r,c,n=5)
    for s in (-1,1):
        stem(.43*s,0,0,.97,.064,brass)
        stem(.36*s,.015,0,.92,.02,cold)
        stem(.39*s,0,0,-.43,.053,gold)
    stem(0,-.15,0,.59,.048,rim)
    blade((x,y-h*.08),(x,y+h*.44),.23*w,-z+.052,.18,silk,gold)
for i in range(3):
    dz=-122.65+24*i
    for s in [-1,1]:
        for j in range(3):
            h=6.7+j*.73
            x=s*(10.82+.45*j)
            blade((x,3.52),(s*(6.3+j*.96),12+j*1.2),.56,-dz+1.37-.26*j,1.22,iron,gold)
            rod((x,5.62,-dz+1.7),(s*(7.92+j*.67),h+4,-dz+1.69),.062,gold,n=6)
        for j in range(6):
            x=s*(2.2+1.51*j)
            blade((x,6.91),(x,8.15+1.66*(1-j/5)),.41,-dz+.82,.57,steel,gold)
        # Floor fillets are flush and do not change collision.
        for j in range(7):
            x=s*9.3
            z=dz-2.85-j*3.23
            for r,offset,c in [(.047,.044,brass),(.016,.32,cold)]:
                rod((x+s*offset,.024,-z),(x+s*offset,.024,-z+2.81),r,c,n=4)
            rod((x-.25,.046,-z),(x+.25,.046,-z),.04,gold,n=4)
    lancet(0,8.33,dz-1.22,3.36,2.91)
    for r,w,col in [(1.24,.064,brass),(1.41,.027,cold),(1.52,.024,gold)]:
        ring((0,8.38,-dz+1.15),r,w,col,36,4)
    for j in range(9):
        a=pi*j/8
        blade(point(1.42,a)+[0,8.38],point(2.34 if j%2==0 else 1.84,a)+[0,8.38],.129,-dz+1.3,.32,brass,rim)
    for s in [-1,1]:
        for j in range(3):
            z=-74.5+40*i+4.5+j*8
            x=s*11
            rod((x,-9,-z),(x,8,-z),.58,iron,.38,8)
            rod((x,8,-z),(x,12,-z),.45,brass,.02,8)
            blade((x,1),(x-s*2.2,10),.51,-z+.5,.8,iron,gold)
            rod((x,-3,-z+.68),(x,7,-z+.68),.045,cold,n=5)
for side in (-1,1):
    for j in range(5):
        z=48+j*8;x=side*29;h=11+j*3.6
        lancet(x,.52*h,z-2.21,1.78,2.44)
        for s in [-1,1]:
            blade((x+s*1.24,h-5),(x+s*1.92,h+3.68),.38,-z+2.18,1.11,bone,gold)
            rod((x+s*1.2,0,-z+2.11),(x+s*1.2,h,-z+2.11),.065,brass,n=5)
            rod((x-side*1.96,1,-z+s*1.5),(x-side*1.96,h-2,-z+s*1.5),.112,brass,n=5)
        blade((x,h-1.02),(x,h+5.3),1.12,-z+.74,2.62,iron,rim)
        blade((x,h+.19),(x,h+4.35),.29,-z+1.41,.69,cold,gold)
        for i in range(7):
            a=i/7
            rod((x-side*1.73,h*.28+a*2,-z-.9),(x-side*1.73,h*.28+a*2,-z+.9),.061,rim,n=4)
# Zodiac inlay on arena approach and the rim.
for j in range(96):
    angle=2*pi*j/96
    u=point(1,angle);v=point(1,angle+pi/2)
    def mark(p,q,width,col):
        p=p+[0,65.5];q=q+[0,65.5]
        rod((p[0],.027,-p[1]),(q[0],.027,-q[1]),width,col,n=4)
    mark(u*10.02,u*(8.46 if j%4==0 else 9.51),.037,gold if j%4 else brass)
    if j%4==0:
        for s in (-1,1):
            mark(u*10.64,u*9.67+v*s*.55,.043,brass)
            mark(u*9.67+v*s*.55,u*8.52,.04,brass)
            mark(u*4.4,u*5.47+v*s*.53,.026,gold)
# Paired suspended tide clocks. Different dial subdivisions identify each airlock.
for j in range(3):
    for s in (-1,1):
        z=124.62-24*j
        x=s*8.21
        tint=cold if s<0 else ember
        rod((x,4.86,z),(x,8.84,z),.055,brass,n=6)
        for h in (6.31,6.78,7.25):
            rod((x,h,z),(x,h+.13,z),.146,rim,.105,6)
        for r,w,col in [(1.29,.09,brass),(1.13,.036,rim),(.91,.03,tint)]:
            ring((x,3.75,z),r,w,col,32,5)
        for i in range(8+j*4):
            a=pi*2*i/(8+j*4)
            rod((x+.96*cos(a),3.75+.96*sin(a),z),(x+1.37*cos(a),3.75+1.37*sin(a),z),.041,gold,n=4)
        for h,d,w in [(5.13,3.77,.31),(2.38,3.7,.32),(2.38,1.18,.185)]:
            blade((x,h),(x,d),w,z,.48,brass,rim)
        orb((x,3.75,z+.13),(.28,.43,.32),tint,12,6)
        for height in (1.13,5.52):
            rod((x-.54,height,z),(x+.54,height,z),.047,gold,n=5)
# Buttressed galleries on both sides of Atlas. Leave the central silhouette clear.
for s in (-1,1):
    for i in range(4):
        z=-(52+8*i)
        h=7.6+3.6*i
        for x,w,c in [(27.45,.44,iron),(27.02,.094,rim),(26.81,.045,cold)]:
            # Arcs in the vertical plane along the side of the arena.
            for k in range(12):
                a,b=pi*k/12,pi*(k+1)/12
                rod((x*s,h+5.6*sin(a),z+4*cos(a)),(x*s,h+5.6*sin(b),z+4*cos(b)),w,c,n=5)
        rod((27*s,h+5.6,z),(27*s,h+2,z),.067,gold,n=5)
        orb((27*s,h+2,z),(.42,.97,.42),ember,10,5)
    for j in range(6):
        a=.18+.134*j
        x=s*48*cos(a);y=5+48*sin(a)
        blade((x,y),(x+s*(9+2*j),y+7+j*2.7),2.1,-129,5.4,iron,gold)
        blade((x,y),(x+s*6,y+3.8+j*1.2),.52,-125,1.64,cold,brass)
    for r,w,c in [(47,.8,iron),(46,.14,gold),(45.3,.079,cold)]:
        ring((0,5,-129),r,w,c,36,5,.04 if s>0 else pi-.99,.95)
# Partition scenery into contiguous visibility bounds without changing its triangles.
scenery=np.concatenate(parts)
distance=-scenery[:,:,2].mean(axis=1)
# Court, RelayVault and SunVault are exported separately by Blender.
for title,mask in [('Viaduct',(distance>=-74.53)&(distance<45.42)),('Expedition',distance>=45.42),
        ('Outbound',(distance>=-74.53)&(distance< -34.51)),('Inbound',(distance>=5.44)&(distance<45.42))]:
    clear()
    parts.append(scenery[mask])
    write(title)

# Evacuation launch, aft engine banks and engraved hull.
clear()
orb((0,.05,-.37),(1.04,.65,2.34),iron,26,12)
orb((0,.49,-1.02),(.64,.402,1.07),steel,18,10)
for s in (-1,1):
    for j in range(3):
        a=(s*(.67+.26*j),-.165*j,-1.64+.72*j)
        b=(s*(3.4-.36*j),.64-.56*j,1.53+.42*j)
        rod(a,b,.47-j*.042,bone if j!=1 else brass,.05,8)
        rod((a[0],a[1]+.322,a[2]),(b[0],b[1]+.09,b[2]),.075,gold,.03,6)
    rod((s*1.36,0,-1.42),(s*1.36,0,1.2),.39,steel,.56,14)
    for z,w,c in [(1.18,.56,brass),(1.28,.49,iron),(1.39,.376,cold)]:
        ring((s*1.36,0,z),w,.084,c,24)
    orb((s*1.36,0,1.35),(.32,.32,.24),opal,12,8)
    blade((s*.78,.18),(s*1.97,1.88),.24,.39,.94,bone,gold)
    blade((s*.53,-.24),(s*1.43,-1.12),.146,.52,.47,iron,gold)
    for j in range(6):
        x=s*(.83+j*.205)
        orb((x,.012,1.21),(.071,.041,.08),cold,8,4)
collar(0,.06,1.88,.42,rim)
write('Ark');clear()

# Meridian, a portable astrolabe. Its open halo is centered at (0,.15,.14).
# A single draw section, with separate facets for pearl, enamel, brass and light.
def carapace(sections,colors):
    contour=np.array([(-.65,1),(.65,1),(1,.53),(1,-.5),(.55,-1),(-.55,-1),(-1,-.5),(-1,.53)])
    last=None
    for z,y,w,h in sections:
        q=np.column_stack([contour[:,0]*w,contour[:,1]*h+y,np.full(8,z)])
        if last is None:
            for i in range(8):triangles([q[i-1],q[i],[0,y,z]],dark)
        else:
            for i in range(8):quad(last[i-1],q[i-1],q[i],last[i],colors[i%len(colors)])
        last=q
    for i in range(8):triangles([q[i],q[i-1],[0,y,z]],iron)
carapace([(-.59,0,.035,.036),(-.43,0,.055,.049),(-.17,0,.062,.052),
          (.11,-.018,.076,.081),(.222,-.038,.064,.069),(.233,-.055,.049,.052)],
          [gold,steel,iron,dark,steel,iron,dark,iron])
# Ivory spine and stepped enamel borders.
for front,back,width in [(-.57,-.42,.062),(-.405,-.16,.077),(-.145,.075,.085),(.082,.21,.081)]:
    carapace([(front,-.008,width*.85,.053),(front+.016,-.008,width,.068),
              (back-.018,-.008,width,.068),(back,-.008,width*.82,.052)],
              [gold,iron,bone,iron,brass,dark,brass,iron])
    for side in (-1,1):
        for x,y,c,r in [(.62,.061,gold,.003),(.82,.052,cold,.0024),(.992,.013,brass,.0037)]:
            rod((side*width*x,y,front+.018),(side*width*x,y,back-.021),r,c,n=6)
        for j in range(4):
            z=front+.024+(back-front-.052)*j/4
            rod((side*(width+.001),-.038,z),(side*(width+.001),.027,z+.019),.0043,dark,n=5)
for s in (-1,1):
    # Swept side vanes and luminous veins.
    for i in range(3):
        a=(s*(.072+i*.008),-.035+.018*i,.188-.05*i)
        b=(s*(.105+i*.006),-.009+.021*i,-.01-.076*i)
        d=(s*(.078+i*.01),.01+.016*i,-.41-.049*i)
        rod(a,b,.006,gold,.018,7);rod(b,d,.018,bone,.002,7)
        rod((b[0],b[1]+.016,b[2]),d,.0024,cold,.0006,5)
    blade((s*.023,.023),(s*.082,.127),.017,.146,.081,brass,rim)
    blade((s*.047,.024),(s*.107,.163),.018,.155,.048,iron,gold)
    blade((s*.046,.049),(s*.092,.132),.006,.16,.022,bone,rim)
    orb((s*.081,.097,.159),(.006,.006,.004),cold,8,5)
# Nested open annuli, fluted outer crown and four enamel cardinal marks.
for z,r,w,c in [(.108,.079,.009,iron),(.133,.082,.013,dark),(.143,.086,.006,gold),
                (.147,.078,.005,steel),(.15,.074,.0024,cold),(.151,.081,.0018,rim)]:
    ring((0,.15,z),r,w,c,64,7)
for i in range(32):
    a=2*pi*i/32
    v=point(1,a)
    p=v*.085+[0,.15];q=v*(.098 if i%8==0 else .094 if i%4==0 else .09)+[0,.15]
    rod((*p,.151),(*q,.151),.0019 if i%4 else .0028,gold if i%4 else cold,n=5)
    if i%8==0:
        u=v*.084+[0,.15]
        orb((*u,.155),(.004,.004,.003),opal,8,4)
# Rear seal mirrors the chapter emblem, recessed below the clear window.
for z,r,w,c in [(.246,.053,.006,iron),(.255,.045,.005,gold),(.259,.034,.002,cold),(.26,.022,.0025,brass)]:
    ring((0,-.006,z),r,w,c,32,5)
orb((0,-.006,.245),(.042,.042,.013),dark,20,8)
panel([(0,.014),(.012,-.006),(0,-.026),(-.012,-.006)],.265,.006,opal,rim)
for i in range(12):
    a=i*pi/6
    rod((.039*cos(a),.039*sin(a)-.006,.261),(.042*cos(a),.042*sin(a)-.006,.261),.0014,rim,n=4)
# Left sleeve, gauntlet, articulated glove plates and the right wrist.
# The forearm runs out of the frame even at the widest field of view.
elbow=np.array([-.285,-.30,.198])
wrist=np.array([-.089,-.123,-.206])
def sleeve(a,b):
    axis=b-a
    for head,tail,r1,r2,c in [(0,1,.085,.051,dark),(.06,.57,.094,.076,bone),
            (.53,.57,.081,.08,brass),(.58,.61,.075,.074,iron),(.615,.64,.078,.077,gold),
            (.645,.79,.073,.063,steel),(.79,.82,.066,.064,brass),(.824,.852,.061,.061,cold),
            (.852,.89,.063,.061,iron)]:
        rod(a+axis*head,a+axis*tail,r1,c,r2,12)
    for j in range(4):
        k=.90+j*.025
        rod(a+axis*k,a+axis*(k+.012),.054,iron,n=12)
sleeve(np.array([.196,-.31,.327]),np.array([.043,-.135,.134]))
housing=parts.copy()
clear()
sleeve(elbow,wrist)
orb((-.035,-.099,-.253),(.088,.047,.095),dark,16,8)
orb((-.086,-.074,-.229),(.047,.05,.082),iron,16,8)
# Dorsal enamel scales and individual fingertips.
for i in range(4):
    z=-.312+i*.036
    base=(-.071,-.113,z);bend=(.065,-.091,z-.009);tip=(.088,-.038,z-.021)
    rod(base,bend,.021,dark,.018,8)
    rod(bend,tip,.018,iron,.014,9)
    orb(tip,(.017,.017,.016),dark,10,6)
    orb((-.114,-.079,z+.016),(.022,.033,.016),bone if i in (0,3) else brass,10,6)
rod((-.102,-.076,-.204),(-.099,-.012,-.253),.031,dark,.026,10)
rod((-.099,-.012,-.253),(-.087,.013,-.314),.026,iron,.02,10)
orb((-.087,.013,-.314),(.022,.021,.026),dark,12,6)
rod((-.119,-.056,-.214),(-.119,-.009,-.25),.013,brass,.012,7)
rod((-.118,-.008,-.259),(-.106,.016,-.301),.012,bone,.009,7)
orb((-.134,-.064,-.215),(.005,.012,.01),cold,10,5)
write('Glove');clear()
parts.extend(housing)
# Dark top enamel inset against bright skies.
for z0,z1 in [(-.541,-.451),(-.377,-.187),(-.122,.054),(.108,.179)]:
    for side in (-1,1):
        rod((side*.021,.061,z0),(side*.021,.061,z1),.004,iron,n=6)
        rod((side*.024,.063,z0),(side*.024,.063,z1),.0015,cold,n=5)
write('Emitter');clear()

# Per-vertex ambient visibility. Sample projected surface depth in a Fibonacci
# sphere of directions. Keep this separate from HDR pigmentation and hit flashes.
def visibility(name):
    a=np.fromfile(root/(name+'.spm'),'<f4').reshape(-1,3,9)
    v=a[:,:,:3].reshape(-1,3)
    v=(v-(v.min(0)+v.max(0))*.5)/np.ptp(v,axis=0).max()
    n=a[:,:,3:6].reshape(-1,3)
    # Fill large and thin triangles with surface samples for the depth buffers.
    p=v.reshape(-1,3,3)
    steps=np.clip(np.ceil(np.linalg.norm(np.ptp(p,axis=1),axis=1)*61),1,20)
    cloud=[v,p.mean(1)]
    for count in [3,6,12,20]:
        mask=(steps>({3:1,6:3,12:6,20:12}[count]))&(steps<=count)
        cell=p[mask]
        b,c=np.triu_indices(count+1)
        weights=np.stack([b,c-b,count-c],1).astype('f')/count
        cloud.append(np.einsum('ki,nij->nkj',weights,cell).reshape(-1,3))
    points=np.concatenate(cloud)
    lit=np.zeros(len(v));weight=np.zeros(len(v))
    for j in range(32):
        f=(j+.5)/16-1
        angle=j*2.39996323
        right=np.array([cos(angle),sin(angle),0],'f')
        front=np.array([-sin(angle)*np.sqrt(1-f*f),cos(angle)*np.sqrt(1-f*f),f],'f')
        up=np.cross(front,right)
        def dotprod(q,b):return np.einsum('ij,j->i',q,b)
        z=dotprod(points,front)
        pixel=(dotprod(points,right)*88+96).astype(int)+192*(dotprod(points,up)*88+96).astype(int)
        depth=np.full(192*192,-1.,'f')
        np.maximum.at(depth,pixel,z)
        delta=depth[pixel[:len(v)]]-z[:len(v)]
        w=np.maximum(0,dotprod(n,front))
        lit+=w*np.clip(1.7-delta*71,0,1)
        weight+=w
    values=np.rint(255*lit/np.maximum(weight,.001)).astype('u1')
    assert values.size==len(v) and values.max()>160
    values.tofile(root/(name+'.ao'))
for name in 'Warden Mask Arm0 Arm1 Crown Drone Wing WingR Fan Gauntlet Orrery Marshal Iris Palm Digits Claws Willbreaker'.split():
    visibility(name)
# The final boss forms live in ForgeBoss.py / BossForms.py (higher detail pass).
# Rebuild them last so re-running the legacy pipeline never restores the older boss.
import ForgeBoss
ForgeBoss.build()
