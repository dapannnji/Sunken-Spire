"""Oryx-faithful forms for the final boss (Atlas / Oryx).

Rebuilt from the Destiny reference rather than patched:
  * small, dark crimson insect skull with three cold eyes
  * a huge horizontal weathered-bone mantle behind the neck (the "crown")
  * V-shaped ivory collar, dark teal chitin torso, glowing gill slits
  * long arms with layered bone pauldrons and hooked talons
  * torn brown membrane wings, a dark chipped greatsword
  * a ribbed maw around the core (Orrery) instead of a sun gear

Mesh space matches ForgeBoss.py: +X right, +Y up, +Z toward the player.
Colours are stored raw; the runtime and the preview square them.
Applied by ForgeBoss.build().
"""
from numpy import *
import numpy as np
from math import pi
from ForgeBoss import (dark, iron, steel, brass, gold, rim, bone, pearl, silk,
                       cold, ember, opal, obsidian, ash, deep, blood, leather,
                       _n, mixc, cr, ellipse, wrap_y, flip_z, arc_path,
                       polar_outline, add_gem, add_eye, add_cap, add_feather,
                       loft_sections)

# ----------------------------------------------------------------- palette
CHITIN = (.16, .24, .25)
CHITIN_HI = (.24, .34, .35)
CHITIN_DK = (.070, .105, .125)
CRIMSON = (.34, .055, .060)
CRIMSON_HI = (.54, .090, .095)
CRIMSON_DK = (.14, .030, .035)
BONE_M = (.56, .57, .50)          # weathered grey-cyan bone (Oryx mantle)
BONE_HI = (.70, .70, .61)         # highest bone ridge (porcelain branch in engine)
BONE_DK = (.36, .37, .32)
BONE_STAIN = (.17, .18, .16)
BONE_COL = (.46, .47, .40)        # collar / secondary bone, darker than the mantle
GLOW = (.40, 1.06, 1.10)          # eyes / emissive branch in engine (cyan-green)
GILL = (.34, 1.04, .50)           # green abdominal gill slits
BLADE = (.46, .45, .40)           # aged stone-bone blade
BLADE_HI = (.60, .58, .51)
EDGE = (.62, .60, .54)
LEATHER = (.22, .13, .08)
LEATHER_HI = (.34, .21, .12)
WINE_DK = (.13, .045, .045)
TATTER = (.18, .10, .06)


# ----------------------------------------------------------------- helpers
def weather(P, base, seed=0.0, darkc=BONE_STAIN, contrast=.22, stain=.38):
    """Mottled, pitted weathering as per-vertex colour."""
    P = np.asarray(P, float)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    n = (np.sin(x * 5.3 + seed) * np.cos(y * 4.7 + seed * 1.7)
         + .55 * np.sin((x + y) * 11.3 + seed * 2.1)
         + .35 * np.sin(y * 17.9 - x * 13.1 + seed * .7)) / 1.9
    f = np.clip(1. + contrast * n, .45, 1.4)
    base = np.asarray(base, float)
    C = np.broadcast_to(base, P.shape).copy() * f[..., None]
    patch = (np.sin(x * 2.3 + seed * 3.1 + np.cos(y * 2.7 - seed * 1.3))
             * np.cos(y * 3.1 + seed * 2.2 + z * 1.7)
             + .35 * np.sin((x - z) * 8.1 + seed)
             + .22 * np.sin(x * 23.0 + z * 19.0 + seed * 4.7)
             * np.sin(y * 21.0 - x * 17.0 + seed * 2.3))
    w = np.clip((patch - stain) / .55, 0, 1) * .72
    C = mixc(C, np.asarray(darkc, float), np.clip(w, 0, 1))
    return C


def plate(g, outline, z=0.0, depth=.14, bulge=.10, base=BONE_M, edge=BONE_DK,
          back=BONE_DK, darkc=BONE_STAIN, seed=0.0, n=64, holes=(),
          shade=.22, stain=.38, bevel=.05, tf=None, flip=None,
          jag=0.0, jagf=11.0):
    """Weathered plate with dark pitting holes and a dark cavity floor."""
    out = np.asarray(outline, float)
    c2, th, rr = polar_outline(out, n)
    if jag:
        saw = np.abs(np.sin(jagf * th * .5 + seed * 1.3))
        fine = np.abs(np.sin(jagf * 1.7 * th * .5 + 1.1 + seed))
        rr = rr * (1.0 + jag * (saw - .55 + .45 * fine))
    ct, st = np.cos(th), np.sin(th)

    def circle(s, zval, color, seed_off=0.0):
        P = np.zeros((n, 3))
        P[:, 0] = c2[0] + rr * s * ct
        P[:, 1] = c2[1] + rr * s * st
        P[:, 2] = zval
        C = weather(P, color, seed + seed_off, darkc=darkc, contrast=shade, stain=stain)
        return P, C

    # front dome: outer rows first so the winding faces +Z
    frows = [.985, .94, .86, .75, .62, .48, .33, .17, 0.0]
    Pf = np.zeros((n, len(frows), 3))
    Cf = np.zeros((n, len(frows), 3))
    for j, s in enumerate(frows):
        zr = z + bulge * np.sqrt(np.clip(1. - s * s, 0.0, 1.0))
        Pf[:, j, :], Cf[:, j, :] = circle(s, zr, base)
    mask = None
    if holes:
        mask = np.ones((n, len(frows) - 1), bool)
        for i in range(n):
            i2 = (i + 1) % n
            for j in range(len(frows) - 1):
                ok = True
                for a in (i, i2):
                    for b in (j, j + 1):
                        x, y = Pf[a, b, 0], Pf[a, b, 1]
                        for (hx, hy, rx, ry, rot) in holes:
                            dx, dy = x - hx, y - hy
                            co, si = np.cos(rot), np.sin(rot)
                            u, v = dx * co + dy * si, -dx * si + dy * co
                            if (u / rx) ** 2 + (v / ry) ** 2 < 1.0:
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                mask[i, j] = ok
    if tf is not None:
        Pf = tf(Pf)
    g.add_grid(Pf, Cf, cu=True, auto=False, flip=bool(flip))

    # lip / rim wall around the outline
    lrows = [(z, edge), (z - bevel * .35, edge), (z - bevel, edge),
             (z - depth * .5, back), (z - depth, back)]
    Pl = np.zeros((n, len(lrows), 3))
    Cl = np.zeros((n, len(lrows), 3))
    for j, (zr, cc) in enumerate(lrows):
        P, C = circle(1.0, zr, cc)
        Pl[:, j, :], Cl[:, j, :] = P, C
    if tf is not None:
        Pl = tf(Pl)
    g.add_grid(Pl, Cl, cu=True, auto=False, flip=True)

    # back face
    brows = [.0, .25, .5, .72, .9, .985]
    Pb = np.zeros((n, len(brows), 3))
    Cb = np.zeros((n, len(brows), 3))
    for j, s in enumerate(brows):
        Pb[:, j, :], Cb[:, j, :] = circle(s, z - depth, back, 5.7)
    if tf is not None:
        Pb = tf(Pb)
    g.add_grid(Pb, Cb, cu=True, auto=False)

    # cavity floor visible through holes
    if holes:
        crows = [0.0, .25, .5, .78, .985]
        Pc = np.zeros((n, len(crows), 3))
        Cc = np.zeros((n, len(crows), 3))
        for j, s in enumerate(crows):
            Pc[:, j, :], Cc[:, j, :] = circle(s, z - depth * .42, darkc, 3.1)
        if tf is not None:
            Pc = tf(Pc)
        g.add_grid(Pc, Cc, cu=True, auto=False, flip=True)


