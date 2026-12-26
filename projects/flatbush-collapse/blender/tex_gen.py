# Procedural painted textures for the Flatbush sets (no flat colours).  python3 tex_gen.py  -> data/tex/*.png
import random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'tex'); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/fonts/LilitaOne.ttf')
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def jit(c, k, r):   # brightness variation with only a slight tint shift, so brick reads as one material
    d = r.uniform(-k, k); return tuple(max(0, min(255, int(v + d + r.uniform(-k * 0.15, k * 0.15)))) for v in c)
def save(im, n): im.save(os.path.join(OUT, n + '.png')); print('tex', n, im.size)

def brick(name, base, mortar, cols=4, rows=12, S=512, seed=1, soot=0.0):
    r = random.Random(seed); im = Image.new('RGB', (S, S), hx(mortar)); d = ImageDraw.Draw(im)
    bw, bh, m = S / cols, S / rows, 4
    for j in range(rows):
        off = (bw / 2) * (j % 2)
        for i in range(-1, cols + 1):
            x0 = i * bw + off; c = jit(hx(base), 22, r)
            d.rectangle([x0 + m / 2, j * bh + m / 2, x0 + bw - m / 2, (j + 1) * bh - m / 2], fill=c)
            if r.random() < 0.25: d.line([x0 + 6, j * bh + bh * 0.5, x0 + bw * 0.4, j * bh + bh * 0.45], fill=jit(c, 30, r), width=2)
    if soot:
        ov = Image.new('L', (S, S), 0); od = ImageDraw.Draw(ov)
        for _ in range(40): x, y = r.randint(0, S), r.randint(0, S); od.ellipse([x - 40, y - 60, x + 40, y + 60], fill=int(255 * soot * r.random()))
        im = Image.composite(Image.new('RGB', (S, S), (60, 50, 45)), im, ov.filter(ImageFilter.GaussianBlur(30)))
    save(im, name)

def slabs(name, base, S=512, n=2, seed=2):
    r = random.Random(seed); im = Image.new('RGB', (S, S), hx(base)); d = ImageDraw.Draw(im)
    for _ in range(3000): x, y = r.randint(0, S), r.randint(0, S); d.point((x, y), fill=jit(hx(base), 28, r))
    for k in range(n + 1): d.line([0, k * S / n, S, k * S / n], fill=(120, 116, 110), width=5); d.line([k * S / n, 0, k * S / n, S], fill=(120, 116, 110), width=5)
    for _ in range(6): x, y = r.randint(0, S), r.randint(0, S); d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(70, 66, 64))   # gum spots
    d.line([S * 0.2, S * 0.6, S * 0.35, S * 0.68, S * 0.42, S * 0.9], fill=(105, 100, 96), width=3)
    save(im.filter(ImageFilter.GaussianBlur(0.6)), name)

def asphalt(name, S=512, seed=3):
    r = random.Random(seed); im = Image.new('RGB', (S, S), (92, 90, 94)); d = ImageDraw.Draw(im)
    for _ in range(9000): x, y = r.randint(0, S), r.randint(0, S); g = r.randint(70, 120); d.point((x, y), fill=(g, g, g + 3))
    for _ in range(5): x, y = r.randint(0, S), r.randint(0, S); d.rectangle([x, y, x + r.randint(60, 160), y + r.randint(40, 90)], fill=(78, 77, 82))   # patches
    for _ in range(4):
        x, y = r.randint(0, S), r.randint(0, S); pts = [(x, y)]
        for _ in range(6): x += r.randint(-30, 30); y += r.randint(10, 35); pts.append((x, y))
        d.line(pts, fill=(55, 54, 58), width=2)
    save(im.filter(ImageFilter.GaussianBlur(0.7)), name)

def plywood(name, base, S=512, seed=4):
    r = random.Random(seed); im = Image.new('RGB', (S, S), hx(base)); d = ImageDraw.Draw(im)
    for y in range(0, S, 3): d.line([0, y, S, y + r.randint(-2, 2)], fill=jit(hx(base), 10, r), width=1)
    d.line([S / 2, 0, S / 2, S], fill=tuple(int(v * 0.7) for v in hx(base)), width=6)
    for x in (12, S / 2 - 14, S / 2 + 14, S - 12):
        for y in range(20, S, 64): d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(60, 60, 70))
    for _ in range(4): x = r.randint(0, S); d.line([x, S, x + r.randint(-20, 20), S - r.randint(40, 140)], fill=tuple(int(v * 0.82) for v in hx(base)), width=8)  # drips/scuffs
    save(im, name)

