"""Quick offline preview of the final boss, composed with the runtime pose math.
Run: blender -b -P Tools/PreviewBoss.py -- [outdir]
"""
import sys, math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
SPIRE = ROOT / 'Content' / 'Spire'
OUT = Path(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else ROOT / 'BuildLogs'
OUT.mkdir(parents=True, exist_ok=True)

K = 7.56
HEART = np.array([0.0, 21.4, 104.0])

def norm(v):
    v = np.asarray(v, float)
    return v / max(1e-12, np.linalg.norm(v))

class Joint:
    def __init__(self, p, side=(1, 0, 0), up=(0, 1, 0), front=(0, 0, 1)):
        self.p = np.asarray(p, float)
        self.side = np.asarray(side, float)
        self.up = np.asarray(up, float)
        self.front = np.asarray(front, float)
    def rot(self, a):
        a = np.asarray(a, float)
        return self.side * a[0] + self.up * a[1] + self.front * a[2]
    def point(self, a):
        return self.p + self.rot(a)
    def child(self, anchor, angles):
        a = math.cos(angles[0]); b = math.sin(angles[0])
        c = math.cos(angles[1]); d = math.sin(angles[1])
        e = math.cos(angles[2]); f = math.sin(angles[2])
        return Joint(self.point(anchor),
                     self.rot([c * e + d * b * f, a * f, d * e - c * b * f]),
                     self.rot([d * b * e - c * f, a * e, -d * f - c * b * e]),
                     self.rot([-d * a, b, c * a]))
    def angles(self):
        return [math.atan2(self.front[1], math.hypot(self.front[0], self.front[2])),
                math.atan2(-self.front[0], self.front[2]),
                math.atan2(self.side[1], self.up[1])]

def solve_arm(shoulder, s, k, pitch, roll, curl, lift, sweep, release, clock):
    root = Joint(shoulder)
    delay = math.sin(clock * 1.38 + s)
    grip = max(0.0, min(1.0, .19 + .12 * delay + .72 * lift + .52 * sweep - .38 * release))
    a = {}
    a['upper'] = root.child((0, 0, 0), (pitch, 0, roll))
    swivel = a['upper'].child((0, -1.83 * k, 0), (0, 0, -roll))
    a['lower'] = swivel.child((0, 0, 0), (curl - pitch, -s * (.12 + .10 * sweep), s * (.17 + .06 * delay)))
    a['palm'] = a['lower'].child((0, -1.48 * k, 0), (-.06 - .18 * lift + .18 * release, s * (.12 * delay - .23 * sweep), s * .14 * delay))
    a['base'] = a['palm'].child((0, -.62 * k, 0), (.17 + .62 * grip, 0, s * .055))
    a['tips'] = a['base'].child((0, -.432 * k, 0), (.19 + 1.15 * grip, 0, 0))
    return a

def boss_pieces():
    t = 0.0
    heart = HEART
    pieces = []   # (name, shape, pos(x right,y up,z away), scale(3), rot(3 Euler engine)) ; scales are engine P.scale
    at = heart + np.array([0, .1, .98]) * K
    breath = math.sin(t * 1.23)
    release = 0.0; recoil = 0.0; call = 0.0; slam = 0.0; collapse = 0.0; breakWave = 0.0
    pieces.append(('Warden', 'Warden', at, (K, K, K), (-.18 * release + .32 * collapse, .04 * math.sin(t * .74), .12 * collapse)))
    nod = .12 + .044 * math.sin(t * 1.23 - .4) + .14 * slam - .28 * release + .52 * 0 + .57 * collapse
    neck = at + np.array([0, 2.04 + .055 * breath - .16 * slam, -.07 - .31 * slam + .4 * release]) * K
    headYaw = .048 * math.sin(t * .67)
    headRoll = .055 * math.sin(t * .84) + .26 * release
    pieces.append(('Mask', 'Mask', neck, (K, K, K), (nod, headYaw, headRoll)))
    pieces.append(('Crown', 'Crown', neck + np.array([0, .02, -.08]) * K, (K, K, K), (nod, headYaw, headRoll)))
    pieces.append(('Orrery', 'Orrery', heart + np.array([0, 0, 1.9]), (K * (1 + .065 * breath),) * 3, (0, 0, 0)))
    for i in range(2):
        s = 1.0 if i else -1.0
        shoulder = at + np.array([2.09 * s, .72 + .16 * math.sin(t * 1.23 + s), 0.0]) * K
        roll = s * (.56 + .105 * math.sin(t * 1.42 + s))
        pitch = -.39 + .08 * breath
        curl = -1.08 - .19 * math.sin(t * 1.4 + s - .7)
        pose = solve_arm(shoulder, s, K, pitch, roll, curl, 0.0, 0.0, 0.0, t)
        pieces.append(('Arm', 'ArmR' if i else 'ArmL', shoulder, (K, K, K), pose['upper'].angles()))
        pieces.append(('Gauntlet', 'Gauntlet', pose['lower'].p, (s * K, K, K), pose['lower'].angles()))
        pieces.append(('Palm', 'Palm', pose['palm'].p, (s * K, K, K), pose['palm'].angles()))
        pieces.append(('Digits', 'Digits', pose['base'].p, (s * K, K, K), pose['base'].angles()))
        pieces.append(('Claws', 'Claws', pose['tips'].p, (s * K, K, K), pose['tips'].angles()))
        if i == 1:
            pieces.append(('Willbreaker', 'Willbreaker', pose['tips'].point((0, -.22 * K, .05 * K)), (K * .78,) * 3, (3.30, 0.0, .22)))
        wing = .48 + .54 + .041 * math.sin(t * .92 + s * .24)
        pieces.append(('Fan', 'Fan', at + np.array([2.13 * s, 1.18, 1.35]) * K, (s * K * wing, K * wing, K), (0.0, 0.0, 0.0)))
        pieces.append(('Chain', 'Chain%d' % i, at + np.array([(i - 1) * 2.25, .9, .4]) * K, (K, K, K), (0.0, 0.0, -(i - 1) * .85)))
    for i in range(5):
        s = float(i - 2)
        q = at + np.array([s * 2.35, 1.55 + .2 * (2 - abs(s)) + .07 * math.sin(t * .9 + i), .95 + .18 * abs(s)]) * K
        pieces.append(('Blades', 'Willbreaker', q, (K * .36,) * 3, (3.25 + .05 * math.sin(t * .8 + i), 0.0, s * .5)))
    pieces.append(('Heart', 'Heart', heart, (K * .94,) * 3, (0.0, t, 0.0)))
    pieces.append(('Ring', 'Ring', heart, (K * 1.2,) * 3, (0.0, 0.0, 0.0)))
    return pieces

def ue_axes(rot):
    # runtime feeds radians through FRotator(R.x*57.29578, -R.y*57.29578, -R.z*57.29578)
    P, Y, R = rot[0], -rot[1], -rot[2]
    ax = (math.cos(P) * math.cos(Y), math.cos(P) * math.sin(Y), math.sin(P))
    ay = (math.sin(R) * math.sin(P) * math.cos(Y) - math.cos(R) * math.sin(Y),
          math.sin(R) * math.sin(P) * math.sin(Y) + math.cos(R) * math.cos(Y),
          -math.sin(R) * math.cos(P))
    az = (-math.cos(R) * math.sin(P) * math.cos(Y) - math.sin(R) * math.sin(Y),
          -math.cos(R) * math.sin(P) * math.sin(Y) + math.sin(R) * math.cos(Y),
          math.cos(R) * math.cos(P))
    return np.array([ax, ay, az])

_loaded = {}
def load_shape(name):
    if name in _loaded:
        return _loaded[name]
    path = SPIRE / (name + '.spm')
    if not path.exists():
        return None
    a = np.fromfile(path, '<f4').reshape(-1, 3, 9).astype(float)
    pos = a[:, :, :3].reshape(-1, 3)
    nrm = a[:, :, 3:6].reshape(-1, 3)
    col = a[:, :, 6:9].reshape(-1, 3)
    faces = [(i, i + 1, i + 2) for i in range(0, len(pos), 3)]
    _loaded[name] = (pos, nrm, col, faces)
    return _loaded[name]

def make_mat():
    mat = bpy.data.materials.new('BossPreview')
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes; links = nt.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    attr = nodes.new('ShaderNodeAttribute'); attr.attribute_name = 'Col'
    sep = nodes.new('ShaderNodeSeparateColor')
    links.new(attr.outputs['Color'], sep.inputs[0])
    cols = []
    emis = []
    for i in range(3):
        m = nodes.new('ShaderNodeMath'); m.operation = 'POWER'; m.inputs[1].default_value = 2.0
        links.new(sep.outputs[i], m.inputs[0]); cols.append(m.outputs[0])
        e = nodes.new('ShaderNodeMath'); e.operation = 'MAXIMUM'; e.inputs[1].default_value = 0.0
        links.new(sep.outputs[i], e.inputs[0])
        h = nodes.new('ShaderNodeMath'); h.operation = 'SUBTRACT'; h.inputs[1].default_value = 1.0
        links.new(sep.outputs[i], h.inputs[0])
        k = nodes.new('ShaderNodeMath'); k.operation = 'MAXIMUM'; k.inputs[1].default_value = 0.0
        links.new(h.outputs[0], k.inputs[0]); emis.append(k.outputs[0])
    c1 = nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        links.new(cols[i], c1.inputs[i])
    c2 = nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        links.new(emis[i], c2.inputs[i])
    links.new(c1.outputs[0], bsdf.inputs['Base Color'])
    links.new(c2.outputs[0], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 2.5
    bsdf.inputs['Metallic'].default_value = .35
    bsdf.inputs['Roughness'].default_value = .38
    links.new(bsdf.outputs[0], out.inputs[0])
    return mat

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def add_piece(mat, shape, pos, scale, rot, name, tint=None):
    loaded = load_shape(shape)
    if loaded is None:
        return
    posv, nrm, col, faces = loaded
    if tint is not None:
        col = col * np.array(tint)[None, :]
    # engine local axes: X = -z_F (away), Y = x_F (right), Z = y_F (up)
    ue = np.column_stack([-posv[:, 2], posv[:, 0], posv[:, 1]]) * np.array([scale[2], scale[0], scale[1]])
    R = ue_axes(rot)
    world_ue = ue @ R + np.array([pos[2], pos[0], pos[1]])
    # Blender world: X = right = UE Y, Y = away = UE X, Z = up = UE Z
    bw = np.column_stack([world_ue[:, 1], world_ue[:, 0], world_ue[:, 2]])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(bw.tolist(), [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = True
    attr = mesh.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='POINT')
    flat = np.column_stack([col, np.ones(len(col))]).astype('f').ravel()
    attr.data.foreach_set('color', flat)
    # transform normals into blender space (for smooth shading)
    ue_n = np.column_stack([-nrm[:, 2], nrm[:, 0], nrm[:, 1]])
    sw = np.array([scale[2], scale[0], scale[1]])
    inv = np.where(np.abs(sw) > 1e-6, 1.0 / sw, 0.0)
    nw = (ue_n * inv) @ R
    bn = np.column_stack([nw[:, 1], nw[:, 0], nw[:, 2]])
    bn = bn / np.maximum(1e-12, np.linalg.norm(bn, axis=1, keepdims=True))
    try:
        mesh.normals_split_custom_set_from_vertices(bn.tolist())
    except Exception as e:
        print('normals fallback', name, e)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)

def setup_render(cam_pos, look_at, lens=26.0, res=(1600, 1000)):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new('Cam'); cam_data.lens = lens
    cam = bpy.data.objects.new('Cam', cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = Vector(cam_pos)
    d = Vector(look_at) - Vector(cam_pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    world = bpy.data.worlds.new('World'); scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.025, 0.05, 0.085, 1)
    bg.inputs[1].default_value = 1.0
    # key sun
    sd = bpy.data.lights.new('Key', 'SUN'); sd.energy = 4.0
    so = bpy.data.objects.new('Key', sd); bpy.context.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), math.radians(0), math.radians(35))
    # rim area light
    ad = bpy.data.lights.new('Rim', 'AREA'); ad.energy = 60000.0; ad.size = 18.0
    ad.color = (0.55, 0.8, 1.0)
    ao = bpy.data.objects.new('Rim', ad); bpy.context.collection.objects.link(ao)
    ao.location = (-22, 72, 44)
    ao.rotation_euler = (Vector((0, 104, 24)) - Vector(ao.location)).to_track_quat('-Z', 'Y').to_euler()
    # moon disk backdrop
    bpy.ops.mesh.primitive_uv_sphere_add(radius=26, location=(0, 240, 105))
    moon = bpy.context.object
    mm = bpy.data.materials.new('Moon'); mm.use_nodes = True
    mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.008, 0.012, 0.02, 1)
    mm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0
    moon.data.materials.append(mm)
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.film_transparent = False
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    if 'BLENDER_EEVEE_NEXT' in engines: scene.render.engine = 'BLENDER_EEVEE_NEXT'
    elif 'BLENDER_EEVEE' in engines: scene.render.engine = 'BLENDER_EEVEE'
    else: scene.render.engine = 'CYCLES'
    if scene.render.engine == 'CYCLES':
        scene.cycles.samples = 16
    scene.view_settings.view_transform = 'Filmic' if 'Filmic' in [v.name for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else scene.view_settings.view_transform
    return cam

def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print('rendered', path)

def main():
    clear_scene()
    mat = make_mat()
    for nm, shape, pos, scale, rot in boss_pieces():
        tint = (1.6, .32, .12) if shape in ('Heart', 'Orrery') else None
        add_piece(mat, shape, pos, scale, rot, nm + '_' + shape, tint=tint)
    def shoot(tag, eye, target, lens):
        # engine coordinates (x right, y up, z away) -> blender (x, z, y)
        cpos = (eye[0], eye[2], eye[1])
        lk = (target[0], target[2], target[1])
        cam = setup_render(cpos, lk, lens)
        bpy.context.scene.render.image_settings.file_format = 'PNG'
        render(OUT / ('boss-preview-' + tag + '.png'))
        bpy.context.scene.camera = None
        # remove camera and lights added by setup_render for the next shot
        for ob in list(bpy.context.collection.objects):
            if ob.type in ('LIGHT', 'CAMERA') or ob.name == 'Sphere' or ob.name.startswith('Sphere'):
                bpy.data.objects.remove(ob, do_unlink=True)
    shoot('full', (5, 10, 20), (0, 34, 100), 20.0)
    shoot('threequarter', (56, 20, 55), (0, 32, 100), 30.0)
    shoot('head', (-8, 42, 76), (0, 43, 114), 30.0)
    shoot('arms', (-36, 24, 80), (0, 24, 112), 30.0)

main()