def poly_plate(g, pts, z=0.0, depth=.14, bulge=.10, base=BONE_M, edge=BONE_DK,
               back=BONE_DK, darkc=BONE_STAIN, seed=0.0, shade=.22, stain=.38,
               bevel=.05, tf=None, flip=None):
    """Sharp-edged plate: the polygon outline is kept exactly (no polar smoothing)."""
    A = np.asarray(pts, float)
    if np.sum(A[:, 0] * np.roll(A[:, 1], -1) - A[:, 1] * np.roll(A[:, 0], -1)) < 0:
        A = A[::-1]
    c = A.mean(0)
    n = len(A)
    rows = [1.0, .94, .82, .66, .48, .28, 0.0]

    def ring(s, zval, color, off=0.0):
        P = np.zeros((n, 3))
        P[:, :2] = c + (A - c) * s
        P[:, 2] = zval
        C = weather(P, color, seed + off, darkc=darkc, contrast=shade, stain=stain)
        return P, C

    Pf = np.zeros((n, len(rows), 3))
    Cf = np.zeros((n, len(rows), 3))
    for j, s in enumerate(rows):
        zz = z + bulge * np.sqrt(np.clip(1. - s * s, 0.0, 1.0))
        Pf[:, j, :], Cf[:, j, :] = ring(s, zz, base)
    if tf is not None:
        Pf = tf(Pf)
    g.add_grid(Pf, Cf, cu=True, auto=False, flip=bool(flip))

    lrows = [(z, edge), (z - bevel * .35, edge), (z - bevel, edge),
             (z - depth * .5, back), (z - depth, back)]
    Pl = np.zeros((n, len(lrows), 3))
    Cl = np.zeros((n, len(lrows), 3))
    for j, (zr, cc) in enumerate(lrows):
        Pl[:, j, :], Cl[:, j, :] = ring(1.0, zr, cc)
    if tf is not None:
        Pl = tf(Pl)
    g.add_grid(Pl, Cl, cu=True, auto=False, flip=True)

    brows = [.0, .25, .5, .72, .9, 1.0]
    Pb = np.zeros((n, len(brows), 3))
    Cb = np.zeros((n, len(brows), 3))
    for j, s in enumerate(brows):
        Pb[:, j, :], Cb[:, j, :] = ring(s, z - depth, back, 5.7)
    if tf is not None:
        Pb = tf(Pb)
    g.add_grid(Pb, Cb, cu=True, auto=False)


def pit(g, x, y, z, rx=.18, ry=.09, seed=0.0):
    """Flat eroded cavity patch on a bone plate (reads as a tear/hole)."""
    g.add_blob((x, y, z), (rx * 1.35, ry * 1.35, .014), obsidian, 18, 9,
               color_fn=lambda D: mixc(weather(np.asarray(D, float), CHITIN_DK,
                                               seed, darkc=obsidian, contrast=.25,
                                               stain=.3), np.asarray(obsidian, float), .35))


def loft(g, secs, base, seed=0.0, n=36, p=2.6, darkc=CHITIN_DK, contrast=.28,
         stain=.35, bands=None, color_fn=None):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    secs = np.asarray(secs, float)
    m = len(secs)
    Pg = np.zeros((n, m, 3))
    for j, sec in enumerate(secs):
        y, rx, rz = sec[0], sec[1], sec[2]
        cx = sec[3] if len(sec) > 3 else 0.0
        cz = sec[4] if len(sec) > 4 else 0.0
        x = rx * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / p)
        z = rz * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / p)
        Pg[:, j, 0] = cx + x
        Pg[:, j, 1] = y
        Pg[:, j, 2] = cz + z
    C = weather(Pg, base, seed, darkc=darkc, contrast=contrast, stain=stain)
    if bands is not None:
        w = np.clip(bands(Pg), 0, 1) * .85
        C = mixc(C, np.asarray(darkc, float), w)
    if color_fn is not None:
        C = color_fn(Pg, C)
    g.add_grid(Pg, C, cu=True, auto=True)
    for j, flp in ((0, True), (m - 1, False)):
        cen = Pg[:, j, :].mean(0)
        ring = Pg[:, j, :]
        V = np.vstack([cen, ring])
        Tt = np.array([[0, 1 + i, 1 + (i + 1) % n] for i in range(n)])
        Cc = weather(cen[None, :], base, seed, darkc=darkc, contrast=contrast,
                     stain=stain)[0]
        g.add(V, Tt, Cc, auto=False, flip=flp)
    return Pg


def seam_band(freq=5.2, width=.16):
    def f(P):
        return np.clip(1 - np.abs(np.sin(P[..., 1] * freq)) / width, 0, 1)
    return f


def horn_path(g, ctrl, radii, col0=None, col1=None, sides=10, per=5):
    col0 = BONE_DK if col0 is None else col0
    col1 = BONE_M if col1 is None else col1
    path = cr(ctrl, per)
    rad = np.asarray(radii, float)
    if len(rad) != len(path):
        rad = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(rad)), rad)
    def cf(tg):
        return mixc(np.asarray(col0, float), np.asarray(col1, float),
                    np.clip(tg * 2.4, 0, 1))
    g.add_tube(path, rad, col1, sides=sides, color_fn=cf)
    return path


def sharp_eye(g, c, w=.085, h=.115, slant=0.0, glow=GLOW, rim=None, slit=False):
    c = np.asarray(c, float)
    nrm = np.array([0., 0., 1.])
    up = np.array([np.sin(slant), np.cos(slant), 0.])
    right = np.array([np.cos(slant), -np.sin(slant), 0.])
    R = np.column_stack([right, up, nrm])
    g.add_blob(c - nrm * .05, (w * 1.25, h * 1.20, .06), obsidian, 20, 10, R=R,
               color_fn=lambda D: weather(np.asarray(D, float), obsidian, .3,
                                          darkc=CRIMSON_DK, contrast=.15, stain=.2))
    g.add_blob(c + nrm * .035, (w * .80, h * .92, .10), glow, 18, 9, R=R)
    if slit:
        g.add_blob(c + nrm * .125, (w * .16, h * .66, .030), obsidian, 12, 7, R=R)
    if rim is not None:
        bp = np.array([c + right * (-w * 1.5) + up * (h * .55) + nrm * .08,
                       c + right * 0 + up * (h * 1.1) + nrm * .12,
                       c + right * (w * 1.45) + up * (h * .70) + nrm * .08])
        g.add_tube(cr(bp, 4), np.array([.014, .026, .030, .022, .008]), rim, sides=8)


