// Kalabaw at si Hesus cast: the carabao and Jesus in the locked Ricks style (rick.js), details from the user's reference image.
// Respectful portrayal of Jesus: warm, gentle expressions only.

FACES.warm     = { eyes: ["happy", "happy"], brows: [[-5, -2, 7], [-5, -2, 7]], mouth: "smile" };
FACES.gentle   = { eyes: ["dot", "dot"],     brows: [[-6, -1, 7], [-6, -1, 7]], mouth: "smile" };
FACES.worried  = { eyes: ["dot", "dot"],     brows: [[-14, 2, 5], [-14, 2, 5]], mouth: "squiggle" };
FACES.sad      = { eyes: ["dot", "dot"],     brows: [[-12, 5, 3], [-12, 5, 3]], mouth: "tinyfrown" };
FACES.hopeful  = { eyes: ["dot", "dot"],     brows: [[-8, -4, 8], [-8, -4, 8]], mouth: "smile" };
FACES.determined = { eyes: ["half", "half"], brows: [[7, -4, 2], [7, -4, 2]],   mouth: "grin" };

// ---------- the carabao head: grey head, horns, ears, muzzle, then the face redrawn on top ----------
// Drawn as the character's "hat" so it sits inside the head transform (tilt etc.); expression comes in via o._expr / o._look.
HATS.carabao = (g, cx, cy, o) => {
  const C = o.skin ?? "#6a6570", CD = mulc(C, 0.78);
  // horns behind the head: big crescent curves
  for (const s of [-1, 1]) {
    const horn = [...qc([cx + s * 70, cy - 50], [cx + s * 190, cy - 90], [cx + s * 150, cy - 210], 14), ...qc([cx + s * 150, cy - 210], [cx + s * 150, cy - 120], [cx + s * 60, cy - 84], 14)];
    softShade(g, horn, cx + s * 120, cy - 120, 80, "#8a8278", "#5a544c"); inkRing(g, horn, 8, 0.3, Math.PI * 0.5, FC);
    for (let k = 1; k < 5; k++) line(g, qc([cx + s * (80 + k * 18), cy - 60 - k * 18], [cx + s * (100 + k * 18), cy - 72 - k * 18], [cx + s * (96 + k * 16), cy - 90 - k * 18]), 2.5, "#4a443c");
  }
  // ears (floppy, pink inside)
  for (const s of [-1, 1]) {
    const ear = sup(cx + s * 118, cy - 8, 40, 20, 2.2, 2.2).map(([x, y]) => [x, y + (x - (cx + s * 118)) * s * 0.35]);
    softShade(g, ear, cx + s * 118, cy - 8, 40, C, CD); inkRing(g, ear, 7, 0.3, Math.PI * 0.5, FC);
    P(g, sup(cx + s * 124, cy - 6, 22, 9, 2.2, 2.2)); fillLine(g, "#e8a0a8", 0);
  }
  // grey head over the white one
  const hp = sup(cx, cy, 104, 97, 2.05, 2.25, 80); softShade(g, hp, cx, cy, 100, C, CD); inkRing(g, hp, 12, 0.35, Math.PI * 0.5, FC);
  // the face, redrawn exactly like rick.js does (scaled 1.2 about the eyes), so expressions keep working
  g.save(); g.translate(cx, cy - 8); g.scale(1.2, 1.2); g.translate(-cx, -(cy - 8));
  face(g, cx, cy, o._expr ?? "neutral", o._look ?? 0, { blink: o._blink, talk: o._talk });
  g.restore();
  // muzzle over the lower face, with nostrils (drawn after the face, so the mouth sits on the muzzle)
  const mz = sup(cx, cy + 52, 62, 40, 2.2, 2.2); softShade(g, mz, cx, cy + 46, 60, "#8a8590", "#6e6974"); inkRing(g, mz, 7, 0.3, Math.PI * 0.5, FC);
  for (const s of [-1, 1]) ell(g, cx + s * 20, cy + 40, 8, 6, "#2a2428", 0);
  const T = o._talk, E = o._expr;
  if (T && T > 0.5) ell(g, cx, cy + 70, 16, 11, "#5a2a30", 4);
  else if (E === "sad" || E === "worried") line(g, qc([cx - 22, cy + 76], [cx, cy + 64], [cx + 22, cy + 76]), 6, FC);
  else line(g, qc([cx - 30, cy + 64], [cx, cy + (E === "determined" || E === "laugh" || E === "hopeful" || E === "warm" ? 84 : 74)], [cx + 30, cy + 64]), 6, FC);
  if (E === "laugh" || E === "determined") { P(g, [...qc([cx - 26, cy + 66], [cx, cy + 92], [cx + 26, cy + 66])]); fillLine(g, "#5a2a30", 4); }
  // salakot with a chin strap, sitting on the crown (brows stay visible)
  const hc = o.hatCol ?? "#e0b462"; g.save(); g.translate(cx, cy - 92);
  const cone = [[-128, 6], [0, -64], [128, 6], ...qc([128, 6], [0, 24], [-128, 6])]; softShade(g, cone, 0, -20, 130, hc, mulc(hc, [0.78, 0.7, 0.55]));
  clip(g, cone, () => { for (let i = -7; i <= 7; i++) line(g, [[i * 19, 14], [0, -64]], 1.8, mulc(hc, 0.72)); for (let k = 1; k < 4; k++) line(g, qc([-128 + k * 30, 6 - k * 16], [0, 18 - k * 18], [128 - k * 30, 6 - k * 16]), 1.8, mulc(hc, 0.75)); });
  inkRing(g, cone, 9, 0.3, Math.PI * 0.5, FC); g.restore();
  for (const s of [-1, 1]) line(g, qc([cx + s * 96, cy - 80], [cx + s * 104, cy + 20], [cx + s * 40, cy + 96]), 3.5, "#c08a3a");
};

