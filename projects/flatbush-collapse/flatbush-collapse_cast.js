// Flatbush collapse cast: new outfits, hats, props and serious faces in the locked Ricks style (rick.js).
// Respectful story: no gag faces in the plan. Victims and children are never characters.

// ---------- serious expressions (brows: [innerDy, outerDy, arch]) ----------
RMOUTH.sad = (g, x, y) => line(g, qc([x - 18, y + 12], [x, y + 2], [x + 18, y + 12]), 6.5, FC);
RMOUTH.set = (g, x, y) => line(g, [[x - 16, y + 6], [x + 16, y + 6]], 7, FC);
FACES.somber     = { eyes: ["dot", "dot"],   brows: [[-12, 5, 3], [-12, 5, 3]],  mouth: "sad" };
FACES.worried    = { eyes: ["dot", "dot"],   brows: [[-14, 2, 5], [-14, 2, 5]],  mouth: "squiggle" };
FACES.determined = { eyes: ["half", "half"], brows: [[7, -4, 2], [7, -4, 2]],    mouth: "set" };
FACES.grief      = { eyes: ["dash", "dash"], brows: [[-14, 6, 2], [-14, 6, 2]],  mouth: "sad" };
FACES.focused    = { eyes: ["dot", "dot"],   brows: [[5, -2, 3], [5, -2, 3]],    mouth: "set" };

// ---------- outfits ----------
const band = (g, b, y, h = 14, c = "#d9e64a") => { g.fillStyle = "#eef2f4"; g.fillRect(b.x0 - 20, y, b.w + 40, h); g.fillStyle = c; g.fillRect(b.x0 - 20, y, b.w + 40, h * 0.3); g.fillRect(b.x0 - 20, y + h * 0.7, b.w + 40, h * 0.3); line(g, [[b.x0 - 20, y], [b.x1 + 20, y]], 2); line(g, [[b.x0 - 20, y + h], [b.x1 + 20, y + h]], 2); };
const dust = (g, b, seed = 1) => { for (let i = 0; i < 7; i++) { const r = Math.sin(seed * 31 + i * 7.3) * 0.5 + 0.5, q = Math.sin(seed * 17 + i * 3.1) * 0.5 + 0.5; g.fillStyle = "rgba(120,96,70,0.22)"; g.beginPath(); g.ellipse(b.x0 + r * b.w, b.y0 + 30 + q * (b.h - 50), 10 + 8 * r, 6 + 5 * q, i, 0, Math.PI * 2); g.fill(); } };

// firefighter turnout coat: dark coat, lime/silver bands, clasp strip, high collar
OUTFIT.turnout = (g, b, o) => { const c = o.top ?? "#34312d"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, sup(b.cx, b.y0 + 2, 58, 24, 2, 2)); fillLine(g, mulc(c, 1.25), 3);
  band(g, b, b.y0 + 64, 16); band(g, b, b.y1 - 52, 16);
  g.fillStyle = mulc(c, 0.8); g.fillRect(b.cx - 9, b.y0 + 18, 18, b.h); line(g, [[b.cx - 9, b.y0 + 18], [b.cx - 9, b.y1 + 10]], 2.5); line(g, [[b.cx + 9, b.y0 + 18], [b.cx + 9, b.y1 + 10]], 2.5);
  for (const k of [40, 104, 140]) { P(g, [[b.cx - 7, b.y0 + k], [b.cx + 7, b.y0 + k], [b.cx + 7, b.y0 + k + 12], [b.cx - 7, b.y0 + k + 12]]); fillLine(g, "#c9ccd0", 2); }
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 22, b.y0 + 116], [b.cx + s * 56, b.y0 + 116], [b.cx + s * 58, b.y0 + 158], [b.cx + s * 22, b.y0 + 158]]); fillLine(g, mulc(c, 1.12), 3); }
  if (o.dust) dust(g, b, 3); };

