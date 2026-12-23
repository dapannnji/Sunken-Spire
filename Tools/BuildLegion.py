"""Legion, metres. Local +Y is up, +Z faces the viewer. Limb pivots at proximal joints."""
from MeshKit import *
ruby=(.5,.044,.038); ocean=(.031,.19,.26);night=(.027,.046,.082)
cream=(.96,.924,.813); red=(1.93,.145,.028);lamp=(.37,1.29,1.89)
def save(n):
    write(n);clear()
def gem(x,y,z,r,lit=lamp):
    rod((x,y,z-.04),(x,y,z+.012),r,ink,n=12)
    band((x,y,z+.018),r*.88,r*.09,brass,n=16)
    orb((x,y,z+.018),(r*.67,r*.67,r*.36),lit,12,6)
def disk(y,r,h,c):rod((0,y-h/2,0),(0,y+h/2,0),r,c,n=12)
def shell(a,b,w,c,z=.12):
    panel([(-w*.71,a),(w*.71,a),(w,a-.062),(w*.65,b+.043),(0,b),(-w*.65,b+.043),(-w,a-.062)],z,.115,c,brass)
for heavy in [True,False]:
    tone=ocean if heavy else ruby
    flare=lamp if heavy else ember
    # Sternum origin. Inner spine, articulated faulds, paired collar plates, lens.
    rod((0,-.457,0),(0,.31,0),.157,night,.166,12)
    orb((0,.024,-.036),(.332,.248,.216),iron,16,8)
    for i in range(3):
        y=-.165-.084*i
        disk(y,.197-.011*i,.048,steel)
        shell(y+.016,y-.125,.19-.016*i,tone,.209-i*.012)
    pair([(.008,.135),(.155,.266),(.395,.206),(.348,.045),(.215,-.13),(.085,-.146)],.224,.194,cream if heavy else ruby,gold)
    pair([(.066,.172),(.155,.253),(.345,.184),(.294,.149),(.16,.147)],.255,.055,tone,gold)
    for s in [-1,1]:
        for j in range(3):
            rod((s*(.173+.048*j),.024+.031*j,.251),(s*(.189+.048*j),-.024+.031*j,.252),.013,night,n=6)
        rod((s*.226,.108,-.12),(s*.276,.243,-.32),.113,brass,.069,10)
        rod((s*.242,.22,-.178),(s*.313,-.245,-.21),.061,tone,.046,8)
        rod((s*.05,-.36,.148),(s*.25,-.054,.179),.022,brass,n=6)
    disk(.198,.265,.071,ink);disk(.256,.204,.029,brass)
    gem(0,0,.237,.153,ember)
    band((0,0,.287),.103,.014,cream,n=18)
    orb((0,0,.299),(.032,.067,.031),red,8,5)
    save('PhalanxHull' if heavy else 'RacerHull')
    # Ceramic death mask and a recessed split visor.
    orb((0,0,-.013),(.183,.213,.185),ink,16,9)
    orb((0,.048,-.033),(.194,.188,.188),tone,16,8)
    pair([(.005,.076),(.066,.204),(.169,.114),(.187,.015),(.061,.037)],.142,.128,cream if heavy else ruby,gold)
    pair([(.026,-.181),(.139,-.106),(.17,.016),(.051,-.049)],.169,.13,cream if heavy else steel,gold)
    for s in [-1,1]:
        rod((s*.011,-.031,.192),(s*.152,.015,.185),.021,red,.009,8)
        rod((s*.138,.013,0),(s*.214,.013,0),.091,brass,.066,10)
    panel([(-.047,.165),(0,.242),(.047,.165),(.031,-.083),(0,-.161),(-.031,-.083)],.194,.039,tone,gold)
    gem(0,.089,.213,.037,flare)
    if heavy:
        band((0,.03,-.114),.277,.026,brass,-.48,pi+.96,26)
        band((0,.03,-.115),.237,.009,lamp,-.41,pi+.82,20)
    else:
        for s in [-1,1]:
            rod((s*.139,.033,.008),(s*.195,.182,-.291),.059,ruby,.019,8)
            rod((s*.165,.08,.018),(s*.217,.189,-.294),.011,ember,n=6)
    save('PhalanxHelm' if heavy else 'RacerHelm')
orb((0,.016,0),(.27,.145,.161),ink,12,7)
disk(.083,.227,.042,brass)
for s in [-1,1]:
    rod((s*.147,.056,0),(s*.261,-.168,-.03),.099,ocean,.11,10)
