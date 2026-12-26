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

# Pax Silica (Philippines) sets, three.js Y-up coords under ROOT. Camera usually on the road (+z) looking north (-z).
# 'site'  (x 0):  provincial road, rice paddies + carabao + egrets (west), bahay kubo + sari-sari store, the empty 4,000-acre site with
#                 survey stakes and the billboard (centre/east), fishpond (far east), old air-base hangars + tower and a volcano in the haze.
# 'room'  (x 90): the "club" round table with country cards, a giant chip, server rack, ore; a senate-hearing podium; the DRAFT agreement.
SETS = {}; SET_X = {}; SET_LOOK = {}
TRIM = mat_toon('#f1ece2', 0.6); IRON = mat_toon('#23211f', 0.5, 0.3); DARK = mat_toon('#2e2a28')
def tex(name, w, h, tile=1.0, **k): return mat_tex(name, rep=(max(1, round(w / tile, 2)), max(1, round(h / tile, 2))), **k)
def plane(name, w, h, m, loc, rot=(0, 0, 0), parent=None): return obj(name, g_plane(w, h), m, loc, rot, parent, ink=0)
def box(name, w, h, d, m, loc, parent, ink=0.008, rot=(0, 0, 0), **k): return obj(name, g_box(w, h, d), m, loc, rot, parent, ink=ink, **k)
rr = random.Random(7)

# ======================= SITE =======================
SET_X['site'] = 0; ST = grp('set_site', (0, 0, 0)); SETS['site'] = ST
SET_LOOK['site'] = ('#bcd6ec', 0.9, 2.8, (1.0, 0.95, 0.85))
plane('ground', 260, 220, tex('grass', 260, 220, 4), (0, -0.02, -80), (-P2, 0, 0), ST)
plane('road', 260, 6.0, tex('asphalt', 260, 6, 4), (0, 0.0, 3.0), (-P2, 0, 0), ST)
for i in range(-30, 31): box('lane', 1.8, 0.012, 0.12, mat_toon('#f4f1e6', 0.6), (i * 4.0, 0.006, 3.0), ST, ink=0)
for z in (-0.2, 6.2): plane('shoulder', 260, 1.2, tex('dirt', 260, 1.2, 2), (0, 0.004, z), (-P2, 0, 0), ST)
# --- rice paddies (west): water plots with rice rows, raised earth dikes, egrets, a carabao ---
PADDY = grp('paddies', (-26, 0, -20), parent=ST)
for i in range(4):
    for j in range(4):
        plane('plot', 7.6, 7.6, tex('paddy', 7.6, 7.6, 2.5), (-12 + i * 8, 0.03, 12 - j * 8), (-P2, 0, 0), PADDY)
for i in range(5): box('dike', 0.5, 0.22, 32.4, tex('dirt', 0.5, 32, 1), (-16 + i * 8, 0.11, 0), PADDY, ink=0.004)
for j in range(5): box('dike', 32.4, 0.22, 0.5, tex('dirt', 32, 0.5, 1), (0, 0.11, 16 - j * 8), PADDY, ink=0.004)
EGRETS = []
for k, (x, z) in enumerate([(-6, 9), (-5.2, 10.2), (2.5, 4), (7.5, 11), (-9, 1)]):
    e = grp('egret', (x, 0.03, z), parent=PADDY); EGRETS.append(e)
    obj('eb', g_sphere(0.16, 10, 8), mat_toon('#fbfaf6', 0.6), (0, 0.45, 0), parent=e, ink=0.003, smooth=True)
    obj('en', g_tube([(0.1, 0.5, 0), (0.18, 0.75, 0), (0.26, 0.82, 0)], 0.03, 6), mat_toon('#fbfaf6', 0.6), parent=e, ink=0.002)
    obj('ebk', g_cone(0.025, 0.14, 6), mat_toon('#e8b830'), (0.36, 0.82, 0), (0, 0, -P2), e, ink=0)
    for s in (-1, 1): obj('eleg', g_cyl(0.008, 0.008, 0.36, 4), DARK, (0, 0.18, s * 0.05), parent=e, ink=0)
CARABAO = grp('carabao', (5.5, 0.03, 0.5), (0, 0.5, 0), parent=PADDY)
CBM = mat_toon('#5a5560', 0.7)
obj('cb_body', g_rbox(1.9, 0.9, 0.9, 0.3, 3), CBM, (0, 0.95, 0), parent=CARABAO, ink=0.012)
CB_HEAD = grp('cb_head', (1.1, 1.05, 0), parent=CARABAO)
obj('cb_h', g_rbox(0.6, 0.5, 0.5, 0.18, 3), CBM, (0.25, 0, 0), parent=CB_HEAD, ink=0.008)
for s in (-1, 1): obj('cb_horn', g_tube([(0.2, 0.25, s * 0.2), (0.1, 0.4, s * 0.55), (-0.25, 0.45, s * 0.6)], 0.05, 6), mat_toon('#d9cfbf', 0.5), parent=CB_HEAD, ink=0.003)
for dx in (-0.65, 0.6):
    for s in (-1, 1): obj('cb_leg', g_cyl(0.11, 0.12, 0.6, 8), CBM, (dx, 0.3, s * 0.3), parent=CARABAO, ink=0.004)
CB_TAIL = obj('cb_tail', g_tube([(-0.95, 1.1, 0), (-1.1, 0.8, 0), (-1.1, 0.5, 0)], 0.035, 5), CBM, parent=CARABAO, ink=0.002)
# --- bahay kubo (nipa hut on stilts) + sari-sari store + laundry line ---
KUBO = grp('kubo', (-9.0, 0, -6.5), parent=ST)
for x in (-1.6, 1.6):
    for z in (-1.4, 1.4): obj('stilt', g_cyl(0.09, 0.1, 1.2, 8), tex('bamboo', 0.3, 1.2, 0.3), (x, 0.6, z), parent=KUBO, ink=0.004)