// construction worker: dusty work shirt under a lime hi-vis jacket with silver bands and braces
OUTFIT.hivis = (g, b, o) => { const sh = o.shirt ?? "#7d6a58", c = o.top ?? "#c6e43a"; g.fillStyle = sh; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 10, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 12, b.y1 + 20]]); fillLine(g, c, 3); line(g, [[b.cx + s * 34, b.y0 - 10], [b.cx + s * 38, b.y0 + 96]], 9, "#eef2f4"); }
  band(g, { ...b, x0: b.x0, x1: b.cx - 12, w: b.w / 2 - 12 }, b.y0 + 104, 13, c); band(g, { ...b, x0: b.cx + 12, x1: b.x1, w: b.w / 2 - 12 }, b.y0 + 104, 13, c);
  line(g, [[b.cx, b.y0 + 4], [b.cx, b.y1 + 10]], 3, "#6b6f74");
  g.fillStyle = o.pants ?? "#4b5563"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
  if (o.dust !== false) dust(g, b, o.seed ?? 1); };

// flannel + harness variant for a second worker
OUTFIT.flannel = (g, b, o) => { const c = o.top ?? "#a8443a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let i = -5; i <= 5; i++) { g.fillStyle = "rgba(30,15,15,0.18)"; g.fillRect(b.cx + i * 22 - 4, b.y0 - 20, 8, b.h + 40); g.fillRect(b.x0 - 20, b.y0 + 10 + (i + 5) * 22, b.w + 40, 6); }
  for (const s of [-1, 1]) { line(g, [[b.cx + s * 46, b.y0 - 10], [b.cx - s * 30, b.y0 + 130]], 14, LINE); line(g, [[b.cx + s * 46, b.y0 - 10], [b.cx - s * 30, b.y0 + 130]], 9, "#c6e43a"); }
  g.fillStyle = o.pants ?? "#3f4a5c"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3); dust(g, b, 5); };

// survey engineer: olive field jacket with flap pockets
OUTFIT.field = (g, b, o) => { const c = o.top ?? "#6e7a4c"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 2], [b.cx + s * 36, b.y0 - 10], [b.cx + s * 26, b.y0 + 30]]); fillLine(g, mulc(c, 1.15), 3);
    P(g, [[b.cx + s * 14, b.y0 + 54], [b.cx + s * 50, b.y0 + 54], [b.cx + s * 50, b.y0 + 92], [b.cx + s * 14, b.y0 + 92]]); fillLine(g, mulc(c, 0.92), 2.5);
    P(g, [[b.cx + s * 12, b.y0 + 48], [b.cx + s * 52, b.y0 + 48], [b.cx + s * 52, b.y0 + 62], [b.cx + s * 12, b.y0 + 62]]); fillLine(g, mulc(c, 1.1), 2.5); }
  line(g, [[b.cx, b.y0 + 20], [b.cx, b.y1 + 10]], 3, mulc(c, 0.6)); g.fillStyle = o.pants ?? "#5b4a3a"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3); };

// city inspector: navy windbreaker, white yoke stripe, badge
OUTFIT.windbreaker = (g, b, o) => { const c = o.top ?? "#24365e"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  g.fillStyle = "#f2f4f6"; g.fillRect(b.x0 - 20, b.y0 + 36, b.w + 40, 10); line(g, [[b.x0 - 20, b.y0 + 36], [b.x1 + 20, b.y0 + 36]], 2); line(g, [[b.x0 - 20, b.y0 + 46], [b.x1 + 20, b.y0 + 46]], 2);
  line(g, [[b.cx, b.y0 + 2], [b.cx, b.y1 + 10]], 3, "#9aa4b8"); P(g, [[b.cx + 22, b.y0 + 60], [b.cx + 44, b.y0 + 60], [b.cx + 44, b.y0 + 82], [b.cx + 33, b.y0 + 90], [b.cx + 22, b.y0 + 82]]); fillLine(g, "#e5c158", 2.5);
  g.fillStyle = o.pants ?? "#2f3340"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3); };

