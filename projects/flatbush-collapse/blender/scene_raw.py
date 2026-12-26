# Blender stage, part 1: render setup, toon materials, ink outlines, geometry helpers.
# The 3D world is built from simple shapes in three.js Y-up coordinates (under ROOT) so the camera plan from the browser
# drops straight in. Characters stay 2D cards; everything else is real 3D.
# Run (after build.py):  blender -b -P scene.py -- --data data --out frames --frames 0-449 [--engine EEVEE|CYCLES|WORKBENCH] [--scale 1.0] [--samples 16] [--resume]
#              demo:     blender -b -P scene.py -- --demo --out demo        (no browser export needed: renders 3 stills of the example set)
import bpy, bmesh, json, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
DATA = os.path.abspath(arg('--data', 'out')); OUT = os.path.abspath(arg('--out', 'frames'))
ENGINE = arg('--engine', 'EEVEE'); SCALE = float(arg('--scale', '1')); SAMPLES = int(arg('--samples', '16'))
spec = arg('--frames', '0-449'); FR = []
for part in spec.split(','):
    if '-' in part: a, b = map(int, part.split('-')); FR += list(range(a, b + 1))
    else: FR.append(int(part))
RESUME = '--resume' in argv
INKX = float(arg('--ink', '2.6'))
os.makedirs(OUT, exist_ok=True)
DEMO = '--demo' in argv
FRAMES = [] if DEMO else json.load(open(os.path.join(DATA, 'frames.json')))
ASPECT = arg('--aspect', '9:16')   # 9:16 Shorts or 16:9 longform

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = (int(1080 * SCALE), int(1920 * SCALE)) if ASPECT == '9:16' else (int(1920 * SCALE), int(1080 * SCALE))
S.render.fps = 30
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0.45
if ENGINE == 'WORKBENCH':   # fast motion proxy for the QA gate only
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.color_type = 'TEXTURE'
    S.display.render_aa = 'OFF'
elif ENGINE == 'CYCLES':
    S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
    try:
        pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'CUDA'; pref.get_devices()
        for d in pref.devices: d.use = True
        S.cycles.device = 'GPU' if any(d.type != 'CPU' for d in pref.devices) else 'CPU'
    except Exception: S.cycles.device = 'CPU'
else:
    # Blender 4.2-4.5 calls EEVEE 'BLENDER_EEVEE_NEXT'; 4.1 and 5.x call it 'BLENDER_EEVEE'
    _engines = [e.identifier for e in S.render.bl_rna.properties['engine'].enum_items]
    S.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in _engines else 'BLENDER_EEVEE'
    ee = S.eevee
    # EEVEE ray tracing on macOS/Metal tints the whole frame red with speckle noise; default it off there.  --rt on|off overrides.
    RT = arg('--rt', 'off' if sys.platform == 'darwin' else 'on') == 'on'
    for k, v in [('taa_render_samples', SAMPLES), ('use_shadows', True), ('use_raytracing', RT), ('shadow_ray_count', 2), ('shadow_step_count', 6), ('use_gtao', True)]:
        try: setattr(ee, k, v)
        except Exception: pass
    try: ee.ray_tracing_options.resolution_scale = '2'
    except Exception: pass

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)   # sRGB -> linear

# ---------------- world light ----------------
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True
bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = hexc('#c9b8b0'); bg.inputs[1].default_value = 0.5

# ---------------- materials ----------------
MATS = {}
def mat_toon(col, rough=0.62, spec=0.18, emit=None, emit_s=0.0):
    key = ('t', col, rough, spec, emit, emit_s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = emit_s
    MATS[key] = m; return m
def mat_emit(col, s=3.0):
    key = ('e', col, s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('e_' + col); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = s
    nt.links.new(e.outputs[0], o.inputs[0]); MATS[key] = m; return m
IMGS = {}
def img(path):
    if path not in IMGS: IMGS[path] = bpy.data.images.load(path, check_existing=True)
    return IMGS[path]
def mat_tex(name, rep=(1, 1), alpha=False, unlit=False, rough=0.62):
    key = ('x', name, rep, alpha, unlit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('x_' + name); m.use_nodes = True; nt = m.node_tree
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p): return mat_toon('#d9a32e' if name == 'coin' else '#8fbf6a' if name == 'bill' else '#e9e1d2')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(p)
    if rep != (1, 1):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if unlit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.12
    if alpha:
        nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    MATS[key] = m; return m
def mat_fade(col, emit=False):
    m = bpy.data.materials.new('f_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = 0.8
    if emit: b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = 1.2
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
def set_alpha(m, a): m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = max(0.0, min(1.0, a))
# ink outline (inverted hull): dark where the hull faces away from us, invisible where it faces us
INK = bpy.data.materials.new('ink'); INK.use_nodes = True; nt = INK.node_tree; nt.nodes.clear()
_o = nt.nodes.new('ShaderNodeOutputMaterial'); _e = nt.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value = hexc('#1c1410'); _e.inputs[1].default_value = 1.0
_t = nt.nodes.new('ShaderNodeBsdfTransparent'); _g = nt.nodes.new('ShaderNodeNewGeometry'); _mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(_g.outputs['Backfacing'], _mx.inputs[0]); nt.links.new(_e.outputs[0], _mx.inputs[1]); nt.links.new(_t.outputs[0], _mx.inputs[2]); nt.links.new(_mx.outputs[0], _o.inputs[0])
try: INK.surface_render_method = 'DITHERED'
except Exception: pass
INK.use_backface_culling = False
try: INK.use_backface_culling_shadow = True
except Exception: pass

# ---------------- geometry (built in three.js Y-up coordinates under a root rotated +90 deg on X) ----------------
ROOT = bpy.data.objects.new('ROOT', None); S.collection.objects.link(ROOT); ROOT.rotation_euler = (math.pi / 2, 0, 0)
def grp(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); S.collection.objects.link(e); e.parent = parent or ROOT; e.rotation_mode = 'ZYX'; e.location = loc; e.rotation_euler = rot; return e
def bm_rotx(bm, ang): bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, 'X'))
def g_box(w, h, d):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); return bm
def g_cyl(rt, rb, h, seg=20, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=rb, radius2=rt, depth=h, calc_uvs=True); bm_rotx(bm, -math.pi / 2); return bm
def g_sphere(r, u=16, v=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r, calc_uvs=True); return bm
def g_plane(w, h):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = c
    return bm
def g_circle(r, seg=48):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); c = bm.verts.new((0, 0, 0)); ring = [bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)) for a in [i / seg * 2 * math.pi for i in range(seg)]]
    for i in range(seg):
        f = bm.faces.new([c, ring[i], ring[(i + 1) % seg]])
        for l in f.loops: x, y, _ = l.vert.co; l[uv].uv = (0.5 + x / (2 * r), 0.5 + y / (2 * r))
    return bm
def g_ring(ri, ro, seg=32):
    bm = bmesh.new(); A = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ri, math.sin(i / seg * 2 * math.pi) * ri, 0)) for i in range(seg)]
    B = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ro, math.sin(i / seg * 2 * math.pi) * ro, 0)) for i in range(seg)]
    for i in range(seg): bm.faces.new([A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]])
    return bm
def g_torus(R, r, tseg=32, rseg=8, arc=2 * math.pi):
    bm = bmesh.new(); closed = arc >= 2 * math.pi - 1e-6; n = tseg if closed else tseg + 1; rows = []
    for i in range(n):
        a = i / tseg * arc; row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi; row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(tseg if closed else tseg):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(rseg): bm.faces.new([A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]])
    return bm
def g_cone(r, h, seg=12, open_end=False):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=not open_end, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h); bm_rotx(bm, -math.pi / 2); return bm
def g_octa(r):
    bm = bmesh.new(); P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]; v = [bm.verts.new(p) for p in P]
    for a, b, c in [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]: bm.faces.new([v[a], v[b], v[c]])
    return bm
def g_tube(pts, r, seg=8):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        rings.append([bm.verts.new(p + (n1 * math.cos(j / seg * 6.283) + n2 * math.sin(j / seg * 6.283)) * r) for j in range(seg)])
    for i in range(len(rings) - 1):
        for j in range(seg): bm.faces.new([rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]])
    return bm
MESHES = {}
def obj(name, bm, mats, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, ink=0.012, share=None, smooth=False, shadow=True):
    if share and share in MESHES: me = MESHES[share]
    else:
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        if smooth:
            for p in me.polygons: p.use_smooth = True
        for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
        if ink: me.materials.append(INK)
        if share: MESHES[share] = me
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.parent = parent or ROOT; o.rotation_mode = 'ZYX'; o.location = loc; o.rotation_euler = rot
    if ink:
        md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = ink * INKX; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
        md.material_offset = len(me.materials) - 1
    if not shadow:
        try: o.visible_shadow = False
        except Exception: pass
    return o
def mesh_from(bm, name='tmp'): return bm
R = random.Random(11).random
P2 = math.pi / 2


# Blender stage, part 2: reusable props (rooms, lamps, desks, shelves, books, rounded boxes, a cartoon car).
DARKW = mat_toon('#2a1d16')
def sign_mat(name, lines, bg, fg, w=1024, h=320, border='#f0c75a'):
    # signs are generated by the exporter (tex/<name>.png); fall back to a solid colour
    p = os.path.join(DATA, 'tex', name + '.png')
    return mat_tex(name, unlit=True) if os.path.exists(p) else mat_toon(bg)
def room(parent, w, d, h, wallmat, floormat, ceilcol='#3a2a2a', ink_trim='#e0b04a'):
    obj('fl', g_plane(w, d), floormat, (0, 0, 0), (-P2, 0, 0), parent, ink=0)
    obj('wb', g_plane(w, h), wallmat, (0, h / 2, -d / 2), (0, 0, 0), parent, ink=0)
    obj('wl', g_plane(d, h), wallmat, (-w / 2, h / 2, 0), (0, P2, 0), parent, ink=0)
    obj('wr', g_plane(d, h), wallmat, (w / 2, h / 2, 0), (0, -P2, 0), parent, ink=0)
    obj('NOCEIL', g_plane(w, d), mat_toon(ceilcol), (0, h, 0), (P2, 0, 0), parent, ink=0)
    obj('bb', g_box(w, 0.18, 0.06), mat_toon(ink_trim), (0, 0.09, -d / 2 + 0.03), parent=parent, ink=0.006)