def soil(name, S=512, seed=5):
    r = random.Random(seed); im = Image.new('RGB', (S, S), (120, 88, 60)); d = ImageDraw.Draw(im)
    for _ in range(14000): x, y = r.randint(0, S), r.randint(0, S); c = jit((120, 88, 60), 30, r); d.point((x, y), fill=c)
    for _ in range(160): x, y, s = r.randint(0, S), r.randint(0, S), r.randint(3, 9); d.ellipse([x - s, y - s * 0.7, x + s, y + s * 0.7], fill=jit((150, 140, 128), 25, r), outline=(60, 45, 35))
    for k in range(6): y = k * S / 6 + r.randint(-8, 8); d.line([0, y, S, y + r.randint(-10, 10)], fill=(98, 70, 48), width=4)   # strata
    save(im.filter(ImageFilter.GaussianBlur(0.8)), name)

def sign(name, lines, bg, fg, W=1024, H=320, border=None, sizes=None, aged=0.15, seed=6):
    r = random.Random(seed); im = Image.new('RGB', (W, H), hx(bg)); d = ImageDraw.Draw(im)
    if border: d.rectangle([8, 8, W - 9, H - 9], outline=hx(border), width=14)
    sizes = sizes or [int(H * 0.5 / len(lines) * 1.4)] * len(lines); tot = sum(sizes) * 1.1; y = (H - tot) / 2
    for t, s in zip(lines, sizes):
        f = ImageFont.truetype(FONT, s)
        while d.textlength(t, font=f) > W * 0.9 and s > 10: s -= 2; f = ImageFont.truetype(FONT, s)
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=hx(fg)); y += s * 1.1
    if aged:
        for _ in range(int(900 * aged * 10)): x, yy = r.randint(0, W), r.randint(0, H); d.point((x, yy), fill=jit(hx(bg), 40, r))
    save(im, name)

def window(name, lit=False, curtain='#c9a26b', S=256, seed=7):
    r = random.Random(seed); bg = (255, 214, 140) if lit else (64, 86, 112); im = Image.new('RGB', (S, int(S * 1.5)), bg); d = ImageDraw.Draw(im)
    h = int(S * 1.5)
    if not lit:
        d.polygon([(0, 0), (S * 0.5, 0), (0, h * 0.5)], fill=(96, 124, 152))   # sky reflection streak
    c = hx(curtain)
    d.rectangle([0, 0, S * 0.28, h], fill=c); d.rectangle([S * 0.72, 0, S, h], fill=c)
    for x in (S * 0.1, S * 0.2, S * 0.8, S * 0.9): d.line([x, 0, x, h], fill=tuple(int(v * 0.8) for v in c), width=3)
    if r.random() < 0.5: d.rectangle([S * 0.38, h * 0.82, S * 0.62, h], fill=(70, 140, 70))   # plant on sill
    save(im, name)

def crackwall(name, base='#e3cfa4', S=512, seed=8):
    brick(name + '_b', base, '#cdbb98', seed=seed); im = Image.open(os.path.join(OUT, name + '_b.png')); os.remove(os.path.join(OUT, name + '_b.png'))
    save(im, name)