shell(.095,-.175,.138,cream,.199);gem(0,.005,.208,.053)
save('LegGirdle')
# Long bones, fixed upper pivots. Legs 54 cm, arms 40 cm between joint centres.
for name,thigh,r,length in [('Cuisse',True,.129,.54),('Greave',False,.115,.54),('Rerebrace',True,.099,.40),('Cestus',False,.109,.40)]:
    rod((0,0,0),(0,-length,0),r,ink,r*.72,10)
    orb((0,0,0),(r,r,r),iron,10,6)
    for y in [-.09,-length*.72,-length*.85]:disk(y,r*.98,.029,brass if y==-.09 else steel)
    shell(-.086,-length+.041,r*1.07,ocean if thigh else cream,r*1.072)
    shell(-.104,-length+.132,r*.66,iron if thigh else ocean,r*1.17)
    for s in [-1,1]:
        rod((s*r,-.118,-.012),(s*r*.78,-length+.052,-.008),.019,brass,n=6)
    if not thigh:
        gem(0,-.039,r*.89,r*.69)
        if name=='Cestus':
            orb((0,-.39,.008),(.103,.114,.108),dark,10,6)
            for i in range(4):
                y=-.318-.048*i
                rod((-.081,y,.067),(.077,y,.068),.024,steel,n=6)
    save(name)
orb((0,0,.046),(.124,.112,.187),iron,10,6)
rod((0,-.071,-.081),(0,-.071,.183),.078,ink,.089,8)
panel([(-.118,-.116),(-.106,-.03),(-.073,.029),(.073,.029),(.106,-.03),(.118,-.116)],.264,.273,cream,gold)
rod((-.106,-.112,.205),(.106,-.112,.205),.018,brass,n=6)
save('Sabaton')
orb((0,.002,0),(.197,.164,.196),ocean,14,7)
shell(.154,-.113,.191,cream,.168)
gem(0,.038,.176,.076)
save('Mantlet')
for n,h in [('Falx',1.13),('DuelKnife',.596)]:
    rod((0,-.224,0),(0,.247,0),.037,iron,n=10)
    for y in [-.204,.144,.187]:disk(y,.062,.026,brass)
    panel([(-.175,.128),(-.061,.229),(.061,.229),(.175,.128),(.03,.15)],.043,.087,gold,steel)
    panel([(-.067,.222),(-.104,h*.67),(-.037,h),(.122,h*.662),(.063,.222)],.039,.079,iron,gold)
    panel([(-.027,.233),(-.041,h*.67),(-.029,h*.937),(.076,h*.661),(.03,.233)],.058,.019,ember,copper)
    gem(0,.203,.049,.059,red)
    save(n)
# Convex kite shield; outer bronze rim and concentric lit enamel channels.
path=[(0,.616),(.408,.466),(.521,.149),(.436,-.264),(0,-.728),(-.436,-.264),(-.521,.149),(-.408,.466)]
for scale,z,c in [(1,.122,ink),(.938,.16,ocean),(.793,.179,iron)]:
    panel([(x*scale,y*scale) for x,y in path],z,.09,c,gold,.061)
for s in [-1,1]:
    for j in range(2):
        line([(s*x*(1-.17*j),y*(1-.17*j),.207) for x,y in [(0,.524),(.364,.392),(.451,.137),(.391,-.208),(0,-.609)]],.014,lamp if not j else brass)
    panel([(s*x,y) for x,y in [(.017,.423),(.324,.295),(.219,.201),(.03,.219)]],.215,.051,cream,gold)
    for j in range(3):
        rod((s*.151,-.22-.064*j,.221),(s*.021,-.296-.064*j,.218),.014,brass,n=6)
gem(0,.0,.212,.215);band((0,0,.235),.265,.022,gold,n=22)
band((0,0,.291),.104,.017,ink,n=18)
save('Targe')
# Warning sector, anchored on the ground and visually matching the cone check.
for r in (2.53,2.62):
    for i in range(18):
        a=-.876+i*1.752/18
        rod((r*sin(a),0,r*cos(a)),(r*sin(a+.082),0,r*cos(a+.082)),.019,red,n=5)
for s in [-1,1]:rod((s*.34,0,.284),(s*2.024,0,1.689),.022,ember,n=6)
save('ShieldWake')
# Auxiliary articulated cowls for the existing airborne families.
for n,c,r in [('HunterArray',ruby,.46),('SpindleArray',jade,.54),('ScoutArray',iron,.41),('TowerArray',ocean,.57)]:
    edges=6 if n=='SpindleArray' else 4 if n=='TowerArray' else 3
    for j in range(edges):
        a=2*pi*j/edges
        band((0,0,.446),r,.021,gold,a+.068,2*pi/edges-.136,10)
        band((0,0,.462),r*.917,.011,lamp,a+.142,2*pi/edges-.284,9)
        u=a+pi/edges
        panel([point(d,v) for d,v in [(r*.71,u),(r,u+.23),(r*1.51,u+.12),(r*1.63,u),(r*1.38,u-.13)]],.48,.137,c,gold)
        x,y=point(r*1.14,u);orb((x,y,.514),(.038,.038,.034),ember if n=='HunterArray' else lamp,8,4)
    save(n)