// tenant: knit cardigan over a shirt
OUTFIT.cardigan = (g, b, o) => { const sh = o.shirt ?? "#e8dcc6", c = o.top ?? "#8a6d9e"; g.fillStyle = sh; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 16, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 20, b.y1 + 20]]); fillLine(g, c, 3);
    for (let i = 0; i < 6; i++) line(g, [[b.cx + s * 30, b.y0 + 20 + i * 30], [b.cx + s * 70, b.y0 + 26 + i * 30]], 1.8, mulc(c, 0.8)); }
  for (const k of [40, 80, 120]) ell(g, b.cx + 26, b.y0 + k, 5, 5, "#f2e6c8", 2.5);
  g.fillStyle = o.pants ?? "#3d4a63"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3); };

// neighbour: quilted puffer jacket
OUTFIT.puffer = (g, b, o) => { const c = o.top ?? "#d0662c"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let i = 0; i < 7; i++) { const y = b.y0 + 10 + i * 30; line(g, qc([b.x0 - 20, y], [b.cx, y + 8], [b.x1 + 20, y]), 3, mulc(c, 0.7)); }
  line(g, [[b.cx, b.y0 + 4], [b.cx, b.y1 + 10]], 3.5, "#d8d8d8"); P(g, sup(b.cx, b.y0 + 4, 50, 18, 2, 2)); fillLine(g, mulc(c, 0.9), 3); };

// neighbour: long coat (older woman)
OUTFIT.coat = (g, b, o) => { const c = o.top ?? "#5f7f8a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) P(g, [[b.cx, b.y0 + 6], [b.cx + s * 40, b.y0 - 8], [b.cx + s * 24, b.y0 + 40]]), fillLine(g, mulc(c, 1.15), 3);
  for (const k of [70, 110, 150]) ell(g, b.cx - 14, b.y0 + k, 5, 5, mulc(c, 0.6), 2.5); };

// EMT: navy shirt, reflective chest stripe, patch
OUTFIT.emt = (g, b, o) => { const c = o.top ?? "#1f2c4a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); band(g, b, b.y0 + 78, 12, "#eef2f4");
  P(g, sup(b.cx - 36, b.y0 + 50, 14, 14, 2, 2)); fillLine(g, "#d84a3a", 2.5); line(g, [[b.cx - 44, b.y0 + 50], [b.cx - 28, b.y0 + 50]], 4, "#fff"); line(g, [[b.cx - 36, b.y0 + 42], [b.cx - 36, b.y0 + 58]], 4, "#fff");
  g.fillStyle = o.pants ?? "#1a2236"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3); };

// ---------- hats ----------
// traditional fire helmet: domed crown, ridge, long rear brim, leather front shield
HATS.firehelmet = (g, cx, cy, o) => { const c = o.hatCol ?? "#2b2927"; g.save(); g.translate(cx, cy - 40);   // raised so the brows show under the brim
  const br = [...qc([-150, -40], [-40, -62], [110, -50]), ...qc([110, -50], [150, -44], [150, -30]), ...qc([150, -30], [0, -18], [-150, -40])]; softShade(g, br, 0, -40, 150, mulc(c, 1.2), mulc(c, 0.7)); inkRing(g, br, 8, 0.3, Math.PI * 0.5, FC);
  const dome = [[-86, -46], ...qc([-86, -46], [-92, -150], [0, -150]), ...qc([0, -150], [92, -150], [86, -46])]; softShade(g, dome, 0, -100, 95, c, mulc(c, 0.6)); clip(g, dome, () => line(g, qc([-6, -150], [-4, -100], [-2, -46]), 10, mulc(c, 1.6))); inkRing(g, dome, 9, 0.3, Math.PI * 0.5, FC);
  const sh = sup(-2, -86, 34, 40, 2.4, 2.4); softShade(g, sh, -2, -86, 40, o.shield ?? "#b98a3c", mulc(o.shield ?? "#b98a3c", 0.7)); inkRing(g, sh, 6, 0.3, Math.PI * 0.5, FC);
  g.fillStyle = "#f4efe2"; g.font = "bold 34px sans-serif"; g.textAlign = "center"; g.fillText(o.num ?? "7", -2, -74); g.restore(); };