box('floor', 3.6, 0.15, 3.2, tex('bamboo', 3.6, 3.2, 0.8), (0, 1.25, 0), KUBO, ink=0.008)
for (x, z, w, d, ry) in [(0, -1.55, 3.4, 0.08, 0), (-1.75, 0, 3.0, 0.08, P2), (1.75, 0, 3.0, 0.08, P2)]:
    box('wall', w, 1.5, d, tex('bamboo', w, 1.5, 0.6), (x, 2.05, z), KUBO, ink=0.006, rot=(0, ry, 0))
box('wall_f_l', 1.1, 1.5, 0.08, tex('bamboo', 1.1, 1.5, 0.6), (-1.15, 2.05, 1.55), KUBO, ink=0.006); box('wall_f_r', 1.1, 1.5, 0.08, tex('bamboo', 1.1, 1.5, 0.6), (1.15, 2.05, 1.55), KUBO, ink=0.006)
for s in (-1, 1): obj('roof', g_box(4.4, 0.12, 2.6), tex('thatch', 4.4, 2.6, 1.0), (0, 3.45, s * 0.95), (s * -0.75, 0, 0), KUBO, ink=0.012)
box('porch', 3.6, 0.12, 1.4, tex('bamboo', 3.6, 1.4, 0.8), (0, 1.25, 2.3), KUBO, ink=0.006)
for i in range(4): box('ladder', 0.9, 0.06, 0.1, tex('bamboo', 0.9, 0.1, 0.3), (0.6, 0.3 + i * 0.3, 3.1 + i * 0.06), KUBO, ink=0.002)
for i in range(3): obj('pot', g_cyl(0.18, 0.14, 0.3, 10), mat_toon(['#c05a3a', '#3f8f6f', '#c05a3a'][i], 0.6), (-1.4 + i * 0.45, 1.46, 2.7), parent=KUBO, ink=0.004)
STORE = grp('store', (-15.5, 0, -2.6), parent=ST)
box('st_body', 3.4, 2.6, 2.6, tex('concrete', 3.4, 2.6, 1.0), (0, 1.3, 0), STORE, ink=0.012)
plane('st_win', 2.6, 1.0, mat_tex('win3', rep=(2, 1), unlit=True), (0, 1.4, 1.31), parent=STORE)
for i in range(6): box('st_bar', 0.04, 1.0, 0.04, IRON, (-1.2 + i * 0.48, 1.4, 1.36), STORE, ink=0.001)
plane('st_sign', 3.2, 0.9, mat_tex('sarisari', unlit=True), (0, 2.55, 1.34), parent=STORE)
obj('st_roof', g_box(3.9, 0.08, 3.2), tex('corrugated', 3.9, 3.2, 1.0), (0, 2.75, 0.2), (0.12, 0, 0), STORE, ink=0.008)
box('st_bench', 1.6, 0.08, 0.4, tex('bamboo', 1.6, 0.4, 0.8), (0.4, 0.45, 1.9), STORE, ink=0.004)
for i in range(3): obj('crate', g_box(0.4, 0.3, 0.3), mat_toon('#d63a30', 0.5), (-1.2 + i * 0.45, 0.15, 1.7), parent=STORE, ink=0.004)
LAUNDRY = []
for s in (-1, 1): obj('cl_post', g_cyl(0.04, 0.05, 1.9, 6), tex('bamboo', 0.1, 1.9, 0.3), (-12.5 + s * 1.8, 0.95, -4.5), parent=ST, ink=0.003)
obj('cl_line', g_tube([(-14.3, 1.85, -4.5), (-10.7, 1.85, -4.5)], 0.01, 4), DARK, parent=ST, ink=0)
for i, c in enumerate(['#d63a30', '#f2c14e', '#2f6fb5', '#f4f1e6', '#3f9f52']):
    LAUNDRY.append(obj('cloth', g_box(0.5, 0.65, 0.02), mat_toon(c, 0.7), (-13.9 + i * 0.75, 1.5, -4.5), parent=ST, ink=0.003))
# --- coconut palms ---
PALMS = []
def palm(x, z, h=7.0, lean=0.15):
    p = grp('palm', (x, 0, z), parent=ST); PALMS.append(p)
    pts = [(0, 0, 0), (lean * 1.5, h * 0.35, 0), (lean * 3.5, h * 0.7, 0.1), (lean * 5, h, 0.2)]
    obj('trunk', g_tube(pts, 0.17, 8), mat_toon('#8a7258', 0.8), parent=p, ink=0.008)
    top = pts[-1]
    for k in range(8):
        a = k * math.pi / 4; L = 2.6
        obj('frond', g_tube([top, (top[0] + L * 0.55 * math.cos(a), top[1] + 0.5, top[2] + L * 0.55 * math.sin(a)), (top[0] + L * math.cos(a), top[1] - 0.6, top[2] + L * math.sin(a))], 0.14, 4), mat_toon(['#4f8f3a', '#5fa046'][k % 2], 0.7), parent=p, ink=0.006)
    for k in range(3): obj('coco', g_sphere(0.16, 8, 6), mat_toon('#6a8a3a', 0.6), (top[0] + 0.15 * math.cos(k * 2), top[1] - 0.25, top[2] + 0.15 * math.sin(k * 2)), parent=p, ink=0.003)
for (x, z, h, l) in [(-19, -1.0, 7.5, 0.2), (-4.5, -1.6, 6.5, -0.12), (-11, -9.5, 8, 0.1), (16, -1.2, 7, 0.16), (29, -2.0, 8, -0.1), (-30, -6, 7, 0.12), (35, -12, 7.5, 0.1)]:
    palm(x, z, h, l)
