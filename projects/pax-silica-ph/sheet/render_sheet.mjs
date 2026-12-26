// Renders the cast design sheet + expression strip:  node render_sheet.mjs   (from this folder)
import { chromium } from 'playwright'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../..');
const src = ['characters/rick.js', 'characters/rick_ext.js'].map((f) => fs.readFileSync(path.join(root, f), 'utf8')).join('\n')
  + '\n' + fs.readFileSync(path.join(here, '../pax-silica-ph_cast.js'), 'utf8');
const font = fs.readFileSync(path.join(root, 'tools/fonts/LilitaOne.ttf')).toString('base64');
const page_js = `
const draw = (cv, bg, fn) => { const g = cv.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, cv.width, cv.height); fn(g); };
const label = (g, t, x, y, sz = 34) => { g.font = sz + 'px Lilita'; g.textAlign = 'center'; g.fillStyle = '#2e211d'; g.fillText(t, x, y); };
window.go = async () => { await document.fonts.load('34px Lilita');
  const keys = Object.keys(CAST), per = 5, cw = 400, ch = 620, s = 0.62;
  const A = document.getElementById('a'); A.width = cw * per; A.height = ch * Math.ceil(keys.length / per) + 120;
  draw(A, '#e9d3a3', (g) => { label(g, 'Pax Silica (Philippines): new cast (locked Ricks style)', A.width / 2, 70, 52);
    keys.forEach((k, i) => { const c = CAST[k], x = (i % per) * cw + cw / 2, y = 120 + Math.floor(i / per) * ch + ch - 90;
      g.fillStyle = 'rgba(46,33,29,0.12)'; g.beginPath(); g.ellipse(x, y + 4, 90, 16, 0, 0, 7); g.fill();
      g.save(); g.translate(x, y); g.scale(s, s); rick(g, c.o, c.opts); g.restore(); label(g, c.name, x, y + 62); }); });
  const B = document.getElementById('b'), F = SHEET_FACES, leads = ['ph_official', 'farmer', 'us_official'], fw = 270, fh = 330, fs = 0.82;
  B.width = fw * F.length; B.height = fh * leads.length + 100;
  draw(B, '#e9d3a3', (g) => { label(g, 'Expressions (focused, hopeful, skeptic, worried, determined, somber...)', B.width / 2, 60, 44);
    leads.forEach((k, r) => F.forEach((e, i) => { const x = i * fw + fw / 2, y = 100 + r * fh; g.save(); g.beginPath(); g.rect(i * fw + 6, y, fw - 12, fh - 50); g.clip();
      g.translate(x, y + 640 * fs - 10); g.scale(fs, fs); rick(g, CAST[k].o, { expr: e }); g.restore(); if (r === leads.length - 1 || true) label(g, e, x, y + fh - 16, 30); })); });
  return [A.toDataURL('image/jpeg', 0.92), B.toDataURL('image/jpeg', 0.92)]; };`;
const html = `<!doctype html><html><head><style>@font-face{font-family:Lilita;src:url(data:font/ttf;base64,${font})}</style></head><body>
<canvas id=a></canvas><canvas id=b></canvas><script type=module>${src.replace(/^export /gm, '')}\n${page_js}\nwindow.ready=1;</script></body></html>`;
const b = await chromium.launch(); const p = await b.newPage(); p.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
await p.setContent(html); await p.waitForFunction('window.ready === 1', null, { timeout: 15000 });
const [a, c] = await p.evaluate('go()');
fs.writeFileSync(path.join(here, 'cast_sheet.jpg'), Buffer.from(a.split(',')[1], 'base64'));
fs.writeFileSync(path.join(here, 'faces_sheet.jpg'), Buffer.from(c.split(',')[1], 'base64'));
console.log('wrote cast_sheet.jpg, faces_sheet.jpg'); await b.close();