// ---------- outfits ----------
// carabao: embroidered cream shirt (cross-stitch borders) + red neckerchief knotted at the front
OUTFIT.kalabaw = (g, b, o) => { const c = o.top ?? "#efe2c4"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const x of [b.cx - 34, b.cx + 34]) for (let y = b.y0 + 40; y < b.y1; y += 16) { line(g, [[x - 6, y - 6], [x + 6, y + 6]], 2.2, "#b08a4a"); line(g, [[x - 6, y + 6], [x + 6, y - 6]], 2.2, "#b08a4a"); }
  for (let x = b.x0; x < b.x1; x += 16) { line(g, [[x - 5, b.y1 - 34], [x + 5, b.y1 - 24]], 2, "#b08a4a"); line(g, [[x - 5, b.y1 - 24], [x + 5, b.y1 - 34]], 2, "#b08a4a"); }
  P(g, [[b.cx - 62, b.y0 - 6], [b.cx + 62, b.y0 - 6], [b.cx, b.y0 + 56]]); fillLine(g, "#c8302a", 3.5);
  P(g, [[b.cx - 10, b.y0 + 30], [b.cx + 10, b.y0 + 30], [b.cx + 22, b.y0 + 84], [b.cx, b.y0 + 72], [b.cx - 22, b.y0 + 84]]); fillLine(g, "#b52a26", 3);
  ell(g, b.cx, b.y0 + 30, 12, 10, "#d8403a", 3); ell(g, b.cx, b.y0 + 14, 5, 5, "#e5c158", 2); };
// Jesus: cream robe, red sash over the shoulder, rope belt
OUTFIT.robe = (g, b, o) => { const c = o.top ?? "#f2ead8"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let i = 0; i < 5; i++) line(g, qc([b.cx - 40 + i * 20, b.y0 + 60], [b.cx - 44 + i * 22, b.y0 + 140], [b.cx - 40 + i * 21, b.y1 + 10]), 2, mulc(c, 0.86));
  line(g, qc([b.cx - 22, b.y0 + 2], [b.cx, b.y0 + 18], [b.cx + 22, b.y0 + 2]), 3, mulc(c, 0.7));
  P(g, [[b.x0 - 20, b.y0 - 10], [b.x0 + 34, b.y0 - 20], [b.x1 + 20, b.y1 - 60], [b.x1 + 20, b.y1 - 6]]); fillLine(g, o.sash ?? "#b8302c", 3.5);
  line(g, [[b.x0 - 10, b.y0 + 4], [b.x1 + 10, b.y1 - 40]], 2.2, mulc(o.sash ?? "#b8302c", 0.7));
  g.fillStyle = "#b08a5a"; g.fillRect(b.x0 - 20, b.y0 + 150, b.w + 40, 10); line(g, [[b.x0 - 20, b.y0 + 150], [b.x1 + 20, b.y0 + 150]], 2); line(g, [[b.x0 - 20, b.y0 + 160], [b.x1 + 20, b.y0 + 160]], 2);
  line(g, [[b.cx + 16, b.y0 + 158], [b.cx + 20, b.y0 + 200]], 4, "#b08a5a"); };
