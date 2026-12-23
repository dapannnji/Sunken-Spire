"""Bake the boss high-poly detail into a shared texture atlas + per-shape UV streams.

Run:  blender -b -P Tools/BossBake.py            (all pieces)
      blender -b -P Tools/BossBake.py -- Mask     (debug one piece, skips incomplete save)

Outputs
  Tools/T_Boss_D.tga   albedo (bone/chitin micro detail + cavity dirt, sRGB)
  Tools/T_Boss_N.tga   tangent normal (DirectX / UE green-down, linear)
  Tools/T_Boss_M.tga   R=AO  G=roughness  B=metal
  Tools/T_Boss_E.tga   emissive (eyes / gills, sRGB)
  Content/Spire/<Shape>.buv   two float32 per vertex (u, 1-v) in .spm vertex order
"""
import sys
import math
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector, kdtree

ROOT = Path(__file__).resolve().parent.parent
SPM = ROOT / "Content" / "Spire"
TOOLS = ROOT / "Tools"
LOGS = ROOT / "BuildLogs"

PIECES = ["Warden", "Mask", "Crown", "Arm0", "Arm1", "Gauntlet", "Palm",
          "Digits", "Claws", "Fan", "Willbreaker"]

# atlas regions in Blender UV space (u right, v up)
REGIONS = {
    "Warden":      (0.00, 0.00, 0.55, 0.55),
    "Crown":       (0.55, 0.00, 1.00, 0.40),
    "Mask":        (0.55, 0.40, 0.80, 0.65),
    "Arm0":        (0.80, 0.40, 1.00, 0.65),
    "Arm1":        (0.55, 0.65, 0.80, 0.90),
    "Fan":         (0.80, 0.65, 1.00, 0.90),
    "Gauntlet":    (0.55, 0.90, 0.70, 1.00),
    "Palm":        (0.70, 0.90, 0.82, 1.00),
    "Digits":      (0.82, 0.90, 0.91, 1.00),
    "Claws":       (0.91, 0.90, 1.00, 1.00),
    "Willbreaker": (0.00, 0.55, 0.55, 0.75),
}

RES = 2048
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = None
for i, a in enumerate(argv):
    if a == "--only" and i + 1 < len(argv):
        ONLY = argv[i + 1].split(",")
    if a == "--res" and i + 1 < len(argv):
        RES = int(argv[i + 1])
ACTIVE = [p for p in PIECES if (ONLY is None or p in ONLY)]


def load_spm(name):
    a = np.fromfile(SPM / (name + ".spm"), dtype="<f4")
    assert a.size % 27 == 0, (name, a.size)
    t = a.reshape(-1, 3, 9)
    return (t[:, :, :3].astype(np.float64), t[:, :, 3:6].astype(np.float64),
            t[:, :, 6:9].astype(np.float64))


def new_image(name, srgb, base=(0.0, 0.0, 0.0, 1.0)):
    img = bpy.data.images.new(name, RES, RES, alpha=True, float_buffer=False,
                              is_data=not srgb)
    img.generated_color = base
    px = np.empty(RES * RES * 4, np.float32)
    px[:] = np.tile(np.asarray(base, np.float32), RES * RES)
    img.pixels.foreach_set(px)
    img.update()
    return img


# ---------------------------------------------------------------- materials
def emit_material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    tgt = nt.nodes.new("ShaderNodeTexImage")
    nt.nodes.active = tgt
    return mat, nt, em, tgt


def make_pass_materials(imgs):
    mats = {}
    # albedo
    mat, nt, em, tgt = emit_material("Bake_D")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    nt.links.new(attr.outputs["Color"], em.inputs["Color"])
    tgt.image = imgs["D"]
    mats["D"] = (mat, tgt)
    # AO (bake type AO writes to the active image node)
    mat, nt, em, tgt = emit_material("Bake_A")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    nt.links.new(attr.outputs["Color"], em.inputs["Color"])
    tgt.image = imgs["A"]
    mats["A"] = (mat, tgt)
    # roughness (emission, grayscale)
    mat, nt, em, tgt = emit_material("Bake_R")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Rough"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.32
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Min"].default_value = -0.16
    mr.inputs["To Max"].default_value = 0.16
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.use_clamp = True
    nt.links.new(attr.outputs["Fac"], add.inputs[0])
    nt.links.new(mr.outputs["Result"], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(add.outputs["Value"], comb.inputs[k])
    nt.links.new(comb.outputs["Color"], em.inputs["Color"])
    tgt.image = imgs["R"]
    mats["R"] = (mat, tgt)
    # emissive
    mat, nt, em, tgt = emit_material("Bake_E")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    eattr = nt.nodes.new("ShaderNodeAttribute")
    eattr.attribute_name = "Emit"
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(eattr.outputs["Fac"], comb.inputs[k])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(attr.outputs["Color"], mix.inputs[6])
    nt.links.new(comb.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], em.inputs["Color"])
    tgt.image = imgs["E"]
    mats["E"] = (mat, tgt)
    # normal bake target material
    mat, nt, em, tgt = emit_material("Bake_N")
    em.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1.0)
    tgt.image = imgs["N"]
    mats["N"] = (mat, tgt)
    return mats


