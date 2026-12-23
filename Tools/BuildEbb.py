"""Ebb models, metres, +Y up."""
from MeshKit import *
# Crystal lattice with a floating inner flame and an open equatorial lock.
for i in range(8):
    a=i*pi/4
    def v(ang,y,r):return (r*cos(ang),y,r*sin(ang))
    p=v(a,0,.58);q=v(a+pi/4,0,.58)
    for s in [-1,1]:
        tip=(0,s*.99,0)
        b=v(a+.17,.54*s,.31);d=v(a+pi/4+.17,.54*s,.31)
        quad(p,q,d,b,[cold,opal,jade,sea][(i+s)%4])
        triangles([b,d,tip],opal if i%2 else cold)
        if not i%2:
            line([tip,v(a,.44*s,.57),v(a,.09*s,.65)],.039,brass)
            rod(v(a,.42*s,.60),v(a,.11*s,.68),.014,rim,n=5)
    rod(v(a,0,.63),v(a+pi/4,0,.63),.043,gold,n=6)
    orb(v(a,0,.65),(.059,.072,.059),cold,8,4)
for s in (-1,1):
    rod((0,s*.86,0),(0,s*1.02,0),.158,brass,.064,10)
    orb((0,s*1.045,0),(.056,.061,.056),opal,8,5)
write('Seaglass');clear()
band((0,0,0),1.04,.032,iron)
for i in range(4):
    a=i*pi/2
    band((0,0,.022),1.065,.023,gold,a+.08,1.41,12)
    band((0,0,.06),.941,.014,cold,a+.22,1.14,9)
    panel([point(r,b) for r,b in [(1.17,a),(.988,a+.097),(.86,a),(.988,a-.097)]],.088,.185,pearl,brass)
