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