# ----------------------------------------------------------------- crown / mantle
def crown(g):
    main = [(0.50, 1.05), (1.10, 1.75), (1.85, 2.35), (2.65, 2.85),
            (3.45, 3.10), (3.95, 2.95), (3.60, 2.50), (4.05, 2.30),
            (3.55, 1.95), (3.90, 1.65), (3.35, 1.50), (2.95, 1.20),
            (2.35, 1.05), (1.75, .80), (1.15, .60), (0.62, .50)]
    front = [(0.45, .95), (1.00, 1.55), (1.70, 2.05), (2.45, 2.35),
             (3.05, 2.35), (2.80, 2.00), (3.10, 1.85), (2.65, 1.60),
             (2.80, 1.35), (2.25, 1.25), (1.85, .95), (1.30, .72),
             (.85, .52), (.55, .50)]
    lower = [(0.40, .55), (1.05, .72), (1.75, .62), (2.45, .35),
             (3.00, 0.0), (3.35, -.35), (2.95, -.25), (3.05, -.75),
             (2.60, -.45), (2.30, -1.00), (1.95, -.55), (1.60, -.85),
             (1.25, -.45), (.85, -.45), (.55, -.15)]
    for s in (1, -1):
        def mo(o):
            return [(x * s, y) for x, y in o]

        # lower ragged lobe (dark, recessed)
        poly_plate(g, mo(lower), z=-.46, depth=.16, bulge=.10, base=BONE_DK,
                   edge=BONE_STAIN, back=BONE_STAIN, darkc=CHITIN_DK,
                   seed=1.5 + .4 * s, shade=.40, stain=.56)
        # main spreading bone wing (the huge horizontal mantle)
        poly_plate(g, mo(main), z=-.72, depth=.26, bulge=.22, base=BONE_M,
                   edge=BONE_STAIN, back=BONE_DK, darkc=CHITIN_DK,
                   seed=2.4 + .5 * s, shade=.48, stain=.64)
        # front layer, smaller, overlaps the root
        poly_plate(g, mo(front), z=-.48, depth=.18, bulge=.16, base=BONE_M,
                   edge=BONE_DK, back=BONE_DK, darkc=CHITIN_DK,
                   seed=3.4 + .5 * s, shade=.44, stain=.60)
        # swept horn rooted deep in the mantle: thick flared root, curving
        # outward and back, with a spur that merges into the wing ridge
        horn_path(g, [(.16 * s, .80, -.40), (.22 * s, 1.22, -.50),
                      (.38 * s, 1.78, -.62), (.50 * s, 2.28, -.80),
                      (.44 * s, 2.72, -1.04)],
                  [.17, .145, .10, .052, .008], BONE_DK, BONE_M,
                  sides=18, per=8)
        horn_path(g, [(.20 * s, .78, -.43), (.52 * s, 1.12, -.40),
                      (.90 * s, 1.52, -.38), (1.20 * s, 1.86, -.38)],
                  [.12, .09, .055, .008], BONE_DK, BONE_HI,
                  sides=12, per=6)
        # root collar tying the horn base into the dark crown mass
        g.add_blob((.22 * s, .84, -.42), (.24, .22, .22), BONE_DK, 20, 10)
        # dark erosion pits on the wing surface
        for k, (px, py, rx, ry) in enumerate(((1.55, 1.42, .19, .09),
                                               (2.35, 2.02, .26, .11),
                                               (3.05, 2.42, .22, .10),
                                               (2.72, 1.38, .17, .08),
                                               (3.30, 1.72, .13, .07))):
            pit(g, s * px, py, -.505, rx, ry, seed=6.0 + k + .3 * s)
        # bony ridges sweeping along the mantle
        horn_path(g, [(.85 * s, 1.22, -.27), (1.65 * s, 1.65, -.33),
                      (2.55 * s, 2.12, -.40), (3.42 * s, 2.62, -.48)],
                  [.045, .038, .028, .010], BONE_STAIN, BONE_M, sides=10, per=5)
        horn_path(g, [(.95 * s, .95, -.26), (1.85 * s, 1.20, -.30),
                      (2.80 * s, 1.50, -.36), (3.62 * s, 1.85, -.42)],
                  [.038, .032, .024, .009], BONE_STAIN, BONE_COL, sides=9, per=5)
        # ragged spur blades under the main wing
        for px, py, ln in ((1.45, .25, .85), (2.10, -.05, 1.05), (2.75, -.20, .95)):
            horn_path(g, [(px * s, py + .35, -.44), (px * s * 1.10, py - ln * .45, -.52),
                          (px * s * 1.18, py - ln, -.60)],
                      [.10, .065, .010], BONE_DK, BONE_M, sides=9, per=4)
    # dark root mass behind the neck, mostly hidden by the mantle
    g.add_blob((0, .42, -.44), (1.05, .80, .42), CRIMSON_DK, 26, 12)
    g.add_blob((0, .55, -.38), (.72, .62, .32), CHITIN_DK, 22, 10)
    # two central hood fins rising straight up behind the skull
    for s in (1, -1):
        horn_path(g, [(.06 * s, .85, -.44), (.10 * s, 1.55, -.57),
                      (.14 * s, 2.25, -.70), (.16 * s, 2.85, -.76)],
                  [.09, .07, .045, .008], BONE_DK, BONE_M, sides=9, per=5)

# ----------------------------------------------------------------- mask / skull
def mask(g):
    # neck stalk (largely hidden by the collar)
    path = cr([(0, -.98, -.12), (0, -.60, -.10), (0, -.22, -.06), (0, .05, -.03)], 5)
    g.add_tube(path, np.array([.24, .28, .31, .34]), CHITIN, sides=18,
               color_fn=lambda tg: mixc(np.asarray(CHITIN_DK), np.asarray(CHITIN),
                                        (.5 + .5 * np.sin(tg * pi * 5)) * .7))
    # tall insect cranium
    secs = [(-.92, .06, .08, 0, .02), (-.70, .18, .18, 0, .02),
            (-.40, .31, .28, 0, .0), (-.06, .38, .33, 0, -.02),
            (.28, .40, .36, 0, -.03), (.60, .36, .34, 0, -.05),
            (.92, .30, .30, 0, -.07), (1.18, .24, .25, 0, -.08),
            (1.42, .15, .18, 0, -.10), (1.58, .03, .05, 0, -.12)]
    loft(g, secs, CRIMSON, seed=3.3, n=36, p=2.2, darkc=CRIMSON_DK,
         contrast=.36, stain=.42)
    # two cheek plates: angular, dark crimson with worn pale edges
    for s in (1, -1):
        out = [(s * .04, 1.32), (s * .20, 1.22), (s * .36, .94), (s * .44, .54),
               (s * .43, .12), (s * .35, -.25), (s * .22, -.53), (s * .08, -.68),
               (s * .04, -.45), (s * .10, -.10), (s * .12, .35), (s * .10, .85)]
        plate(g, out, z=.24, depth=.12, bulge=.10, base=CRIMSON_DK, edge=BONE_DK,
              back=CRIMSON_DK, darkc=CRIMSON_DK, seed=4.1 + .3 * s, n=64,
              holes=[(s * .28, .38, .08, .06, .3 * s)], shade=.30, stain=.38,
              jag=.04, jagf=9.0)
    # forehead plate
    plate(g, [(0, 1.58), (.11, 1.38), (.17, 1.10), (.12, .88), (0, .82),
              (-.12, .88), (-.17, 1.10), (-.11, 1.38)],
          z=.30, depth=.10, bulge=.08, base=CRIMSON_HI, edge=CRIMSON_DK,
          back=CRIMSON_DK, darkc=CRIMSON_DK, seed=4.6, n=48, shade=.30, stain=.40)
    # vertical sagittal crest fin (sharp single blade)
    poly_plate(g, [(0, 1.95), (.075, 1.78), (.13, 1.60), (.13, 1.38),
                   (0, 1.30), (-.13, 1.38), (-.13, 1.60), (-.075, 1.78)],
               z=-.12, depth=.10, bulge=.05, base=CRIMSON, edge=CRIMSON_HI,
               back=CRIMSON_DK, darkc=CRIMSON_DK, seed=5.1, shade=.34, stain=.46)
    # slim dark keel ridge from brow to lip (kept almost flush to the skull)
    hp = cr([(0, 1.52, .30), (0, 1.08, .34), (0, .58, .35),
             (0, .05, .34), (0, -.32, .30), (0, -.62, .24)], 4)
    g.add_tube(hp, np.linspace(.034, .008, len(hp)), CRIMSON_DK, sides=10,
               color_fn=lambda tg: mixc(np.asarray(CRIMSON_DK), np.asarray(BONE_DK),
                                        np.clip(tg * 1.4, 0, 1) * .7))
    # three cold eyes; center one higher and larger
    sharp_eye(g, (0, .64, .365), w=.085, h=.115)
    sharp_eye(g, (-.20, .36, .36), w=.070, h=.092, slant=.24)
    sharp_eye(g, (.20, .36, .36), w=.070, h=.092, slant=-.24)
    # nostrils
    for s in (1, -1):
        g.add_blob((s * .055, .02, .34), (.026, .050, .018), obsidian, 12, 7)
    # mouth cavity and fangs
    g.add_blob((0, -.50, .22), (.19, .15, .08), obsidian, 20, 10)
    xs = (-.18, -.11, -.04, .04, .11, .18)
    for i, x in enumerate(xs):
        ln = .07 + .10 * (abs(x) / .18) ** 1.3
        g.add_tube(cr([(x, -.42, .30), (x * .98, -.42 - ln * .5, .30),
                       (x * .92, -.42 - ln, .27)], 3),
                   np.array([.032, .022, .004]), BONE_M if i % 2 else BONE_DK,
                   sides=8)
    for i, x in enumerate((-.14, -.07, .07, .14)):
        ln = .06 + .04 * (abs(x) / .14)
        g.add_tube(cr([(x, -.63, .28), (x, -.63 + ln * .5, .30),
                       (x * .95, -.63 + ln, .31)], 3),
                   np.array([.028, .020, .004]), BONE_DK if i % 2 else BONE_M,
                   sides=8)
    # jaw plates and curving mandibles
    for s in (1, -1):
        out = [(s * .22, -.34), (s * .40, -.28), (s * .48, -.52),
               (s * .41, -.78), (s * .28, -.86), (s * .17, -.66)]
        plate(g, out, z=.22, depth=.10, bulge=.05, base=CRIMSON, edge=BONE_DK,
              back=CRIMSON_DK, darkc=CRIMSON_DK, seed=4.9, n=48, stain=.38)
        horn_path(g, [(s * .34, -.18, .22), (s * .44, -.46, .26),
                      (s * .36, -.72, .30), (s * .24, -.86, .28)],
                  [.065, .060, .038, .010], BONE_DK, BONE_M, sides=10, per=5)
    # chitin ridges wrapping the back of the cranium
    for s in (1, -1):
        horn_path(g, [(s * .28, .80, -.12), (s * .30, .30, -.18),
                      (s * .27, -.20, -.20)], [.06, .05, .012],
                  CRIMSON_DK, CRIMSON_HI, sides=8, per=4)