def lamp(parent, x, y, z, energy=80, col=(1.0, 0.88, 0.7), r=0.3):
    L = bpy.data.lights.new('pl', 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    lo = bpy.data.objects.new('pl', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = (x, y, z); return lo
def desk(parent, x, z, col='#8a5a34', w=1.0, d=0.6, h=0.72):
    g = grp('desk', (x, 0, z), parent=parent); obj('top', g_box(w, 0.05, d), mat_toon(col), (0, h, 0), parent=g, ink=0.008)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('leg', g_box(0.05, h, 0.05), mat_toon('#4a3020'), (sx * (w / 2 - 0.05), h / 2, sz * (d / 2 - 0.05)), parent=g, ink=0.004)
    return g
def books(parent, x, y, z, n=8, w=0.9):
    cols = ['#b8282b', '#2a4f9c', '#2fa35a', '#e0b04a', '#8a3fd1', '#c98a3a', '#1f6f73']
    for i in range(n): hgt = 0.22 + (i * 37 % 9) / 60; obj('bk', g_box(w / n * 0.9, hgt, 0.18), mat_toon(cols[i % len(cols)]), (x - w / 2 + (i + 0.5) * w / n, y + hgt / 2, z), parent=parent, ink=0.004)
def shelf(parent, x, z, ry=0.0, rows=4, w=1.4):
    g = grp('shelf', (x, 0, z), (0, ry, 0), parent); obj('frame', g_box(w, 2.2, 0.32), mat_toon('#5a3420'), (0, 1.1, -0.04), parent=g, ink=0.01)
    for r in range(rows): obj('board', g_box(w - 0.08, 0.04, 0.3), mat_toon('#8a5a34'), (0, 0.3 + r * 0.5, 0.0), parent=g, ink=0); books(g, 0, 0.32 + r * 0.5, 0.02, 7 + r, w - 0.2)
    return g

# ---- rounded / tapered boxes for the car and props ----
def g_rbox(w, h, d, r=0.05, seg=3, top_x=1.0, top_z=1.0, top_dz=0.0):
    bm = g_box(w, h, d)
    for v in bm.verts:
        if v.co.y > 0: v.co.x *= top_x; v.co.z = v.co.z * top_z + top_dz
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    return bm
def tire(parent, loc, R_=0.34, white=True):
    w = grp('wheel', loc, parent=parent)
    obj('tyre', g_torus(R_ - 0.1, 0.11, 28, 10), mat_toon('#1a1418', 0.8), (0, 0, 0), (0, P2, 0), w, ink=0.008, smooth=True)
    if white: obj('ww', g_torus(R_ - 0.13, 0.035, 28, 6), mat_toon('#f6f3ee'), (0.075, 0, 0), (0, P2, 0), w, ink=0)
    obj('hub', g_cyl(R_ - 0.17, R_ - 0.17, 0.16, 20), mat_toon('#e8edf2', 0.15, 0.95), (0, 0, 0), (0, 0, P2), w, ink=0.004)
    obj('hubs', g_box(0.18, 0.04, 0.03), mat_toon('#d8282f'), (0.085, 0, 0), parent=w, ink=0)   # makes the spin visible
    return w
def make_car(parent, body='#3fc1c9', roof='#f6efe0', loc=(0, 0, 0), ry=0.0):
    car = grp('car', loc, (0, ry, 0), parent)
    B_ = mat_toon(body, 0.28, 0.55); RF = mat_toon(roof, 0.3, 0.4); CH = mat_toon('#eef3f8', 0.12, 0.95); GL = mat_toon('#9fd6f5', 0.08, 0.6, '#9fd6f5', 0.25)
    obj('body', g_rbox(1.9, 0.55, 4.7, 0.16, 4), B_, (0, 0.6, 0), parent=car, ink=0.016)
    obj('belt', g_rbox(1.94, 0.06, 4.5, 0.02, 2), CH, (0, 0.74, 0), parent=car, ink=0)
    obj('cabin', g_rbox(1.66, 0.5, 2.2, 0.08, 3, 0.9, 0.72), GL, (0, 1.1, -0.25), parent=car, ink=0.012)
    obj('roof', g_rbox(1.56, 0.08, 1.72, 0.04, 2), RF, (0, 1.37, -0.25), parent=car, ink=0.01)
    for sx in (-1, 1):
        obj('pillar', g_box(0.06, 0.48, 0.1), RF, (sx * 0.74, 1.1, -0.27), (0.0, 0, 0), car, ink=0.004)
        obj('fin', g_rbox(0.16, 0.34, 1.2, 0.05, 2, 0.6, 0.6, -0.25), B_, (sx * 0.84, 0.92, -1.75), parent=car, ink=0.008)
        obj('tail', g_sphere(0.07, 10, 8), mat_emit('#ff3a3a', 4), (sx * 0.84, 0.95, -2.37), parent=car, ink=0.003)
        obj('hlr', g_torus(0.11, 0.025, 20, 6), CH, (sx * 0.66, 0.7, 2.36), parent=car, ink=0)
        obj('hl', g_sphere(0.1, 12, 10), mat_emit('#fff6c8', 3), (sx * 0.66, 0.7, 2.33), parent=car, ink=0.003)
        obj('stripe', g_box(0.02, 0.1, 2.6), CH, (sx * 0.96, 0.55, 0.2), parent=car, ink=0)
    for z in (2.42, -2.42): obj('bump', g_rbox(2.0, 0.16, 0.16, 0.06, 3), CH, (0, 0.4, z), parent=car, ink=0.006)
    obj('grille', g_box(1.1, 0.22, 0.04), mat_toon('#2a2a30'), (0, 0.58, 2.36), parent=car, ink=0.004)
    for i in range(5): obj('gbar', g_box(1.08, 0.025, 0.03), CH, (0, 0.5 + i * 0.04, 2.38), parent=car, ink=0)
    obj('orn', g_cone(0.04, 0.16, 8), CH, (0, 0.92, 2.15), (P2 * 0.9, 0, 0), car, ink=0.002)
    obj('ant', g_cyl(0.006, 0.006, 0.8, 4), CH, (0.8, 1.2, 1.2), (0.25, 0, 0), car, ink=0)
    wheels = [tire(car, (sx * 0.86, 0.34, z)) for sx in (-1, 1) for z in (1.45, -1.45)]
    return car, wheels


# Blender stage, part 3: 3D FX pool (coins, bills, smoke puffs, sweat drops, shock rings, sparks, a fly). Hidden until a shot uses them.
FXG = grp('FXG')
COINM = [mat_toon('#d9a32e', 0.3, 0.6), mat_tex('coin', rough=0.3)]
COINS = []
for i in range(64):
    o = obj('coin', g_cyl(0.065, 0.065, 0.014, 22), COINM, parent=FXG, ink=0.004, share='coin')
    COINS.append({'o': o, 'r': [R() for _ in range(5)]})
# put the $ texture on the coin caps only (faces whose normal points along the axis)
me = MESHES['coin']
for p in me.polygons: p.material_index = 1 if abs(p.normal.y) > 0.9 else 0
BILLS = [{'o': obj('bill', g_plane(0.2, 0.094), mat_tex('bill'), parent=FXG, ink=0, share='bill'), 'r': [R() for _ in range(4)]} for i in range(12)]
PUFFS = []
for i in range(26):
    m = mat_fade('#f1eadf'); o = obj('puff', g_sphere(1.0, 14, 10), m, parent=FXG, ink=0.0, smooth=True, shadow=False); PUFFS.append({'o': o, 'm': m, 'r': [R(), R(), R()]})
SMOKE, SLAMP, CRASHP = PUFFS[:6], PUFFS[6:14], PUFFS[14:26]
SW = mat_toon('#8fd4ff', 0.15, 0.7)
SWEAT = []
for i in range(2):
    g = grp('drop', parent=FXG); obj('dr', g_sphere(0.03, 12, 10), SW, parent=g, ink=0.004, smooth=True); obj('dc', g_cone(0.029, 0.06, 12), SW, (0, 0.04, 0), parent=g, ink=0.004); SWEAT.append(g)
RINGS = []
for i in range(4):
    m = mat_fade('#7af0ff', emit=True); RINGS.append({'o': obj('ring', g_torus(1.0, 0.06, 40, 8, math.pi * 0.9), m, parent=FXG, ink=0, shadow=False), 'm': m})
TAG = grp('TAG', parent=FXG)
obj('tagp', g_plane(0.3, 0.13), mat_tex('tag', alpha=True, unlit=True), (-0.15, 0, 0), parent=TAG, ink=0)
obj('tags', g_cyl(0.003, 0.003, 0.12, 4), DARKW, (0.02, 0.05, 0), (0, 0, 1.0), TAG, ink=0)
BANG = grp('BANG', parent=FXG); BM = mat_toon('#ffd84a', 0.4)
obj('bang1', g_cyl(0.07, 0.035, 0.32, 14), BM, (0, 0.2, 0), parent=BANG, ink=0.01); obj('bang2', g_sphere(0.05, 12, 10), BM, (0, -0.04, 0), parent=BANG, ink=0.01, smooth=True)
AMB = [{'o': obj('spark', g_octa(1.0), mat_emit('#fff6c8', 5), parent=FXG, ink=0, share='spark', shadow=False), 'p': ((R() - 0.5) * 5, 1.6 + R() * 3, -4 + R() * 5), 'k': R() * 6} for i in range(14)]
FLY = grp('FLY', parent=FXG); obj('flyb', g_sphere(0.018, 10, 8), mat_toon('#1a1418'), parent=FLY, ink=0.003)
WM = mat_fade('#e8f4ff'); set_alpha(WM, 0.8)
WINGS = [obj('wing', g_plane(0.03, 0.018), WM, (s * 0.016, 0.01, 0), parent=FLY, ink=0, shadow=False) for s in (-1, 1)]

# ---------------- key light ----------------
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun)
sun.data.energy = 2.2; sun.data.color = (1.0, 0.95, 0.88); sun.data.angle = math.radians(12); sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); S.collection.objects.link(fill)
fill.data.energy = 350; fill.data.size = 6; fill.data.color = (0.85, 0.9, 1.0); fill.location = (0, -9, 4); fill.rotation_euler = (math.radians(70), 0, 0)

# Flatbush collapse sets (three.js Y-up coords under ROOT). Building fronts sit at z = -2 facing +z (the street).
# Set 'street' = Flatbush Ave block: the three-story apartment building (x -3.5..3.5), the dig site next door (x 3.6..13), neighbours, street.
# The same street is relit for March day / October dusk / November night by per-frame 'look' (see g_views.py).
SETS = {}; SET_X = {}; SET_LOOK = {}
TRIM = mat_toon('#f1ece2', 0.6); STONE = mat_toon('#d8cdb8', 0.8); IRON = mat_toon('#23211f', 0.5, 0.3); DARK = mat_toon('#2e2a28')

def tex(name, w, h, tile=1.0, **k): return mat_tex(name, rep=(max(1, round(w / tile, 2)), max(1, round(h / tile, 2))), **k)
def plane(name, w, h, m, loc, rot=(0, 0, 0), parent=None): return obj(name, g_plane(w, h), m, loc, rot, parent, ink=0)
def box(name, w, h, d, m, loc, parent, ink=0.008, rot=(0, 0, 0), **k): return obj(name, g_box(w, h, d), m, loc, rot, parent, ink=ink, **k)

WIN_LIT = []   # window glass objects that light up at night: (obj, day_mat, night_mat)
def window(parent, x, y, z, w=0.95, h=1.45, k=0, grille=False):
    day = tex(f'win{k % 3}', 1, 1); night = mat_tex(f'win{3 + k % 2}', unlit=True)
    g = plane('glass', w, h, day, (x, y, z + 0.03), parent=parent); WIN_LIT.append((g, day, night))
    for (dx, dy, ww, hh) in [(-w / 2, 0, 0.08, h + 0.08), (w / 2, 0, 0.08, h + 0.08), (0, h / 2, w + 0.08, 0.08), (0, -h / 2, w + 0.08, 0.08), (0, 0.1, w, 0.05)]:
        box('trim', ww, hh, 0.08, TRIM, (x + dx, y + dy, z + 0.06), parent, ink=0.004, share=None)
    box('sill', w + 0.3, 0.09, 0.22, STONE, (x, y - h / 2 - 0.08, z + 0.1), parent, ink=0.006)
    box('lintel', w + 0.36, 0.2, 0.1, STONE, (x, y + h / 2 + 0.14, z + 0.06), parent, ink=0.006)
    if grille:
        for i in range(5): box('bar', 0.03, h, 0.03, IRON, (x - w / 2 + 0.1 + i * (w - 0.2) / 4, y, z + 0.14), parent, ink=0.002)
        box('barh', w, 0.03, 0.03, IRON, (x, y, z + 0.14), parent, ink=0.002)

def cornice(parent, w, H, col='#e9e1cf'):
    m = mat_toon(col, 0.7)
    box('frieze', w + 0.1, 0.5, 0.14, m, (0, H - 0.45, 0.08), parent, ink=0.008)
    box('corn', w + 0.5, 0.22, 0.55, m, (0, H - 0.08, 0.26), parent, ink=0.012)
    for i in range(int(w / 0.32)): box('dentil', 0.12, 0.14, 0.14, m, (-w / 2 + 0.2 + i * 0.32, H - 0.27, 0.22), parent, ink=0.003)
    for s in (-1, 1): box('bracket', 0.18, 0.5, 0.4, m, (s * (w / 2 + 0.05), H - 0.4, 0.22), parent, ink=0.006)