# --- the site (east of the hut): empty cleared land, survey stakes with pink ribbons, the billboard, a site container, a pickup ---
SITE = grp('the_site', (9.0, 0, -6.0), parent=ST)
plane('cleared', 26, 30, tex('grass_dry', 26, 30, 4), (0, 0.01, -12), (-P2, 0, 0), SITE)
STAKES = []
for i in range(7):
    for j in range(6):
        x, z = -11 + i * 3.6, -1 - j * 4.2
        s = obj('stake', g_box(0.05, 0.7, 0.05), mat_toon('#c9a46a', 0.7), (x, 0.35, z), parent=SITE, ink=0.002, share='stake')
        obj('ribbon', g_box(0.12, 0.06, 0.02), mat_toon('#f25a9a', 0.5), (x + 0.05, 0.66, z), parent=SITE, ink=0, share='ribbon'); STAKES.append(s)
obj('survey_line', g_tube([(-11, 0.5, -1), (11, 0.5, -1)], 0.008, 4), mat_toon('#f25a9a'), parent=SITE, ink=0)
BB = grp('billboard', (0.5, 0, 1.4), parent=SITE)
for s in (-1, 1): box('bb_post', 0.15, 3.0, 0.15, IRON, (s * 1.9, 1.5, 0), BB, ink=0.004)
box('bb_back', 4.5, 2.3, 0.1, mat_toon('#f4f1e6'), (0, 3.85, -0.06), BB, ink=0.01)
plane('bb_face', 4.3, 2.15, mat_tex('billboard'), (0, 3.85, 0.0), parent=BB)
plane('acres', 1.8, 0.68, mat_tex('acres'), (3.6, 1.0, 0.6), parent=SITE)
for s in (-1, 1): box('ac_post', 0.08, 1.0, 0.08, mat_toon('#c9a46a'), (3.6 + s * 0.8, 0.5, 0.55), SITE, ink=0.002)
box('container', 2.4, 2.5, 6.0, tex('container', 6, 2.5, 1.0), (8.5, 1.25, -5.0), SITE, ink=0.014, rot=(0, 0.2, 0))
PICKUP, PICKUP_W = make_car(SITE, body='#f4f1e6', loc=(6.0, 0, -1.0), ry=0.4)
# the planned factory park (shown rising on the 'future' cue): clean white halls with blue glass
FUTURE = grp('future', (0, 0, 0), parent=SITE); FUT = []
for k, (x, z, w, h, d) in enumerate([(-6, -10, 6, 4.5, 8), (2, -12, 7, 6, 9), (9, -9, 5, 3.5, 6), (-2, -20, 9, 5, 7), (8, -19, 5, 8, 5)]):
    f = grp('hall', (x, 0, z), parent=FUTURE); FUT.append(f)
    box('h_body', w, h, d, mat_toon('#f4f6f8', 0.4, 0.3), (0, h / 2, 0), f, ink=0.014)
    plane('h_glass', w * 0.8, h * 0.35, mat_toon('#5f9fd8', 0.15, 0.6), (0, h * 0.6, d / 2 + 0.01), parent=f)
    box('h_roof', w + 0.3, 0.15, d + 0.3, mat_toon('#cfd6dd', 0.5), (0, h + 0.07, 0), f, ink=0.006)
    for i in range(int(w / 1.6)): box('h_panel', 1.2, 0.05, 1.6, mat_toon('#2f4f7a', 0.2, 0.5), (-w / 2 + 0.9 + i * 1.6, h + 0.17, 0), f, ink=0.002)
# --- fishpond (east): water, bamboo poles, a hut on stilts ---
POND = grp('fishpond', (27, 0, -10), parent=ST)
plane('pond', 12, 9, mat_toon('#5f9fb0', 0.15, 0.6), (0, 0.04, 0), (-P2, 0, 0), POND)
for i in range(14): obj('pole', g_cyl(0.04, 0.04, 1.4, 5), tex('bamboo', 0.1, 1.4, 0.3), (-5.5 + i * 0.85, 0.6, -4.2 + (i % 3) * 0.1), parent=POND, ink=0.002)
box('bank', 12.6, 0.3, 0.5, tex('dirt', 12, 0.5, 1), (0, 0.15, 4.7), POND, ink=0.004)
HUT2 = grp('pond_hut', (3.5, 0, -1.0), parent=POND)
for x in (-0.8, 0.8):
    for z in (-0.7, 0.7): obj('stilt', g_cyl(0.06, 0.07, 1.4, 6), tex('bamboo', 0.2, 1.4, 0.3), (x, 0.7, z), parent=HUT2, ink=0.003)