# ----------------------------------------------------------------- torso / warden
TORSO = [(1.62, .62, .55, 0, -.05), (1.36, 1.15, .72, 0, -.08),
         (1.02, 1.60, .80, 0, -.10), (.62, 1.86, .82, 0, -.12),
         (.10, 1.96, .84, 0, -.14), (-.45, 1.92, .82, 0, -.16),
         (-1.05, 1.74, .78, 0, -.18), (-1.65, 1.50, .72, 0, -.20),
         (-2.30, 1.28, .66, 0, -.22), (-2.95, 1.10, .60, 0, -.24),
         (-3.60, .94, .54, 0, -.26), (-4.25, .76, .46, 0, -.28),
         (-4.85, .54, .36, 0, -.30), (-5.25, .24, .18, 0, -.32)]


def body_front(y, x):
    ys = np.array([s[0] for s in TORSO])[::-1]
    rx = np.array([s[1] for s in TORSO])[::-1]
    rz = np.array([s[2] for s in TORSO])[::-1]
    cz = np.array([s[4] for s in TORSO])[::-1]
    r_x = np.interp(y, ys, rx)
    r_z = np.interp(y, ys, rz)
    c_z = np.interp(y, ys, cz)
    q = np.clip(1 - (x / np.maximum(r_x, 1e-4)) ** 2, 0, 1)
    return float(c_z + r_z * np.sqrt(q))


def gill(g, x, y, z):
    g.add_blob((x, y, z), (.19, .040, .026), GILL, 16, 8)
    plate(g, ellipse(x, y, .23, .060, 16), z=z - .030, depth=.025, bulge=.015,
          base=CHITIN_DK, edge=obsidian, back=CHITIN_DK, darkc=obsidian,
          seed=0.0, n=24, bevel=.012, stain=.1)


def warden(g):
    # dark teal chitin trunk with segment seams
    loft(g, TORSO, CHITIN, seed=7.2, n=40, p=2.5, darkc=CHITIN_DK,
         contrast=.30, stain=.34, bands=seam_band(5.2, .16))
    # shoulder root blobs (kept small so the pauldron plates read instead)
    for s in (1, -1):
        g.add_blob((s * 1.80, 1.00, -.08), (.50, .50, .50), CHITIN, 24, 12,
                   color_fn=lambda D, s=s: weather(D * 1.3 + s, CHITIN, 8.3, darkc=CHITIN_DK,
                                                   contrast=.25, stain=.32))
    # dark throat behind the core
    g.add_blob((0, -.10, .44), (1.02, 1.14, .30), obsidian, 30, 15,
               color_fn=lambda D: weather(D * .8, CHITIN_DK, 7.9, darkc=obsidian,
                                          contrast=.25, stain=.3))
    # Oryx-like bone cradle arcs framing the glowing core cavity
    for s in (1, -1):
        arc = cr([(s * 1.72, 1.05, .50), (s * 1.50, .80, .80), (s * 1.36, .35, 1.00),
                  (s * 1.28, -.20, 1.04), (s * 1.12, -.78, .92), (s * .78, -1.25, .74),
                  (s * .42, -1.52, .55)], 7)
        pc = np.column_stack([arc[:, 0], arc[:, 1], arc[:, 2]])
        g.add_tube(pc, np.linspace(.110, .030, len(pc)), BONE_COL, sides=12,
                   color_fn=lambda tg: mixc(np.asarray(BONE_DK), np.asarray(BONE_M),
                                            np.clip(.2 + tg * .9, 0, 1) * .8))
    # dark chitin pectoral plates
    for s in (1, -1):
        out = [(s * .62, 1.32), (s * 1.18, 1.58), (s * 1.72, 1.42),
               (s * 1.92, .95), (s * 1.86, .35), (s * 1.64, -.20),
               (s * 1.28, -.62), (s * .90, -.78), (s * .64, -.50),
               (s * .66, .05), (s * .72, .65)]
        plate(g, out, z=.50, depth=.16, bulge=.16, base=CHITIN, edge=BONE_DK,
              back=CHITIN_DK, darkc=CHITIN_DK, seed=8.1 + .3 * s, n=80,
              holes=[(s * 1.32, .75, .20, .09, .2 * s), (s * 1.36, -.14, .16, .08, 0)],
              shade=.32, stain=.34)
    # Oryx-style V collar: two sharp bone lapels from the shoulders
    # converging at the top of the core cavity, with the dark chest left open.
    for s in (1, -1):
        out = [(s * .12, 2.06), (s * .55, 2.02), (s * 1.12, 1.82),
               (s * 1.46, 1.44), (s * 1.30, 1.12), (s * .95, .92),
               (s * .55, .75), (s * .16, .62), (s * .07, .80),
               (s * .08, 1.35), (s * .10, 1.75)]
        poly_plate(g, out, z=.58, depth=.12, bulge=.09, base=BONE_COL, edge=BONE_DK,
                   back=BONE_DK, darkc=BONE_STAIN, seed=9.2 + .4 * s,
                   shade=.36, stain=.58)
        pit(g, s * 1.16, 1.30, .655, .15, .06, seed=9.9 + s)
        g.add_relief([(s * .30, 1.88, .70), (s * .62, 1.55, .74),
                      (s * .84, 1.22, .74), (s * .80, .92, .70)],
                     width=.05, height=.045, col=BONE_HI, trim=BONE_DK,
                     inlay=BONE_DK, n=24)
        # gorget scales behind the collar
        gout = [(s * .30, 2.18), (s * .55, 2.06), (s * .78, 1.82),
                (s * .52, 1.66), (s * .22, 1.74)]
        plate(g, gout, z=.25, depth=.12, bulge=.08, base=CHITIN_HI, edge=BONE_DK,
              back=CHITIN_DK, darkc=CHITIN_DK, seed=11.3, n=48, stain=.3)
    # slim sternum keel from the neck down to the top of the cavity
    horn_path(g, [(0, 2.02, .70), (0, 1.70, .74), (0, 1.35, .76),
                  (0, 1.00, .72), (0, .66, .62)],
              [.075, .075, .065, .050, .018], BONE_DK, BONE_M, sides=11, per=4)
    # Oryx-style segmented chitin abdomen: broad overlapping chevron plates
    for j in range(6):
        y = -1.36 - j * .74
        w = 1.26 - .11 * j
        h = .72
        zz = body_front(y, w * .5) + .10
        out = [(0, y + h * .55), (w * .55, y + h * .34), (w, y + h * .06),
               (w * .86, y - h * .28), (w * .42, y - h * .44), (0, y - h * .40),
               (-w * .42, y - h * .44), (-w * .86, y - h * .28), (-w, y + h * .06),
               (-w * .55, y + h * .34)]
        poly_plate(g, out, z=zz, depth=.10, bulge=.09, base=CHITIN_HI, edge=BONE_DK,
                   back=CHITIN_DK, darkc=CHITIN_DK, seed=12.0 + j * .7,
                   shade=.30, stain=.34)
        horn_path(g, [(0, y + .44, zz + .12), (0, y + .12, zz + .22),
                      (0, y - .32, zz + .18)],
                  [.050, .062, .016], CHITIN_DK, BONE_DK, sides=9, per=3)
    # glowing green gill slits showing in the gaps between the belly plates
    for s in (1, -1):
        for j in range(5):
            y = -1.70 - j * .74
            x = s * (1.00 - .075 * j)
            z = body_front(y, x) + .10
            gill(g, x, y, z)
    # torn back robe (3 strips)
    def strip(xoff, w, ytop, ybot, ztop, zbot, seed, n=18, m=22):
        u = np.linspace(-1, 1, n)
        v = np.linspace(0, 1, m)
        U, V = np.meshgrid(u, v, indexing='ij')
        rag = .62 + .38 * np.abs(np.sin(u * 5.1 + seed * 2.3 + np.sin(u * 11 + seed))) ** .7
        Y = ytop + (ybot - ytop) * V * (.55 + .45 * rag)[:, None]
        X = xoff + w * U * (.78 + .22 * V)
        Z = ztop + (zbot - ztop) * V + .09 * np.sin(U * 3.1 + V * 5 + seed) - .22 * U * U
        Pg = np.stack([X, Y, Z], axis=2)
        C = weather(Pg, WINE_DK, seed, darkc=obsidian, contrast=.30, stain=.42)
        fold = (.5 + .5 * np.sin(U * 5.2 + seed)) * .35 * V
        C = mixc(C, np.asarray(TATTER, float), fold)
        g.add_sheet(Pg, C, thick=.035, flip=False)
    strip(0.0, 1.20, 1.48, -5.95, -.88, -1.22, .7)
    strip(-.95, .72, 1.22, -5.25, -.82, -1.08, 2.9)
    strip(.95, .72, 1.22, -5.25, -.82, -1.08, 4.3)