brick('brick_cream', '#e3cfa4', '#cdbb98', seed=1)
brick('brick_red', '#b4573f', '#cfc3b2', seed=2, soot=0.35)
brick('brick_brown', '#8c5a3c', '#b9a68e', seed=3, soot=0.25)
brick('brick_side', '#d9c39a', '#c6b28c', cols=4, rows=12, seed=4, soot=0.2)
slabs('sidewalk', '#c4beb4'); asphalt('asphalt'); soil('soil')
plywood('ply_blue', '#3f6fb5'); plywood('ply_raw', '#c9a46a', seed=9)
for k, (lit, cur) in enumerate([(False, '#c9a26b'), (False, '#d9e3ea'), (False, '#a8443a'), (True, '#e8c27a'), (True, '#d0d8e0')]): window(f'win{k}', lit, cur, seed=10 + k)
sign('deli', ['DELI · GROCERY', 'OPEN 24 HRS'], '#c0392b', '#fff4d6', sizes=[120, 60])
sign('laundry', ['FLATBUSH', 'LAUNDROMAT'], '#2f6f8f', '#f4f1e6', sizes=[80, 110])
sign('permit', ['NEW BUILDING', '2625 BEDFORD AVE', 'PERMIT # ON FILE'], '#f4f1e6', '#24365e', W=800, H=600, border='#24365e', sizes=[110, 80, 54])
sign('postnobills', ['POST NO BILLS'], '#3f6fb5', '#f4f1e6', W=1024, H=200, aged=0.05)
sign('addr', ['1321'], '#2b2420', '#e5c158', W=512, H=200, aged=0.02)
sign('stopwork', ['STOP WORK', 'ORDER'], '#f39a2b', '#1c1410', W=600, H=800, border='#1c1410', sizes=[120, 120], aged=0.0)
sign('bus', ['BUS STOP'], '#1f4e9a', '#ffffff', W=512, H=256, aged=0.0)
sign('poster', ['COMING SOON', 'LUXURY RENTALS'], '#2a2d36', '#f2c14e', W=800, H=1000, sizes=[90, 110], aged=0.05)

sign('st_flatbush', ['FLATBUSH AV'], '#1f6b45', '#ffffff', W=900, H=200, border='#ffffff', aged=0.0)
sign('st_bedford', ['BEDFORD AV'], '#1f6b45', '#ffffff', W=900, H=200, border='#ffffff', aged=0.0)
sign('board', ['HOT COFFEE', 'EGG & CHEESE', '$4.50'], '#22252b', '#f4f1e6', W=500, H=700, border='#b07a45', sizes=[70, 64, 90], aged=0.05)
sign('tape', ['POLICE LINE  DO NOT CROSS  ·  POLICE LINE  DO NOT CROSS'], '#f2d13a', '#1c1410', W=2048, H=96, aged=0.0)
sign('wallpaper', [' '], '#b9cfa8', '#b9cfa8', W=256, H=256, aged=0.0)

def hextile(name, S=512, seed=11):
    import math
    r = random.Random(seed); im = Image.new('RGB', (S, S), (90, 86, 80)); d = ImageDraw.Draw(im); R = 16
    for j in range(-1, int(S / (R * 1.5)) + 2):
        for i in range(-1, int(S / (R * 1.73)) + 2):
            cx = i * R * 1.732 + (R * 0.866 if j % 2 else 0); cy = j * R * 1.5
            pts = [(cx + (R - 1.5) * math.cos(math.pi / 6 + k * math.pi / 3), cy + (R - 1.5) * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
            ring = math.hypot((cx % 160) - 80, (cy % 160) - 80) < 26   # black flower motif in white field
            d.polygon(pts, fill=jit((40, 38, 40) if ring else (238, 234, 226), 8, r))
    save(im, name)
hextile('hextile')
sign('notice', ['TENANT NOTICE', 'Boiler check Tues 9am', 'Recycling: Thursdays'], '#f6f1e2', '#2e211d', W=600, H=800, border='#b07a45', sizes=[64, 40, 40], aged=0.1)
sign('folder', ['1321 FLATBUSH AVE', 'PRE-CONSTRUCTION SURVEY', 'MARCH 2026'], '#e8c98a', '#2e211d', W=900, H=500, sizes=[80, 52, 70], aged=0.1)
sign('drawer', ['FLATBUSH  1300-1399'], '#f4f1e6', '#2e211d', W=600, H=160, border='#2e211d', aged=0.0)
sign('records', ['RECORDS'], '#24365e', '#f4f1e6', W=800, H=220, aged=0.0)
sign('depth14', ['14 FT'], '#f4f1e6', '#c0392b', W=400, H=200, border='#c0392b', aged=0.05)
sign('stopwork_fence', ['STOP WORK ORDER', 'DEPARTMENT OF BUILDINGS', 'NO WORK UNTIL CORRECTED'], '#f39a2b', '#1c1410', W=600, H=800, border='#1c1410', sizes=[90, 44, 44], aged=0.0)