// hardhat with a headlamp and a sticker
// hard hat raised on the crown so the brows always show (the base hardhat sits over them)
HATS.hardhatHi = (g, cx, cy, o) => { g.save(); g.translate(cx, cy - 56); g.scale(0.84, 1); HATS.hardhat(g, 0, 0, o); g.restore(); };   // base hardhat's own fit is (28, 0.84); +28 more
HATS.hardhat2 = (g, cx, cy, o) => { HATS.hardhatHi(g, cx, cy, o); cy -= 56; ell(g, cx + 46, cy - 70, 12, 9, "#5f8fd8", 3); P(g, sup(cx, cy - 66, 16, 12, 3, 3)); fillLine(g, "#dfe6ee", 3); ell(g, cx, cy - 66, 7, 6, "#fff6c2", 2.5); };
// beanie raised on the crown so the brows always show (base beanie fit is (26, 0.84); +38 more (clears even the raised shock brows))
HATS.beanieHi = (g, cx, cy, o) => { g.save(); g.translate(cx, cy - 64); g.scale(0.84, 1); HATS.beanie(g, 0, 0, o); g.restore(); };
// headscarf: covers the crown and sides, ends above the brows
HATS.headscarf = (g, cx, cy, o) => { const c = o.hatCol ?? "#a63d5a";
  const s = [[cx - 104, cy + 30], ...qc([cx - 104, cy + 30], [cx - 118, cy - 132], [cx, cy - 128]), ...qc([cx, cy - 128], [cx + 118, cy - 132], [cx + 104, cy + 30]), ...qc([cx + 104, cy + 30], [cx + 84, cy - 70], [cx, cy - 74]), ...qc([cx, cy - 74], [cx - 84, cy - 70], [cx - 104, cy + 30])];
  softShade(g, s, cx, cy - 70, 110, c, mulc(c, 0.7)); clip(g, s, () => { for (let i = -4; i <= 4; i++) ell(g, cx + i * 26, cy - 100 + (i % 2) * 18, 6, 6, mulc(c, 1.4), 0); }); inkRing(g, s, 9, 0.3, Math.PI * 0.5, FC); };