# ---------------------------------------------------------------- mesh build
def make_low(name, pos, nor, col):
    """pos/nor/col: (ntri, 3, 3). Returns (object, welded mesh, kdtree of verts)."""
    soup = pos.reshape(-1, 3)
    ntri = pos.shape[0]
    bm = bmesh.new()
    bverts = [bm.verts.new(tuple(p)) for p in soup]
    bm.verts.ensure_lookup_table()
    faces = []
    for t in range(ntri):
        try:
            faces.append(bm.faces.new((bverts[t * 3], bverts[t * 3 + 1], bverts[t * 3 + 2])))
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.update()
    for p in me.polygons:
        p.use_smooth = True

    # vertex colours are already linear (source rgb squared)
    lin = np.clip(col.reshape(-1, 3), 0.0, 1.0) ** 2
    tall = lin.reshape(ntri, 3, 3)
    # weld: nearest welded vertex for every soup vertex
    kd = kdtree.KDTree(len(me.vertices))
    for i, v in enumerate(me.vertices):
        kd.insert(v.co, i)
    kd.balance()

    def key_of(pts):
        return tuple(sorted(kd.find(Vector(p))[1] for p in pts))

    # per welded vertex attributes averaged over all soup corners mapping to it
    nv = len(me.vertices)
    acc_col = np.zeros((nv, 3))
    acc_n = np.zeros((nv, 3))
    acc_emit = np.zeros(nv)
    acc_rough = np.zeros(nv)
    cnt = np.zeros(nv)
    tri_emit = (col[:, :, 1] > 0.86) & (col[:, :, 0] < 0.55)
    tri_emit = tri_emit & (col[:, :, 2] > 0.20)
    for t in range(ntri):
        for k in range(3):
            idx = kd.find(Vector(soup[t * 3 + k]))[1]
            c = lin[t * 3 + k]
            acc_col[idx] += c
            acc_n[idx] += nor[t, k]
            acc_emit[idx] += 1.0 if tri_emit[t, k] else 0.0
            mx = float(c.max())
            if mx < 0.09:
                rg = 0.30
            elif c[0] > 0.25 and abs(c[0] - c[1]) < 0.08:
                rg = 0.62
            elif c[2] > c[0] * 1.4:
                rg = 0.48
            else:
                rg = 0.52
            acc_rough[idx] += rg
            cnt[idx] += 1
    cnt = np.maximum(cnt, 1)
    me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT")
    ca = me.color_attributes["Col"]
    ca.data.foreach_set("color", np.column_stack(
        [acc_col / cnt[:, None], np.ones(nv)]).astype(np.float32).ravel())
    me.attributes.new(name="Emit", type="FLOAT", domain="POINT")
    me.attributes["Emit"].data.foreach_set(
        "value", (acc_emit / cnt).astype(np.float32))
    me.attributes.new(name="Rough", type="FLOAT", domain="POINT")
    me.attributes["Rough"].data.foreach_set(
        "value", np.clip(acc_rough / cnt, 0.2, 0.85).astype(np.float32))

    # custom split normals from the source data (closest source normal per loop)
    try:
        # collect source normals per welded vertex
        lists = [[] for _ in range(nv)]
        for t in range(ntri):
            for k in range(3):
                idx = kd.find(Vector(soup[t * 3 + k]))[1]
                lists[idx].append(nor[t, k])
        normals = []
        for poly in me.polygons:
            pn = np.asarray(poly.normal)
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                cand = lists[vi]
                if cand:
                    best = max(cand, key=lambda n: float(np.dot(n, pn)))
                    normals.append(Vector(best).normalized())
                else:
                    normals.append(Vector(pn))
        me.normals_split_custom_set(normals)
    except Exception as exc:  # fall back to smooth shading
        print("custom normals failed", name, exc)

    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    return obj, me, kd


def smart_uv(obj, region):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.004,
                             area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    me = obj.data
    uv = me.uv_layers.active.data
    x0, y0, x1, y1 = region
    pad = 0.025
    w = x1 - x0
    h = y1 - y0
    arr = np.empty(len(uv) * 2, np.float32)
    uv.foreach_get("uv", arr)
    arr = arr.reshape(-1, 2)
    arr[:, 0] = x0 + pad * w + (arr[:, 0] * (1 - 2 * pad)) * w
    arr[:, 1] = y0 + pad * h + (arr[:, 1] * (1 - 2 * pad)) * h
    uv.foreach_set("uv", arr.astype(np.float32).ravel())
    me.update()