// long wavy hair parted in the middle (on top), with the kit's long hair behind
HATS.wavy = (g, cx, cy, o) => { const c = o.hair ?? "#6a4226";
  const pts = [[cx - 104, cy + 10], ...qc([cx - 104, cy + 10], [cx - 118, cy - 122], [cx, cy - 120]), ...qc([cx, cy - 120], [cx + 118, cy - 122], [cx + 104, cy + 10]), ...qc([cx + 104, cy + 10], [cx + 84, cy - 70], [cx + 6, cy - 82]), ...qc([cx + 6, cy - 82], [cx - 84, cy - 70], [cx - 104, cy + 10])];
  softShade(g, pts, cx, cy - 70, 110, c, mulc(c, 0.7)); P(g, pts); fillLine(g, null);
  for (const s of [-1, 1]) line(g, qc([cx + s * 6, cy - 116], [cx + s * 50, cy - 100], [cx + s * 86, cy - 40]), 3, mulc(c, 1.4));
  // trimmed beard along the jaw (leaves the mouth free, like the reference) + moustache, both in the hair colour
  const bc = o.trimBeard ?? mulc(c, 0.9);
  const bd = [...qc([cx - 96, cy + 18], [cx - 96, cy + 150], [cx, cy + 156], 16), ...qc([cx, cy + 156], [cx + 96, cy + 150], [cx + 96, cy + 18], 16), ...qc([cx + 74, cy + 40], [cx + 60, cy + 104], [cx, cy + 106], 12), ...qc([cx, cy + 106], [cx - 60, cy + 104], [cx - 74, cy + 40], 12)];
  softShade(g, bd, cx, cy + 100, 90, bc, mulc(bc, 0.78)); inkRing(g, bd, 7, 0.3, Math.PI * 0.5, FC);
  for (const dx of [-60, -30, 30, 60]) line(g, qc([cx + dx, cy + 60], [cx + dx * 1.05, cy + 100], [cx + dx * 0.8, cy + 134]), 2.4, mulc(bc, 0.72));
  for (const s of [-1, 1]) { P(g, [...qc([cx + s * 4, cy + 18], [cx + s * 26, cy + 10], [cx + s * 46, cy + 26]), ...qc([cx + s * 46, cy + 26], [cx + s * 28, cy + 22], [cx + s * 4, cy + 26])]); fillLine(g, bc, 3); } };   // moustache sits above the mouth
HAIR_BEHIND.wavy = (g, cx, cy, o) => { const c = o.hair ?? "#6a4226";
  for (const s of [-1, 1]) { const lk = [[cx + s * 96, cy - 40], ...qc([cx + s * 96, cy - 40], [cx + s * 140, cy + 60], [cx + s * 112, cy + 170]), ...qc([cx + s * 112, cy + 170], [cx + s * 80, cy + 120], [cx + s * 70, cy + 20])];
    softShade(g, lk, cx + s * 110, cy + 60, 90, c, mulc(c, 0.7)); P(g, lk); fillLine(g, null);
    for (let k = 0; k < 3; k++) line(g, qc([cx + s * (92 + k * 8), cy - 10], [cx + s * (124 + k * 6), cy + 70], [cx + s * (104 + k * 4), cy + 150]), 2.2, mulc(c, 0.65)); } };
PROPS.ricestalk = (g, x, y) => { for (let i = -3; i <= 3; i++) line(g, qc([x, y + 24], [x + i * 3, y - 16], [x + i * 9, y - 52]), 2.5, "#c9a43a"); for (let i = -3; i <= 3; i++) ell(g, x + i * 9, y - 54, 4, 7, "#e8c95a", 1.5); };
PROPS.milk = (g, x, y) => { P(g, [[x - 16, y - 30], [x + 16, y - 30], [x + 18, y + 26], [x - 18, y + 26]]); fillLine(g, "#f8f6f0", 3.5); P(g, [[x - 10, y - 44], [x + 10, y - 44], [x + 16, y - 30], [x - 16, y - 30]]); fillLine(g, "#3f7fb5", 3); g.fillStyle = "#3f7fb5"; g.font = "bold 11px sans-serif"; g.textAlign = "center"; g.fillText("GATAS", x, y + 4); };

export const CAST = {
  kalabaw: { name: "Kalabaw (carabao)", o: { outfit: "kalabaw", hat: "carabao", skin: "#6a6570", shoes: "#4a4248", _expr: "grin" }, opts: { expr: "grin", L: "hang", R: "thumb" } },
  hesus:   { name: "Hesus (Jesus)", o: { outfit: "robe", hat: "wavy", hairStyle: "wavy", hair: "#6a4226", shoes: "#8a6a4a" }, opts: { expr: "wink", L: "hang", R: "point" } },
};
export const SHEET_FACES = ["warm", "gentle", "hopeful", "worried", "sad", "determined", "laugh", "shock", "neutral"];