# ----------------------------------------------------------------- arm
def band_col(base, hi, dk, freq=5.0, amp=.55):
    def cf(tg):
        c = mixc(np.asarray(base, float), np.asarray(hi, float),
                 np.clip(.5 + .5 * np.sin(tg * pi * freq), 0, 1) * amp)
        d = np.clip(1 - np.abs(np.sin(tg * pi * (freq + .6))) / .14, 0, 1)
        return mixc(c, np.asarray(dk, float), d * .8)
    return cf


def arm(g):
    # two overlapping weathered-bone shells over the shoulder
    def pcol(D):
        dimg = np.asarray(D, float)
        return weather(dimg * 1.7 + .3, BONE_M, 21.0, darkc=BONE_STAIN,
                       contrast=.30, stain=.42)

    add_cap(g, (.10, .35, .0), (1.06, .82, 1.00), BONE_M, edge=BONE_DK,
            u=(-2.05, 2.05), v=(.10, 1.30), n=46, m=14, color_fn=pcol,
            rim_lo=True, rim_hi=True, rim_r=.055)
    add_cap(g, (.16, .02, -.02), (.97, .46, .93), BONE_DK, edge=BONE_STAIN,
            u=(-1.75, 1.75), v=(.55, 1.55), n=40, m=12,
            color_fn=lambda D: weather(np.asarray(D, float) * 1.7, BONE_DK, 22.3,
                                       darkc=CHITIN_DK, contrast=.25, stain=.34),
            rim_lo=True, rim_hi=True, rim_r=.05)
    # dark chitin under-shell
    add_cap(g, (.06, .10, 0), (.90, .62, .88), CHITIN, edge=CHITIN_DK,
            u=(-2.35, 2.35), v=(.45, 1.55), n=36, m=10,
            color_fn=lambda D: weather(np.asarray(D, float) * 1.4, CHITIN, 9.7,
                                       darkc=CHITIN_DK, contrast=.28, stain=.34),
            rim_lo=True, rim_hi=False, rim_r=.04)
    # ragged ivory shoulder plate breaking the silhouette (Oryx's layered pauldrons)
    pa = [(-.88, .80), (-.58, 1.26), (-.12, 1.62), (.48, 1.78), (.98, 1.54),
          (1.24, 1.10), (1.06, .70), (.74, .84), (.50, .56), (.12, .72),
          (-.30, .58)]
    poly_plate(g, pa, z=.40, depth=.16, bulge=.14, base=BONE_M, edge=BONE_DK,
               back=BONE_DK, darkc=BONE_STAIN, seed=25.1, shade=.36, stain=.52)
    pit(g, .30, 1.22, .505, .15, .06, seed=25.5)
    pit(g, .72, 1.05, .505, .11, .05, seed=25.8)
    # a few short horns on the pauldron crest
    horn_path(g, [(.02, .98, -.10), (.04, 1.38, -.30), (.08, 1.74, -.48)],
              [.11, .075, .012], BONE_DK, BONE_M, sides=10, per=5)
    horn_path(g, [(.46, .88, -.14), (.72, 1.22, -.34), (.92, 1.52, -.52)],
              [.09, .060, .010], BONE_DK, BONE_M, sides=9, per=5)
    horn_path(g, [(-.36, .84, -.12), (-.58, 1.12, -.36), (-.72, 1.34, -.52)],
              [.08, .05, .009], BONE_DK, BONE_DK, sides=9, per=4)
    # upper arm
    path = cr([(.02, .0, .0), (.10, -.45, .0), (.12, -.95, .0),
               (.06, -1.45, .0), (0, -1.84, .0)], 5)
    g.add_tube(path, np.array([.42, .46, .40, .34, .30]), CHITIN, sides=22,
               color_fn=band_col(CHITIN, CHITIN_HI, CHITIN_DK, 4.4, .55))
    # outer arm plate on the front
    out = [(-.26, -.15), (.34, -.18), (.44, -.55), (.36, -1.05),
           (.10, -1.30), (-.20, -1.15), (-.34, -.65)]
    plate(g, out, z=.28, depth=.12, bulge=.10, base=CHITIN_HI, edge=BONE_DK,
          back=CHITIN_DK, darkc=CHITIN_DK, seed=23.0, n=56,
          holes=[(.10, -.55, .10, .06, 0)], stain=.30)
    # bone osteoderm strips along the outer arm
    for j, (xc, yc, ln) in enumerate(((.40, -.40, .34), (.42, -.95, .30),
                                      (.34, -1.42, .26))):
        p = cr([(xc, yc, .00), (xc + .10, yc - ln * .4, .04),
                (xc + .06, yc - ln, .06)], 4)
        g.add_tube(p, np.linspace(.07, .015, len(p)), BONE_DK, sides=9,
                   color_fn=lambda tg: mixc(np.asarray(BONE_DK), np.asarray(BONE_M),
                                            np.clip(tg * 1.8, 0, 1)))
    # elbow joint and swept spur
    g.add_blob((0, -1.84, 0), (.36, .32, .36), obsidian, 22, 12,
               color_fn=lambda D: weather(D * .9, obsidian, 24.0, darkc=CHITIN_DK,
                                          contrast=.25, stain=.3))
    horn_path(g, [(0, -1.72, -.22), (-.02, -2.04, -.56), (-.04, -2.38, -.72)],
              [.11, .075, .018], BONE_DK, BONE_DK, sides=10, per=5)