box('h2_floor', 2.0, 0.1, 1.8, tex('bamboo', 2, 1.8, 0.8), (0, 1.4, 0), HUT2, ink=0.004)
obj('h2_roof', g_cone(1.7, 1.2, 4), tex('thatch', 3, 1.2, 1), (0, 2.6, 0), (0, math.pi / 4, 0), HUT2, ink=0.01)
# --- the road: a jeepney and a tricycle drive through ---
JEEP = grp('jeepney', (-60, 0, 1.6), parent=ST)
box('j_body', 5.2, 1.6, 2.0, mat_toon('#eeeae0', 0.4), (0, 1.3, 0), JEEP, ink=0.014)
for k, c in enumerate(['#d63a30', '#f2c14e', '#2f6fb5', '#3f9f52']): box('j_stripe', 5.22, 0.09, 2.02, mat_toon(c, 0.5), (0, 0.72 + k * 0.12, 0), JEEP, ink=0)
for sd in (-1, 1): plane('j_sign', 2.6, 0.5, mat_tex('jeepney', unlit=True), (-0.4, 2.0, sd * 1.012), (0, 0 if sd > 0 else math.pi, 0), JEEP)
box('j_roof', 5.4, 0.15, 2.1, mat_toon('#f4f1e6', 0.4), (0, 2.25, 0), JEEP, ink=0.008)
box('j_hood', 1.4, 0.8, 1.9, mat_toon('#c9ccd0', 0.3, 0.7), (3.2, 0.95, 0), JEEP, ink=0.01)
obj('j_horse', g_cone(0.12, 0.35, 6), mat_toon('#e5c158', 0.3, 0.7), (3.9, 1.5, 0), parent=JEEP, ink=0.003)
for s in (-1, 1): box('j_window', 3.6, 0.5, 0.02, mat_toon('#2a2d36', 0.3), (-0.3, 1.75, s * 1.01), JEEP, ink=0)
JEEP_W = [tire(JEEP, (dx, 0.42, s * 0.95), 0.42, white=False) for dx in (-1.6, 2.6) for s in (-1, 1)]
TRIKE = grp('tricycle', (60, 0, 4.4), parent=ST)
box('t_side', 1.4, 1.3, 1.1, mat_toon('#2f6fb5', 0.5), (0, 0.95, 0.5), TRIKE, ink=0.01)
box('t_roof', 1.6, 0.08, 1.3, mat_toon('#d63a30', 0.5), (0, 1.7, 0.5), TRIKE, ink=0.006)
box('t_moto', 1.4, 0.6, 0.35, mat_toon('#2a2d36', 0.4), (0, 0.65, -0.35), TRIKE, ink=0.006)
TRIKE_W = [tire(TRIKE, (dx, 0.3, z), 0.3, white=False) for (dx, z) in ((-0.5, -0.35), (0.5, -0.35), (0, 1.05))]
# --- far background: old air-base hangars + control tower, a volcano in the haze, clouds ---
BASE = grp('airbase', (34, 0, -55), parent=ST)
for k in range(3):
    h = grp('hangar', (k * 11 - 8, 0, 0), parent=BASE)
    obj('hg', g_cyl(4.0, 4.0, 10, 20), tex('corrugated', 12, 10, 2), (0, 0, 0), (P2, 0, 0), h, ink=0.02)   # lying along z: a half-buried arched hangar
    plane('hg_door', 6, 3.6, mat_toon('#4a4e54'), (0, 1.8, 5.02), parent=h)
TOWER = grp('tower', (22, 0, -6), parent=BASE)
box('tw_shaft', 1.6, 9, 1.6, mat_toon('#d8d0c0', 0.8), (0, 4.5, 0), TOWER, ink=0.012)
box('tw_cab', 3.0, 1.6, 3.0, mat_toon('#5f7f9f', 0.3, 0.5), (0, 9.8, 0), TOWER, ink=0.012)
box('tw_top', 3.4, 0.25, 3.4, mat_toon('#d8d0c0'), (0, 10.7, 0), TOWER, ink=0.006)
obj('volcano', g_cone(55, 26, 24), mat_toon('#8fae9a', 0.9), (-45, 0, -170), parent=ST, ink=0.0, shadow=False)
for i in range(10):
    h = 3 + (i * 37 % 5); box('treeline%d' % i, 14, h, 4, mat_toon('#6f9a5a', 0.9), (-70 + i * 15, h / 2, -95 - (i % 3) * 6), ST, ink=0.0, shadow=False)
HAZE = [plane('haze%d' % i, 300, 80, mat_fade('#e3eef6'), (0, 30, z), parent=ST) for i, z in enumerate((-70.0, -120.0))]
for h_ in HAZE: set_alpha(h_.active_material, 0.3)
CLOUDS = []
for i in range(7):
    c = grp('cloud', (-60 + i * 20, 28 + (i % 3) * 3, -90), parent=ST); CLOUDS.append(c)
    for k in range(3): obj('puff', g_sphere(4.0 - k * 0.6, 12, 8), mat_toon('#ffffff', 0.9), (k * 3.6 - 3.6, 0.6 * (k % 2), 0), parent=c, ink=0.03, smooth=True)

# ======================= ROOM (the club table, the hearing podium, the draft) =======================
SET_X['room'] = 90; RM = grp('set_room', (90, 0, 0)); SETS['room'] = RM
SET_LOOK['room'] = ('#e8dcc8', 0.9, 1.2, (1.0, 0.94, 0.85))
room(RM, 12.0, 10.0, 3.6, mat_toon('#e9e1cf', 0.8), tex('concrete', 12, 10, 1.2), ceilcol='#f2ead8', ink_trim='#5a3b2a')
plane('wains', 12, 1.0, mat_toon('#7a5236', 0.6), (0, 0.5, -4.98), parent=RM)
plane('pax_sign', 3.4, 0.86, mat_tex('paxsilica', unlit=True), (-2.2, 2.7, -4.97), parent=RM)
TABLE = grp('club_table', (-2.2, 0, -1.2), parent=RM)
obj('tbl_top', g_cyl(2.0, 2.0, 0.1, 40), mat_toon('#6f4a32', 0.5), (0, 0.78, 0), parent=TABLE, ink=0.012)
obj('tbl_leg', g_cyl(0.3, 0.5, 0.75, 16), mat_toon('#4a3222', 0.6), (0, 0.38, 0), parent=TABLE, ink=0.008)
CARDS_PL = []
for k, c in enumerate(['USA', 'JAPAN', 'SKOREA', 'SINGAPORE', 'UK', 'AUSTRALIA', 'ISRAEL', 'PHILIPPINES']):
    a = math.pi * 0.15 + k * (math.pi * 1.7 / 7); x, z = 1.6 * math.cos(a), 1.6 * math.sin(a)
    pc = grp('placard', (x, 0.83, z), (0, -a + P2, 0), parent=TABLE); CARDS_PL.append(pc)
    obj('pl_tent', g_box(0.6, 0.2, 0.02), mat_toon('#f6f3ee'), (0, 0.1, 0), (-0.25, 0, 0), pc, ink=0.003)
    plane('pl_face', 0.56, 0.18, mat_tex('pl_' + c), (0, 0.1, 0.025), (-0.25, 0, 0), pc)
    obj('chair', g_rbox(0.6, 0.9, 0.6, 0.06, 2), mat_toon('#24365e', 0.6), (2.4 * math.cos(a) - x, -0.4, 2.4 * math.sin(a) - z), parent=pc, ink=0.008)
