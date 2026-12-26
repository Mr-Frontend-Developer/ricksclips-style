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


def paddy(name, S=512, seed=21):
    r = random.Random(seed); im = Image.new('RGB', (S, S), (120, 170, 160)); d = ImageDraw.Draw(im)
    for y in range(0, S, 2): d.line([0, y, S, y], fill=jit((118, 172, 168), 6, r))
    for row in range(10):
        for col in range(14):
            x = col * S / 14 + (row % 2) * 6; y = row * S / 10 + 10
            for k in range(5): d.line([x + k * 2 - 4, y + 22, x + k * 3 - 6, y], fill=jit((88, 150, 60), 18, r), width=2)
    save(im.filter(ImageFilter.GaussianBlur(0.4)), name)
def grass(name, base=(112, 156, 70), S=512, seed=22):
    r = random.Random(seed); im = Image.new('RGB', (S, S), base); d = ImageDraw.Draw(im)
    for _ in range(9000): x, y = r.randint(0, S), r.randint(0, S); d.line([x, y, x + r.randint(-2, 2), y - r.randint(3, 8)], fill=jit(base, 26, r))
    for _ in range(14): x, y = r.randint(0, S), r.randint(0, S); d.ellipse([x - 30, y - 18, x + 30, y + 18], fill=jit((150, 130, 90), 15, r))
    save(im, name)
def dirt(name, S=512, seed=23):
    r = random.Random(seed); im = Image.new('RGB', (S, S), (168, 132, 92)); d = ImageDraw.Draw(im)
    for _ in range(12000): x, y = r.randint(0, S), r.randint(0, S); d.point((x, y), fill=jit((168, 132, 92), 26, r))
    for _ in range(80): x, y, s = r.randint(0, S), r.randint(0, S), r.randint(2, 6); d.ellipse([x - s, y - s, x + s, y + s], fill=jit((190, 175, 150), 20, r))
    for k in range(3): y = r.randint(0, S); d.line([0, y, S, y + r.randint(-20, 20)], fill=(140, 108, 74), width=6)   # tyre ruts
    save(im.filter(ImageFilter.GaussianBlur(0.6)), name)
def thatch(name, S=256, seed=24):
    r = random.Random(seed); im = Image.new('RGB', (S, S), (176, 140, 80)); d = ImageDraw.Draw(im)
    for row in range(12):
        y = row * S / 12
        for _ in range(60): x = r.randint(0, S); d.line([x, y, x + r.randint(-3, 3), y + S / 12 + 6], fill=jit((176, 140, 80), 30, r), width=2)
        d.line([0, y + S / 12, S, y + S / 12], fill=(120, 92, 50), width=2)
    save(im, name)
def bamboo(name, S=256, seed=25):
    r = random.Random(seed); im = Image.new('RGB', (S, S), (196, 170, 104)); d = ImageDraw.Draw(im)
    for i in range(0, S, 16):
        d.rectangle([i, 0, i + 14, S], fill=jit((200, 172, 106), 14, r)); d.line([i + 14, 0, i + 14, S], fill=(130, 104, 60), width=2)
        for y in range(r.randint(0, 30), S, 64): d.line([i, y, i + 14, y], fill=(120, 96, 54), width=3)
    save(im, name)
def corrugated(name, base=(158, 164, 168), S=256, seed=26):
    r = random.Random(seed); im = Image.new('RGB', (S, S), base); d = ImageDraw.Draw(im)
    for i in range(0, S, 10): d.rectangle([i, 0, i + 4, S], fill=tuple(int(v * 0.82) for v in base))
    for _ in range(10): x = r.randint(0, S); d.line([x, r.randint(0, S), x + r.randint(-10, 10), S], fill=(150, 96, 60), width=r.randint(3, 8))   # rust streaks
    save(im, name)
def jeepney(name, S=512):
    im = Image.new('RGB', (S, S // 2), (238, 236, 228)); d = ImageDraw.Draw(im)
    for k, c in enumerate(['#d63a30', '#f2c14e', '#2f6fb5', '#3f9f52']): d.rectangle([0, 40 + k * 18, S, 50 + k * 18], fill=hx(c))
    f = ImageFont.truetype(FONT, 46); d.text((S / 2 - d.textlength('CAPAS - CLARK', font=f) / 2, 140), 'CAPAS - CLARK', font=f, fill=hx('#24365e'))
    save(im, name)

paddy('paddy'); grass('grass'); grass('grass_dry', base=(150, 160, 84), seed=27); dirt('dirt'); thatch('thatch'); bamboo('bamboo'); corrugated('corrugated'); corrugated('container', base=(52, 108, 170), seed=28); jeepney('jeepney')
slabs('concrete', '#c9c4ba', n=1); asphalt('asphalt')
for k, (lit, cur) in enumerate([(False, '#c9a26b'), (False, '#d9e3ea'), (False, '#a8443a'), (True, '#e8c27a'), (True, '#d0d8e0')]): window(f'win{k}', lit, cur, seed=10 + k)
sign('billboard', ['FUTURE SITE', 'CLARK ADVANCED', 'MANUFACTURING PARK'], '#f4f1e6', '#1f4e9a', W=1200, H=600, border='#1f4e9a', sizes=[110, 100, 100], aged=0.06)
sign('acres', ['4,000 ACRES'], '#f2c14e', '#1c1410', W=800, H=300, border='#1c1410', aged=0.04)
sign('sarisari', ['SARI-SARI STORE', 'LOAD · SOFTDRINKS · BIGAS'], '#3f8f6f', '#fff4d6', W=1024, H=300, sizes=[110, 56])
sign('paxsilica', ['PAX SILICA'], '#24365e', '#f2c14e', W=1024, H=260, border='#f2c14e', aged=0.0)
sign('hearing', ['SENATE HEARING'], '#7a2a3a', '#fff4d6', W=1024, H=220, aged=0.0)
sign('draft', ['DRAFT', 'FRAMEWORK AGREEMENT', 'NOT YET SIGNED'], '#f6f1e2', '#2e211d', W=700, H=900, border='#b07a45', sizes=[130, 54, 54], aged=0.05)
sign('chipface', ['A.I. CHIP'], '#1f5a3a', '#e5c158', W=512, H=512, border='#e5c158', aged=0.0)
for c in ['USA', 'JAPAN', 'S. KOREA', 'SINGAPORE', 'U.K.', 'AUSTRALIA', 'ISRAEL', 'PHILIPPINES']:
    sign('pl_' + c.replace(' ', '').replace('.', ''), [c], '#f6f3ee', '#24365e', W=600, H=200, border='#24365e', aged=0.0)
sign('gatas', ['GATAS NG KALABAW'], '#f6f3ee', '#3f7fb5', W=800, H=200, border='#3f7fb5', aged=0.0)
sign('keso', ['KESONG PUTI'], '#f6f3ee', '#3f8f52', W=600, H=200, border='#3f8f52', aged=0.0)