def fire_escape(parent, x, floors, fh, w=2.6):
    for f in range(1, floors):
        y = f * fh + 0.05
        box('fe_deck', w, 0.05, 0.85, IRON, (x, y, 0.45), parent, ink=0.004)
        for dz in (0.85,): box('fe_rail', w, 0.04, 0.04, IRON, (x, y + 0.9, dz), parent, ink=0.002)
        for i in range(9): box('fe_post', 0.03, 0.9, 0.03, IRON, (x - w / 2 + i * w / 8, y + 0.45, 0.85), parent, ink=0.002)
        for s in (-1, 1): box('fe_side', 0.04, 0.9, 0.85, IRON, (x + s * w / 2, y + 0.45, 0.45), parent, ink=0.002)
        # stair to the deck below
        if f > 1:
            obj('fe_stair', g_box(2.4, 0.05, 0.5), IRON, (x + 0.3, y - fh / 2, 0.55), (0, 0, 0.9), parent, ink=0.004)
            for t in range(6): box('fe_tread', 0.06, 0.04, 0.5, IRON, (x + 0.3 - 0.75 + t * 0.3, y - fh / 2 - 0.9 + t * 0.36, 0.55), parent, ink=0.001)
    box('fe_ladder', 0.45, 1.6, 0.04, IRON, (x + 1.0, fh - 0.75, 0.85), parent, ink=0.003)
    for t in range(5): box('fe_rung', 0.45, 0.03, 0.03, IRON, (x + 1.0, fh - 1.4 + t * 0.32, 0.87), parent, ink=0.001)

def water_tank(parent, x, y, z):
    obj('tank', g_cyl(0.9, 0.9, 1.8, 16), tex('ply_raw', 4, 1.8), (x, y + 2.3, z), parent=parent, ink=0.012)
    obj('tank_top', g_cone(1.0, 0.7, 16), mat_toon('#5a4a3a'), (x, y + 3.55, z), parent=parent, ink=0.01)
    for i in range(4): box('tank_leg', 0.1, 1.4, 0.1, IRON, (x + (0.6 if i % 2 else -0.6), y + 0.7, z + (0.6 if i > 1 else -0.6)), parent, ink=0.003)
    for k in range(3): obj('hoop', g_torus(0.92, 0.025, 24, 6), IRON, (x, y + 1.7 + k * 0.6, z), (P2, 0, 0), parent, ink=0)

def facade(name, parent, x, w, floors, brick, fh=3.3, depth=14.0, shop=None, fe=False, tank=False, k0=0, side_mat=None, grille=False):
    """A row building whose front sits at z=-2. shop = (sign tex, awning colour) for a ground-floor store, else a residential entry."""
    g = grp(name, (x, 0, -2.0), parent=parent); H = floors * fh + 0.9
    box('body', w, H, depth, side_mat or mat_toon('#9a8a7a', 0.9), (0, H / 2, -depth / 2), g, ink=0.016)
    plane('front', w, H, tex(brick, w, H), (0, H / 2, 0.012), parent=g)
    cornice(g, w, H)
    cols = max(2, int(w / 2.1))
    for f in range(1 if shop else 0, floors):
        for c in range(cols):
            if not shop and f == 0 and c == cols // 2: continue
            window(g, -w / 2 + (c + 0.5) * w / cols, f * fh + 1.75, 0, k=k0 + f * 3 + c, grille=grille and f == 0)
    if shop:
        sign_t, awn = shop
        plane('store', w - 0.6, 2.6, mat_tex('win3', rep=(3, 1), unlit=True), (0, 1.5, 0.03), parent=g)
        for i in range(4): box('mull', 0.08, 2.7, 0.1, IRON, (-w / 2 + 0.3 + i * (w - 0.6) / 3, 1.45, 0.06), g, ink=0.003)
        plane('signb', w - 0.4, 0.9, mat_tex(sign_t, unlit=True), (0, 3.25, 0.07), parent=g)
        aw = obj('awning', g_box(w - 0.4, 0.06, 1.4), mat_toon(awn, 0.7), (0, 2.85, 0.75), (0.32, 0, 0), g, ink=0.006)
        for i in range(int(w / 0.5)): box('stripe', 0.22, 0.065, 1.41, mat_toon('#f4efe2', 0.7), (-w / 2 + 0.45 + i * 0.5, 2.86, 0.75), g, ink=0, rot=(0.32, 0, 0))
        for i in range(3): box('crate', 0.55, 0.32, 0.4, tex('ply_raw', 1, 1), (-w / 2 + 0.8 + i * 0.65, 0.5, 0.45), g, ink=0.006)
        for i in range(9): obj('fruit', g_sphere(0.07, 8, 6), mat_toon(['#d8442f', '#f2a53a', '#7fb24a'][i % 3], 0.5), (-w / 2 + 0.62 + i * 0.2, 0.71, 0.4 + (i % 2) * 0.1), parent=g, ink=0.002, share='fruit%d' % (i % 3))
    else:
        dx = 0.0
        plane('door', 1.1, 2.2, mat_toon('#6a3b2a', 0.5), (dx, 1.45, 0.04), parent=g)
        for (ox, oy, ww, hh) in [(-0.62, 1.45, 0.16, 2.4), (0.62, 1.45, 0.16, 2.4), (0, 2.68, 1.4, 0.2)]: box('dtrim', ww, hh, 0.12, STONE, (dx + ox, oy, 0.07), g, ink=0.005)
        plane('dglass', 0.6, 0.8, mat_tex('win1'), (dx, 1.9, 0.06), parent=g)
        for i in range(3): box('step', 1.6 - i * 0.1, 0.17, 0.42, STONE, (dx, 0.085 + i * 0.17, 0.62 - i * 0.3), g, ink=0.005)
        obj('lamp_d', g_sphere(0.1, 10, 8), mat_emit('#fff1c4', 2.0), (dx + 0.9, 2.5, 0.12), parent=g, ink=0.003)
    if fe: fire_escape(g, w * 0.22 if shop else w * 0.25, floors, fh)
    if tank: water_tank(g, -w * 0.2, H, -depth * 0.45)
    rr = random.Random(k0 * 13 + 1)
    for f in range(1, floors):
        for c in range(cols):
            if rr.random() < 0.35:
                cx_ = -w / 2 + (c + 0.5) * w / cols; ac = grp('ac', (cx_, f * fh + 1.0, 0.3), parent=g)
                box('ac_body', 0.7, 0.42, 0.55, mat_toon('#e4e2dc', 0.5), (0, 0, 0), ac, ink=0.008)
                for i in range(6): box('ac_vent', 0.6, 0.02, 0.01, mat_toon('#9a9890'), (0, -0.15 + i * 0.06, 0.28), ac, ink=0)
                box('ac_brace', 0.6, 0.04, 0.04, IRON, (0, -0.25, 0.1), ac, ink=0.002)
    if rr.random() < 0.6:
        d = grp('dish', (w * 0.3, H + 0.2, -1.5), parent=g)
        obj('dish_b', g_sphere(0.4, 12, 8), mat_toon('#d9d9d4', 0.5), (0, 0.6, 0), parent=d, ink=0.006); box('dish_p', 0.05, 0.6, 0.05, IRON, (0, 0.3, 0), d, ink=0.002)
    if not shop:
        for i, c_ in enumerate(['#2f3a44', '#3f6fb5', '#3f7f52']): obj('bin', g_rbox(0.55, 0.95, 0.6, 0.05, 2), mat_toon(c_, 0.6), (-w / 2 + 0.7 + i * 0.62, 0.64, 0.65), parent=g, ink=0.008)
    box('parapet_cap', w + 0.1, 0.1, 0.3, STONE, (0, H + 0.05, -0.1), g, ink=0.005)
    return g, H

# ======================= STREET =======================
SET_X['street'] = 0; ST = grp('set_street', (0, 0, 0)); SETS['street'] = ST
SET_LOOK['street'] = ('#cfdbe6', 0.85, 2.6, (1.0, 0.95, 0.86))
# ground: road, curb, sidewalk (the lot strip has no ground: that's the pit)
plane('road', 80, 16, tex('asphalt', 80, 16, 4), (0, 0, 8), (-P2, 0, 0), ST)
for i in range(-10, 11): box('lane', 1.6, 0.012, 0.12, mat_toon('#f4f1e6', 0.6), (i * 4, 0.006, 6), ST, ink=0)
for s in (-0.1, 0.1): box('yellow', 80, 0.012, 0.1, mat_toon('#f2c14e', 0.6), (0, 0.006, 11 + s), ST, ink=0)
for i in range(10): box('xwalk', 0.5, 0.012, 3.2, mat_toon('#f4f1e6', 0.6), (-24 + i * 0.9, 0.006, 4), ST, ink=0)
box('curb', 80, 0.16, 0.25, STONE, (0, 0.08, 0.0), ST, ink=0.006)
for (x0, x1) in [(-40, 3.6), (13, 40)]:
    plane('walk', x1 - x0, 2.0, tex('sidewalk', x1 - x0, 2.0, 1.5), ((x0 + x1) / 2, 0.16, -1.0), (-P2, 0, 0), ST)
plane('walk_lot', 9.4, 1.6, tex('sidewalk', 9.4, 1.6, 1.5), (8.3, 0.16, -0.8), (-P2, 0, 0), ST)   # sidewalk in front of the fence

# the three-story apartment building (built 1930), cream brick, fire escape
HERO, HERO_H = facade('hero', ST, 0.0, 7.0, 3, 'brick_cream', fe=True, k0=1, side_mat=tex('brick_side', 14, 11), grille=True)
plane('hero_north', 14.0, HERO_H, tex('brick_side', 14, HERO_H), (3.51, HERO_H / 2, -9.0), (0, P2, 0), ST)   # the wall facing the lot
plane('addr', 0.6, 0.24, mat_tex('addr'), (0.0, 2.95, -1.92), parent=ST)
CRACKS = grp('cracks', (3.53, 0, -2.0), parent=ST)   # cracks on the north wall (the March survey's finding), in the wall's plane
CRK = mat_toon('#2a2220', 0.9)
for (z0, y0, segs, seed) in [(-1.2, 2.2, 7, 1), (-3.0, 5.6, 6, 2), (-2.2, 8.4, 5, 3), (-5.5, 3.4, 6, 4), (-0.6, 6.4, 4, 5)]:
    rr = random.Random(seed); pts = [(0, y0, z0)]
    for _ in range(segs): x_, y_, z_ = pts[-1]; pts.append((0, y_ + rr.uniform(0.25, 0.55), z_ + rr.uniform(-0.35, 0.35)))
    obj('crack', g_tube(pts, 0.022, 5), CRK, parent=CRACKS, ink=0)

# neighbours
facade('deli_bldg', ST, -7.4, 7.6, 4, 'brick_red', shop=('deli', '#c0392b'), tank=True, k0=4)
facade('laundry_bldg', ST, -15.0, 7.2, 3, 'brick_brown', shop=('laundry', '#2f6f8f'), fe=True, k0=7)
facade('next_bldg', ST, 16.5, 7.0, 3, 'brick_brown', fe=True, k0=2, grille=True)
facade('far_r', ST, 23.8, 7.4, 4, 'brick_red', shop=('deli', '#3f8f6f'), k0=5)
facade('far_l', ST, -22.4, 7.4, 4, 'brick_cream', k0=8, tank=True)
for i, (x, fl, b) in enumerate([(-30, 5, 'brick_brown'), (31, 5, 'brick_cream'), (-38, 6, 'brick_red'), (38, 6, 'brick_brown')]):
    facade('dist%d' % i, ST, x, 7.6, fl, b, k0=i)