# ----------------------------------------------------------------- gauntlet / forearm
def gauntlet(g):
    path = cr([(0, .10, 0), (.04, -.30, 0), (.05, -.85, 0), (0, -1.42, 0)], 5)
    g.add_tube(path, np.array([.30, .36, .30, .24]), CHITIN, sides=20,
               color_fn=band_col(CHITIN, CHITIN_HI, CHITIN_DK, 4.0, .5))
    # elbow guard plate
    plate(g, [(-.30, .28), (.20, .34), (.42, .05), (.30, -.30),
              (-.15, -.38), (-.38, -.05)],
          z=.12, depth=.14, bulge=.14, base=BONE_M, edge=BONE_DK, back=BONE_DK,
          darkc=BONE_STAIN, seed=24.0, n=56, holes=[(.05, .02, .10, .07, 0)],
          stain=.42)
    # front forearm plate with a long vent
    plate(g, [(-.22, -.35), (.26, -.38), (.34, -.72), (.28, -1.10),
              (.06, -1.32), (-.20, -1.16), (-.30, -.80)],
          z=.27, depth=.12, bulge=.11, base=BONE_M, edge=BONE_DK, back=BONE_DK,
          darkc=BONE_STAIN, seed=25.0, n=60,
          holes=[(-.02, -.75, .09, .16, 0)], stain=.44)
    # bone ridges on the back of the forearm
    horn_path(g, [(0, -.25, -.30), (.02, -.55, -.56), (.02, -.95, -.64)],
              [.10, .07, .015], BONE_DK, BONE_DK, sides=10, per=5)
    horn_path(g, [(.06, -.72, -.30), (.04, -.95, -.62), (.0, -1.20, -.72)],
              [.085, .055, .012], BONE_DK, BONE_M, sides=9, per=4)
    # wrist cuff
    g.add_loop((0, -1.36, 0), (0, -1, 0), (1, 0, 0), .25, .25, .065, CHITIN_DK,
               n=32, sides=9,
               color_fn=lambda tg: mixc(np.asarray(CHITIN_DK), np.asarray(BONE_DK),
                                        (.5 + .5 * np.sin(tg * pi * 8)) * .5))


# ----------------------------------------------------------------- palm / digits / claws
def palm(g):
    secs = [(.10, .26, .22, 0, 0), (-.08, .42, .30, 0, 0),
            (-.36, .52, .34, 0, 0), (-.66, .50, .32, 0, 0),
            (-.84, .40, .26, 0, -.02)]
    loft(g, secs, CHITIN, seed=26.0, n=24, p=3.0, darkc=CHITIN_DK,
         contrast=.24, stain=.30)
    # back-of-hand plate and knuckle guards
    plate(g, [(-.38, .05), (.36, .02), (.48, -.35), (.40, -.55),
              (-.40, -.58), (-.50, -.30)],
          z=.33, depth=.08, bulge=.06, base=CHITIN_HI, edge=BONE_DK,
          back=CHITIN_DK, darkc=CHITIN_DK, seed=27.0, n=44, stain=.30)
    for x in (-.36, -.12, .12, .36):
        g.add_blob((x, -.74, .22), (.105, .13, .10), BONE_DK, 16, 8,
                   color_fn=lambda D: weather(D * .8, BONE_M, 27.6 + x, darkc=BONE_STAIN,
                                              contrast=.22, stain=.35))
    g.add_blob((-.50, -.08, .10), (.16, .22, .16), CHITIN_HI, 18, 10)


def digits(g):
    for k, x in enumerate((-.36, -.12, .12, .36)):
        path = cr([(x, .08, .08), (x * 1.04, -.12, .12), (x * 1.10, -.40, .18)], 4)
        g.add_tube(path, np.array([.105, .100, .090]), CHITIN_HI, sides=12,
                   color_fn=lambda tg, k=k: mixc(np.asarray(CHITIN_HI), np.asarray(CHITIN_DK),
                                                 (.5 + .5 * np.sin(tg * pi * 4 + k)) * .55))
        g.add_loop((x * 1.04, -.14, .115), (0, -1, 0), (1, 0, 0), .105, .100,
                   .028, BONE_DK, n=20, sides=7)
    path = cr([(-.50, .05, .14), (-.60, -.12, .24), (-.66, -.34, .30)], 4)
    g.add_tube(path, np.array([.100, .095, .085]), CHITIN_HI, sides=12,
               color_fn=lambda tg: mixc(np.asarray(CHITIN_HI), np.asarray(CHITIN_DK),
                                        (np.sin(tg * pi * 3)) * .35))


def claws(g):
    def talon(x, zs, scale=1.0, thumb=False, side=1.0):
        y0 = .12
        if not thumb:
            ctrl = [(x, y0, zs), (x * 1.06, y0 - .26 * scale, zs + .16),
                    (x * 1.12, y0 - .54 * scale, zs + .26),
                    (x * 1.10, y0 - .80 * scale, zs + .22)]
        else:
            ctrl = [(x, y0, zs), (x - .18, y0 - .26 * scale, zs + .16),
                    (x - .26, y0 - .54 * scale, zs + .22),
                    (x - .24, y0 - .80 * scale, zs + .18)]
        rad = np.array([.10, .088, .052, .004]) * scale
        def cf(tg):
            return mixc(np.asarray(CHITIN_HI), np.asarray(BONE_M),
                        np.clip((tg - .22) / .58, 0, 1))
        g.add_tube(cr(ctrl, 5), rad, BONE_M, sides=12, color_fn=cf)
    for x in (-.40, -.135, .135, .40):
        talon(x, .12 + .03 * abs(x), 1.0)
    talon(-.66, .30, 1.08, thumb=True)


