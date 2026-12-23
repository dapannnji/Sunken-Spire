"""Generate the SunkenUE second/third-act scenery with the first act's gothic marine language.
blender -b --factory-startup --python-exit-code 1 --python Tools/BuildPassage.py
Blender coordinates: X lateral, Y forward, Z up, metres.
"""
import bpy, math, random, runpy
from mathutils import Vector as V
from math import sin, cos, pi, sqrt, tau
from pathlib import Path
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bpy.context.preferences.filepaths.save_version = 0
rng = random.Random(20261217)

def material(name, tint, metal=0, rough=.55):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*(min(1, x*x) for x in tint), 1)
    m['pigment'] = list(tint)
    m.metallic = metal; m.roughness = rough
    return m

stone = material("01 | Drowned limestone", (.344,.407,.449))
deep = material("02 | Black basalt", (.106,.154,.203))
slate = material("03 | Soapstone", (.213,.288,.341))
bone = material("04 | Salt marble", (.704,.675,.57))
bronze = material("05 | Aged bronze", (.643,.39,.204), .78, .38)
gold = material("06 | Chased gold", (.995,.723,.349), .88, .26)
jade = material("07 | Verdigris", (.084,.385,.394), .47)
aqua = material("08 | Lumen", (.21,1.07,1.28))
amber = material("09 | Fire", (1.52,.575,.19))
rust = material("10 | Cinnabar", (.526,.074,.109))
moss = material("11 | Kelps", (.121,.361,.233))
fern = material("12 | Eelgrass", (.307,.549,.281))
black = material("13 | Silhouette", (.042,.076,.092))
tiles = [material("Floor | "+str(i), (.323+i*.024,.393+i*.023,.421+i*.024)) for i in range(5)]
materials = list(bpy.data.materials)

src = []; faces = []; mids = []; smooth = []
collection = None
_T = [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0]