for i in range(14):   # hazy skyline far behind (depth layer)
    h = 14 + (i * 37 % 9) * 2.0; box('sky%d' % i, 6.0, h, 3.0, mat_toon('#b9c6d4', 0.9), (-42 + i * 6.5, h / 2, -38 - (i % 3) * 4), ST, ink=0.0, shadow=False)

# the dig site next door: fence, permit, pit, shoring, excavator, clutter
LOT = grp('lot', (8.3, 0, 0), parent=ST)
for i in range(4):
    plane('fence', 2.35, 2.44, tex('ply_blue', 2.35, 2.44, 2.44), (-3.55 + i * 2.37, 1.38, -1.6), parent=LOT)
    box('fpost', 0.1, 2.6, 0.1, mat_toon('#2c4f86'), (-4.7 + i * 2.37, 1.3, -1.55), LOT, ink=0.004)
plane('permit', 1.0, 0.75, mat_tex('permit'), (-2.4, 1.7, -1.56), parent=LOT)
plane('nobills', 1.6, 0.31, mat_tex('postnobills'), (1.2, 2.25, -1.56), parent=LOT)
plane('poster', 0.9, 1.12, mat_tex('poster'), (2.9, 1.45, -1.56), parent=LOT)
box('gate_bar', 0.9, 0.06, 0.06, IRON, (0.2, 1.2, -1.5), LOT, ink=0.003)
PIT_D = 4.27   # 14 feet
plane('pit_floor', 9.4, 13.5, tex('soil', 9.4, 13.5, 2), (0, -PIT_D, -8.9), (-P2, 0, 0), LOT)
plane('pit_back', 9.4, PIT_D, tex('soil', 9.4, PIT_D, 2), (0, -PIT_D / 2, -15.6), parent=LOT)
plane('pit_front', 9.4, PIT_D + 0.2, tex('soil', 9.4, PIT_D, 2), (0, -PIT_D / 2 + 0.1, -2.0), (0, math.pi, 0), LOT)
plane('pit_l', 13.6, PIT_D, tex('soil', 13.6, PIT_D, 2), (-4.69, -PIT_D / 2, -8.8), (0, P2, 0), LOT)
plane('pit_r', 13.6, PIT_D, tex('soil', 13.6, PIT_D, 2), (4.69, -PIT_D / 2, -8.8), (0, -P2, 0), LOT)
plane('lot_rim', 9.4, 0.4, tex('soil', 9.4, 0.4, 2), (0, 0.0, -1.8), (-P2, 0, 0), LOT)
STEEL = mat_toon('#7a6f66', 0.5, 0.4); WOOD = tex('ply_raw', 1, 1)
for i in range(7):   # soldier piles + timber lagging along the back wall
    box('pile', 0.22, PIT_D + 0.6, 0.22, STEEL, (-4.2 + i * 1.4, -PIT_D / 2 + 0.3, -15.4), LOT, ink=0.006)
for j in range(8): box('lag', 9.2, 0.42, 0.08, WOOD, (0, -PIT_D + 0.3 + j * 0.5, -15.3), LOT, ink=0.004)
for i in range(4): obj('raker', g_box(0.2, 0.2, 4.0), STEEL, (4.0, -PIT_D + 1.4, -13.5 + i * 3.0), (0, 0, 0.6), LOT, ink=0.006)
# excavator in the pit
EXC = grp('exc', (-0.8, -PIT_D, -9.0), parent=LOT)
YEL = mat_toon('#f2b42a', 0.45, 0.4)
for s in (-1, 1): obj('track', g_rbox(0.5, 0.6, 3.0, 0.2, 3), mat_toon('#2e2c2a', 0.7), (s * 0.95, 0.3, 0), parent=EXC, ink=0.01)
box('turret', 2.0, 0.9, 2.4, YEL, (0, 1.05, 0.1), EXC, ink=0.012)
obj('cab', g_rbox(1.0, 1.2, 1.1, 0.08, 2), YEL, (-0.45, 2.1, 0.55), parent=EXC, ink=0.012)
plane('cabglass', 0.8, 0.8, mat_tex('win1'), (-0.45, 2.2, 1.11), parent=EXC)
BOOM = grp('boom', (0.4, 1.4, 0.8), (0, P2 * 0.85, 0), parent=EXC)
obj('boom1', g_box(0.35, 0.4, 3.2), YEL, (0, 1.0, 1.3), (-0.6, 0, 0), BOOM, ink=0.01)
obj('stick', g_box(0.28, 0.3, 2.2), YEL, (0, 1.4, 3.3), (0.7, 0, 0), BOOM, ink=0.01)
obj('bucket', g_rbox(0.8, 0.6, 0.6, 0.08, 2), mat_toon('#4a4440', 0.6), (0, 0.5, 3.9), parent=BOOM, ink=0.01)
for k in range(4): obj('tooth', g_cone(0.05, 0.16, 6), mat_toon('#4a4440'), (-0.3 + k * 0.2, 0.15, 4.15), (P2, 0, 0), BOOM, ink=0.002)
obj('hyd', g_cyl(0.06, 0.06, 1.8, 8), mat_toon('#c9ccd0', 0.3, 0.6), (0, 1.5, 1.4), (-0.4, 0, 0), BOOM, ink=0.003)
obj('counterweight', g_rbox(2.0, 0.7, 0.6, 0.15, 2), YEL, (0, 1.1, -1.25), parent=EXC, ink=0.01)
# site clutter
for i in range(5): box('lumber', 3.0, 0.12, 0.25, WOOD, (2.5, -PIT_D + 0.06 + i * 0.12, -4.0 + (i % 2) * 0.05), LOT, ink=0.004)
box('dumpster', 2.6, 1.3, 1.6, mat_toon('#2f7a52', 0.6), (2.2, -PIT_D + 0.65, -13.0), LOT, ink=0.014)
obj('cone1', g_cone(0.18, 0.5, 12), mat_toon('#f2702e', 0.5), (-3.8, -PIT_D + 0.25, -4.0), parent=LOT, ink=0.006)
obj('cone2', g_cone(0.18, 0.5, 12), mat_toon('#f2702e', 0.5), (4.6, 0.41, -0.6), parent=LOT, ink=0.006)
box('jersey', 1.8, 0.8, 0.5, STONE, (-3.6, 0.56, -0.5), LOT, ink=0.008)

# street furniture
def tree(x):
    t = grp('tree', (x, 0.16, -1.1), parent=ST)
    box('pit_soil', 1.2, 0.04, 1.2, tex('soil', 1.2, 1.2, 1.2), (0, 0.02, 0), t, ink=0)
    for s in (-1, 1):
        box('guard', 1.2, 0.04, 0.04, IRON, (0, 0.45, s * 0.6), t, ink=0.002); box('guard', 0.04, 0.04, 1.2, IRON, (s * 0.6, 0.45, 0), t, ink=0.002)
    obj('trunk', g_cyl(0.11, 0.15, 3.2, 10), mat_toon('#7b6a55', 0.8), (0, 1.6, 0), parent=t, ink=0.008)
    for j, (dx, dy, dz, r) in enumerate([(0, 4.0, 0, 1.3), (0.8, 3.6, 0.3, 0.9), (-0.7, 3.7, -0.2, 1.0), (0.2, 4.7, 0.2, 0.9)]):
        obj('leaf', g_sphere(r, 14, 10), mat_toon(['#5f9a45', '#6fae4f', '#548a3c', '#7bb85a'][j], 0.8), (dx, dy, dz), parent=t, ink=0.014, smooth=True)
    return t
TREES = [tree(x) for x in (-11.0, -4.2, 14.5, 21.0)]
def streetlight(x):
    l = grp('slight', (x, 0.16, -0.35), parent=ST)
    obj('pole', g_cyl(0.06, 0.09, 6.5, 10), mat_toon('#4a5a52', 0.5), (0, 3.25, 0), parent=l, ink=0.006)
    obj('arm', g_box(0.08, 0.08, 1.6), mat_toon('#4a5a52', 0.5), (0, 6.4, 0.75), parent=l, ink=0.004)
    obj('head', g_rbox(0.6, 0.18, 0.3, 0.06, 2), mat_toon('#4a5a52', 0.5), (0, 6.35, 1.5), parent=l, ink=0.006)
    b = obj('bulb', g_box(0.45, 0.04, 0.2), mat_emit('#fff1c4', 1.0), (0, 6.25, 1.5), parent=l, ink=0); return l, b
SLIGHTS = [streetlight(x) for x in (-18.0, -6.0, 6.0, 19.0)]
obj('hydrant', g_cyl(0.13, 0.15, 0.6, 12), mat_toon('#d8402f', 0.5), (11.6, 0.46, -0.4), parent=ST, ink=0.006)
obj('hyd_top', g_sphere(0.15, 12, 8), mat_toon('#d8402f', 0.5), (11.6, 0.78, -0.4), parent=ST, ink=0.005)
obj('trash', g_cyl(0.28, 0.25, 0.85, 14), mat_toon('#3f7f52', 0.6), (-2.6, 0.6, -0.5), parent=ST, ink=0.008)
obj('mailbox', g_rbox(0.5, 1.1, 0.5, 0.12, 3), mat_toon('#2f5aa8', 0.5), (-9.5, 0.71, -0.45), parent=ST, ink=0.01)
BUS = grp('busstop', (-7.0, 0.16, -0.7), parent=ST)
for s in (-1, 1): box('bpost', 0.07, 2.4, 0.07, IRON, (s * 1.4, 1.2, 0.5), BUS, ink=0.003)
box('broof', 3.0, 0.1, 1.3, mat_toon('#3b3f52', 0.5), (0, 2.45, 0.0), BUS, ink=0.006)
plane('bglass', 2.8, 2.0, mat_fade('#cfe6f5'), (0, 1.2, -0.55), parent=BUS)
plane('bsign', 0.7, 0.35, mat_tex('bus', unlit=True), (1.4, 2.7, 0.55), parent=BUS)
box('bench', 1.6, 0.08, 0.4, WOOD, (0, 0.45, -0.3), BUS, ink=0.004)
CARS = [make_car(ST, body=c, loc=(x, 0, 1.3), ry=P2) for (x, c) in [(-13, '#d8402f'), (-3.0, '#f2f0ea'), (19.5, '#3f6fb5')]]
MOVER, MOVER_W = make_car(ST, body='#f2b42a', loc=(-30, 0, 5.0), ry=P2)   # a yellow cab that drives through
# pigeons (alive): on the fence top and the sidewalk
PMAT = [mat_toon('#8a8f9e', 0.7), mat_toon('#6c7180', 0.7)]
PIGEONS = []
for i, (x, y, z) in enumerate([(5.0, 2.62, -1.6), (5.4, 2.62, -1.6), (9.8, 2.62, -1.6), (-1.5, 0.16, -0.6), (-1.1, 0.16, -0.9), (12.4, 0.16, -0.7)]):
    p = grp('pigeon', (x, y, z), parent=ST)
    obj('pb', g_sphere(0.09, 10, 8), PMAT[i % 2], (0, 0.09, 0), parent=p, ink=0.003, smooth=True)
    obj('ph', g_sphere(0.05, 8, 6), PMAT[1], (0.08, 0.17, 0), parent=p, ink=0.002, smooth=True)
    obj('pk', g_cone(0.015, 0.05, 6), mat_toon('#e0a030'), (0.14, 0.16, 0), (0, 0, -P2), p, ink=0)
    PIGEONS.append(p)
CLOUDS = []
for i in range(6):
    c = grp('cloud', (-30 + i * 11, 24 + (i % 3) * 2.5, -45), parent=ST); CLOUDS.append(c)
    for k in range(3): obj('puff', g_sphere(2.6 - k * 0.4, 12, 8), mat_toon('#ffffff', 0.9), (k * 2.4 - 2.4, 0.4 * (k % 2), 0), parent=c, ink=0.02, smooth=True)