// ---------- props ----------
PROPS.halligan = (g, x, y) => { line(g, [[x - 6, y + 120], [x + 6, y - 120]], 12); line(g, [[x - 6, y + 120], [x + 6, y - 120]], 7, "#9aa3ad"); line(g, [[x + 6, y - 120], [x + 34, y - 132]], 9); line(g, [[x + 6, y - 120], [x - 22, y - 140]], 9); line(g, [[x - 6, y + 120], [x + 16, y + 132]], 8); };
PROPS.flashlight = (g, x, y) => { P(g, [[x - 8, y - 30], [x + 8, y - 30], [x + 8, y + 18], [x - 8, y + 18]]); fillLine(g, "#f2b733", 3); P(g, [[x - 13, y - 44], [x + 13, y - 44], [x + 9, y - 30], [x - 9, y - 30]]); fillLine(g, "#3b3f52", 3); ell(g, x, y - 46, 12, 4, "#fff6c2", 2.5); };
PROPS.shovel = (g, x, y) => { line(g, [[x, y + 40], [x, y - 150]], 10); line(g, [[x, y + 40], [x, y - 150]], 6, "#a8743f"); P(g, [[x - 26, y + 40], [x + 26, y + 40], [x + 22, y + 92], [x, y + 108], [x - 22, y + 92]]); fillLine(g, "#8d969f", 4); line(g, [[x - 16, y - 150], [x + 16, y - 150]], 8); };
PROPS.crowbar = (g, x, y) => { line(g, qc([x, y + 100], [x + 2, y - 40], [x + 22, y - 70]), 11); line(g, qc([x, y + 100], [x + 2, y - 40], [x + 22, y - 70]), 6, "#c0392b"); };
PROPS.tablet = (g, x, y) => { P(g, sup(x, y, 30, 40, 5, 5)); fillLine(g, "#2a2d36", 3.5); P(g, sup(x, y - 2, 24, 32, 5, 5)); fillLine(g, "#d9ecff", 0); line(g, [[x - 12, y - 18], [x + 4, y + 2], [x - 2, y + 18]], 2.5, "#c0392b"); };
PROPS.notice = (g, x, y) => { P(g, [[x - 30, y - 40], [x + 30, y - 40], [x + 30, y + 40], [x - 30, y + 40]]); fillLine(g, "#f39a2b", 4); g.fillStyle = FC; g.font = "bold 15px sans-serif"; g.textAlign = "center"; g.fillText("STOP", x, y - 14); g.fillText("WORK", x, y + 4); for (let i = 0; i < 3; i++) line(g, [[x - 20, y + 16 + i * 7], [x + 20, y + 16 + i * 7]], 2, mulc("#f39a2b", 0.6)); };
PROPS.tape = (g, x, y) => { P(g, sup(x, y, 20, 20, 3, 3)); fillLine(g, "#f2c14e", 3.5); ell(g, x, y, 7, 7, "#3b3f52", 2); line(g, [[x + 20, y + 10], [x + 70, y + 14]], 6, "#f2e28a"); };
PROPS.medbag = (g, x, y) => { P(g, sup(x, y + 30, 42, 26, 3, 3)); fillLine(g, "#c0392b", 3.5); line(g, [[x - 12, y + 30], [x + 12, y + 30]], 6, "#fff"); line(g, [[x, y + 18], [x, y + 42]], 6, "#fff"); line(g, qc([x - 18, y + 6], [x, y - 12], [x + 18, y + 6]), 5); };
PROPS.bag = (g, x, y) => { P(g, [[x - 26, y + 6], [x + 26, y + 6], [x + 30, y + 64], [x - 30, y + 64]]); fillLine(g, "#efe3c4", 3.5); line(g, qc([x - 14, y + 6], [x, y - 14], [x + 14, y + 6]), 4); ell(g, x - 8, y + 2, 12, 10, "#6fa84a", 3); ell(g, x + 10, y, 10, 9, "#e2803a", 3); };


PROPS.finepaid = (g, x, y) => { P(g, [[x - 34, y - 46], [x + 34, y - 46], [x + 34, y + 40], [x - 34, y + 40]]); fillLine(g, "#f6f1e2", 4); g.fillStyle = FC; g.font = "bold 15px sans-serif"; g.textAlign = "center"; g.fillText("FINE PAID", x, y - 18); g.font = "bold 20px sans-serif"; g.fillText("$10,000", x, y + 6); line(g, [[x - 20, y + 22], [x + 20, y + 22]], 2.5, "#8a8a9a"); ell(g, x + 18, y + 26, 11, 11, null, 3); };
PROPS.casefile = (g, x, y) => { P(g, [[x - 46, y - 10], [x + 46, y - 10], [x + 46, y + 56], [x - 46, y + 56]]); fillLine(g, "#c9a46a", 4); P(g, [[x - 30, y + 6], [x + 30, y + 6], [x + 30, y + 30], [x - 30, y + 30]]); fillLine(g, "#f6f1e2", 2.5); g.fillStyle = FC; g.font = "bold 14px sans-serif"; g.textAlign = "center"; g.fillText("CASE FILE", x, y + 23); };
PROPS.flowers = (g, x, y) => { for (let i = -2; i <= 2; i++) line(g, [[x, y + 30], [x + i * 9, y - 30]], 3.5, "#3f7f3a"); for (let i = -2; i <= 2; i++) ell(g, x + i * 9, y - 34 - Math.abs(i) * -2, 9, 9, ["#f4f1e6", "#e8b8c8", "#f2d13a", "#f4f1e6", "#e8b8c8"][i + 2], 3); P(g, [[x - 14, y + 4], [x + 14, y + 4], [x + 8, y + 34], [x - 8, y + 34]]); fillLine(g, "#d9e6f2", 3); };