# ----------------------------------------------------------------- membrane wing (fan)
def fan(g):
    fingers = [
        [(.10, .10, -.05), (.36, 1.10, -.34), (.62, 2.20, -.60), (.80, 3.42, -.66)],
        [(.10, .10, -.05), (.55, 2.00, -.32), (1.05, 4.20, -.52), (1.35, 5.75, -.54),
         (1.55, 6.95, -.48)],
        [(.10, .10, -.05), (.75, 2.10, -.32), (1.50, 4.30, -.50), (2.25, 6.25, -.46),
         (2.78, 8.00, -.38)],
        [(.10, .10, -.05), (1.05, 1.90, -.26), (2.25, 3.95, -.40), (3.35, 5.80, -.32),
         (4.15, 7.10, -.22)],
        [(.10, .10, -.05), (1.40, 1.60, -.20), (2.95, 3.25, -.28), (4.45, 4.55, -.14),
         (5.35, 5.20, -.02)],
    ]

    def sample(ctrl, n=44):
        p = cr(ctrl, 10)
        t = np.linspace(0, 1, len(p))
        tt = np.linspace(0, 1, n)
        return np.column_stack([np.interp(tt, t, p[:, k]) for k in range(3)])

    sp = [sample(f, n=22) for f in fingers]
    # bony wing fingers
    for idx, f in enumerate(fingers):
        path = cr(f, 10)
        rad = np.linspace(.155, .012, len(path)) * (1.0 + .04 * idx)
        def cf(tg, idx=idx):
            return mixc(np.asarray(WINE_DK), np.asarray(LEATHER_HI),
                        np.clip(.3 + .7 * np.sin(tg * pi * 1.2), 0, 1))
        g.add_tube(path, rad, LEATHER, sides=10, color_fn=cf)
        # joint knuckles
        for j, p in enumerate(f):
            if j == 0:
                continue
            g.add_blob(p, (.085, .085, .085), LEATHER_HI, 12, 6)
    # trailing membrane panels between fingers
    u = np.linspace(0, 1, 22)
    v = np.linspace(0, 1, 36)
    U, V = np.meshgrid(u, v, indexing='ij')
    tear_pts = []
    for idx in range(len(fingers) - 1):
        A, B = sp[idx], sp[idx + 1]
        P = A[:, None, :] * (1 - U)[..., None] + B[:, None, :] * U[..., None]
        sag = 1.25 * np.sin(pi * U) * V ** 1.8
        P[..., 1] -= sag
        P[..., 2] -= .30 * np.sin(pi * U) * V
        C = weather(P, LEATHER, seed=31.0 + idx * .9, darkc=WINE_DK,
                    contrast=.34, stain=.40)
        lift = (np.clip(V - .30, 0, 1) * .55
                * (.5 + .5 * np.sin(U * 6.0 + V * 3.0 + idx * 1.7)))
        C = mixc(C, np.asarray(LEATHER_HI, float), lift)
        noise = (np.sin(U * 13.0 + idx * 2.1 + V * 3.0) *
                 np.sin(V * 11.0 - U * 4.0 + idx) +
                 .40 * np.sin(U * 25.0 + V * 17.0 + idx * 2.7))
        mask = ~((noise > .50) & (V > .34) & (V < .92) & (U > .10) & (U < .90))
        g.add_sheet(P, C, thick=.045, flip=False, mask=mask)
        # ragged hanging tatters at the outer edge of the membrane
        for k, uu in enumerate((.28, .55, .80)):
            iu = int(uu * (len(u) - 1))
            root = P[iu, -1].copy()
            tear_pts.append((root, .55 + .50 * np.sin(idx * 2.3 + k * 1.1) ** 2 + .25 * np.sin(uu * 3.0 + idx)))
    for q, (root, ln) in enumerate(tear_pts):
        uu = np.linspace(-1, 1, 5)
        vv = np.linspace(0, 1, 12)
        U2, V2 = np.meshgrid(uu, vv, indexing='ij')
        w = .17 * (1 - V2) * (.65 + .35 * np.sin(U2 * 1.4 + q * 1.7)) + .01
        X = root[0] + U2 * w + .10 * np.sin(V2 * 4 + q) * V2
        Y = root[1] - V2 * ln + .06 * np.sin(U2 + q * .7) * V2
        Z = root[2] - .12 * V2 + .05 * np.sin(U2 * 2 + V2 * 3 + q)
        Pg = np.stack([X, Y, Z], axis=2)
        Cc = weather(Pg, TATTER, seed=40.0 + q * .8, darkc=obsidian,
                     contrast=.32, stain=.40)
        g.add_sheet(Pg, Cc, thick=.030, flip=False)
    # root bunch covering the bone convergence
    g.add_blob((.12, .22, -.04), (.34, .46, .32), WINE_DK, 22, 12,
               color_fn=lambda D: weather(np.asarray(D, float) * .6, LEATHER, 49.0,
                                          darkc=WINE_DK, contrast=.30, stain=.40))
    # short root spikes
    for j, a in enumerate((.55, .95, 1.35, 1.75)):
        d = np.array([np.cos(a), np.sin(a) * 1.6, -.35])
        g.add_tube(cr([(.12, .22, -.05), (.12 + d[0] * .35, .22 + d[1] * .5, -.30),
                       (.12 + d[0] * .60, .22 + d[1] * .95, -.55)], 3),
                   np.array([.07, .045, .010]), BONE_DK, sides=8)


# ----------------------------------------------------------------- greatsword (Willbreaker)
def bone_band_cf(tg):
    c = mixc(np.asarray(LEATHER, float), np.asarray(BONE_M, float),
             np.clip(.5 + .5 * np.sin(tg * pi * 3), 0, 1))
    band = np.clip(1 - np.abs(np.sin(tg * pi * 8)) / .14, 0, 1)
    return mixc(c, np.asarray(BONE_DK, float), band * .8)


def willbreaker(g):
    # grip with wrapped leather and worn brass collars
    path = cr([(0, 1.10, 0), (0, .70, 0), (0, .10, 0), (0, -.70, 0),
               (0, -1.00, 0)], 6)
    def gcf(tg):
        c = mixc(np.asarray(LEATHER), np.asarray(WINE_DK),
                 np.clip(.5 + .5 * np.sin(tg * pi * 26), 0, 1))
        band = np.clip(1 - np.abs(np.sin(tg * pi * 7)) / .12, 0, 1)
        return mixc(c, np.asarray(BONE_DK), band * .8)
    g.add_tube(path, np.array([.135, .125, .12, .12, .135]), LEATHER, sides=14,
               color_fn=gcf)
    # pommel: obsidian knot with ivory prongs
    g.add_blob((0, 1.16, 0), (.20, .18, .20), obsidian, 20, 10,
               color_fn=lambda D: weather(np.asarray(D, float) * .5, obsidian, 51.0,
                                          darkc=CHITIN_DK, contrast=.25, stain=.3))
    for j in range(4):
        a = j * pi / 2 + .4
        horn_path(g, [(.12 * np.cos(a), 1.20, .12 * np.sin(a)),
                      (.26 * np.cos(a), 1.42, .26 * np.sin(a)),
                      (.30 * np.cos(a), 1.62, .30 * np.sin(a))],
                  [.065, .04, .008], BONE_DK, BONE_M, sides=8, per=4)
    # crossguard
    hp = cr([(-.92, -.86, .02), (-.55, -1.02, 0), (0, -1.10, 0),
             (.55, -1.02, 0), (.92, -.86, .02)], 6)
    g.add_tube(hp, np.array([.10, .13, .15, .13, .10]), BONE_DK, sides=12,
               color_fn=bone_band_cf)
    for s in (1, -1):
        horn_path(g, [(s * .66, -.94, .0), (s * .95, -1.12, -.02),
                      (s * 1.18, -1.42, -.06)], [.10, .065, .010],
                  BONE_DK, BONE_M, sides=10, per=5)
        horn_path(g, [(s * .30, -1.02, .05), (s * .42, -.60, .08),
                      (s * .38, -.30, .06)], [.06, .04, .008],
                  BONE_DK, BONE_M, sides=8, per=4)
    # blade
    blade = [(.36, -1.16), (.52, -1.60), (.45, -2.02), (.70, -2.22),
             (.52, -2.52), (.76, -2.96), (.58, -3.24), (.80, -3.48),
             (.52, -3.88), (.64, -4.24), (.38, -4.80), (.18, -5.42),
             (0.0, -5.62), (-.20, -5.30), (-.32, -4.88), (-.56, -4.58),
             (-.38, -4.18), (-.64, -3.92), (-.44, -3.48), (-.68, -3.22),
             (-.46, -2.82), (-.64, -2.52), (-.43, -2.12), (-.60, -1.82),
             (-.42, -1.48), (-.36, -1.16)]
    plate(g, blade, z=-.02, depth=.20, bulge=.12, base=BLADE, edge=EDGE,
          back=CHITIN_DK, darkc=CHITIN_DK, seed=53.0, n=120,
          holes=[(.04, -2.65, .05, .16, 0), (-.02, -4.10, .04, .14, 0),
                 (.12, -1.95, .05, .12, .1), (-.10, -3.6, .04, .10, -.1)],
          shade=.30, stain=.34)

    # raised central spine + fuller
    g.add_tube(cr([(0, -1.10, .00), (0, -2.2, .00), (0, -3.4, .00),
                   (0, -4.8, .00), (0, -5.55, .00)], 4),
               np.linspace(.115, .028, 17), BLADE_HI, sides=10,
               color_fn=lambda tg: mixc(np.asarray(BLADE), np.asarray(BLADE_HI),
                                        (.5 + .5 * np.sin(tg * pi * 6)) * .7))
    for s in (1, -1):
        g.add_relief([(s * .28, -1.40, .06), (s * .30, -2.3, .06),
                      (s * .26, -3.3, .06), (s * .18, -4.3, .06),
                      (s * .06, -5.0, .06)], z=.0, width=.055, height=.05,
                     col=BLADE_HI, trim=BONE_DK, inlay=BONE_HI, n=30,
                     tf=None)
    # a torn banner near the grip
    u = np.linspace(0, 1, 12)
    v = np.linspace(-1, 1, 5)
    U, V = np.meshgrid(u, v, indexing='ij')
    Pg = np.stack([.70 + .06 * np.sin(U * 5) + V * .09 * (1 - .4 * U),
                   -.55 - 1.30 * U, -.14 + np.sin(U * 7 + V * 2) * .07], axis=2)
    Cb = weather(Pg, WINE_DK, 55.0, darkc=obsidian, contrast=.3, stain=.4)
    g.add_sheet(Pg, Cb, thick=.035, flip=False)