def animate_sets(f, setname):
    if setname == 'street':
        for i, c in enumerate(CLOUDS): c.location = (-30 + i * 11 + f * 0.01, c.location[1], c.location[2])
        MOVER.location = (-30 + f * 0.25, 0, 5.0)
        for w in MOVER_W: w.rotation_euler = (f * 0.5, 0, 0)
        for i, p in enumerate(PIGEONS):
            ph = (f * 0.11 + i * 1.7); p.rotation_euler = (0, math.sin(ph * 0.3) * 0.6, 0); p.children[1].location = (0.08, 0.17 - max(0, math.sin(ph)) * 0.06, 0)
        for i, t in enumerate(TREES): t.rotation_euler = (math.sin(f * 0.05 + i) * 0.012, 0, math.sin(f * 0.04 + i * 2) * 0.012)
        BOOM.rotation_euler = (math.sin(f * 0.03) * 0.12, 0, 0)

# ======================= DETAIL PASS: street clutter, life, haze =======================
def street_sign(x, z, a, b):
    sp = grp('stsign', (x, 0.16, z), parent=ST)
    obj('sp_pole', g_cyl(0.04, 0.04, 3.4, 8), mat_toon('#4a5a52', 0.5), (0, 1.7, 0), parent=sp, ink=0.004)
    plane('sp_a', 1.0, 0.22, mat_tex(a), (0, 3.35, 0.03), parent=sp); plane('sp_a2', 1.0, 0.22, mat_tex(a), (0, 3.35, -0.03), (0, math.pi, 0), sp)
    plane('sp_b', 1.0, 0.22, mat_tex(b), (0.03, 3.08, 0), (0, P2, 0), sp)
street_sign(-19.2, -0.3, 'st_flatbush', 'st_bedford')
street_sign(13.4, -0.3, 'st_flatbush', 'st_bedford')
# bike rack + bike, deli sandwich board, parking meter, newspaper box, planter
RACK = grp('rack', (-12.6, 0.16, -1.4), parent=ST)
for i in range(3): obj('hoop', g_torus(0.35, 0.025, 20, 6, math.pi), IRON, (i * 0.5, 0.0, 0), (0, P2, 0), RACK, ink=0.002)
BIKE = grp('bike', (0.5, 0, 0.25), parent=RACK)
for dx in (-0.45, 0.45): obj('wheel', g_torus(0.3, 0.025, 20, 6), mat_toon('#22201e'), (dx, 0.32, 0), parent=BIKE, ink=0.002)
for (a, b) in [((-0.45, 0.32, 0), (0, 0.55, 0)), ((0, 0.55, 0), (0.45, 0.32, 0)), ((0, 0.55, 0), (-0.05, 0.85, 0)), ((0.3, 0.75, 0), (0.45, 0.32, 0))]:
    obj('frame', g_tube([a, b], 0.025, 6), mat_toon('#d8402f', 0.5), parent=BIKE, ink=0.002)
obj('seat', g_box(0.22, 0.05, 0.1), DARK, (-0.05, 0.88, 0), parent=BIKE, ink=0.002)
BOARD = grp('board', (-9.0, 0.16, -1.0), parent=ST)
for s in (-1, 1): obj('bd', g_box(0.55, 0.85, 0.03), tex('ply_raw', 1, 1), (0, 0.42, s * 0.12), (s * 0.15, 0, 0), BOARD, ink=0.004)
plane('bd_face', 0.45, 0.62, mat_tex('board'), (0, 0.45, 0.15), (-0.15, 0, 0), BOARD)
obj('meter', g_cyl(0.04, 0.04, 1.2, 8), IRON, (-1.8, 0.76, -0.35), parent=ST, ink=0.003)
obj('meter_h', g_rbox(0.18, 0.3, 0.14, 0.03, 2), mat_toon('#7a8a9a', 0.4), (-1.8, 1.45, -0.35), parent=ST, ink=0.004)
box('news', 0.45, 0.9, 0.4, mat_toon('#d8402f', 0.6), (-5.2, 0.61, -1.6), ST, ink=0.008)
for x in (-16.5, 18.0): box('planter', 0.8, 0.5, 0.8, STONE, (x, 0.41, -1.5), ST, ink=0.006); obj('shrub', g_sphere(0.45, 10, 8), mat_toon('#5f9a45', 0.8), (x, 0.95, -1.5), parent=ST, ink=0.008, smooth=True)
# a cat on the hero stoop (alive)
CAT = grp('cat', (-0.55, 0.67, -1.45), parent=ST)
CATM = mat_toon('#e08a3a', 0.7)
obj('cat_b', g_sphere(0.16, 10, 8), CATM, (0, 0.13, 0), parent=CAT, ink=0.004, smooth=True)
obj('cat_h', g_sphere(0.1, 10, 8), CATM, (0.14, 0.28, 0.04), parent=CAT, ink=0.003, smooth=True)
for s in (-1, 1): obj('cat_e', g_cone(0.035, 0.07, 6), CATM, (0.15, 0.38, 0.04 + s * 0.05), parent=CAT, ink=0.002)
CAT_TAIL = obj('cat_t', g_tube([(-0.12, 0.1, 0), (-0.25, 0.2, 0.05), (-0.28, 0.38, 0.1)], 0.03, 6), CATM, parent=CAT, ink=0.002)
# pigeons in flight (alive, sky layer)
FLOCK = []
for i in range(5):
    b = grp('bird', (0, 0, 0), parent=ST); FLOCK.append(b)
    obj('bb', g_sphere(0.08, 8, 6), PMAT[0], (0, 0, 0), parent=b, ink=0.003)
    for s in (-1, 1): obj('bw', g_box(0.28, 0.02, 0.1), PMAT[1], (0, 0, s * 0.14), parent=b, ink=0.002)
# haze layers: fade the far blocks and skyline into the sky (aerial perspective)
HAZE = [plane('haze%d' % i, 120, 50, mat_fade('#dfe8f0'), (0, 20, z), parent=ST) for i, z in enumerate((-22.0, -34.0))]
for h_ in HAZE: set_alpha(h_.active_material, 0.28)

# ======================= LIGHTING STATES + COLLAPSE =======================
SL_LAMPS = [lamp(l, 0, 6.1, 1.5, energy=0, col=(1.0, 0.82, 0.55), r=0.4) for (l, b) in SLIGHTS]
LOOKS = {   # sky colour, sky strength, sun energy, sun colour, fill energy, night?
    'day':   ('#cfdbe6', 0.85, 2.6, (1.0, 0.95, 0.86), 350, False),
    'dusk':  ('#9db1d6', 0.62, 1.5, (1.0, 0.74, 0.52), 320, True),   # blue-violet sky, only the low sun is warm (no orange grade)
    'night': ('#2f56a8', 0.55, 0.25, (0.62, 0.72, 1.0), 520, True),
}
# rubble (shown only after the collapse): a mound spilling into the pit and onto the sidewalk, a jagged remaining wall with exposed floors
RUB = grp('rubble', (0, 0, 0), parent=ST)
rr = random.Random(21); BR = [tex('brick_cream', 0.5, 0.5), tex('brick_cream', 0.5, 0.5), tex('brick_side', 0.5, 0.5), mat_toon('#bfae8e', 0.9), mat_toon('#8a7a66', 0.9), mat_toon('#d9cfbf', 0.9)]
def mound(x, z):
    h = 5.0 * math.exp(-((x - 2.2) ** 2 / 16 + (z + 5.0) ** 2 / 26))
    return h - (4.27 * min(1, max(0, (x - 3.6) / 1.5)) if (3.6 < x < 13 and z < -2.0) else 0)
for i in range(520):
    x = rr.uniform(-1.5, 9.0); z = rr.uniform(-11.0, 0.2); y = max(0.1, mound(x, z)) if x < 3.6 or z > -2.0 else mound(x, z) + 0.2
    s = rr.uniform(0.12, 0.55) if i % 6 else rr.uniform(0.6, 1.0)
    obj('chunk', g_rbox(s, s * rr.uniform(0.3, 0.8), s * rr.uniform(0.5, 1.0), 0.02, 1), BR[i % len(BR)], (x, y, z), (rr.uniform(-1, 1), rr.uniform(-3, 3), rr.uniform(-1, 1)), RUB, ink=0.006)
for i in range(16):   # broken joists and floor boards
    x = rr.uniform(-1, 7); z = rr.uniform(-10, -1.5)
    obj('joist', g_box(rr.uniform(2, 4), 0.2, 0.25), mat_toon('#b0844f', 0.8), (x, max(0.3, mound(x, z) + 0.3), z), (rr.uniform(-0.6, 0.6), rr.uniform(-3, 3), rr.uniform(-0.5, 0.5)), RUB, ink=0.006)
for i in range(9):   # broken window frames (white trim) and a bent fire-escape deck: it reads as this building
    x = rr.uniform(-0.5, 6.0); z = rr.uniform(-8, -0.8); y = max(0.4, mound(x, z) + 0.3); fr_ = grp('wframe', (x, y, z), (rr.uniform(-1, 1), rr.uniform(-3, 3), rr.uniform(-1, 1)), parent=RUB)
    for (dx, dy, ww, hh) in [(-0.47, 0, 0.08, 1.5), (0.47, 0, 0.08, 1.5), (0, 0.72, 1.0, 0.08), (0, -0.72, 1.0, 0.08)]: box('wf', ww, hh, 0.08, TRIM, (dx, dy, 0), fr_, ink=0.004)
FE_B = grp('fe_bent', (2.4, 2.2, -2.6), (0.5, 0.3, -0.7), parent=RUB)
box('feb_deck', 2.6, 0.05, 0.85, IRON, (0, 0, 0), FE_B, ink=0.004)
for i in range(9): box('feb_post', 0.03, 0.9, 0.03, IRON, (-1.3 + i * 0.32, 0.45, 0.4), FE_B, ink=0.002)
for i in range(10):   # rebar / pipes sticking out
    x = rr.uniform(0, 6); z = rr.uniform(-8, -1); y = max(0.4, mound(x, z)); a = rr.uniform(0, 6.28)
    obj('rebar', g_tube([(x, y, z), (x + 0.6 * math.cos(a), y + rr.uniform(0.6, 1.4), z + 0.6 * math.sin(a))], 0.025, 5), mat_toon('#6a4a3a', 0.6), parent=RUB, ink=0.002)
WALL = grp('wall_left', (-2.4, 0, -2.0), parent=RUB)   # the left part of the facade still standing, jagged top
for i, (dx, h) in enumerate([(-0.9, 10.6), (-0.3, 9.2), (0.3, 7.4), (0.8, 5.1)]):
    box('wall_piece', 0.62, h, 0.35, tex('brick_cream', 0.62, h), (dx, h / 2, -0.18), WALL, ink=0.012)
for f in range(1, 3):   # exposed floor edges + wallpapered room wall on the inside
    box('floor_edge', 1.4, 0.22, 3.0, mat_toon('#b0844f', 0.8), (0.7, f * 3.3, -1.6), WALL, ink=0.008)
    plane('room_wall', 2.2, 3.0, tex('wallpaper', 2.2, 3.0, 0.5), (-0.4, f * 3.3 + 1.6, -3.0), parent=WALL)