def make_high(low, name):
    high = low.copy()
    high.data = low.data.copy()
    high.name = "hi_" + name
    bpy.context.collection.objects.link(high)
    me = high.data
    # drop custom normals for the high copy (displaced smooth surface)
    for a in list(me.attributes):
        if a.name == "custom_normal":
            me.attributes.remove(a)
    for p in me.polygons:
        p.use_smooth = True
    ntri = max(1, len(me.polygons))
    levels = int(min(4, max(1, round(math.log(max(1.0, 90000.0 / ntri)) / math.log(4.0)))))
    sub = high.modifiers.new("Sub", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = levels
    sub.render_levels = levels
    # surface scale from bounding box
    xs = np.array([v.co.x for v in me.vertices])
    ys = np.array([v.co.y for v in me.vertices])
    zs = np.array([v.co.z for v in me.vertices])
    size = float(max(np.ptp(xs), np.ptp(ys), np.ptp(zs)))
    for n, (nscale, strength) in enumerate(((0.16, 0.0010), (0.045, 0.0004), (0.014, 0.00015))):
        tex = bpy.data.textures.new(f"bx_{name}_{n}", "CLOUDS")
        tex.noise_scale = max(0.015, nscale * size)
        tex.noise_depth = 2
        tex.noise_type = "SOFT_NOISE"
        tex.contrast = 1.4
        disp = high.modifiers.new(f"Disp{n}", "DISPLACE")
        disp.texture = tex
        disp.texture_coords = "LOCAL"
        disp.strength = strength * size * 4.0
        disp.mid_level = 0.5
    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True)
    bpy.context.view_layer.objects.active = high
    for m in list(high.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    me = high.data
    print(f"  high {name}: {len(me.polygons)} faces (levels {levels}, size {size:.2f})")
    return high, size


def hide_all(except_objs):
    for o in bpy.context.scene.objects:
        o.hide_render = o not in except_objs
        o.hide_viewport = False


def bake_pass(obj, mat, tgt, image, kind, samples, high=None, cage=0.05):
    hide_all([obj] + ([high] if high else []))
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    if high is not None:
        high.data.materials.clear()
        high.data.materials.append(mat)
    nt = mat.node_tree
    nt.nodes.active = tgt
    tgt.image = image
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = max(2, RES // 340)
    scene.render.bake.use_clear = False
    bpy.ops.object.select_all(action="DESELECT")
    if high is not None:
        high.select_set(True)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        scene.render.bake.use_selected_to_active = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.bake(type="NORMAL", use_selected_to_active=True,
                            cage_extrusion=cage, max_ray_distance=cage * 4.0,
                            margin=scene.render.bake.margin, use_clear=False)
    else:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        scene.render.bake.use_selected_to_active = False
        bpy.ops.object.bake(type=kind, margin=scene.render.bake.margin, use_clear=False)
        scene.render.bake.use_selected_to_active = False


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "Standard"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Strength"].default_value = 0.0

    imgs = {
        "D": new_image("BakeD", True, (0.0, 0.0, 0.0, 1.0)),
        "A": new_image("BakeA", False, (1.0, 1.0, 1.0, 1.0)),
        "R": new_image("BakeR", False, (0.5, 0.5, 0.5, 1.0)),
        "E": new_image("BakeE", True, (0.0, 0.0, 0.0, 1.0)),
        "N": new_image("BakeN", False, (0.5, 0.5, 1.0, 1.0)),
    }
    mats = make_pass_materials(imgs)

    records = {}
    for name in ACTIVE:
        print("== bake", name)
        pos, nor, col = load_spm(name)
        low, me, kd = make_low(name, pos, nor, col)
        smart_uv(low, REGIONS[name])
        high, size = make_high(low, name)
        cage = max(0.01, size * 0.007)
        # EMIT passes (low only)
        bake_pass(low, mats["D"][0], mats["D"][1], imgs["D"], "EMIT", 4)
        print("  D done")
        bake_pass(low, mats["R"][0], mats["R"][1], imgs["R"], "EMIT", 2)
        print("  R done")
        bake_pass(low, mats["E"][0], mats["E"][1], imgs["E"], "EMIT", 2)
        print("  E done")
        bake_pass(low, mats["A"][0], mats["A"][1], imgs["A"], "AO", 8)
        print("  A done")
        bake_pass(low, mats["N"][0], mats["N"][1], imgs["N"], "EMIT", 1,
                  high=high, cage=cage)
        print("  N done")

        # export uv stream from the low mesh (u, 1-v)
        uv_of_loop = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv_of_loop)
        uv_of_loop = uv_of_loop.reshape(-1, 2)
        poly_by_key = {}
        for poly in me.polygons:
            key = tuple(sorted(me.loops[li].vertex_index for li in poly.loop_indices))
            poly_by_key.setdefault(key, poly)
        soup_pos = pos.reshape(-1, 3)
        widx = np.array([kd.find(Vector(p))[1] for p in soup_pos], np.int64)
        out = np.zeros((len(soup_pos), 2), np.float32)
        missing = 0
        for t in range(pos.shape[0]):
            key = tuple(sorted(int(widx[t * 3 + k]) for k in range(3)))
            poly = poly_by_key.get(key)
            if poly is None:
                missing += 1
                continue
            loop_map = {}
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                loop_map.setdefault(vi, li)
            for k in range(3):
                vi = int(widx[t * 3 + k])
                li = loop_map.get(vi)
                if li is None:
                    missing += 1
                    continue
                out[t * 3 + k] = (uv_of_loop[li, 0], 1.0 - uv_of_loop[li, 1])
        print(f"  uv export: {len(out)} verts, {missing} missing")
        if ONLY is None:
            out.tofile(SPM / (name + ".buv"))
        records[name] = {"missing": missing, "verts": int(len(out))}
        # remove high for this piece to keep memory flat
        bpy.data.objects.remove(high, do_unlink=True)
        bpy.data.objects.remove(low, do_unlink=True)

    print("COMPOSITE START", flush=True)
    # ---------------- composite and save textures
    def pixels(img):
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(RES, RES, 4)

    D = pixels(imgs["D"])[:, :, :3].copy()
    print("D pixels", flush=True)
    A = pixels(imgs["A"])[:, :, 0].copy()
    print("A pixels", flush=True)
    R = pixels(imgs["R"])[:, :, 0].copy()
    E = pixels(imgs["E"])[:, :, :3].copy()
    N = pixels(imgs["N"]).copy()
    print("pixels read", flush=True)
    for k in ("D", "A", "R", "E", "N"):
        bpy.data.images.remove(imgs[k])

    def save_img(img, path, fmt):
        img.file_format = fmt
        img.filepath_raw = str(path)
        img.save()
        print("wrote", path.name, flush=True)

    # albedo: AO cavity dirt in linear space
    ao = np.clip(A, 0.0, 1.0)
    dout = np.empty((RES, RES, 4), np.float32)
    dout[:, :, :3] = D * (0.62 + 0.38 * ao)[:, :, None]
    dout[:, :, 3] = 1.0
    img = bpy.data.images.new("OutD", RES, RES, alpha=False, is_data=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(dout.ravel())
    img.update()

    # roughness / metal pack
    mout = np.empty((RES, RES, 4), np.float32)
    mout[:, :, 0] = ao
    mout[:, :, 1] = np.clip(R, 0.0, 1.0)
    mout[:, :, 2] = 0.0
    mout[:, :, 3] = 1.0
    imgM = bpy.data.images.new("OutM", RES, RES, alpha=False, is_data=True)
    imgM.pixels.foreach_set(mout.ravel())
    imgM.update()

    # emissive
    eout = np.empty((RES, RES, 4), np.float32)
    eout[:, :, :3] = E
    eout[:, :, 3] = 1.0
    imgE = bpy.data.images.new("OutE", RES, RES, alpha=False, is_data=False)
    imgE.colorspace_settings.name = "sRGB"
    imgE.pixels.foreach_set(eout.ravel())
    imgE.update()

    # normal: DirectX (green down)
    nout = np.ones((RES, RES, 4), np.float32)
    nout[:, :, 0] = N[:, :, 0]
    nout[:, :, 1] = 1.0 - N[:, :, 1]
    nout[:, :, 2] = N[:, :, 2]
    imgN = bpy.data.images.new("OutN", RES, RES, alpha=False, is_data=True)
    imgN.pixels.foreach_set(nout.ravel())
    imgN.update()

    if ONLY is not None:
        save_img(img, LOGS / "boss-atlas-D.png", "PNG")
        save_img(imgE, LOGS / "boss-atlas-E.png", "PNG")
        save_img(imgN, LOGS / "boss-atlas-N.png", "PNG")
        print("partial run: previews in BuildLogs/boss-atlas-*.png")
    else:
        save_img(img, TOOLS / "T_Boss_D.tga", "TARGA")
        save_img(imgM, TOOLS / "T_Boss_M.tga", "TARGA")
        save_img(imgE, TOOLS / "T_Boss_E.tga", "TARGA")
        save_img(imgN, TOOLS / "T_Boss_N.tga", "TARGA")
        save_img(img, LOGS / "boss-atlas-D.png", "PNG")
        save_img(imgN, LOGS / "boss-atlas-N.png", "PNG")
        print("saved textures", RES)


main()
