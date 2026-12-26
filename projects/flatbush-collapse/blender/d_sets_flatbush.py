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