CHIP = grp('chip', (0, 0.9, 0), parent=TABLE)
box('chip_body', 0.9, 0.12, 0.9, mat_toon('#1f5a3a', 0.3, 0.4), (0, 0, 0), CHIP, ink=0.008)
plane('chip_face', 0.8, 0.8, mat_tex('chipface'), (0, 0.065, 0), (-P2, 0, 0), CHIP)
for i in range(8):
    for s in (-1, 1):
        box('pin', 0.05, 0.03, 0.14, mat_toon('#e5c158', 0.3, 0.7), (-0.35 + i * 0.1, -0.03, s * 0.5), CHIP, ink=0)
        box('pin', 0.14, 0.03, 0.05, mat_toon('#e5c158', 0.3, 0.7), (s * 0.5, -0.03, -0.35 + i * 0.1), CHIP, ink=0)
for k in range(5): obj('ore', g_octa(0.12 + 0.04 * (k % 2)), mat_toon(['#6a6f60', '#8a7a5a', '#4a5a5a'][k % 3], 0.6), (0.9 + 0.15 * k, 0.9, -0.5 + 0.12 * (k % 2)), (k, k * 2, 0), TABLE, ink=0.003)
RACK = grp('server', (3.6, 0, -4.2), parent=RM)
box('rk_body', 1.0, 2.2, 1.0, mat_toon('#2a2d36', 0.4), (0, 1.1, 0), RACK, ink=0.012)
LEDS = [obj('led', g_box(0.06, 0.03, 0.01), mat_emit('#5fe08a', 3), (-0.3 + (i % 5) * 0.12, 0.4 + (i // 5) * 0.3, 0.51), parent=RACK, ink=0) for i in range(30)]
POD = grp('podium', (3.4, 0, 0.8), parent=RM)
box('pd_body', 1.4, 1.15, 0.7, mat_toon('#6f4a32', 0.5), (0, 0.58, 0), POD, ink=0.012)
plane('pd_sign', 1.2, 0.26, mat_tex('hearing', unlit=True), (0, 0.85, 0.36), parent=POD)
for s in (-1, 1): obj('mic', g_tube([(s * 0.25, 1.15, 0), (s * 0.2, 1.45, 0.25)], 0.015, 5), DARK, parent=POD, ink=0)
DESK = grp('desk', (-4.4, 0, 2.2), parent=RM)
box('dk_top', 2.0, 0.08, 1.0, mat_toon('#6f4a32', 0.5), (0, 0.76, 0), DESK, ink=0.008)
for (dx, dz) in [(-0.9, -0.4), (0.9, -0.4), (-0.9, 0.4), (0.9, 0.4)]: box('dk_leg', 0.06, 0.74, 0.06, mat_toon('#4a3222'), (dx, 0.37, dz), DESK, ink=0.002)
DRAFT = obj('draft_doc', g_box(0.42, 0.02, 0.55), mat_toon('#f6f1e2'), (0.1, 0.81, 0), (0, 0.15, 0), DESK, ink=0.003)
plane('draft_face', 0.4, 0.52, mat_tex('draft'), (0.1, 0.822, 0), (-P2, 0, -0.15), DESK)
obj('pen', g_cyl(0.01, 0.01, 0.16, 6), DARK, (0.42, 0.81, 0.1), (0, 0, P2), DESK, ink=0)
FAN = grp('fan', (0, 3.45, 0), parent=RM)
obj('fan_hub', g_cyl(0.12, 0.12, 0.12, 12), mat_toon('#d9d4c4'), (0, 0, 0), parent=FAN, ink=0.004)
FAN_B = [obj('blade', g_box(1.1, 0.02, 0.18), mat_toon('#a07850', 0.6), (0.6 * math.cos(k * 2.094), -0.05, 0.6 * math.sin(k * 2.094)), (0, -k * 2.094, 0), FAN, ink=0.003) for k in range(3)]
plane('rm_window', 2.4, 1.6, mat_fade('#bcd6ec'), (5.98, 2.0, -1.0), (0, -P2, 0), RM)
for (dz, dy, ww, hh) in [(0, 0.82, 2.5, 0.08), (0, -0.82, 2.5, 0.08), (-1.22, 0, 0.08, 1.7), (1.22, 0, 0.08, 1.7), (0, 0, 0.06, 1.6)]:
    box('rwtrim', 0.08, hh, ww if abs(dy) > 0 else 0.08, TRIM, (5.96, 2.0 + dy, -1.0 + dz), RM, ink=0.003)
lamp(RM, -2.2, 3.0, -1.2, energy=260, col=(1.0, 0.92, 0.8)); lamp(RM, 3.4, 3.0, 0.8, energy=160, col=(1.0, 0.92, 0.8))


# --- detail pass: roadside life (power poles + wires, houses, bananas, bushes, cogon, bamboo fence) ---
POLES = []
for i in range(-6, 8):
    x = i * 8.0 - 2; pl = grp('pole', (x, 0, -0.9), parent=ST); POLES.append((x, pl))
    obj('pl_post', g_cyl(0.11, 0.14, 7.5, 8), mat_toon('#9a948a', 0.8), (0, 3.75, 0), parent=pl, ink=0.006)
    box('pl_arm', 1.6, 0.1, 0.1, mat_toon('#6a5a4a'), (0, 7.0, 0), pl, ink=0.003)
    obj('pl_tf', g_cyl(0.25, 0.25, 0.6, 10), mat_toon('#7a8088', 0.5), (0.35, 6.3, 0.2), parent=pl, ink=0.004) if i % 3 == 0 else None
for k in range(len(POLES) - 1):
    (xa, _), (xb, _) = POLES[k], POLES[k + 1]
    for dz, dy in ((-0.6, 7.05), (0.6, 7.05), (0.0, 6.6)):
        pts = [(xa + (xb - xa) * t, dy - 0.7 * math.sin(math.pi * t), -0.9 + dz * 0.5) for t in (0, 0.25, 0.5, 0.75, 1)]
        obj('wire', g_tube(pts, 0.012, 4), DARK, parent=ST, ink=0)
for i, (x, c) in enumerate([(-34, '#e8c27a'), (-27.5, '#9fc4d8'), (21.5, '#e8a0a0'), (36.5, '#bfe0a8')]):
    hs = grp('house', (x, 0, -3.4), parent=ST)
    box('hs_body', 4.6, 2.8, 4.0, mat_toon(c, 0.8), (0, 1.4, 0), hs, ink=0.014)
    obj('hs_roof', g_box(5.2, 0.08, 4.8), tex('corrugated', 5, 4.8, 1.0), (0, 3.05, 0.1), (0.14, 0, 0), hs, ink=0.008)
    plane('hs_win', 1.1, 0.9, mat_tex('win%d' % (i % 3)), (-1.1, 1.6, 2.02), parent=hs); plane('hs_door', 0.9, 1.9, mat_toon('#7a4a30'), (1.0, 0.95, 2.02), parent=hs)
    for j in range(4): obj('hs_plant', g_sphere(0.28, 8, 6), mat_toon('#5f9a45', 0.7), (-1.9 + j * 0.5, 0.25, 2.4), parent=hs, ink=0.004, smooth=True)
def banana(x, z):
    b = grp('banana', (x, 0, z), parent=ST)
    obj('bn_trunk', g_cyl(0.12, 0.16, 1.8, 8), mat_toon('#7f9a4a', 0.7), (0, 0.9, 0), parent=b, ink=0.005)
    for k in range(6):
        a = k * 1.05; obj('bn_leaf', g_box(1.6, 0.03, 0.45), mat_toon(['#5fa046', '#6fb24f'][k % 2], 0.7), (0.7 * math.cos(a), 1.95, 0.7 * math.sin(a)), (0, -a, -0.35), b, ink=0.004)
for (x, z) in [(-26.5, -2.4), (-6.5, -2.2), (-2.0, -8.5), (14.0, -2.4), (25.0, -2.6), (-38, -2.2)]: banana(x, z)
for k in range(40):
    x = rr.uniform(-45, 45); z = rr.uniform(-3.2, -1.4)
    if -4 < x < 1: continue
    obj('bush', g_sphere(0.35 + rr.random() * 0.35, 8, 6), mat_toon(rr.choice(['#5f9a45', '#6f9a3a', '#4f8a3a']), 0.8), (x, 0.25, z), parent=ST, ink=0.005, smooth=True)
for k in range(30):
    x = rr.uniform(-2, 22); z = rr.uniform(-34, -4); obj('cogon', g_cone(0.25, 0.9, 6), mat_toon('#b9b06a', 0.8), (x, 0.45, z), parent=ST, ink=0.003)
for i in range(30):
    x = -4.5 + i * 0.95; obj('fence_post', g_cyl(0.05, 0.05, 1.3, 6), tex('bamboo', 0.12, 1.3, 0.3), (x, 0.65, -4.2), parent=ST, ink=0.002)
for dy in (0.45, 1.0): obj('fence_rail', g_tube([(-4.5, dy, -4.2), (23.0, dy, -4.2)], 0.035, 5), tex('bamboo', 0.1, 28, 0.3), parent=ST, ink=0.002)

def animate_sets(f, setname):
    if setname == 'site':
        for i, c in enumerate(CLOUDS): c.location = (-60 + i * 20 + f * 0.012, c.location[1], c.location[2])
        for i, e in enumerate(EGRETS): e.rotation_euler = (0, math.sin(f * 0.04 + i * 1.3) * 0.5, 0); e.children[1].rotation_euler = (0, 0, max(0, math.sin(f * 0.09 + i)) * 0.5)
        CB_HEAD.rotation_euler = (0, 0, -0.25 - 0.2 * max(0, math.sin(f * 0.05))); CB_TAIL.rotation_euler = (math.sin(f * 0.3) * 0.5, 0, 0)
        for i, l in enumerate(LAUNDRY): l.rotation_euler = (math.sin(f * 0.12 + i) * 0.25, 0, 0)
        for i, p in enumerate(PALMS): p.rotation_euler = (math.sin(f * 0.03 + i) * 0.012, 0, math.sin(f * 0.025 + i * 2) * 0.015)
        JEEP.location = (-200, 0, 1.6)   # parked off-set unless a shot's 'jeep' cue drives it through (look_and_state)
        for w in JEEP_W: w.rotation_euler = (f * 0.5, 0, 0)
        TRIKE.location = (60 - f * 0.16, 0, 4.4); TRIKE.rotation_euler = (0, math.pi, 0)
    if setname == 'room':
        FAN.rotation_euler = (0, f * 0.25, 0)
        for i, l in enumerate(LEDS): l.hide_render = ((f // 6 + i * 7) % 5) == 0

LOOKS = {'day': ('#bcd6ec', 0.9, 2.8, (1.0, 0.95, 0.85), 350), 'dusk': ('#a9b8de', 0.62, 1.6, (1.0, 0.74, 0.55), 330)}
SITE_LOC0 = {f.name: tuple(f.location) for f in FUT}
def look_and_state(f, st):
    if st.get('set') == 'site':
        L = LOOKS[st.get('look', 'day')]; bg.inputs[0].default_value = hexc(L[0]); bg.inputs[1].default_value = L[1]; sun.data.energy = L[2]; sun.data.color = L[3]; fill.data.energy = L[4]
        u = st.get('future', 0.0)
        show(FUTURE, u > 0.001)
        for k, h in enumerate(FUT):   # halls rise out of the ground one after another
            v = max(0.0, min(1.0, u * 1.6 - k * 0.15)); h.scale = (1, max(0.001, v), 1)
        if st.get('jeep') is not None: JEEP.location = (st['jeep'], 0, 1.6)
        for s in STAKES: s.hide_render = False


# Workbench proxy fidelity (QA only): give every material its real colour as the viewport colour, so the fast proxy isn't flat grey.
for m_ in bpy.data.materials:
    try:
        nt_ = m_.node_tree; b_ = nt_.nodes.get('Principled BSDF') if nt_ else None
        if b_ is not None: m_.diffuse_color = tuple(b_.inputs['Base Color'].default_value)
        elif nt_ and nt_.nodes.get('Emission'): m_.diffuse_color = tuple(nt_.nodes['Emission'].inputs[0].default_value)
    except Exception: pass

# ======================= KALABAW AT SI HESUS: the farm (reuses the Tarlac site) =======================
SET_X['farm'] = 0; SETS['farm'] = ST; SET_LOOK['farm'] = SET_LOOK['site']
HIDE_ALWAYS = [BB, FUTURE, BASE, CARABAO, PICKUP] + STAKES + [o for o in SITE.children if o.name.startswith(('ribbon', 'acres', 'ac_post', 'container', 'survey_line'))] + [JEEP]
# red tractor working the paddies (moves slowly along the plots)
TRACTOR = grp('tractor', (-34, 0.03, -12), parent=ST)
RED = mat_toon('#c8302a', 0.4, 0.4)
box('tr_body', 2.0, 1.0, 1.1, RED, (0, 1.1, 0), TRACTOR, ink=0.012)
box('tr_hood', 1.2, 0.8, 0.9, RED, (1.4, 1.0, 0), TRACTOR, ink=0.01)
box('tr_seat', 0.5, 0.15, 0.5, DARK, (-0.4, 1.7, 0), TRACTOR, ink=0.004)
obj('tr_stack', g_cyl(0.07, 0.07, 0.8, 8), DARK, (1.6, 1.8, 0.2), parent=TRACTOR, ink=0.003)
TR_W = [tire(TRACTOR, (-0.6, 0.75, s * 0.8), 0.75, white=False) for s in (-1, 1)] + [tire(TRACTOR, (1.5, 0.42, s * 0.65), 0.42, white=False) for s in (-1, 1)]
TR_SMOKE = [obj('tr_puff', g_sphere(0.18, 8, 6), mat_fade('#8a8580'), (1.6, 2.3 + k * 0.3, 0.2), parent=TRACTOR, ink=0, smooth=True, shadow=False) for k in range(4)]
for p_ in TR_SMOKE: set_alpha(p_.active_material, 0.35)
# the old wooden plough (araro) and the yoke (pamatok) by the dike
WOOD2 = mat_toon('#8a5a34', 0.7)
PLOUGH = grp('araro', (-24.0, 0.22, -5.2), (0, 0.3, 0), parent=ST)
obj('ar_beam', g_tube([(0, 0.5, 0), (1.6, 0.9, 0)], 0.06, 6), WOOD2, parent=PLOUGH, ink=0.004)
obj('ar_handle', g_tube([(0, 0.5, 0), (-0.4, 1.2, 0)], 0.05, 6), WOOD2, parent=PLOUGH, ink=0.004)
obj('ar_share', g_cone(0.12, 0.4, 6), mat_toon('#7a7f86', 0.4, 0.6), (0.05, 0.25, 0), (0, 0, 2.6), PLOUGH, ink=0.003)
YOKE = grp('pamatok', (-22.2, 0.22, -4.9), (0, 0.2, 0), parent=ST)
obj('yk_bar', g_tube([(-0.8, 0.95, 0), (-0.3, 1.05, 0), (0.3, 1.05, 0), (0.8, 0.95, 0)], 0.07, 8), WOOD2, parent=YOKE, ink=0.005)
for s in (-1, 1): obj('yk_bow', g_torus(0.22, 0.03, 16, 6, math.pi), WOOD2, (s * 0.5, 0.82, 0), (0, 0, math.pi), YOKE, ink=0.002)
for s in (-1, 1): obj('yk_post', g_cyl(0.04, 0.05, 0.75, 6), WOOD2, (s * 0.9, 0.38, 0), parent=YOKE, ink=0.002)
# a bowl of rice on the kubo porch ("may kanin sa bawat mesa")
RICE = grp('rice_table', (-9.6, 1.31, -4.0), parent=ST)
box('rt_top', 0.8, 0.05, 0.55, WOOD2, (0, 0.42, 0), RICE, ink=0.004)
for (dx, dz) in [(-0.35, -0.22), (0.35, -0.22), (-0.35, 0.22), (0.35, 0.22)]: box('rt_leg', 0.04, 0.42, 0.04, WOOD2, (dx, 0.21, dz), RICE, ink=0.001)
obj('bowl', g_cyl(0.16, 0.1, 0.1, 14), mat_toon('#f4f1e6', 0.4), (0, 0.5, 0), parent=RICE, ink=0.003)
obj('rice', g_sphere(0.15, 12, 8), mat_toon('#fbfaf6', 0.6), (0, 0.55, 0), parent=RICE, ink=0.002, smooth=True)
# dairy table: carabao milk, kesong puti in banana leaves, pastillas
DAIRY = grp('dairy', (-23.4, 0, -0.8), parent=ST)   # off to the side, clear of the dike where they talk
box('dy_top', 1.6, 0.06, 0.7, WOOD2, (0, 0.78, 0), DAIRY, ink=0.006)
for (dx, dz) in [(-0.72, -0.3), (0.72, -0.3), (-0.72, 0.3), (0.72, 0.3)]: box('dy_leg', 0.05, 0.76, 0.05, WOOD2, (dx, 0.38, dz), DAIRY, ink=0.002)
for i in range(4):
    obj('milk', g_cyl(0.07, 0.07, 0.28, 12), mat_toon('#f8f6f0', 0.3), (-0.6 + i * 0.17, 0.95, -0.1), parent=DAIRY, ink=0.003)
    obj('cap', g_cyl(0.05, 0.05, 0.05, 10), mat_toon('#3f7fb5', 0.4), (-0.6 + i * 0.17, 1.11, -0.1), parent=DAIRY, ink=0.002)
for i in range(3):
    obj('leaf', g_box(0.28, 0.03, 0.22), mat_toon('#4f8f3a', 0.6), (0.1 + i * 0.3, 0.83, 0.05), parent=DAIRY, ink=0.002)
    obj('keso', g_rbox(0.2, 0.08, 0.15, 0.03, 2), mat_toon('#fbf8ee', 0.5), (0.1 + i * 0.3, 0.89, 0.05), parent=DAIRY, ink=0.003)
for i in range(8): obj('pastillas', g_cyl(0.025, 0.025, 0.12, 8), mat_toon('#f6efe0', 0.5), (0.25 + (i % 4) * 0.08, 0.84, 0.25 + (i // 4) * 0.06), (0, 0, P2), DAIRY, ink=0.001)
plane('dy_sign', 0.9, 0.22, mat_tex('gatas'), (-0.35, 1.25, -0.3), parent=DAIRY)
for s in (-1, 1): box('dy_signpost', 0.03, 0.5, 0.03, WOOD2, (-0.35 + s * 0.4, 1.0, -0.3), DAIRY, ink=0.001)
# a flock of birds over the paddies ("Tingnan mo ang mga ibon")
BIRDS2 = []
for i in range(9):
    b = grp('bird', (0, 0, 0), parent=ST); BIRDS2.append(b)
    obj('bd_b', g_sphere(0.1, 8, 6), mat_toon('#3a3a42'), (0, 0, 0), parent=b, ink=0.002)
    for s in (-1, 1): obj('bd_w', g_box(0.36, 0.02, 0.12), mat_toon('#3a3a42'), (0, 0, s * 0.18), parent=b, ink=0.001)

LOOKS['sunrise'] = ('#f0c8a8', 0.7, 2.0, (1.0, 0.82, 0.62), 340)
_look_pax = look_and_state
def look_and_state(f, st):
    if st.get('set') != 'farm': return
    L = LOOKS[st.get('look', 'day')]; bg.inputs[0].default_value = hexc(L[0]); bg.inputs[1].default_value = L[1]; sun.data.energy = L[2]; sun.data.color = L[3]; fill.data.energy = L[4]
    for o in HIDE_ALWAYS: show(o, False)
    tx = st.get('tractor', -34 + f * 0.02); TRACTOR.location = (tx, 0.03, -12)
    for w in TR_W: w.rotation_euler = (f * 0.08, 0, 0)
    for k, p_ in enumerate(TR_SMOKE): p_.location = (1.6 - (f * 0.01 + k * 0.25) % 1.0, 2.3 + ((f * 0.02 + k * 0.3) % 1.2), 0.2)
    birds = st.get('birds', 0.0)
    for i, b in enumerate(BIRDS2):
        show(b, birds > 0)
        t = f * 0.05 + i * 0.6; b.location = (-30 + ((f * 0.09 + i * 3.1) % 26), 6 + i * 0.35 + math.sin(t) * 0.4, -14 - (i % 3) * 3)
        for w_, s in zip(b.children[1:], (-1, 1)): w_.rotation_euler = (s * math.sin(f * 0.9 + i) * 0.8, 0, 0)

# proxy colours again for the farm materials added above (QA preview only)
for m_ in bpy.data.materials:
    try:
        nt_ = m_.node_tree; b_ = nt_.nodes.get('Principled BSDF') if nt_ else None
        if b_ is not None: m_.diffuse_color = tuple(b_.inputs['Base Color'].default_value)
        elif nt_ and nt_.nodes.get('Emission'): m_.diffuse_color = tuple(nt_.nodes['Emission'].inputs[0].default_value)
    except Exception: pass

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
VIEWS = {'farm': [
    ('farm', (-24.0, 1.8, 6.0), (-26.0, 1.5, -10.0), 56, 0),          # paddies + tractor
    ('farm', (-21.0, 1.4, -1.0), (-23.0, 0.9, -5.0), 50, 0),          # plough + yoke by the dike
    ('farm', (-18.6, 1.4, 0.8), (-20.0, 0.9, -1.4), 46, 0),           # dairy table
    ('farm', (-8.6, 2.2, -1.6), (-9.6, 1.8, -4.0), 46, 0),            # rice bowl on the porch
    ('farm', (-16.0, 1.6, 6.0), (-22.0, 4.5, -12.0), 56, 0, {'look': 'sunrise', 'birds': 1}),   # sunrise + birds
]}
if '--views' in argv and '--midshots' not in argv:
    want = arg('--views', 'farm').split(','); FRAMES = []
    for name in want:
        for v in VIEWS[name]:
            sname, p, l, fov, roll = v[:5]; extra = v[5] if len(v) > 5 else {}
            FRAMES.append({'f': len(FRAMES), 'sid': sname, 'set': sname, 'actors': [], 'dof': {'focus': 8, 'cinf': 0}, 'cam': {'pos': list(p), 'look': list(l), 'fov': fov, 'roll': roll}, **extra})
    FR = [fr['f'] for fr in FRAMES]
_apply_kit = apply
def apply(f, st):
    used = _apply_kit(f, st); look_and_state(f, st); return used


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