export const CAST = {
  captain:   { name: "Fire captain",       o: { outfit: "turnout", hat: "firehelmet", num: "1", shoes: "#1b1a18", pants: "#34312d" }, opts: { expr: "determined", L: "hip", R: "point" } },
  fire2:     { name: "Firefighter",        o: { outfit: "turnout", hat: "firehelmet", hatCol: "#e8e2d6", num: "7", dust: true, shoes: "#1b1a18" }, opts: { expr: "focused", L: "hang", R: "hold", propR: "halligan" } },
  fire3:     { name: "Firefighter (search)", o: { outfit: "turnout", top: "#c9a25a", hat: "firehelmet", hatCol: "#c8402f", num: "4", shoes: "#1b1a18" }, opts: { expr: "worried", L: "holdUp", propL: "flashlight", R: "hang" } },
  worker1:   { name: "Rescuer (worker)",   o: { outfit: "hivis", hat: "hardhat2", hatCol: "#f2f0ea", shirt: "#7d6a58", seed: 2, moustache: "#3a2a22" }, opts: { expr: "determined", L: "hang", R: "hold", propR: "shovel" } },
  worker2:   { name: "Rescuer (worker 2)", o: { outfit: "flannel", hat: "hardhatHi", hatCol: "#3f7fd0" }, opts: { expr: "worried", L: "hold", propL: "crowbar", R: "hang" } },
  worker3:   { name: "Rescuer (worker 3)", o: { outfit: "hivis", top: "#f2873a", shirt: "#4c5a6a", hat: "beanieHi", hatCol: "#3b3f52", seed: 4, beard: "#2f241e" }, opts: { expr: "grief", L: "hang", R: "hang" } },
  engineer:  { name: "Survey engineer",    o: { outfit: "field", hat: "hardhatHi", hatCol: "#f6f4ee", glasses: "round" }, opts: { expr: "think", L: "hold", propL: "tablet", R: "hold", propR: "tape" } },
  inspector: { name: "City inspector",     o: { outfit: "windbreaker", hairStyle: "bun", hair: "#2b211c" }, opts: { expr: "stern", L: "hang", R: "holdUp", propR: "notice" } },
  tenant:    { name: "Tenant",             o: { outfit: "cardigan", hairStyle: "curly", hair: "#1e1714", glasses: "round" }, opts: { expr: "worried", L: "hang", R: "holdUp", propR: "phone" } },
  emt:       { name: "EMT",                o: { outfit: "emt", hair: "#5a3b2a" }, opts: { expr: "focused", L: "hold", propL: "medbag", R: "hang" } },
  neighbor1: { name: "Neighbour",          o: { outfit: "coat", hat: "headscarf", hatCol: "#a63d5a", shoes: "#4a3222" }, opts: { expr: "somber", L: "hold", propL: "bag", R: "mouth" } },
  neighbor2: { name: "Neighbour 2",        o: { outfit: "puffer", top: "#3f8f6f", hat: "beanieHi", hatCol: "#e2b33a" }, opts: { expr: "shock", L: "hang", R: "holdUp", propR: "phone" } },
};
export const SHEET_FACES = ["somber", "worried", "determined", "grief", "focused", "think", "stern", "shock", "neutral"];