obj('hanging_lamp', g_cone(0.2, 0.25, 10, True), mat_toon('#e8d9a8', 0.5), (0.4, 2 * 3.3 + 2.6, -2.0), parent=WALL, ink=0.004)
# response: fire truck, ambulance, floodlights, police tape, dust
TRUCK = grp('truck', (-6.8, 0, 4.0), (0, 0.18, 0), parent=RUB)
RED = mat_toon('#c8302a', 0.4, 0.4)
obj('t_body', g_rbox(7.0, 2.2, 2.4, 0.12, 2), RED, (0, 1.5, 0), parent=TRUCK, ink=0.014)
obj('t_cab', g_rbox(2.0, 2.6, 2.4, 0.18, 2), RED, (3.6, 1.7, 0), parent=TRUCK, ink=0.014)
plane('t_glass', 1.5, 1.0, mat_tex('win1'), (3.6, 2.4, 1.21), parent=TRUCK)
for s in (-1, 1): box('t_stripe', 7.0, 0.2, 2.42, mat_toon('#f4f1e6', 0.5), (0, 1.0, 0), TRUCK, ink=0)
for i in range(7): box('t_rung', 0.08, 0.06, 0.9, mat_toon('#d9dde2', 0.3, 0.6), (-2.6 + i * 0.8, 2.85, 0), TRUCK, ink=0.002)
for s in (-1, 1): box('t_rail', 5.6, 0.08, 0.06, mat_toon('#d9dde2', 0.3, 0.6), (-0.2, 2.9, s * 0.45), TRUCK, ink=0.003)
for dx in (-2.4, 1.0, 3.6): [tire(TRUCK, (dx, 0.45, s * 1.2), 0.45, white=False) for s in (-1, 1)]
FLASH_R = mat_emit('#ff3b30', 4.0); FLASH_W = mat_emit('#ffffff', 4.0)
for k, dx in enumerate((3.0, 3.6, 4.2)): obj('t_light', g_box(0.35, 0.18, 0.3), FLASH_R if k % 2 == 0 else FLASH_W, (dx, 3.1, 0), parent=TRUCK, ink=0.003)
AMB_ = grp('ambulance', (11.0, 0, 4.4), parent=RUB)
obj('a_body', g_rbox(4.2, 2.4, 2.2, 0.15, 2), mat_toon('#f4f1e6', 0.4), (0, 1.6, 0), parent=AMB_, ink=0.014)
box('a_stripe', 4.2, 0.3, 2.22, mat_toon('#e0582f', 0.5), (0, 1.3, 0), AMB_, ink=0)
for dx in (-1.3, 1.3): [tire(AMB_, (dx, 0.4, s * 1.1), 0.4, white=False) for s in (-1, 1)]
for k, dx in enumerate((-1.2, 0.0, 1.2)): obj('a_light', g_box(0.4, 0.16, 0.3), FLASH_W if k % 2 == 0 else FLASH_R, (dx, 2.9, 0), parent=AMB_, ink=0.003)
FLOODS = []
for (x, z) in [(-1.5, 1.2), (8.5, 1.4)]:
    fl = grp('flood', (x, 0, z), parent=RUB)
    obj('f_mast', g_cyl(0.06, 0.08, 5.0, 8), mat_toon('#d8d4c8', 0.5), (0, 2.5, 0), parent=fl, ink=0.004)
    for s in (-1, 1): obj('f_head', g_box(0.6, 0.45, 0.2), mat_emit('#fffbe8', 6.0), (s * 0.35, 5.1, 0), (-0.4, 0, 0), fl, ink=0.004)
    L = bpy.data.lights.new('flood', 'SPOT'); L.energy = 2500; L.spot_size = 1.3; L.color = (1.0, 0.97, 0.9); lo = bpy.data.objects.new('flood', L); S.collection.objects.link(lo); lo.parent = fl; lo.location = (0, 5.2, 0); lo.rotation_euler = (-1.0, 0, 0)
    FLOODS.append(lo)
TAPEM = mat_tex('tape', rep=(2, 1), unlit=True)
for (x0, x1) in [(-9.0, -3.8), (-3.8, 2.0), (2.0, 13.0)]: plane('tape', x1 - x0, 0.1, TAPEM, ((x0 + x1) / 2, 1.0, 0.6), parent=RUB)
for x in (-9.0, -3.8, 2.0, 13.0): obj('t_cone', g_cone(0.2, 0.7, 12), mat_toon('#f2702e', 0.5), (x, 0.35, 0.6), parent=RUB, ink=0.006)
DUST = []
for i in range(14):
    d = obj('dust', g_sphere(0.25 + 0.3 * rr.random(), 10, 8), mat_fade('#d8ccb8'), (rr.uniform(0, 6), rr.uniform(1.0, 3.5), rr.uniform(-7, -1)), parent=RUB, ink=0, smooth=True, shadow=False)
    set_alpha(d.active_material, 0.16); DUST.append((d, rr.random() * 6.28))
FENCE_UP = [o for o in LOT.children if o.name.startswith(('fence', 'fpost', 'permit'))][:5]
FALLEN = grp('fallen_fence', (4.6, 0.1, -1.0), (-1.25, 0.2, 0.15), parent=RUB)
plane('fallen_ply', 2.35, 2.44, tex('ply_blue', 2.35, 2.44, 2.44), (0, 1.22, 0), parent=FALLEN)
STANDING = [HERO, CRACKS] + FENCE_UP + [ ] + [o for o in ST.children if o.name.startswith(('hero_north', 'addr'))]