# ----------------------------------------------------------------- heart
def heart(g):
    u = np.linspace(0, 2 * pi, 48, endpoint=False)
    v = np.linspace(-pi / 2, pi / 2, 33)
    U, V = np.meshgrid(u, v, indexing='ij')
    dirs = np.stack([np.cos(V) * np.cos(U), np.sin(V), np.cos(V) * np.sin(U)], axis=2)
    # fused, slightly faceted seed core
    lobes = (1 + .055 * np.sin(3 * U + V * 2.0)
             + .035 * np.cos(5 * V - 2 * U) + .02 * np.sin(7 * U + 4 * V))
    Pg = dirs * lobes[..., None] * .62
    hot = np.clip(.5 + .5 * np.sin(U * 3.0 + V * 4.0), 0, 1)
    C = mixc(np.asarray(ember, float), np.asarray(deep, float), hot * .55)
    C = mixc(C, np.asarray(ember, float), (np.clip(.7 + .3 * np.sin(V * 6 - U), 0, 1)) * .3)
    g.add_grid(Pg, C, cu=True, auto=True)


# ----------------------------------------------------------------- ribbed maw (Orrery)
def orrery(g):
    # dark chitin ring
    g.add_loop((0, 0, 0), (0, 0, 1), (0, 1, 0), 1.02, 1.02, .16, CHITIN_DK,
               n=56, sides=12,
               color_fn=lambda tg: mixc(np.asarray(CHITIN_DK), np.asarray(CHITIN_HI),
                                        (.5 + .5 * np.sin(tg * pi * 14)) * .6))
    # broken bone segments around the rim
    for i in range(7):
        a0 = i * 2 * pi / 7 + .06
        span = 2 * pi / 7 - .24
        path = arc_path((0, 0, .03), (0, 0, 1), (0, 1, 0), 1.17, 1.17, a0, span, 16)
        g.add_tube(path, np.linspace(.09, .055, len(path)), BONE_DK, sides=10)
    # inward fangs, some broken away
    for i in range(12):
        if i in (5, 9):
            continue
        a = 2 * pi * i / 12 + .13
        long = (i % 2 == 0)
        r1 = .70 if long else .82
        pts = [(1.14 * np.cos(a), 1.14 * np.sin(a), -.06),
               (0.98 * np.cos(a + .04), 0.98 * np.sin(a + .04), .06),
               ((r1 + .12) * np.cos(a + .07), (r1 + .12) * np.sin(a + .07), .10),
               (r1 * np.cos(a + .10), r1 * np.sin(a + .10), .14)]
        p = cr(pts, 4)
        rad = np.linspace(.11, .012, len(p)) * (1.0 if long else .82)
        g.add_tube(p, rad, BONE_M, sides=10,
                   color_fn=lambda tg: mixc(np.asarray(CHITIN_DK), np.asarray(BONE_M),
                                            np.clip(tg * 1.3, 0, 1)))
    # broken outer spurs
    for i, (a0, ln) in enumerate(((.35, 1.62), (1.55, 1.48), (2.9, 1.66),
                                  (4.05, 1.40), (5.35, 1.58))):
        pts = [(1.10 * np.cos(a0), 1.10 * np.sin(a0), -.02),
               (1.28 * np.cos(a0 + .05), 1.28 * np.sin(a0 + .05), -.05),
               (ln * np.cos(a0 + .11), ln * np.sin(a0 + .11), -.09)]
        p = cr(pts, 4)
        g.add_tube(p, np.linspace(.085, .010, len(p)), BONE_DK, sides=9,
                   color_fn=lambda tg: mixc(np.asarray(BONE_DK), np.asarray(BONE_M),
                                            np.clip(tg * 1.7, 0, 1)))
    # small lamp runes on the ring
    for i in range(10):
        a = 2 * pi * i / 10 + .31
        if i in (3, 7):
            continue
        g.add_blob((1.02 * np.cos(a), 1.02 * np.sin(a), .17),
                   (.065, .040, .030), GLOW, 12, 6)


# ----------------------------------------------------------------- chains
def chain(g, length):
    a = .15
    b = .36
    r = .045
    y0 = -.42 + b + r
    y1 = length - .42 - b - r
    n = int(np.maximum(4, int(round((y1 - y0) / .6)) + 1))
    sp = (y1 - y0) / (n - 1)
    ph = np.linspace(0, 2 * pi, 40, endpoint=False)
    for k in range(n):
        cy = y0 + k * sp
        if k % 2 == 0:
            path = np.stack([a * np.cos(ph), cy + b * np.sin(ph), np.zeros_like(ph)], axis=1)
            nrm = np.array([0, 0, 1.])
        else:
            path = np.stack([np.zeros_like(ph), cy + b * np.sin(ph), a * np.cos(ph)], axis=1)
            nrm = np.array([1., 0, 0])
        linkcol = (.20, .23, .25) if k % 2 == 0 else (.13, .16, .18)
        def cf(tg, linkcol=linkcol):
            c = np.empty(tg.shape + (3,))
            c[:] = linkcol
            c[(np.abs(tg - .25) < .06) | (np.abs(tg - .75) < .06)] = (.34, .31, .25)
            return c
        g.add_closed_ring(path, r, linkcol, nrm, n=40, sides=8, color_fn=cf)


# ----------------------------------------------------------------- apply
def apply(module_globals):
    module_globals['crown'] = crown
    module_globals['mask'] = mask
    module_globals['warden'] = warden
    module_globals['arm'] = arm
    module_globals['gauntlet'] = gauntlet
    module_globals['palm'] = palm
    module_globals['digits'] = digits
    module_globals['claws'] = claws
    module_globals['fan'] = fan
    module_globals['willbreaker'] = willbreaker
    module_globals['heart'] = heart
    module_globals['orrery'] = orrery
    module_globals['chain'] = chain