write('ReliquaryRing');clear()
# A hot interior visible through separate basalt plates. Kept low poly for live targets.
orb((0,0,0),(.782,.771,.76),ember,15,9)
rng=np.random.default_rng(319)
def sphere(t,a):return np.array([cos(t)*cos(a),sin(t),cos(t)*sin(a)])
for row in range(6):
    for j in range(10):
        t=-pi/2+pi*row/6;a=j*pi/5+row*.19
        pts=np.array([sphere(t,a),sphere(t,a+.628),sphere(t+pi/6,a+.818),sphere(t+pi/6,a+.19)])
        mid=norm(pts.mean(0));r=rng.uniform(.94,1.085)
        q=(mid+.886*(pts-mid))*r
        for k in range(4):
            triangles([q[k-1],q[k],mid*r*1.026],(iron,ink,sea,dark)[(j+row+k//2)%4])
            quad(q[k-1],q[k],q[k]*.72,q[k-1]*.72,copper)
for a in (0,pi):
    band((0,0,0),1.11,.035,gold,a+.3,2.53,14)
    orb((1.085*cos(a),0,0),(.09,.12,.12),ember,8,5)
for i in range(5):
    a=i*1.2566
    orb((.58*cos(a),.58*sin(a),.741),(.118,.118,.107),ink,10,5)
    orb((.58*cos(a),.58*sin(a),.823),(.089,.089,.084),ember,8,5)
band((0,0,.961),.331,.058,brass,n=20)
orb((0,0,.972),(.274,.274,.151),ember,12,6)
band((0,0,1.103),.135,.031,rim,n=14)
write('Bolide');clear()
# A folded, ribbed solar sail. Three broad enamel lobes replace the spike silhouette.
for i in range(3):
    ang=-.32+.68*i
    def shell(t,u,d):
        r=.21+(5.29+.42*i)*sin(t*pi*.5)
        w=.20+.94*sin(pi*t)**.58+.16*t
        return np.array([cos(ang)*r-sin(ang)*w*u,sin(ang)*r+cos(ang)*w*u,
                         d+.55*sin(t*pi)*(1-u*u)-.23*r])
    for j in range(18):
        for m in range(10):
            a=j/18;b=(j+1)/18;u=-1+.2*m;v=u+.2
            c=brass if m in (0,9) or j==17 else (sea,iron,steel)[i] if m in (1,8) else (ink,sea,iron)[i]
            quad(shell(a,u,0),shell(b,u,0),shell(b,v,0),shell(a,v,0),c)
    for u,col,w in [(-.96,gold,.049),(.96,brass,.034),(.0,cold,.027)]:
        line([shell(t,u,.03) for t in np.linspace(.05,1,13)],w,col)
    for u in (-1,1):rod(shell(.97,u,.0),shell(1,-u,.0),.064,brass,n=7)
write('SunSail');clear()
for r,c in [(2.4,brass),(2.61,pearl),(2.72,gold),(4.8,brass)]:
    band((0,0,-.46),r,.054,c,-.58,1.92,30)
for j in range(15):
    a=-.55+j*.131
    rod((*point(2.39,a),-.46),(*point(2.8,a),-.46),.038,gold,n=6)
write('LaceWing');clear()
for i in range(3):
    a=i*.67-.31
    rod((*point(.14,a),.04),(*point(2.95,a),-.38),.16,iron,.08,12)
    orb((*point(2.95,a),-.38),(.26,.26,.16),gold,12,6)
    orb((*point(2.95,a),-.244),(.173,.173,.11),cold,12,6)
write('SilkEdge');clear()
# Crown is a broken eclipse, with cardinal cabochons instead of a forest of points.
for r,w,col in [(1.45,.145,ink),(1.56,.062,gold),(1.32,.052,pearl),(1.68,.033,cold)]:
    band((0,.55,-.26),r,w,col,-.35,pi+.70,48)
for i in range(9):
    a=pi/8*i
    x,y=point(1.51,a)
    orb((x,.55+y,-.145),(.089,.091,.106),gold,9,6)
    orb((x,.55+y,-.065),(.048,.048,.063),opal,8,4)
write('SolCrown');clear()
for y,r,z,c in [(.22,1.15,0,ink),(.48,1.11,.06,pearl),(.74,.97,.04,sea),(.95,.71,.075,gold)]:
    orb((.16,y,z),(r,.54,r*.99),c,26,12)
for r,w,c in [(.66,.12,iron),(.61,.048,gold),(.41,.059,pearl),(.34,.05,brass)]:
    band((.21,.45,1.065),r,w,c,n=32)
orb((.21,.45,1.07),(.32,.32,.18),jade,16,9)
orb((.21,.45,1.25),(.16,.16,.11),cold,12,7)
for j in range(3):
    y=-.18-.33*j
    path=[(-.59,y+.07),(.84,y+.16),(1.01,y-.04),(.78,y-.39),(.11,y-.56),(-.6,y-.27)]
    panel(path,.806-.093*j,.38,pearl if j!=1 else sea,gold)
for j in range(3):
    y=-.18-.33*j
    line([(-.49,y+.028,.863-j*.093),(.13,y-.14,.935-j*.093),(.77,y+.064,.868-j*.093)],.026,brass)
    for x in [-.38,.64]:
        orb((x,y-.09,.87-.093*j),(.055,.055,.042),gold,8,4)
for j in range(12):
    a=2*pi*j/12
    rod((.21+.46*cos(a),.45+.46*sin(a),1.137),(.21+.56*cos(a),.45+.56*sin(a),1.137),.023,gold,n=6)
write('Pauldron');clear()
for i in range(4):
    y=-.99-.53*i;w=1.52-.13*i
    panel([(-w,y+.16),(0,y-.18),(w,y+.16),(w*.86,y-.41),(0,y-.84),(-w*.86,y-.41)],1.30-.097*i,.43,sea if i%2 else iron,gold)
    orb((0,y-.53,1.38-.097*i),(.073,.092,.046),cold,8,5)
for s in [-1,1]:
    panel([(s*x,y) for x,y in [(1.05,.91),(1.7,1.56),(2.13,1.37),(1.87,.45),(1.49,-.97),(1.15,-.68)]],1.15,.35,pearl,gold)
# Articulated pectoral arcs: double rim, enamel filigree and an inlaid clasp per side.
for i in range(4):
    y=-.99-.53*i;w=1.52-.13*i
    for s in [-1,1]:
        for j in range(2):
            a=np.linspace(.06,.93-j*.13,8)
            line([(s*w*u,y-.69+.43*u**1.54+.185*j,1.39-.097*i-.064*u*u) for u in a],.029 if not j else .017,gold if not j else steel)
        for j in range(3):
            u=.49+j*.107
            rod((s*w*u,y-.4+.32*u**1.54,1.38-.097*i),(s*w*(u+.052),y-.295+.32*u**1.54,1.382-.097*i),.016,brass,n=6)
    band((0,y-.53,1.407-.097*i),.119,.029,brass,n=12)
for s in [-1,1]:
    for j in range(3):
        path=[(s*(1.53+.102*j+.20*sin(pi*u)-.2*u),1.277-1.76*u,1.219+.04*sin(pi*u)) for u in np.linspace(0,1,12)]
        line(path,.043,ink)
        line([(x,y,z+.043) for x,y,z in path],.016,brass if j!=1 else cold)
    for r,w,c in [(.325,.063,iron),(.253,.038,gold),(.178,.027,cold)]:
        band((1.74*s,1.08,1.27),r,w,c,n=20)
    orb((1.74*s,1.08,1.291),(.145,.145,.08),sea,12,6)
    orb((1.74*s,1.08,1.363),(.081,.081,.044),opal,10,6)
    for i in range(3):
        y=.06-.226*i
        band((s*1.43,y,1.24),.062,.019,brass,n=10)
write('Tabard');clear()
# Paired porcelain cheek guards, dark visor, luminous central lens.
for s in [-1,1]:
    panel([(s*x,y) for x,y in [(.1,-.82),(.08,.08),(.95,.48),(.82,-.14),(.42,-.55)]],.875,.33,pearl,gold)
    panel([(s*x,y) for x,y in [(.08,.34),(.66,.94),(.56,.26),(.1,.07)]],.96,.205,sea,gold)
    rod((s*.11,.018,1.02),(s*.74,.234,1.005),.066,cold,.022,8)
band((0,.53,.96),.285,.047,gold,n=28)
orb((0,.53,.973),(.22,.22,.115),cold,16,8)
# Six swept cheek inlays framing an inset hourglass and a two-piece ocular bezel.
for s in (-1,1):
    for j in range(3):
        path=[(s*(.142+u*(.69-j*.097)),-.045-.13*j+.215*u-.08*sin(u*pi),.952+.063*sin(pi*u)) for u in np.linspace(0,1,8)]
        line(path,.036,ink)
        line([(x,y+.021,z+.025) for x,y,z in path],.013,gold if j!=1 else cold)
    for j in range(4):
        a=.18+.29*j
        rod((s*.38*cos(a),.53+.38*sin(a),1),(s*.46*cos(a),.53+.46*sin(a),1),.024,brass,n=6)
    rod((s*.133,.04,.973),(s*.11,-.547,.957),.031,brass,.014,8)
    orb((s*.78,.265,.98),(.084,.084,.031),gold,10,5)
band((0,.53,1.027),.331,.045,ink,n=32)
band((0,.53,1.066),.299,.022,rim,n=32)
band((0,.53,1.096),.172,.028,sea,n=28)
orb((0,.53,1.122),(.062,.144,.041),ink,12,6)
orb((0,.53,1.16),(.024,.071,.013),ember,8,4)
write('CrestGuard');clear()
# Sword axis +Y. Grip centre is local origin on the closed palm.
for y,r,c in [(-1.04,.25,gold),(-.9,.199,sea),(.86,.205,brass),(1,.296,gold)]:
    rod((0,y-.068,0),(0,y+.068,0),r,c,n=16)
rod((0,-1.08,0),(0,1.21,0),.148,iron,n=20)
for j in range(12):
    y=-.824+.14*j
    rod((0,y,0),(0,y+.052,0),.161,brass,n=12)
orb((0,-1.21,0),(.26,.29,.26),gold,16,7)
orb((0,-1.25,.18),(.154,.18,.15),cold,10,6)
for s in (-1,1):
    panel([(s*x,y) for x,y in [(0,1.23),(.31,1.05),(.41,1.81),(.228,4.64),(0,5.79)]],.13,.26,pearl,brass)
    rod((s*.27,1.66,.14),(s*.136,4.63,.14),.04,sea,.027,8)
    rod((s*.145,1.53,.15),(0,5.66,.15),.047,cold,.008,8)
    panel([(s*x,y) for x,y in [(.02,.91),(1.18,1.33),(.76,1.55),(.21,1.34)]],.145,.38,gold,brass)
band((0,1.24,.175),.389,.083,iron,n=24)
band((0,1.24,.222),.34,.04,rim,n=24)
orb((0,1.24,.24),(.263,.263,.117),cold,16,8)
for s in (-1,1):
    for j in range(6):
        y=1.71+j*.47
        rod((s*.051,y,.228),(s*(.29-j*.024),y+.19,.199),.029,brass,.021,6)
    band((s*.43,1.16,.18),.11,.029,gold,n=14)
    orb((s*.43,1.16,.19),(.071,.071,.057),sea,8,4)
write('BeaconBlade');clear()
orb((.06,0,-.245),(.454,.55,.294),ink,20,9)
for i in range(4):
    y=-.365+.238*i
    path=[(.36,y,-.24),(.343,y,.113),(.127,y,.294),(-.151,y,.251),(-.24,y,.074)]
    for j,(a,b) in enumerate(zip(path,path[1:])):
        rod(a,b,.122,iron if j!=1 else pearl,.116,10)
        orb(a,(.126,.115,.128),gold if j==2 else steel,10,5)
    rod((.31,y,.18),(.111,y,.351),.038,cold,.026,6)
rod((-.391,.43,-.16),(-.31,.21,.287),.152,iron,.135,12)
rod((-.31,.21,.287),(-.06,.06,.326),.142,pearl,.102,10)
for i in range(4):
    y=-.365+.238*i
    rod((.288,y,.295),(.149,y,.364),.045,brass,.052,8)
    rod((.116,y,.396),(-.136,y,.348),.044,sea,.049,8)
    rod((.101,y,.437),(-.102,y,.395),.012,cold,.01,6)
    orb((.142,y,.418),(.034,.05,.024),gold,8,4)
write('Clasp');clear()

# Independent sight and receiver meshes, bore along -Z.
for long in [False, True]:
    light=cold if long else ember
    shell=sea if long else silk
    def tube(x,y,z,end,r,c,t=None,n=16):rod((x,y,z),(x,y,end),r,c,t,n)
    tube(0,-.035,.182,-.34,.078,ink,.088,8)
    tube(0,-.039,.159,-.24,.094,shell,.106,8)
    tube(0,-.035,.178,.132,.091,brass,.098,8)
    tube(0,-.035,.181,.176,.074,steel,.076,8)
    tube(0,-.035,.185,.179,.059,ink,.06,8)
    band((0,-.035,.187),.042,.004,light,n=20)
    for i in range(3):tube(0,-.054+.016*i,.193,.183,.005,light)
    for s in [-1,1]:
        tube(s*.058,.028,.135,-.281,.019,pearl,.03,6)
        tube(s*.041,.047,.137,-.278,.004,light)
        tube(s*.086,-.023,.144,-.172,.017,steel,.024,6)
        for i in range(7):
            z=.095-.041*i
            rod((s*.073,.034,z),(s*.098,-.028,z-.024),.009,gold if i%3==0 else iron,.012,6)
    tube(0,-.12,-.08,-.385,.048,iron,.056,8)
    if long:
        tube(0,0,-.22,-.836,.047,steel,.028)
        for i in range(6):
            z=-.34-.063*i
            tube(0,0,z,z-.021,.054,brass,.048)
        for s in [-1,1]:
            tube(s*.054,.011,-.262,-.742,.032,sea,.017,6)
            tube(s*.05,.033,-.28,-.72,.006,cold)
        tube(0,0,-.754,-.857,.044,ink,.038,8)
        tube(0,0,-.827,-.834,.043,gold)
    else:
        tube(0,-.03,-.212,-.431,.114,iron,.122,12)
        for i in range(6):
            a=pi*i/3;x=.076*cos(a);y=.069*sin(a)-.03
            tube(x,y,-.349,-.583,.039,ink,.036,10)
            tube(x,y,-.513,-.551,.041,brass,.04,10)
            tube(x,y,-.558,-.565,.04,light)
        for z in [-.24,-.29,-.36,-.412]:tube(0,-.03,z,z-.021,.126,copper,.123,12)
    write('Needle' if long else 'Broadside');clear()
    n=36 if long else 8
    for i in range(6 if long else 3):
        band((0,0,-.015*i),.089,.011,iron if i else brass,n=n)
    band((0,0,.008),.081,.003,light,n=n)
    for s in [-1,1]:
        rod((s*.053,-.071,0),(s*.055,-.119,-.036),.014,ink,.019,8)
        tube(s*.097,0,.005,-.043,.016,shell,.021,8)
        tube(s*.097,0,.008,.004,.008,light)
    write('NarrowScope' if long else 'BroadScope');clear()