def look_and_state(f, st):
    if st.get('set') != 'street': return
    L = LOOKS[st.get('look', 'day')]; bg.inputs[0].default_value = hexc(L[0]); bg.inputs[1].default_value = L[1]
    sun.data.energy = L[2]; sun.data.color = L[3]; fill.data.energy = L[4]; night = L[5]
    for (o, d_, n_) in WIN_LIT: o.data.materials[0] = n_ if night and (hash(o.name) % 3) else d_
    for lo in SL_LAMPS: lo.data.energy = 400 if night else 0
    collapsed = st.get('state') == 'collapsed'
    show(RUB, collapsed)
    for o in STANDING: show(o, not collapsed)
    for o in [CAT] + PIGEONS + [o for o in LOT.children if o.name.startswith('cone2')]: show(o, not collapsed)
    if collapsed:
        on = (f // 4) % 2; FLASH_R.node_tree.nodes['Emission'].inputs[1].default_value = 6.0 if on else 0.3; FLASH_W.node_tree.nodes['Emission'].inputs[1].default_value = 0.3 if on else 6.0
        for (d, ph) in DUST: d.location = (d.location[0] + 0.004 * math.sin(f * 0.05 + ph), d.location[1] + 0.003, d.location[2])
    for i, b in enumerate(FLOCK):
        t = f * 0.06 + i * 0.7; b.location = (-12 + (f * 0.12 + i * 2.5) % 30, 9 + i * 0.6 + math.sin(t) * 0.5, -6 - i)
        for w_, s in zip(b.children[1:], (-1, 1)): w_.rotation_euler = (s * math.sin(f * 0.8 + i) * 0.7, 0, 0)
    CAT_TAIL.rotation_euler = (0, math.sin(f * 0.15) * 0.4, 0)

# ======================= HALLWAY (the tenant's entrance, October) =======================
SET_X['hall'] = 60; HL = grp('set_hall', (60, 0, 0)); SETS['hall'] = HL
SET_LOOK['hall'] = ('#e8dcc8', 0.9, 1.4, (1.0, 0.92, 0.8))
room(HL, 5.0, 7.0, 3.3, mat_toon('#efe3c6', 0.8), tex('hextile', 5.0, 7.0, 1.0), ceilcol='#f2ead8', ink_trim='#6a3b2a')
for (x, rot, w) in [(-2.49, (0, P2, 0), 7.0), (2.49, (0, -P2, 0), 7.0)]:   # wainscot + chair rail on both side walls
    plane('wains', w, 1.1, mat_toon('#8a5a3a', 0.6), (x + (0.01 if x < 0 else -0.01), 0.55, 0), rot, HL)
    box('rail', 0.06, 0.08, w, mat_toon('#6a3b2a'), (x + (0.04 if x < 0 else -0.04), 1.12, 0), HL, ink=0.004)
plane('wains_b', 5.0, 1.1, mat_toon('#8a5a3a', 0.6), (0, 0.55, -3.49), parent=HL)
# front door at the back wall with daylight outside
plane('hdoor_glass', 0.9, 1.3, mat_tex('win3', unlit=True), (0.6, 1.6, -3.47), parent=HL)
for (ox, oy, ww, hh) in [(0.6 - 0.6, 1.2, 0.14, 2.5), (0.6 + 0.6, 1.2, 0.14, 2.5), (0.6, 2.45, 1.34, 0.14), (0.6, 0.9, 1.1, 0.1)]: box('hdtrim', ww, hh, 0.1, mat_toon('#6a3b2a', 0.5), (ox, oy, -3.44), HL, ink=0.005)
plane('hdoor', 1.1, 2.3, mat_toon('#7a4a30', 0.5), (0.6, 1.15, -3.48), parent=HL)
plane('mat', 1.2, 0.7, mat_toon('#5a3b2a', 0.9), (0.6, 0.01, -2.9), (-P2, 0, 0), HL)
HALL_CRACKS = grp('hall_cracks', (1.62, 0, -3.47), parent=HL)   # the cracks near the entrance the tenant photographed
for (x0, y0, segs, seed) in [(0.0, 1.0, 6, 11), (0.25, 2.1, 4, 12), (-0.05, 2.9, 3, 13)]:
    rr2 = random.Random(seed); pts = [(x0, y0, 0.02)]
    for _ in range(segs): x_, y_, _z = pts[-1]; pts.append((x_ + rr2.uniform(-0.12, 0.18), y_ + rr2.uniform(0.12, 0.3), 0.02))
    obj('hcrack', g_tube(pts, 0.012, 5), CRK, parent=HALL_CRACKS, ink=0)
# brass mailboxes, radiator, stairs + banister, notice board, plant, ceiling light
MB = grp('mailboxes', (-2.42, 1.3, -1.2), (0, P2, 0), parent=HL)
box('mb_back', 1.6, 1.0, 0.1, mat_toon('#6a3b2a'), (0, 0, 0), MB, ink=0.008)
for r_ in range(3):
    for c in range(5): box('mb', 0.28, 0.28, 0.06, mat_toon('#d0a24a', 0.3, 0.6), (-0.64 + c * 0.32, 0.3 - r_ * 0.3, 0.07), MB, ink=0.003); box('mb_slot', 0.16, 0.03, 0.01, DARK, (-0.64 + c * 0.32, 0.36 - r_ * 0.3, 0.11), MB, ink=0)
RAD = grp('radiator', (-2.3, 0.0, 1.5), parent=HL)
for i in range(10): box('fin', 0.12, 0.85, 0.16, mat_toon('#d9d4c4', 0.5), (0, 0.5, -0.6 + i * 0.14), RAD, ink=0.003)
for i in range(9):
    box('stair', 1.2, 0.18, 0.3, mat_toon('#8a5a3a', 0.6), (1.85, 0.09 + i * 0.18, 2.6 - i * 0.3), HL, ink=0.005)
    box('baluster', 0.04, 0.9, 0.04, mat_toon('#5a3420'), (1.27, 0.6 + i * 0.18, 2.6 - i * 0.3), HL, ink=0.002)
obj('handrail', g_tube([(1.27, 1.05, 2.75), (1.27, 2.67, 0.05)], 0.04, 6), mat_toon('#5a3420'), parent=HL, ink=0.003)
obj('newel', g_box(0.14, 1.15, 0.14), mat_toon('#5a3420'), (1.27, 0.58, 2.8), parent=HL, ink=0.004)
plane('noticeb', 0.6, 0.8, mat_tex('notice'), (-2.47, 1.75, 0.4), (0, P2, 0), HL)
box('plant_pot', 0.35, 0.35, 0.35, mat_toon('#b5583a', 0.6), (-1.8, 0.18, -3.0), HL, ink=0.005)
for k in range(5): obj('plant_leaf', g_sphere(0.18, 8, 6), mat_toon('#5f9a45', 0.7), (-1.8 + 0.12 * math.cos(k * 1.3), 0.55 + 0.08 * k, -3.0 + 0.12 * math.sin(k * 1.3)), parent=HL, ink=0.004, smooth=True)
obj('ceil_light', g_sphere(0.22, 12, 8), mat_emit('#fff4d6', 2.5), (0, 3.05, -0.5), parent=HL, ink=0.004)
lamp(HL, 0, 2.9, -0.5, energy=160, col=(1.0, 0.9, 0.75))
lamp(HL, 0.6, 1.8, -4.5, energy=220, col=(1.0, 0.95, 0.85))   # daylight through the door glass
MOTES = [obj('mote', g_sphere(0.012, 6, 4), mat_emit('#fff6d8', 3), (0.6 + R() * 0.8 - 0.4, 0.8 + R() * 1.6, -3.2 + R() * 1.5), parent=HL, ink=0, shadow=False) for _ in range(24)]

# ======================= RECORDS ROOM (the ending: the survey is still on file) =======================
SET_X['records'] = 90; RC = grp('set_records', (90, 0, 0)); SETS['records'] = RC
SET_LOOK['records'] = ('#3a5aa0', 0.5, 0.2, (0.7, 0.78, 1.0))
room(RC, 6.0, 7.0, 3.2, mat_toon('#c9d3cf', 0.8), tex('sidewalk', 6.0, 7.0, 0.6), ceilcol='#d8dcd6', ink_trim='#5b6b66')
CAB = mat_toon('#8e9a96', 0.45, 0.4)
for row, z in enumerate((-2.6, -0.6)):
    for i in range(5):
        x = -2.2 + i * 0.9; cb = grp('cab', (x, 0, z), parent=RC)
        box('cab_body', 0.85, 1.4, 0.7, CAB, (0, 0.7, 0), cb, ink=0.008)
        for d in range(4):
            box('drawer', 0.75, 0.3, 0.04, mat_toon('#a3aeaa', 0.45, 0.4), (0, 0.22 + d * 0.33, 0.36), cb, ink=0.003)
            box('handle', 0.2, 0.03, 0.04, mat_toon('#d9dde2', 0.3, 0.7), (0, 0.27 + d * 0.33, 0.4), cb, ink=0.001)
            plane('dlabel', 0.24, 0.07, mat_tex('drawer'), (0, 0.33 + d * 0.33, 0.383), parent=cb)
# the open drawer with the survey folder (hero prop)
OPEN = grp('open_drawer', (0.5, 0.88, -0.6 + 0.62), parent=RC)
box('od_tray', 0.72, 0.28, 0.9, mat_toon('#a3aeaa', 0.45, 0.4), (0, 0, -0.1), OPEN, ink=0.006)
for k in range(9): box('od_folder', 0.66, 0.36, 0.02, mat_toon(['#e8c98a', '#dcbf7a', '#efd49a'][k % 3], 0.8), (0, 0.1, -0.45 + k * 0.08), OPEN, ink=0.002)
FOLDER = grp('folder', (0, 0.24, 0.25), (-0.35, 0, 0), parent=OPEN)
box('f_body', 0.66, 0.46, 0.02, mat_toon('#e8c98a', 0.8), (0, 0, 0), FOLDER, ink=0.003)
plane('f_label', 0.6, 0.32, mat_tex('folder'), (0, 0.02, 0.012), parent=FOLDER)
box('f_tab', 0.22, 0.06, 0.02, mat_toon('#e8c98a', 0.8), (0.18, 0.26, 0), FOLDER, ink=0.002)
# desk with a lamp, window onto the night street (the empty gap where the building stood), clock, sign
desk(RC, -1.7, 1.8, col='#6f5a44', w=1.4, d=0.7)
DL = grp('desklamp', (-2.0, 0.74, 1.7), parent=RC)
obj('dl_base', g_cyl(0.12, 0.14, 0.04, 14), mat_toon('#2f5a3a', 0.4), (0, 0.02, 0), parent=DL, ink=0.003)
obj('dl_arm', g_tube([(0, 0.02, 0), (0.05, 0.4, 0), (0.25, 0.48, 0)], 0.02, 6), mat_toon('#2f5a3a', 0.4), parent=DL, ink=0.002)
obj('dl_shade', g_cone(0.14, 0.18, 14, True), mat_toon('#2f7a4a', 0.4), (0.28, 0.44, 0), (math.pi, 0, 0), DL, ink=0.004)
lamp(DL, 0.28, 0.35, 0, energy=60, col=(1.0, 0.85, 0.6), r=0.1)
plane('rwindow', 2.0, 1.5, mat_fade('#4a6fb8'), (2.99, 1.8, -0.5), (0, -P2, 0), RC)
for (dz, dy, ww, hh) in [(0, 0.76, 2.1, 0.08), (0, -0.76, 2.1, 0.08), (-1.0, 0, 0.08, 1.6), (1.0, 0, 0.08, 1.6), (0, 0, 0.06, 1.5)]: box('rwtrim', 0.08, hh, ww if dz == 0 and abs(dy) > 0 else 0.08, TRIM, (2.96, 1.8 + dy, -0.5 + dz), RC, ink=0.003)
for i, (dz, h) in enumerate([(-3.2, 9), (-1.4, 11), (2.0, 8), (3.6, 10)]):   # night street outside: buildings with a gap in the middle
    box('out_bldg', 2.0, h, 1.2, mat_toon('#2c3f6e', 0.9), (9.0, h / 2 - 3, -0.5 + dz), RC, ink=0.01)
    for wy in range(3): plane('out_win', 0.5, 0.6, mat_emit('#ffd98a', 1.5), (8.39, 1.0 + wy * 2.2 - 3 + 4, -0.5 + dz), (0, -P2, 0), RC)
obj('out_flood', g_box(0.5, 0.4, 0.3), mat_emit('#fffbe8', 6), (8.6, 1.0, 0.2), parent=RC, ink=0.003)
CLOCK = grp('clock', (0, 2.55, -3.48), parent=RC)
obj('clk_face', g_circle(0.28), mat_toon('#f6f3ee', 0.5), (0, 0, 0.01), parent=CLOCK, ink=0)
obj('clk_rim', g_torus(0.29, 0.03, 32, 6), DARK, (0, 0, 0.02), parent=CLOCK, ink=0)
CLK_M = obj('clk_min', g_box(0.02, 0.22, 0.01), DARK, (0, 0.1, 0.03), parent=CLOCK, ink=0)
CLK_S = obj('clk_sec', g_box(0.01, 0.24, 0.01), mat_toon('#c0392b'), (0, 0.11, 0.035), parent=CLOCK, ink=0)
plane('rsign', 1.2, 0.33, mat_tex('records'), (-1.4, 2.7, -3.48), parent=RC)
obj('rc_light', g_box(1.2, 0.06, 0.3), mat_emit('#eaf2ff', 2.0), (0, 3.15, 0), parent=RC, ink=0.003)
lamp(RC, 0, 2.9, 0.5, energy=120, col=(0.85, 0.92, 1.0))

_animate_street = animate_sets
def animate_sets(f, setname):
    _animate_street(f, setname)
    if setname == 'hall':
        for i, m in enumerate(MOTES): m.location = (m.location[0] + 0.002 * math.sin(f * 0.04 + i), 0.8 + ((f * 0.004 + i * 0.07) % 1.6), m.location[2])
    if setname == 'records':
        CLK_S.rotation_euler = (0, 0, -(f // 30) * math.pi / 30); CLK_S.location = (0.11 * math.sin((f // 30) * math.pi / 30), 0.11 * math.cos((f // 30) * math.pi / 30), 0.035)
        FOLDER.rotation_euler = (-0.35 - 0.02 * math.sin(f * 0.05), 0, 0)

# ======================= STORY CUES (from story.js extrasAt) =======================
NOTICE = plane('notice', 0.55, 0.73, mat_tex('stopwork_fence', unlit=True), (-1.4, 1.55, -1.552), parent=LOT)
DEPTH = grp('depth', (3.9, -PIT_D, -14.9), parent=LOT)
for i in range(14): box('band', 0.08, 0.305, 0.08, mat_toon('#c0392b' if i % 2 else '#f4f1e6', 0.5), (0, 0.15 + i * 0.305, 0), DEPTH, ink=0.002)
plane('depth_sign', 0.7, 0.35, mat_tex('depth14'), (0.0, PIT_D + 0.35, 0.05), parent=DEPTH)
MEM = grp('memorial', (13.55, 0.16, -1.0), parent=ST)
FLAMES = []
for i, (dx, dz, h) in enumerate([(-0.3, 0.1, 0.22), (-0.1, -0.05, 0.3), (0.12, 0.12, 0.18), (0.32, -0.02, 0.26), (0.0, 0.25, 0.2)]):
    obj('candle', g_cyl(0.045, 0.05, h, 12), mat_toon('#f6f1e2', 0.5), (dx, h / 2, dz), parent=MEM, ink=0.003)
    FLAMES.append(obj('flame', g_sphere(0.03, 8, 6), mat_emit('#ffcf6a', 6), (dx, h + 0.04, dz), parent=MEM, ink=0, shadow=False))
lamp(MEM, 0, 0.4, 0.1, energy=25, col=(1.0, 0.8, 0.5), r=0.2)
for i in range(7):
    a = i * 0.9; obj('stem', g_tube([(0.5, 0.0, -0.1), (0.5 + 0.25 * math.cos(a), 0.5, -0.1 + 0.15 * math.sin(a))], 0.012, 5), mat_toon('#3f7f3a'), parent=MEM, ink=0)
    obj('bloom', g_sphere(0.06, 8, 6), mat_toon(['#f4f1e6', '#e8b8c8', '#f2d13a'][i % 3], 0.6), (0.5 + 0.25 * math.cos(a), 0.52, -0.1 + 0.15 * math.sin(a)), parent=MEM, ink=0.003, smooth=True)
FLASHM = mat_emit('#ffffff', 20.0)
FLASHO = obj('flash', g_sphere(0.06, 10, 8), FLASHM, (0, -50, 0), parent=ROOT, ink=0, shadow=False)
FLASHL = lamp(ROOT, 0, -50, 0, energy=0, col=(1, 1, 1), r=0.05)
BURSTM = mat_fade('#d8ccb8')
BURST = [obj('burst', g_sphere(1.0, 10, 8), BURSTM, (2.0 + random.Random(i).uniform(-2, 4), 1.0 + random.Random(i + 50).uniform(0, 5), -6 + random.Random(i + 99).uniform(-4, 4)), parent=ST, ink=0, smooth=True, shadow=False) for i in range(18)]
RESP = [TRUCK, AMB_] + [o for o in RUB.children if o.name.startswith(('flood', 'tape', 't_cone'))]
HERO_LOC0 = tuple(HERO.location)
_look_state_v1 = look_and_state
def look_and_state(f, st):
    sname = st.get('set')
    if sname == 'hall':
        n = len(HALL_CRACKS.children); k = math.ceil(st.get('hallcrack', 1) * n)
        for i, c in enumerate(HALL_CRACKS.children): c.hide_render = i >= k
    fx = st.get('flash')
    if fx: FLASHO.location = tuple(fx[:3]); FLASHO.scale = (1 + 2 * fx[3],) * 3; FLASHL.location = tuple(fx[:3]); FLASHL.data.energy = 400 * fx[3]
    else: FLASHO.location = (0, -50, 0); FLASHL.data.energy = 0
    if sname != 'street': return
    _look_state_v1(f, st)
    collapsed = st.get('state') == 'collapsed'; p = st.get('collapse', 0.0) if not collapsed else 0.0
    # building tips toward the pit and sinks (only while 'collapse' runs; no one is near it)
    th = -1.15 * p; px, py = 3.6, 0.0; x0, y0, z0 = HERO_LOC0
    HERO.location = (px + (x0 - px) * math.cos(th) - (y0 - py) * math.sin(th), py + (x0 - px) * math.sin(th) + (y0 - py) * math.cos(th) - 5.5 * p * p, z0)
    HERO.rotation_euler = (0, 0, th)
    if p > 0.02:
        for o in [CRACKS] + [o for o in ST.children if o.name.startswith(('hero_north', 'addr'))]: show(o, False)
    # cracks appear one after another on the north wall
    n = len(CRACKS.children); k = math.ceil(st.get('crack', 1) * n)
    for i, c in enumerate(CRACKS.children): c.hide_render = (i >= k) or collapsed or p > 0.02
    # dust burst + lingering dust
    dust = st.get('dust', 0); show_b = dust > 0 or p > 0.3
    set_alpha(BURSTM, 0.32 * max(dust, min(1, p * 1.5)))
    for i, b in enumerate(BURST):
        b.hide_render = not show_b; s = (0.4 + 2.6 * max(p, 0.6 if collapsed else 0)) * (0.7 + 0.3 * math.sin(i)); b.scale = (s, s, s)
    # responders only once they have arrived
    for o in RESP: show(o, collapsed and st.get('responders', False))
    if st.get('slowflash'):
        on = (f // 12) % 2; FLASH_R.node_tree.nodes['Emission'].inputs[1].default_value = 3.0 if on else 0.5; FLASH_W.node_tree.nodes['Emission'].inputs[1].default_value = 0.5 if on else 3.0
    # excavator: digs, stops, or idles
    mode = st.get('boom', 'idle')
    BOOM.rotation_euler = (math.sin(f * 0.14) * 0.35 if mode == 'dig' else (0.05 if mode == 'stop' else math.sin(f * 0.03) * 0.08), P2 * 0.85, 0)
    show(NOTICE, bool(st.get('notice')) and not collapsed and p == 0)
    show(MEM, bool(st.get('memorial')))
    for i, fl in enumerate(FLAMES): s = 1 + 0.25 * math.sin(f * 0.9 + i * 2.1); fl.scale = (s, s * 1.3, s)
    fx = st.get('flash')
    if fx: FLASHO.location = tuple(fx[:3]); FLASHO.scale = (1 + 2 * fx[3],) * 3; FLASHL.location = tuple(fx[:3]); FLASHL.data.energy = 400 * fx[3]
    else: FLASHO.location = (0, -50, 0); FLASHL.data.energy = 0

# Blender stage, part 5: key/fill light, 2D character cards (emission + alpha, billboarded to camera), camera.
# ---------------- character cards ----------------
CM = 2.25
CARD_BM = None
CARDS = []
def card_mat(i):
    m = bpy.data.materials.new(f'card{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'IMG'; t.interpolation = 'Linear'
    e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Color'], e.inputs[0]); e.inputs[1].default_value = 2 ** -0.45
    nt.links.new(t.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
def get_card(i):
    while len(CARDS) <= i:
        k = len(CARDS); bm = g_plane(CM * 0.6, CM); bmesh.ops.translate(bm, vec=(0, CM / 2 - CM * 0.025, 0), verts=bm.verts)
        o = obj(f'card{k}', bm, card_mat(k), parent=ROOT, ink=0); CARDS.append(o)
    return CARDS[i]

# ---------------- camera ----------------
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.clip_start = 0.05; camd.clip_end = 400; camd.dof.use_dof = True
def B(p): return Vector((p[0], -p[2], p[1]))


# Blender stage, part 6: the per-frame driver. Reads data/frames.json (exported from your story.js in the browser),
# shows the right set, moves the camera, places the character cards, renders, and mixes dissolves. Resumable.
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def show(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v
for o_ in FXG.children_recursive: o_.hide_render = True          # FX start hidden; reveal them in animate_sets
NOCEIL = [o for o in S.objects if o.name.startswith('NOCEIL')]   # ceilings stay open so the camera can look in
CS = 1.3
IMG_CACHE = {}
def apply(f, st):
    setname = st.get('set') or st['sid']
    for k_, g_ in SETS.items(): show(g_, k_ == setname)
    for o_ in NOCEIL: o_.hide_render = True
    c_, s_, e_, col_ = SET_LOOK[setname]; bg.inputs[0].default_value = hexc(c_); bg.inputs[1].default_value = s_; sun.data.energy = e_; sun.data.color = col_
    sx = SET_X[setname]; fill.location = (sx, -9, 4); FXG.location = (sx, 0, 0)
    animate_sets(f, setname)
    C = st['cam']; cam.location = B(C['pos']); d = B(C['look']) - B(C['pos'])
    q = d.to_track_quat('-Z', 'Y'); q = q @ Quaternion((0, 0, 1), math.radians(C.get('roll', 0))); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    camd.angle_y = math.radians(C['fov'])
    D = st.get('dof', {'focus': 6, 'cinf': 0}); camd.dof.focus_distance = D['focus']; camd.dof.aperture_fstop = 2.2 if D.get('cinf', 0) > 5 else 4.5
    used = set()
    for i, a in enumerate(st['actors']):
        o = get_card(i); show(o, True); o.location = (a['x'], a['y'], a['z']); o.scale = (a['s'] * CS,) * 3
        o.rotation_euler = (0, math.atan2(C['pos'][0] - a['x'], C['pos'][2] - a['z']), 0)
        path = os.path.join(DATA, 'cards', f"c{a['id']}.webp")
        if path not in IMG_CACHE: IMG_CACHE[path] = bpy.data.images.load(path, check_existing=True)
        o.active_material.node_tree.nodes['IMG'].image = IMG_CACHE[path]; used.add(path)
    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)
    return used
if DEMO:   # no browser export: a slow orbit over each example set, 3 stills each
    FRAMES = []
    for k, (name, x0) in enumerate(SET_X.items()):
        for j, u in enumerate((0.0, 0.5, 1.0)):
            a = math.radians(-25 + 50 * u)
            FRAMES.append({'f': k * 3 + j, 'sid': name, 'set': name, 'actors': [], 'dof': {'focus': 7, 'cinf': 0},
                           'cam': {'pos': [x0 + 7 * math.sin(a), 2.0, 7 * math.cos(a) - 1], 'look': [x0, 1.4, -3], 'fov': 50, 'roll': 0}})
    FR = [fr['f'] for fr in FRAMES]
# Check-stills mode: blender -b -P scene.py -- --demo --views street --data data --out stills [--scale 0.5]
# Each view = (set, cam pos, look-at, vertical fov, roll). three.js coords (y up, street toward +z).
VIEWS = {
  'street': [
    ('street', (1.5, 1.7, 13.0), (1.5, 5.0, -2.0), 58, 0),       # wide across Flatbush Ave: the building, deli, the lot fence
    ('street', (10.5, 2.4, 4.5), (3.6, 4.2, -6.5), 52, -1.5),    # angled: the north wall with the cracks, over the fence
    ('street', (8.4, 5.0, -1.0), (8.6, -3.0, -9.5), 58, 1.0),    # over the fence into the 14 ft pit
    ('street', (5.6, 3.2, -0.3), (3.5, 3.6, -3.4), 48, 0),       # macro on the cracks
  ],
  'interiors': [
    ('hall', (60.0 - 1.2, 1.5, 2.2), (60.6, 1.5, -3.4), 56, 0),          # hallway toward the front door
    ('hall', (60.0 + 0.9, 1.6, -1.6), (61.6, 1.7, -3.45), 46, 1.0),      # the cracks by the entrance
    ('records', (90.0 + 0.6, 1.5, 1.4), (90.5, 0.95, -0.2), 44, 0),       # macro: the survey folder in the open drawer
    ('records', (90.0 - 2.0, 1.7, 3.0), (90.6, 1.4, -0.8), 60, -1.0),     # pull back: the room, the window onto the night street
  ],
  'night': [
    ('street', (1.5, 1.7, 13.0), (1.5, 5.0, -2.0), 58, 0, {'look': 'dusk'}),                          # October dusk
    ('street', (2.0, 1.8, 14.0), (2.5, 4.4, -2.0), 60, 0, {'look': 'night'}),                         # November night, still standing
    ('street', (-0.5, 2.8, 12.0), (2.0, 2.4, -3.0), 62, -1.0, {'look': 'night', 'state': 'collapsed'}),  # after: rubble, truck, floodlights
    ('street', (7.0, 2.3, 3.2), (3.0, 1.6, -4.5), 52, 1.5, {'look': 'night', 'state': 'collapsed'}),   # rescue close: the mound
  ],
}
if '--views' in argv and '--midshots' not in argv:
    want = arg('--views', 'street').split(',')
    FRAMES = []
    for name in want:
        for v in VIEWS[name]:
            sname, p, l, fov, roll = v[:5]; extra = v[5] if len(v) > 5 else {}
            FRAMES.append({'f': len(FRAMES), 'sid': sname, 'set': sname, 'actors': [], 'dof': {'focus': 8, 'cinf': 0}, 'cam': {'pos': list(p), 'look': list(l), 'fov': fov, 'roll': roll}, **extra})
    FR = [fr['f'] for fr in FRAMES]

# per-frame lighting look + collapse state on top of the kit's apply()
_apply_kit = apply
def apply(f, st):
    used = _apply_kit(f, st); look_and_state(f, st); return used


# --raw: "under the hood" views of one exported frame (raw object colours / textured cards seen from the side)
N = int(arg('--rawframe', '1241')); base = dict(next(fr for fr in FRAMES if fr['f'] == N)); base.pop('blend', None); ORIG = base['cam']['pos']
VIEWS_RAW = [((14.0, 16.0, 20.0), (3.0, 0.0, -5.0), 42, 'RANDOM'), ((14.0, 16.0, 20.0), (3.0, 0.0, -5.0), 42, 'TEXTURE'), ((1.6, 4.6, 3.4), (3.3, 1.3, -0.3), 52, 'TEXTURE'), ((0.9, 2.2, 2.2), (2.6, 1.6, -0.4), 50, 'TEXTURE')]
FRAMES = []
for i, (p, l, fov, mode) in enumerate(VIEWS_RAW):
    fr = dict(base); fr['f'] = i; fr['cam'] = {'pos': list(p), 'look': list(l), 'fov': fov, 'roll': 0}; fr['dof'] = {'focus': 25, 'cinf': 0}; fr['mode'] = mode; FRAMES.append(fr)
FR = [fr['f'] for fr in FRAMES]
S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.show_cavity = True; S.display.shading.show_object_outline = True
camd.dof.use_dof = False
_apply_raw = apply
def apply(f, st):
    used = _apply_raw(f, st); S.display.shading.color_type = st.get('mode', 'TEXTURE')
    for i, a in enumerate(st['actors']):   # cards keep facing the ORIGINAL shot camera, so from the side you see they are flat
        CARDS[i].rotation_euler = (0, math.atan2(ORIG[0] - a['x'], ORIG[2] - a['z']), 0)
    return used

import time
BYF = {fr['f']: fr for fr in FRAMES}
def render_to(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
def mix(pa, pb, w, outp):
    import numpy as np
    A = bpy.data.images.load(pa); Bi = bpy.data.images.load(pb); n = A.size[0] * A.size[1] * 4
    a = np.empty(n, np.float32); b = np.empty(n, np.float32); A.pixels.foreach_get(a); Bi.pixels.foreach_get(b)
    A.pixels.foreach_set(a * (1 - w) + b * w); A.save_render(outp, scene=S)
    bpy.data.images.remove(A); bpy.data.images.remove(Bi)
t0 = time.time(); n = 0
for f in FR:
    outp = os.path.join(OUT, f'f{f:04d}.jpg')
    if RESUME and os.path.exists(outp): continue
    fr = BYF[f]; S.frame_set(f)
    used = apply(f, fr)
    if 'blend' in fr:     # moving dissolve between shots: render both states and mix
        ta, tb = os.path.join(OUT, '_a.jpg'), os.path.join(OUT, '_b.jpg')
        render_to(ta); used |= apply(f, fr['blend']); render_to(tb); mix(ta, tb, fr['blend']['w'], outp)
    else: render_to(outp)
    for pth in list(IMG_CACHE):
        if pth not in used: bpy.data.images.remove(IMG_CACHE.pop(pth))
    n += 1
    if n % 25 == 0: print(f'frame {f}  avg {(time.time() - t0) / n:.2f} s/frame', flush=True)
print(f'done {n} frames, {(time.time() - t0) / max(n, 1):.2f} s/frame')