def place(x=0.0, y=0.0, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    _T[:] = [x, y, z, yaw, sx, sy, sz]
def clear_place():
    place()
def tr():
    return (_T[4] + _T[5] + _T[6]) / 3.0
def tp(p):
    x, y, z = p
    ox, oy, oz, yaw, sx, sy, sz = _T
    c = cos(yaw); s = sin(yaw)
    return (ox + (x*c - y*s)*sx, oy + (x*s + y*c)*sy, oz + z*sz)

def begin(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    clear_place()

def flush(name, width=0):
    global src, faces, mids, smooth
    if not faces: return None
    m = bpy.data.meshes.new(name)
    m.from_pydata(src, [], faces)
    for mat in materials: m.materials.append(mat)
    m.polygons.foreach_set('material_index', mids)
    m.polygons.foreach_set('use_smooth', smooth)
    m.update()
    ob = bpy.data.objects.new(name, m)
    collection.objects.link(ob)
    if width:
        b = ob.modifiers.new('Worn edges', 'BEVEL')
        b.width = width; b.segments = 1; b.limit_method = 'ANGLE'; b.angle_limit = .6
        b.harden_normals = True
    src = []; faces = []; mids = []; smooth = []
    return ob

def face(points, c, s=False):
    i = len(src); src.extend(tp(p) for p in points)
    faces.append(tuple(range(i, len(src))))
    mids.append(materials.index(c)); smooth.append(s)

def mesh(points, polys, c, s=False):
    i = len(src); src.extend(tp(p) for p in points)
    for f in polys:
        faces.append(tuple(i+j for j in f)); mids.append(materials.index(c)); smooth.append(s)

def box(x, y, z, w, d, h, c, a=0):
    ca, sa = cos(a), sin(a)
    p = [(x+(u*w*ca-v*d*sa)*.5, y+(u*w*sa+v*d*ca)*.5, z+t*h*.5)
         for t in [-1, 1] for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    mesh(p, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c)

def rod(p, q, r, c, n=6, end=None):
    P = V(tp(p)); Q = V(tp(q)); r *= tr()
    direction = (Q-P).normalized()
    i = direction.cross(V((0, 0, 1)) if abs(direction.z) < .91 else V((0, 1, 0))).normalized()
    j = direction.cross(i)
    offsets = [cos(k*tau/n)*i + sin(k*tau/n)*j for k in range(n)]
    poly = [(a, (a+1) % n, n+(a+1) % n, n+a) for a in range(n)]
    poly.extend([tuple(reversed(range(n))), tuple(range(n, 2*n))])
    mesh([P+r*b for b in offsets] + [Q+(r if end is None else r*end)*b for b in offsets], poly, c, True)

def tube(path, r, c, n=5):
    r *= tr()
    verts = []; quads = []; basis = None
    pts = [V(tp(p)) for p in path]
    for idx, p in enumerate(pts):
        d = (pts[min(len(pts)-1, idx+1)] - pts[max(0, idx-1)]).normalized()
        if basis is None:
            basis = d.cross(V((0, 0, 1)) if abs(d.z) < .93 else V((0, 1, 0))).normalized()
        else:
            basis = (basis - d*d.dot(basis)).normalized()
        second = d.cross(basis)
        for j in range(n):
            a = tau*j/n
            verts.append(p + r*(basis*cos(a) + second*sin(a)))
            if idx:
                k = (idx-1)*n + j; l = (idx-1)*n + (j+1) % n
                quads.append((k, l, l+n, k+n))
    mesh(verts, quads, c, True)

def circle(x, y, z, r, w, c, vertical=False, m=44, n=5, a=0, span=tau):
    path = []
    for j in range(m+1):
        t = a + span*j/m
        path.append((x+r*cos(t), y if vertical else y+r*sin(t), z+r*sin(t) if vertical else z))
    tube(path, w, c, n)

def ring_yz(x, y, z, r, w, c, m=18, n=5):
    tube([(x, y+r*cos(tau*j/m), z+r*sin(tau*j/m)) for j in range(m+1)], w, c, n)

def lathe(x, y, rings, c, n=16, flute=0):
    coords = []; polys = []
    for i, row in enumerate(rings):
        h, w, d, *offset = row
        for j in range(n):
            a = tau*j/n
            f = 1 + flute*(cos(7*a + .31*h) + .47*sin(4*a - h))
            coords.append((x+w*f*cos(a), y+d*f*sin(a) + (offset[0] if offset else 0), h))
            if i:
                k = (i-1)*n + j; l = (i-1)*n + (j+1) % n
                polys.append((k, l, l+n, k+n))
    mesh(coords, polys, c, True)

def floor_rect(name, x0, x1, y0, y1, nx, ny, z=0.0, h=.18, bevel=.014, mats=None):
    mats = mats or tiles
    dx = (x1-x0)/nx; dy = (y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            box(x0+dx*(i+.5), y0+dy*(j+.5), z-h*.5, dx-.006, dy-.006, h, rng.choice(mats))
    return flush(name, bevel)

def underlay(x0, x1, y0, y1, z=-.28, h=.4, c=black):
    box((x0+x1)*.5, (y0+y1)*.5, z, x1-x0, y1-y0, h, c)

def hanging(x, y, z, length, k=0):
    phase = rng.random()*tau
    path = []
    for j in range(11):
        t = j*.1
        p = V((x+.31*t*sin(phase+7*t), y+.34*t*cos(phase+5*t), z-t*length))
        path.append(p)
        if j < 1: continue
        for s in (-1, 1):
            a = phase+j*1.1+s*1.4
            size = rng.uniform(.23, .59)*(1.2-t*.62)*(1.29 if k == 1 else 1)
            d = V((cos(a), sin(a), -.94))*size
            w = V((-sin(a), cos(a), .06))*size*.26
            m = p+d*.53 + V((0, 0, size*.16))
            face([p, m-w, p+d, m+w], rng.choice([moss, moss, fern, jade]))
    tube(path, .024, slate if k == 2 else moss, 3)

def flotsam(x, y, z, r):
    p = [(x+r*f*cos(a), y+r*.83*f*sin(a), z) for a, f in [(j*1.2566, rng.uniform(.73, 1.16)) for j in range(5)]]
    top = (x+r*.18, y+r*.214, z+max(.09, r*.45))
    mesh(p+[top], [(j, (j+1) % 5, 5) for j in range(5)], rng.choice([slate, deep, stone, bone]))

def kelp_clump(x, y, z, n=5, spread=.45, hmax=1.25):
    for j in range(n):
        tip = V((x+rng.uniform(-spread, spread), y+rng.uniform(-spread, spread), z+rng.uniform(.3, hmax)))
        p = V((x+rng.uniform(-.09, .09), y+rng.uniform(-.09, .09), z))
        mid = (tip+p)*.5 + V((rng.uniform(-.16, .16), rng.uniform(-.16, .16), .13))
        w = V((rng.uniform(.03, .085), rng.uniform(.03, .085), rng.uniform(.02, .05)))
        face([p, mid-w, tip, mid+w], rng.choice([moss, jade, fern]))

def lantern(x, y, z0, h=2.1, c=None):
    c = c or amber
    box(x, y, z0+.05, .38, .38, .1, black)
    rod((x, y, z0+.1), (x, y, z0+h*.55), .07, bronze, 6, .045)
    rod((x, y, z0+h*.55), (x, y, z0+h*.62), .2, bronze, 7, .13)
    rod((x, y, z0+h*.62), (x, y, z0+h*.82), .11, c, 7, .18)
    rod((x, y, z0+h*.82), (x, y, z0+h*.98), .19, bronze, 7, .2)
    rod((x, y, z0+h*.98), (x, y, z0+h*1.12), .05, gold, 5, .0)

def arch_y(x, f0, f1, spring, rise, r, c, glow=None, n=12, nr=5):
    pts = []
    for j in range(n+1):
        t = j/n
        pts.append((x, f0+(f1-f0)*t, spring+rise*(1-abs(2*t-1)**.85)))
    tube(pts, r, c, nr)
    if glow: tube(pts, r*.26, glow, 4)
    return pts

def arch_x(f, x0, x1, spring, rise, r, c, glow=None, n=14, nr=5):
    pts = []
    for j in range(n+1):
        t = j/n
        pts.append((x0+(x1-x0)*t, f, spring+rise*(1-abs(2*t-1)**.85)))
    tube(pts, r, c, nr)
    if glow: tube(pts, r*.24, glow, 4)
    return pts

def lancet(plane, const, center, z0, hw, spring, rise, glow=None, outer=stone, mid=gold, far=False):
    def pt(pos, z):
        return (const, pos, z) if plane == 'x' else (pos, const, z)
    def path(hw_, z0_, spring_, rise_):
        pts = [pt(center-hw_, z0_), pt(center-hw_, spring_)]
        for j in range(1, 10):
            t = j/10
            pts.append(pt(center-hw_+2*hw_*t, spring_+rise_*(1-abs(2*t-1)**.85)))
        pts += [pt(center+hw_, spring_), pt(center+hw_, z0_)]
        return pts
    tube(path(hw, z0, spring, rise), .12 if not far else .085, outer, 5)
    tube(path(hw*.86, z0+.22, spring, rise*.84), .05 if not far else .035, mid, 4)
    if glow:
        rod(pt(center, z0+.6), pt(center, spring+rise*.7), .055 if not far else .042, glow, 4, .0)

def seer(broken_side=None, far=False):
    x = 0.0; y = 0.0
    box(x, y+.55, 6.28, 3.04, 2.62, .51, deep)
    for i in range(3): box(x, y+.48, 6.63+.126*i, 3.44-i*.22, 2.65-i*.195, .118, gold if i == 1 else stone)
    lathe(x, y, [(6.87, 1.54, .92), (7.18, 1.35, .84), (8.55, .86, .58), (9.41, 1.07, .72),
                 (10.33, 1.34, .75), (10.77, 1.09, .71), (11.02, .36, .46)], bone,
          16 if far else 36, .035 if far else .092)
    if not far:
        for j in range(-5, 6):
            a = j*.225
            pts = [(x+sin(a)*w, y-cos(a)*d, h) for h, w, d in
                   [(6.96, 1.52, 1.02), (7.66, 1.23, .892), (8.53, .975, .69), (9.66, 1.17, .78), (10.51, 1.33, .81)]]
            tube(pts, .042 if j % 2 else .069, bronze if j % 2 == 0 else stone, 5)
    else:
        for j in (-4, -2, 0, 2, 4):
            a = j*.28
            pts = [(x+sin(a)*w, y-cos(a)*d, h) for h, w, d in
                   [(6.96, 1.5, 1.0), (8.0, 1.1, .8), (9.5, 1.1, .75), (10.5, 1.3, .8)]]
            tube(pts, .06, stone, 5)
    lathe(x, y, [(10.35, .8, .84), (10.84, .97, .957), (11.07, .93, .965), (11.48, .832, .93),
                 (11.96, .75, .81), (12.41, .372, .64), (12.72, .055, .18)], slate,
          14 if far else 22, .05 if far else .052)
    lathe(x, y-.83, [(10.59, .04, .09), (10.98, .34, .26), (11.48, .64, .34), (11.92, .46, .25), (12.13, .04, .037)],
          black, 10 if far else 18)
    for j in (-1, 1):
        tube([(x+j*h, y-.99+v, z) for h, v, z in [(.68, -.02, 10.3), (.74, -.11, 11.35), (.56, -.14, 11.94), (0, -.22, 12.43)]],
             .118, gold, 5)
        if not far:
            rod((x+j*.035, y-1.23, 11.265), (x+j*.48, y-1.161, 11.435), .044, aqua, 6, .008)
        if not (broken_side is not None and j == broken_side):
            tube([(x+j*1.03, y, 10.23), (x+j*1.32, y-.48, 9.64), (x+j*1.18, y-.77, 8.87), (x+j*.52, y-1.18, 9.34)],
                 .355, stone, 9 if not far else 6)
            rod((x+j*.569, y-1.15, 9.27), (x+j*.387, y-1.3, 9.46), .275, gold, 9 if not far else 6)
            if not far:
                for k in range(4):
                    rod((x+j*.465, y-1.24-.071*k, 9.36), (x+j*.291, y-1.42-.075*k, 9.86-.07*k), .064, bone, 6, .035)
        for k in range(3 if not far else 1):
            rod((x+j*.66, y+.33, 10.1), (x+j*(1.66+k*.41), y+.48, 12.28-k*.718), .296, bronze, 7 if not far else 5, .012)
    if not far:
        rod((x, y-1.27, 10.92), (x, y-1.28, 11.81), .088, gold, 6, .011)
        for r, w, c in [(1.724, .095, gold), (1.93, .05, bronze), (1.612, .035, aqua)]:
            circle(x, y+.56, 11.4, r, w, c, True, 30, 5, .21 if broken_side is not None else 0,
                   4.36 if broken_side is not None else tau)
        for j in range(17 if broken_side is None else 11):
            t = pi*j/16
            rod((x+1.68*cos(t), y+.56, 11.4+1.68*sin(t)), (x+2.46*cos(t), y+.56, 11.4+2.46*sin(t)), .109, gold, 4, .006)
        for zz0, zz1, r1, r2 in [(8.96, 9.49, .01, .287), (9.49, 10.04, .287, .01)]:
            rod((x, y-1.62, zz0), (x, y-1.62, zz1), r1, aqua, 6, r2)

# ============================================================ SKIFF
def skiff():
    begin('Skiff')
    # walkable deck: flat, top at z = 0, covers the player's ±8 m sailing bounds
    floor_rect('01 | Deck pavers', -7.65, 7.65, -0.05, 12.65, 9, 8, 0.0, .18, .014)
    underlay(-7.65, 7.65, -0.05, 12.65, -.3, .32, black)
    for s in (-1, 1):
        box(s*7.66, 6.3, .008, .16, 12.7, .02, bronze)
        box(s*7.38, 6.3, .008, .07, 12.66, .02, gold)
        for t in (2.7, 6.5, 10.3):
            box(s*3.7, t, .008, 7.0, .075, .018, bronze)
    dialc = (0, 6.5)
    for r, w, c in [(2.2, .055, bronze), (2.62, .04, gold), (3.25, .09, deep), (4.1, .032, jade)]:
        circle(dialc[0], dialc[1], .012, r, w, c, False, 56, 4)
    for i in range(24):
        a = tau*i/24
        box(3.35*cos(a), 6.5+3.35*sin(a), .014, .62 if i % 3 == 0 else .25, .065, .02, gold if i % 3 == 0 else bronze, a)
    flush('02 | Deck astrolabe')

    # hull profile (forward, half-width, keel z, gunwale z)
    F = [-0.25, 0.8, 2.8, 5.2, 7.6, 9.8, 11.4, 12.5, 13.15]
    W = [7.84, 7.95, 8.45, 8.62, 8.6, 8.35, 8.24, 8.13, 7.92]
    BZ = [-1.0, -1.45, -1.75, -1.9, -1.9, -1.8, -1.6, -1.15, -.35]
    GZ = [.93, 1.02, 1.1, 1.17, 1.17, 1.12, 1.07, 1., .93]
    box(0, 6.4, -2.08, 2.2, 13.4, .5, black)
    for s in (-1, 1):
        for i in range(len(F)-1):
            face([(s*W[i]*.86, F[i], BZ[i]), (s*W[i], F[i], GZ[i]),
                  (s*W[i+1], F[i+1], GZ[i+1]), (s*W[i+1]*.86, F[i+1], BZ[i+1])],
                 deep if i % 2 else slate)
            face([(s*7.65, F[i], .0), (s*7.65, F[i+1], .0),
                  (s*(W[i+1]-.05), F[i+1], GZ[i+1]), (s*(W[i]-.05), F[i], GZ[i])],
                 stone if i % 3 else slate)
            face([(s*W[i]*.86, F[i], BZ[i]), (s*W[i+1]*.86, F[i+1], BZ[i+1]),
                  (s*(W[i+1]-.05), F[i+1], GZ[i+1]), (s*(W[i]-.05), F[i], GZ[i])],
                 deep)
            rod((s*(W[i]*.9+.05), F[i], BZ[i]*.92), (s*(W[i]+.06), F[i], GZ[i]+.02), .065, bronze, 5)
        top = [(s*(W[i]+.03), F[i], GZ[i]+.03) for i in range(len(F))]
        tube(top, .105, bronze, 6)
        tube([(x, y, z+.3) for x, y, z in top], .05, gold, 5)
        for i in range(len(F)):
            box(s*(W[i]+.06), F[i], GZ[i]+.36, .17, .17, .62, bronze)
    # A recessed transom with a 5.6 m opening, wider than the 3.8 m light bridge.
    box(0,-.16,-.47,13.9,.28,.86,deep)
    for side in (-1,1):
        box(side*4.86,-.31,.21,4.08,.32,1.43,deep)
        for h in (.12,.68,.94):
            box(side*4.86,-.48,h,4.11,.092,.081,gold if h==.94 else bronze)
        box(side*2.91,-.29,.63,.24,.39,1.33,bronze)
        box(side*2.91,-.51,.84,.115,.08,.84,aqua)
        circle(side*4.86,-.514,.51,.31,.046,gold,True,20,4)
        box(side*1.79,.86,.016,.078,1.76,.028,gold)
        for j in range(3):
            box(side*.35,.6+.54*j,.025,.86,.081,.038,aqua,-side*.57)
    flush('03 | Hull and stern transom')

    # shields
    for s in (-1, 1):
        for i in range(7):
            f = 1.6+i*1.55
            k = max(0, min(len(F)-2, max(j for j in range(len(F)-1) if F[j] <= f)))
            t = (f-F[k])/(F[k+1]-F[k]); w = W[k]+(W[k+1]-W[k])*t; g = GZ[k]+(GZ[k+1]-GZ[k])*t
            ring_yz(s*(w+.06), f, .72, .47, .055, gold, 18, 5)
            ring_yz(s*(w+.06), f, .72, .39, .11, deep, 16, 4)
            rod((s*(w+.0), f, .72), (s*(w+.2), f, .72), .085, bronze, 6, .03)
    flush('04 | Hull shields')

    # masts and furled lateen yards
    for s in (-1, 1):
        x = s*8.15
        rod((x, 5.5, 0), (x, 5.5, 11.4), .2, bronze, 8, .06)
        for zz, r in [(2.2, .28), (8.4, .3), (10.8, .34)]:
            box(x, 5.5, zz, .64, .64, .16, gold if zz == 8.4 else bronze)
        circle(x, 5.5, 8.65, .58, .055, gold, False, 18, 4)
        rod((x, 2.6, 9.7), (x, 9.4, 10.75), .095, bronze, 6)
        rod((x, 2.7, 9.68), (x, 9.35, 10.72), .2, bone, 8, .2)
        for f, z in [(1.6, .8), (12.6, 1.0), (7.4, .9)]:
            rod((x, 5.5, 10.9), (x, f, z), .018, bronze, 4)
        tube([(x, 5.5, 11.35), (x, 9.4, 10.7), (s*7.96, 11.8, 6.0), (s*7.91, 13.06, 3.32)], .022, bronze, 4)
    flush('05 | Masts and yards')

    # bow prow and lanterns
    # Pair the lights at the gunwales to keep the sightline and gangway open.
    for s in (-1, 1):
        x=s*7.91
        tube([(s*7.84, 12.55, -.74), (s*7.9, 13.15, .4), (x, 13.25, 1.36), (x, 13.16, 2.68)], .132, bronze, 8)
        rod((x, 13.16, 2.5), (x, 12.98, 3.9), .105, gold, 7, .09)
        circle(x, 13.13, 3.18, .46, .046, gold, True, 24, 4)
        lantern(x, 12.93, 3.3, .94, amber)
        lantern(s*7.94, .35, 1.35, 2.1, amber)
        for f in (2.6, 7.2, 11.5):
            k = max(0, min(len(F)-2, max(j for j in range(len(F)-1) if F[j] <= f)))
            t = (f-F[k])/(F[k+1]-F[k]); w = W[k]+(W[k+1]-W[k])*t; g = GZ[k]+(GZ[k+1]-GZ[k])*t
            rod((s*(w+.05), f, g+.28), (s*(w+.05), f, g+.95), .055, bronze, 5, .03)
            box(s*(w+.05), f, g+.98, .2, .2, .12, gold)
        for f in (3.0, 6.0, 9.2, 11.9):
            hanging(s*7.6, f, 1.35, rng.uniform(2.0, 3.4), 1)
    for i in range(8):
        f = rng.uniform(1, 12.2)
        hanging(rng.choice([-1, 1])*rng.uniform(7.3, 7.9), f, 1.15, rng.uniform(2.2, 4.2), 0)
    flush('06 | Prow, lanterns and kelp')

# ============================================================ TRENCH
def trench():
    begin('Trench')
    sides = (-1, 1)
    # arcade piers and pointed arches, exactly 68 m periodic
    for s in sides:
        x = s*24.0
        for i in range(16):
            f = i*4.25
            top = 17.2 + 2.4*sin(i*1.7+s*.6)
            box(s*24.9, f, (top-9)*.5-.3, 3.5, 3.7, top+9, deep)
            box(s*24.0, f, 0.7, 3.1, 3.2, 11.4, slate)
            box(s*24.0, f, 7.0, 3.3, 3.5, .34, bronze)
            box(s*24.0, f, top-.55, 3.5, 3.8, .55, stone)
            box(s*24.0, f, top+.0, 3.7, 4.0, .16, gold)
            box(s*24.45, f, top-2.9, 1.6, 4.1, .28, bronze)
            box(s*(24.0-.0), f, 0.9, 3.6, 3.8, .5, black)
            # inner buttress and lit slit
            box(s*25.6, f, (top-9)*.5+1.0, 1.1, 2.1, top+7, deep)
            box(s*21.95, f, 8.2, .08, .4, 4.2, aqua if i % 3 != 1 else amber)
            box(s*22.05, f, 8.2, .14, .7, 4.6, black)
        # spring cornice running the whole tile
        box(s*23.6, 34.0, 13.0, .42, 68.0, .32, bronze)
        box(s*23.6, 34.0, 12.8, .22, 68.0, .1, gold)
        for i in range(16):
            f0 = i*4.25; f1 = (i+1)*4.25
            rise = 4.55 + .35*sin(i*1.15+s*.4)
            if (i+s) % 9 != 4:
                arch_y(s*23.25, f0, f1, 13.15, rise, .33, stone, aqua if (i+s) % 3 == 0 else None, 10, 5)
                arch_y(s*23.25, f0, f1, 13.15, rise, .085, bronze, None, 10, 4)
            if (i+s) % 4 == 0:
                box(s*24.0, (f0+f1)*.5, 13.02+rise*.78, .34, 1.55, .68, deep)
        # upper parapet fragments (prominent silhouette)
        for i in range(8):
            f = 4.25+i*8.5
            for j in range(4):
                if (i*3+j+s) % 5 != 0:
                    box(s*24.0, f-3.0+j*2.0, 21.0, .62, .75, rng.uniform(1.2, 3.4), slate if j % 2 else deep)
        # far inner wall with lancets
        for j in range(8):
            fc = 4.25+j*8.5
            h = 24.0+5.5*sin(j*1.3+s)
            box(s*(34.5+1.2*sin(j*2.1+s)), fc, (h-9)*.5-.5, 4.2, 8.35, h+9, deep if j % 2 else slate)
            box(s*33.0, fc, 5.9, 1.6, 8.4, .42, bronze)
            box(s*32.8, fc, 3.35, .5, 8.0, .25, gold)
            lancet('x', s*32.28, fc, 6.8, 2.15, 17.0, 5.6, aqua if j % 3 else amber, stone, bronze)
            lancet('x', s*32.13, fc, 7.2, 1.72, 16.9, 4.7, None, slate, gold, far=True)
            for k in range(9):
                box(s*32.4, fc-3.1+k*.78, 17.0+2.2*sin((k+.5)*pi/9), .3, .42, rng.uniform(.5, 1.8), deep)
        # waterline plinth with broken columns, kelp and rocks
        for i in range(9):
            f = 2.1+i*7.5+rng.uniform(-1, 1)
            box(s*(14.4+rng.uniform(0, 2.6)), f, -2.1, rng.uniform(3.0, 5.2), rng.uniform(3.2, 6.2), 1.7, slate if i % 2 else deep)
            if i % 2 == 0:
                h = rng.uniform(1.8, 5.6)
                rod((s*15.4, f+1.8, -2.4), (s*15.4, f+1.8, h), .56, stone, 9, .34)
                rod((s*15.4, f+1.8, h), (s*15.4, f+1.8, h+.55), .68, bronze, 9, .5)
                rod((s*15.4, f+1.8, h+.55), (s*15.4, f+1.8, h+1.5), .5, stone, 8, .03)
            for r in range(2):
                flotsam(s*rng.uniform(10.6, 14.0), f+rng.uniform(-1.6, 1.6), rng.uniform(-2.1, -1.7), rng.uniform(.5, 1.4))
            kelp_clump(s*rng.uniform(10.4, 14.0), f+rng.uniform(-2, 2), -1.8, 4, .5, 2.6)
        # hanging kelp from arch cornice
        for i in range(8):
            hanging(s*rng.uniform(21.6, 22.4), rng.uniform(0, 68), 12.7, rng.uniform(4.5, 10.5), i % 3)
        # lantern row on arcade
        for i in range(4):
            f = 8.5+i*17
            lantern(s*23.6, f, 13.15, 1.9, amber if i % 2 else aqua)
    # seer guardians on tall plinths (one per flank, opposite halves)
    for s, f in [(-1, 17.0), (1, 51.0)]:
        box(s*17.3, f, 2.4, 4.2, 4.6, 8.2, deep)
        box(s*17.3, f, 6.7, 4.8, 5.2, .6, slate)
        box(s*17.3, f, 7.07, 4.9, 5.3, .22, gold)
        box(s*17.3, f, 7.3, 4.0, 4.4, .42, bronze)
        place(s*17.3, f, 7.51-6.03, yaw=-s*pi/2)
        seer(broken_side=None, far=False)
        clear_place()
    # far drowned cathedral silhouettes (non periodic extras are fine within one tile)
    for s in sides:
        for i in range(4):
            f = 6.0+i*17.0+s*2.5
            x = s*(58+rng.uniform(0, 16))
            h = rng.uniform(34, 58)
            w = rng.uniform(6, 10)
            box(x, f, (h-9)*.5-1.0, w, w*.9, h+9, deep if i % 2 else slate)
            box(x, f, h-.4, w*1.15, w*1.05, .6, slate)
            box(x, f, h+.5, w*.9, w*.84, .7, bronze)
            rod((x, f, h+.8), (x, f, h+3.8), w*.24, deep, 6, .1)
    flush('01 | Drowned causeway and guardians')

# ============================================================ OUTBOUND
def outbound():
    begin('Outbound')
    f0 = -76.5; f1 = -34.5
    # The masonry stops exactly at the charge pads. UE draws the span beyond.
    lip=-50.0
    floor_rect('01 | Approach pavers', -7.4, 7.4, f0, lip, 8, 16, 0.0, .2, .016)
    underlay(-7.4, 7.4, f0, lip, -.39, .56, black)
    for s in (-1,1):
        box(s*1.36,(f0+lip-5)*.5,.009,.074,lip-5-f0,.016,gold)
        box(s*7.32,(f0+lip)*.5,.08,.15,lip-f0,.16,bronze)
        for j in range(7):
            box(s*.48,f0+2.1+2.72*j,.017,1.16,.091,.03,gold,-s*.54)
        x=s*2.5
        for r,w,c in [(1.99,.066,bronze),(1.78,.041,gold),(.66,.042,deep)]:
            circle(x,-52.5,.02,r,w,c,False,48,5)
        for j in range(16):
            a=tau*j/16
            box(x+1.88*cos(a),-52.5+1.88*sin(a),.021,.22,.064,.035,gold,a)
        box(x,-52.5,.027,.78,.78,.034,bronze,pi/4)
        box(s*4.71,lip-.11,.13,5.38,.22,.26,bronze)
        box(s*4.71,lip-.11,.278,5.38,.15,.035,gold)
    box(0,lip-.1,.022,4.04,.2,.038,gold)
    flush('01 | Two charging stations')
    for s in (-1, 1):
        x = s*8.62
        tops = [10.4+1.1*sin(i*1.17+s*.6) for i in range(11)]
        for i in range(10):
            f = f0+2.0+i*4.2
            top = tops[i]
            box(x, f, (top-2.0)*.5, 1.5, 1.7, top+2.0, deep)
            box(x, f, 0.9, 1.9, 2.1, .4, black)
            box(x, f, 5.0, 1.9, 2.1, .3, bronze)
            box(x, f, top-.25, 2.0, 2.2, .4, stone)
            box(x, f, top+.1, 2.2, 2.4, .16, gold)
            box(x-s*.86, f, 4.2, .55, .62, 6.4, slate)
            lancet('x', s*7.72, f, 1.7, .34, 7.0, 1.5, aqua if i % 3 == 0 else None, stone, bronze, far=True)
            if i % 2 == 0:
                lantern(x-s*1.15, f, 10.7, 1.7, amber if (i//2+s) % 3 else aqua)
        box(x, (f0+f1)*.5, 10.55, .44, f1-f0-2.0, .3, bronze)
        box(x, (f0+f1)*.5, 10.8, .26, f1-f0-2.0, .1, gold)
        for i in range(10):
            fa = f0+2.0+i*4.2; fb = fa+4.2
            if (i*2+s) % 7 != 3:
                spring = min(tops[i], tops[i+1])-1.2
                arch_y(x, fa, fb, spring, 3.15, .27, stone, aqua if (i+s) % 4 == 0 else None, 11, 5)
                arch_y(x, fa, fb, spring, 3.15, .07, bronze, None, 11, 4)
        for i in range(7):
            f = f0+4.5+i*7.6
            for k in range(3):
                if (i*2+k+s) % 5 != 0:
                    box(x, f-1.5+k*1.5, 12.0, .52, .64, rng.uniform(.9, 2.6), slate if k % 2 else deep)
        for i in range(9):
            f = f0+2.4+i*4.7+rng.uniform(-1, 1)
            box(s*(10.6+rng.uniform(0, 2.4)), f, -2.0, rng.uniform(2.4, 4.4), rng.uniform(2.8, 5.2), 1.5, slate if i % 2 else deep)
            if i % 2 == 0:
                h = rng.uniform(1.8, 5.4)
                rod((s*11.4, f+1.4, -2.4), (s*11.4, f+1.4, h), .55, stone, 9, .32)
                box(s*11.4, f+1.4, h+.2, .95, .95, .36, bronze)
            for r in range(2):
                flotsam(s*rng.uniform(9.8, 12.6), f+rng.uniform(-1.5, 1.5), rng.uniform(-2.05, -1.7), rng.uniform(.4, 1.1))
            kelp_clump(s*rng.uniform(9.8, 12.2), f+rng.uniform(-1.8, 1.8), -1.85, 4, .45, 2.3)
        for i in range(6):
            hanging(s*7.95, f0+5+i*8.0, 10.6, rng.uniform(3.6, 8.2), i % 3)
        for i in range(5):
            f = f0+7+i*8.5+s*2.0
            xx = s*(27+rng.uniform(0, 16))
            h = rng.uniform(24, 42)
            w = rng.uniform(6, 10)
            box(xx, f, (h-9)*.5-1.0, w, w*.9, h+9, deep if i % 2 else slate)
            box(xx, f, h-.4, w*1.15, w*1.05, .6, slate)
            box(xx, f, h+.5, w*.9, w*.84, .7, bronze)
            rod((xx, f, h+.8), (xx, f, h+3.6), w*.24, deep, 6, .1)
    # dock arch: wide enough for the skiff, spans the causeway at its end
    for s in (-1, 1):
        box(s*9.45, f1+.3, 7.0, 1.7, 1.9, 18.0, deep)
        box(s*9.45, f1+.3, 15.85, 2.0, 2.2, .4, slate)
        box(s*9.45, f1+.3, 16.17, 2.2, 2.4, .16, gold)
        box(s*9.45, f1+.3, 5.0, 2.0, 2.2, .32, bronze)
        box(s*9.45, f1-0.68, 10.8, 1.1, .18, 3.6, black)
        box(s*9.45, f1-0.78, 10.8, .5, .08, 2.4, aqua if s > 0 else amber)
        lancet('x', s*8.58, f1+.3, 3.0, .42, 11.0, 2.0, None, stone, bronze, far=True)
    arch_x(f1+.3, -8.55, 8.55, 11.4, 3.9, .44, stone, aqua, 18, 5)
    arch_x(f1+.3, -8.35, 8.35, 11.4, 3.66, .12, gold, None, 18, 4)
    box(0, f1+.3, 16.2, 17.6, 1.5, .8, deep)
    box(0, f1+.3, 16.66, 17.8, 1.7, .14, gold)
    # Low beacons leave the eye-to-drone corridor open.
    for s in (-1,1):
        for y in (-72.3,-62.4,-51.1):
            box(s*7.06,y,.41,.58,.66,.82,deep)
            box(s*7.06,y,.85,.62,.69,.067,gold)
            box(s*7.06,y,.965,.35,.45,.17,aqua)
    flush('02 | Arcades, dock arch and seers')

# ============================================================ INBOUND
def inbound():
    begin('Inbound')
    # Landing and last island, with open water between the moving pier meshes.
    # Keep the subsequent decorative geometry deterministic.
    state=rng.getstate()
    floor_rect('01 | Landing pavers', -3.5,3.5,5.46,7.525,6,2)
    underlay(-3.5,3.5,5.46,7.525)
    floor_rect('01 | Guard island', -5,5,25,30,8,4)
    underlay(-5,5,25,30)
    rng.setstate(state)
    for _ in range(10*22):rng.choice(tiles)
    for x,w,y in [(0,7,7.44),(0,10,25.1),(0,10,29.9)]:
        box(x,y,.012,w,.13,.022,gold)
    for s in (-1,1):
        box(s*3.43,6.5,.045,.12,2.05,.09,bronze)
        box(s*4.91,27.5,.095,.18,5,.19,bronze)
        box(s*.37,6.77,.032,.89,.11,.043,aqua,-s*.59)
    flush('01 | Landing edges')
    for s in (-1, 1):
        x = s*9.52
        tops = [11.2+1.2*sin(i*1.07+s*1.3) for i in range(13)]
        for i in range(10):
            f = 3.4+i*4.15
            top = tops[i]
            box(x, f, (top-2.2)*.5, 1.7, 1.9, top+2.2, deep)
            box(x, f, .9, 2.1, 2.3, .45, black)
            box(x, f, 5.2, 2.1, 2.3, .3, bronze)
            box(x, f, top-.25, 2.2, 2.4, .42, stone)
            box(x, f, top+.12, 2.4, 2.6, .16, gold)
            box(x-s*.98, f, 4.6, .6, .66, 7.2, slate)
            lancet('x', s*8.62, f, 1.8, .38, 7.6, 1.7, aqua if i % 3 == 0 else None, stone, bronze, far=True)
            if i % 2 == 0:
                lantern(x-s*1.3, f, top+2.2, 1.8, amber if (i//2) % 2 else aqua)
        box(x, 22.4, 11.35, .46, 43.0, .3, bronze)
        box(x, 22.4, 11.6, .27, 43.0, .1, gold)
        for i in range(9):
            fa = 3.4+i*4.15; fb = fa+4.15
            spring = min(tops[i], tops[i+1])-1.25
            arch_y(x, fa, fb, spring, 3.3, .28, stone, aqua if (i+s) % 4 == 0 else None, 11, 5)
            arch_y(x, fa, fb, spring, 3.3, .075, bronze, None, 11, 4)
        for i in range(8):
            f = 5.5+i*5.2
            for k in range(3):
                if (i*3+k+s) % 5 != 0:
                    box(x, f-1.5+k*1.5, 12.8, .54, .66, rng.uniform(1.0, 2.8), slate if k % 2 else deep)
        for i in range(6):
            f = 5.0+i*7.2
            h = 20.0+3.4*sin(i*1.4+s*.7)
            box(s*16.2, f, (h-9)*.5-1.0, 3.8, 7.4, h+9, deep if i % 2 else slate)
            box(s*14.6, f, 4.4, 1.2, 7.6, .36, bronze)
            lancet('x', s*14.15, f, 5.4, 1.7, 14.0, 4.4, aqua if i % 3 else amber, stone, bronze)
            lancet('x', s*14.0, f, 5.8, 1.32, 13.9, 3.6, None, slate, gold, far=True)
        for i in range(9):
            f = 2.4+i*4.9+rng.uniform(-1, 1)
            box(s*(11.6+rng.uniform(0, 2.2)), f, -2.0, rng.uniform(2.4, 4.4), rng.uniform(2.8, 5.2), 1.5, slate if i % 2 else deep)
            if i % 2 == 0:
                h = rng.uniform(2.0, 5.8)
                rod((s*12.3, f+1.4, -2.4), (s*12.3, f+1.4, h), .58, stone, 9, .32)
                box(s*12.3, f+1.4, h+.2, 1.0, 1.0, .38, bronze)
            for r in range(2):
                flotsam(s*rng.uniform(10.6, 13.4), f+rng.uniform(-1.5, 1.5), rng.uniform(-2.05, -1.7), rng.uniform(.4, 1.1))
            kelp_clump(s*rng.uniform(10.6, 13.0), f+rng.uniform(-1.8, 1.8), -1.85, 4, .45, 2.4)
        for i in range(7):
            hanging(s*8.9, 4+i*5.8, 11.4, rng.uniform(3.6, 8.4), i % 3)
        for i in range(5):
            f = 8+i*8.4+s*1.7
            xx = s*(30+rng.uniform(3, 18))
            h = rng.uniform(26, 48)
            w = rng.uniform(6, 10)
            box(xx, f, (h-9)*.5-1.0, w, w*.9, h+9, deep if i % 2 else slate)
            box(xx, f, h-.4, w*1.15, w*1.05, .6, slate)
            box(xx, f, h+.5, w*.9, w*.84, .7, bronze)
            rod((xx, f, h+.8), (xx, f, h+3.6), w*.24, deep, 6, .1)
    # portal, flanking walls and towers
    for s in (-1, 1):
        box(s*7.2, 42.7, 5.2, 5.4, 1.4, 10.4, deep)
        box(s*7.2, 42.7, 10.55, 5.6, 1.6, .34, slate)
        box(s*7.2, 42.7, 10.82, 5.6, 1.8, .1, gold)
        for k in range(2):
            box(s*(5.45+k*3.3), 42.5, 4.7, 1.4, 1.6, 9.4, slate)
            lancet('y', 42.08, s*(5.45+k*3.3), 2.6, .72, 7.4, 1.9, aqua if k == 0 else None, stone, bronze, far=True)
        x = s*8.9
        box(x, 42.9, 11.0, 3.3, 3.5, 22.0, deep)
        box(x, 42.9, 14.3, 3.6, 3.8, .42, bronze)
        box(x, 42.9, 22.1, 3.5, 3.7, .42, stone)
        box(x, 42.9, 22.45, 3.7, 3.9, .16, gold)
        box(x, 43.0, 24.5, 2.4, 2.6, 3.8, deep)
        box(x, 43.0, 26.55, 2.9, 3.1, .3, slate)
        rod((x, 43.0, 26.75), (x, 43.0, 31.2), 1.1, deep, 6, .12)
        rod((x, 43.0, 29.0), (x, 43.0, 31.6), .34, gold, 6, .02)
    arch_x(42.7, -4.4, 4.4, 10.0, 5.0, .44, stone, aqua, 16, 5)
    arch_x(42.7, -4.2, 4.2, 10.0, 4.7, .12, gold, None, 16, 4)
    box(0, 42.7, 15.55, 9.6, 1.6, .9, deep)
    box(0, 42.7, 16.05, 9.8, 1.8, .15, gold)
    for s in (-1, 1):
        box(s*6.8, 39.6, .65, 3.0, 3.0, 1.3, deep)
        box(s*6.8, 39.6, 1.38, 3.3, 3.3, .2, slate)
        box(s*6.8, 39.6, 1.52, 3.35, 3.35, .08, gold)
        place(s*6.8, 39.6, 1.56-6.03*.85, sx=.85, sy=.85, sz=.85)
        seer()
        clear_place()
    flush('02 | Causeway arcades and shoreline gate')

# ============================================================ EXPEDITION
def expedition():
    begin('Expedition')
    floor_rect('01 | Arena floor', -27.0, 27.0, 45.5, 85.5, 14, 14, 0.0, .22, .02)
    underlay(-27.0, 27.0, 45.5, 85.5, -.34, .42, black)
    for s in (-1, 1):
        box(s*15.8, 45.62, .16, 22.4, .36, .32, deep)
        box(s*15.8, 45.62, .34, 22.4, .16, .04, gold)
    box(0, 85.38, .18, 54.0, .44, .36, deep)
    box(0, 85.56, .2, 54.2, .12, .07, gold)
    for s in (-1, 1):
        box(s*26.3, 65.5, .012, .5, 39.6, .02, bronze)
        box(s*26.78, 65.5, .012, .14, 39.6, .02, gold)
        box(s*13.0, 65.5, .012, .2, 39.4, .018, jade)
    box(0, 65.5, .012, .34, 39.4, .018, gold)
    for r, w, c, m in [(3.0, .12, gold, 72), (3.4, .06, bronze, 72), (4.1, .05, jade, 72), (6.2, .09, bronze, 84),
                       (6.7, .05, gold, 84), (9.4, .12, deep, 84), (9.8, .07, gold, 96), (12.6, .26, bronze, 96),
                       (13.1, .1, gold, 96), (17.2, .16, deep, 112), (17.8, .07, aqua, 112), (24.0, .22, bronze, 128), (24.5, .08, gold, 128)]:
        circle(0, 65.5, .028, r, w, c, False, m, 5)
    for i in range(48):
        a = tau*i/48
        box(15.15*cos(a), 65.5+15.15*sin(a), .03, 3.7, .12 if i % 3 else .3, .022, gold if i % 3 == 0 else bronze, a)
    for i in range(24):
        a = tau*i/24
        box(20.9*cos(a), 65.5+20.9*sin(a), .03, 6.2, .17, .022, bronze if i % 2 else gold, a)
    for sx, sf in [(-19, 56), (15, 77), (-17, 77), (19, 55)]:
        for r, w, c in [(2.4, .16, gold), (2.8, .07, bronze), (3.3, .12, deep), (3.6, .05, jade)]:
            circle(sx, sf, .03, r, w, c, False, 40, 4)
        box(sx, sf, .042, 1.3, .18, .02, gold, 0)
        box(sx, sf, .042, .18, 1.3, .02, gold, 0)
        box(sx, sf, .045, .55, .55, .024, aqua, pi/4)
    for k in (-4, -2, 2, 4):
        box(k*6.0, 65.5, .024, .16, 38.6, .02, bronze)
        box(k*6.0, 65.5, .03, .05, 38.4, .015, aqua if abs(k) == 4 else jade)
    for i in range(31):
        x = -27+i*1.8
        box(x, 85.02, .02, .18 if i % 5 else .34, .85 if i % 5 else 1.25, .04, bronze)
    flush('01 | Astrolabe arena floor')

    for s in (-1, 1):
        x = s*27.62
        tops = [18.2+1.7*sin(i*1.15+s*.8) for i in range(9)]
        for i in range(9):
            f = 47.6+i*4.7
            top = tops[i]
            box(x, f, (top-2.4)*.5, 1.7, 1.9, top+2.4, deep)
            box(x, f, 1.4, 2.2, 2.4, .5, black)
            box(x, f, 5.4, 2.1, 2.3, .34, bronze)
            box(x, f, top-.25, 2.3, 2.5, .44, stone)
            box(x, f, top+.14, 2.5, 2.7, .16, gold)
            box(x-s*1.0, f, 6.2, .64, .7, 10.6, slate)
            lancet('x', s*26.7, f, 2.2, .42, 11.8, 2.3, aqua if i % 3 == 0 else None, stone, bronze, far=True)
            if i % 2 == 0:
                lantern(x-s*1.4, f, top+2.2, 1.8, amber if (i//2+s) % 3 else aqua)
        box(x, 66.0, 18.35, .5, 43.0, .32, bronze)
        box(x, 66.0, 18.65, .3, 43.0, .1, gold)
        for i in range(8):
            fa = 47.6+i*4.7; fb = fa+4.7
            spring = min(tops[i], tops[i+1])-1.4
            arch_y(x, fa, fb, spring, 3.5, .3, stone, aqua if (i+s) % 4 == 0 else None, 11, 5)
            arch_y(x, fa, fb, spring, 3.5, .08, bronze, None, 11, 4)
        for i in range(8):
            f = 50+i*5.1
            for k in range(3):
                if (i*2+k+s) % 5 != 0:
                    box(x, f-1.5+k*1.5, 20.6, .56, .68, rng.uniform(1.1, 3.0), slate if k % 2 else deep)
        for i in range(7):
            f = 49.0+i*5.6
            h = 29.0+5.0*sin(i*1.3+s*.5)
            box(s*36.2, f, (h-9)*.5-1.0, 4.2, 5.85, h+9, deep if i % 2 else slate)
            box(s*34.4, f, 6.4, 1.4, 5.9, .42, bronze)
            box(s*34.2, f, 3.7, .5, 5.6, .26, gold)
            lancet('x', s*33.9, f, 7.2, 1.72, 19.0, 6.2, aqua if i % 3 else amber, stone, bronze)
            lancet('x', s*33.72, f, 7.6, 1.32, 18.9, 5.1, None, slate, gold, far=True)
            for k in range(8):
                box(s*34.0, f-2.5+k*.72, 19.4+2.2*sin((k+.5)*pi/8), .3, .42, rng.uniform(.5, 1.9), deep)
        for i in range(8):
            f = 48+i*4.8+rng.uniform(-1, 1)
            box(s*(29.8+rng.uniform(0, 2.4)), f, -2.0, rng.uniform(2.4, 4.6), rng.uniform(2.8, 5.4), 1.5, slate if i % 2 else deep)
            if i % 2 == 0:
                h = rng.uniform(2.0, 6.2)
                rod((s*30.8, f+1.5, -2.4), (s*30.8, f+1.5, h), .6, stone, 9, .32)
                box(s*30.8, f+1.5, h+.2, 1.0, 1.0, .38, bronze)
            for r in range(2):
                flotsam(s*rng.uniform(28.7, 31.6), f+rng.uniform(-1.5, 1.5), rng.uniform(-2.05, -1.7), rng.uniform(.4, 1.1))
            kelp_clump(s*rng.uniform(28.9, 31.2), f+rng.uniform(-1.8, 1.8), -1.85, 4, .45, 2.5)
        for i in range(7):
            hanging(s*26.9, 49+i*5.2, 18.3, rng.uniform(4.0, 9.0), i % 3)
        for i in range(4):
            f = 50+i*10.8+s*1.4
            xx = s*(50+rng.uniform(3, 22))
            h = rng.uniform(32, 56)
            w = rng.uniform(7, 12)
            box(xx, f, (h-9)*.5-1.0, w, w*.9, h+9, deep if i % 2 else slate)
            box(xx, f, h-.4, w*1.15, w*1.05, .62, slate)
            box(xx, f, h+.5, w*.9, w*.84, .72, bronze)
            rod((xx, f, h+.8), (xx, f, h+4.0), w*.24, deep, 6, .1)
    # front gate wall and towers
    for s in (-1, 1):
        box(s*7.4, 45.28, 5.4, 4.6, 1.4, 11.0, deep)
        box(s*7.4, 45.28, 10.95, 4.9, 1.7, .36, slate)
        box(s*7.4, 45.28, 11.22, 4.9, 1.9, .1, gold)
        box(s*17.6, 45.28, 5.0, 16.4, 1.3, 10.0, deep)
        box(s*17.6, 45.28, 10.05, 16.8, 1.5, .32, slate)
        box(s*17.6, 45.28, 10.32, 16.6, 1.7, .1, gold)
        for k in range(4):
            x = s*(9.6+k*4.3)
            box(x, 45.05, 4.7, 1.5, 1.6, 9.4, slate)
            box(x, 45.05, 9.45, 1.8, 1.9, .28, bronze)
            lancet('y', 44.3, x, 2.2, .62, 7.4, 1.8, None, stone, gold, far=True)
        x = s*12.6
        box(x, 44.9, 14.0, 4.2, 4.4, 32.0, deep)
        box(x, 44.9, 14.6, 4.5, 4.7, .4, bronze)
        box(x, 44.9, 30.2, 4.5, 4.7, .42, slate)
        box(x, 44.9, 30.55, 4.7, 4.9, .16, gold)
        box(x, 45.0, 33.0, 3.1, 3.3, 5.0, deep)
        box(x, 45.0, 35.55, 3.6, 3.8, .3, slate)
        rod((x, 45.0, 35.75), (x, 45.0, 40.6), 1.25, deep, 6, .1)
        rod((x, 45.0, 38.4), (x, 45.0, 40.9), .32, gold, 6, .02)
        for z in (11.5, 18.0, 24.5):
            box(x, 42.65, z, 1.5, .16, 3.0, black)
            box(x, 42.55, z, .5, .08, 2.2, aqua)
    arch_x(45.28, -4.7, 4.7, 9.6, 5.2, .44, stone, aqua, 16, 5)
    arch_x(45.28, -4.5, 4.5, 9.6, 4.9, .12, gold, None, 16, 4)
    box(0, 45.28, 15.2, 10.2, 1.6, .9, deep)
    box(0, 45.28, 15.7, 10.4, 1.8, .15, gold)
    for s in (-1, 1):
        box(s*24.9, 49.4, .7, 3.4, 3.4, 1.4, deep)
        box(s*24.9, 49.4, 1.45, 3.7, 3.7, .2, slate)
        box(s*24.9, 49.4, 1.58, 3.75, 3.75, .08, gold)
        place(s*24.9, 49.4, 1.62-6.03*.85, yaw=-s*pi/2, sx=.85, sy=.85, sz=.85)
        seer()
        clear_place()
    # back rim balustrade and stair
    for s in (-1, 1):
        box(s*18.7, 85.38, 1.0, 17.0, .5, 1.5, deep)
        box(s*18.7, 85.38, 1.82, 17.2, .72, .18, slate)
        box(s*18.7, 85.38, 1.95, 17.2, .88, .08, gold)
        for k in range(7):
            box(s*(10.6+k*2.75), 85.38, 1.1, .44, .68, 1.2, slate if k % 2 else deep)
    for i in range(6):
        box(0, 86.25+i*1.0, (i+1)*.28-.14, 9.8, 1.02, .28, stone if i % 2 else slate)
        box(0, 86.25+i*1.0, (i+1)*.28+.012, 10.0, .08, .03, gold)
    flush('02 | Front gate, seers and rim')
    box(0, 102.0, 1.45, 40.0, 20.0, .46, deep)
    floor_rect('03 | Dais terrace', -19.0, 19.0, 92.3, 111.8, 6, 6, 1.68, .2, .018)
    underlay(-19.0, 19.0, 92.3, 111.8, 1.44, .42, black)
    box(0, 102.0, 1.7, 27.0, 1.0, .06, bronze)
    for r, w, c in [(3.2, .16, gold), (3.6, .06, bronze), (4.8, .1, deep), (5.1, .04, jade)]:
        circle(0, 104.0, 1.71, r, w, c, False, 48, 4)
    for i in range(16):
        a = tau*i/16
        box(4.4*cos(a), 104.0+4.4*sin(a), 1.715, 1.3, .14, .03, gold if i % 4 == 0 else bronze, a)
    flush('03 | Dais terrace and altar dial')

    for r, w, c, m in [(6.8, .42, gold, 64), (7.4, .16, bronze, 64), (6.2, .11, jade, 48)]:
        circle(0, 104.0, 21.4, r, w, c, True, m, 7)
    for i in range(16):
        a = tau*i/16
        rod((6.3*cos(a), 104.0, 21.4+6.3*sin(a)), (8.6*cos(a), 104.0, 21.4+8.6*sin(a)), .12 if i % 2 else .24, gold if i % 4 == 0 else bronze, 5, .01)
    for i in range(8):
        a = tau*(i+.5)/8
        rod((0, 104.0, 21.4), (5.5*cos(a), 104.0, 21.4+5.5*sin(a)), .045, bronze, 4, .01)
    for s in (-1, 1):
        x = s*13.6
        box(x, 108.2, (44.0+1.68)*.5, 5.0, 5.0, 44.0-1.68, deep)
        box(x, 108.2, 42.2, 5.4, 5.4, .4, bronze)
        box(x, 108.2, 44.1, 5.6, 5.6, .5, slate)
        box(x, 108.2, 44.48, 5.8, 5.8, .18, gold)
        box(x, 108.2, 46.4, 3.2, 3.2, 4.0, deep)
        box(x, 108.2, 48.55, 3.7, 3.7, .3, slate)
        rod((x, 108.2, 48.7), (x, 108.2, 55.0), 1.25, deep, 7, .06)
        rod((x, 108.2, 52.2), (x, 108.2, 55.3), .4, gold, 6, .01)
        for z in (10, 19, 28, 37):
            box(x, 105.65, z, 1.5, .16, 4.2, black)
            box(x, 105.52, z, .6, .08, 3.2, amber if z in (19, 37) else aqua)
        tube([(s*11.1, 105.6, 33.0), (s*7.6, 104.2, 26.2), (s*5.6, 104.0, 22.6)], .05, bronze, 4)
        tube([(s*10.6, 105.6, 39.0), (s*6.0, 104.2, 27.6), (s*4.2, 104.0, 23.4)], .035, bronze, 4)
        for i in range(5):
            box(s*19.2, 94.5+i*4.0, 2.25, .6, .7, 1.2, slate if i % 2 else deep)
    box(0, 110.3, (37.0+1.68)*.5, 21.0, 1.8, 37.0-1.68, deep)
    box(0, 110.3, 36.8, 21.5, 2.1, .4, slate)
    box(0, 110.3, 37.12, 21.7, 2.3, .16, gold)
    box(0, 109.35, 4.2, 20.8, .5, .5, bronze)
    box(0, 109.35, 8.0, 20.6, .4, .2, gold)
    lancet('y', 109.4, 0, 5.2, 5.0, 24.0, 8.6, amber, stone, gold)
    lancet('y', 109.3, 0, 5.6, 4.3, 23.8, 7.0, None, slate, gold, far=True)
    for r, w, c in [(3.9, .34, gold), (4.4, .16, bronze), (3.3, .16, aqua)]:
        circle(0, 109.35, 34.5, r, w, c, True, 40, 5)
    for i in range(12):
        a = tau*i/12
        rod((0, 109.35, 34.5), (3.9*cos(a), 109.35, 34.5+3.9*sin(a)), .06, bronze, 4, .01)
    circle(0, 109.35, 34.5, 1.1, .42, amber, True, 24, 4)
    for s in (-1, 1):
        lancet('y', 109.4, s*7.6, 6.0, 1.5, 18.0, 5.0, aqua if s > 0 else None, stone, bronze)
    for i in range(6):
        hanging(rng.uniform(-13, 13), 104.0+rng.uniform(-1, 1), 21.4-rng.uniform(4.0, 6.6), rng.uniform(3.0, 6.0), i % 3)
    flush('04 | Apse, halo and towers')

# ============================================================ VIADUCT
def viaduct():
    begin('Viaduct')
    f0 = -76.5; f1 = 45.5
    floor_rect('01 | Causeway pavers', -7.5, 7.5, f0, f1, 10, 32, 0.0, .2, .016)
    underlay(-7.5, 7.5, f0, f1, -.32, .4, black)
    box(0, (f0+f1)*.5, .008, 2.4, f1-f0-.3, .016, deep)
    for s in (-1, 1):
        box(s*1.2, (f0+f1)*.5, .011, .08, f1-f0-.3, .018, gold)
        box(s*2.65, (f0+f1)*.5, .011, .05, f1-f0-.3, .018, jade)
    for j in range(30):
        f = f0+2.0+j*4.1
        box(0, f, .012, 5.3, .4, .018, deep)
        box(0, f, .015, 4.9, .072, .018, gold)
        for s in (-1, 1):
            circle(s*4.9, f, .012, .58, .062, bronze, False, 18, 4)
    flush('01 | Causeway floor')

    for s in (-1, 1):
        x = s*8.7
        n = 22
        tops = [11.2+1.3*sin(i*1.13+s*.7) for i in range(n+1)]
        for i in range(n+1):
            f = -74.0+i*5.4
            top = tops[i]
            box(x, f, (top-9.0)*.5, 1.7, 1.9, top+9.0, deep)
            box(x, f, 0.8, 2.1, 2.3, .45, black)
            box(x, f, 5.4, 2.0, 2.2, .3, bronze)
            box(x, f, top-.25, 2.2, 2.4, .42, stone)
            box(x, f, top+.12, 2.4, 2.6, .16, gold)
            box(x-s*.98, f, 5.0, .6, .66, 8.2, slate)
            lancet('x', s*7.8, f, 1.9, .36, 7.6, 1.9, aqua if i % 4 == 0 else None, stone, bronze, far=True)
            box(x, f, -7.6, 2.4, 2.6, 2.4, slate if i % 2 else deep)
            if i % 2 == 0:
                lantern(x-s*1.32, f, top+2.2, 1.8, amber if (i//2+s) % 3 else aqua)
        box(x, (f0+f1)*.5, 11.35, .46, f1-f0-1.0, .3, bronze)
        box(x, (f0+f1)*.5, 11.62, .27, f1-f0-1.0, .1, gold)
        for i in range(n):
            fa = -74.0+i*5.4; fb = fa+5.4
            if (i*2+s) % 9 != 4:
                spring = min(tops[i], tops[i+1])-1.4
                arch_y(x, fa, fb, spring, 3.6, .3, stone, aqua if (i+s) % 4 == 0 else None, 12, 5)
                arch_y(x, fa, fb, spring, 3.6, .08, bronze, None, 12, 4)
        for i in range(14):
            f = -72+i*8.6
            for k in range(3):
                if (i*2+k+s) % 5 != 0:
                    box(x, f-1.5+k*1.5, 13.4, .56, .68, rng.uniform(1.0, 3.0), slate if k % 2 else deep)
        for i in range(14):
            f = -73.5+i*8.5+rng.uniform(-1, 1)
            box(s*(10.8+rng.uniform(0, 2.4)), f, -2.0, rng.uniform(2.4, 4.6), rng.uniform(2.8, 5.4), 1.5, slate if i % 2 else deep)
            if i % 2 == 0:
                h = rng.uniform(1.8, 5.8)
                rod((s*11.6, f+1.4, -2.4), (s*11.6, f+1.4, h), .56, stone, 9, .32)
                box(s*11.6, f+1.4, h+.2, 1.0, 1.0, .38, bronze)
            for r in range(2):
                flotsam(s*rng.uniform(9.9, 12.8), f+rng.uniform(-1.5, 1.5), rng.uniform(-2.05, -1.7), rng.uniform(.4, 1.1))
            kelp_clump(s*rng.uniform(9.9, 12.4), f+rng.uniform(-1.8, 1.8), -1.85, 4, .45, 2.4)
        for i in range(18):
            hanging(s*8.05, -72+i*6.6, 11.4, rng.uniform(3.6, 8.4), i % 3)
        for f in (-60.0, -25.0, 7.0, 31.0):
            box(s*12.0, f, 1.4, 3.0, 3.0, 2.8, deep)
            box(s*12.0, f, 2.86, 3.3, 3.3, .2, slate)
            box(s*12.0, f, 3.0, 3.35, 3.35, .08, gold)
            place(s*12.0, f, 3.04-6.03, yaw=-s*pi/2)
            seer()
            clear_place()
        for i in range(10):
            f = -72+i*12.0+s*3.2
            xx = s*(28+rng.uniform(0, 26))
            h = rng.uniform(24, 52)
            w = rng.uniform(6.5, 11.0)
            box(xx, f, (h-9)*.5-1.0, w, w*.9, h+9, deep if i % 2 else slate)
            box(xx, f, h-.4, w*1.15, w*1.05, .62, slate)
            box(xx, f, h+.5, w*.9, w*.84, .72, bronze)
            rod((xx, f, h+.8), (xx, f, h+4.0), w*.24, deep, 6, .1)
    for fg in (-36.6, 42.7):
        for s in (-1, 1):
            box(s*7.65, fg, 6.4, 2.2, 2.2, 12.8, deep)
            box(s*7.65, fg, 12.3, 2.5, 2.5, .4, stone)
            box(s*7.65, fg, 12.62, 2.7, 2.7, .16, gold)
            box(s*7.65, fg, 3.0, 2.4, 2.4, .32, bronze)
            box(s*7.65, fg-.15, 8.6, 1.2, .2, .5, gold)
            box(s*7.65, fg-1.25, 6.3, 1.1, .16, 3.2, black)
            box(s*7.65, fg-1.34, 6.3, .46, .08, 2.3, aqua if s > 0 else amber)
            x = s*11.6
            box(x, fg, 12.0, 3.6, 3.8, 26.0, deep)
            box(x, fg, 13.0, 3.9, 4.1, .4, bronze)
            box(x, fg, 25.2, 3.9, 4.1, .42, stone)
            box(x, fg, 25.55, 4.1, 4.3, .16, gold)
            box(x, fg, 28.0, 2.7, 2.9, 4.4, deep)
            box(x, fg, 30.35, 3.1, 3.3, .3, slate)
            rod((x, fg, 30.55), (x, fg, 35.2), 1.05, deep, 6, .1)
        arch_x(fg, -4.9, 4.9, 10.4, 5.4, .44, stone, aqua, 16, 5)
        arch_x(fg, -4.7, 4.7, 10.4, 5.1, .12, gold, None, 16, 4)
        box(0, fg, 16.4, 10.6, 1.6, .95, deep)
        box(0, fg, 16.92, 10.8, 1.8, .16, gold)
        for s in (-1, 1):
            box(s*8.6, fg, 16.1, 2.4, 2.0, .7, slate)
            rod((s*8.6, fg, 16.4), (s*8.6, fg, 18.6), .34, gold, 6, .1)
            rod((s*8.6, fg, 18.6), (s*8.6, fg, 19.4), .12, amber, 5, .01)
    flush('02 | Arcades, seers and gateways')

# ============================================================ main
if __name__=="__main__":
    skiff()
    trench()
    outbound()
    inbound()
    expedition()
    viaduct()
    scene.world = bpy.data.worlds.new('Blue hour')
    scene.world.color = (.087, .159, .24)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'SunkenPassage.blend'), compress=True)
    runpy.run_path(str(root/'Tools'/'ExportPassage.py'), run_name='__main__')
    print('Passage build complete')
