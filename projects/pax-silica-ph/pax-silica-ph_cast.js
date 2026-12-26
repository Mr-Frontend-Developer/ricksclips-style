// Pax Silica (Philippines) cast: new outfits, hats and props in the locked Ricks style (rick.js). Generic roles, no likenesses of real people.

// ---------- expressions (balanced, lightly wry; brows: [innerDy, outerDy, arch]) ----------
RMOUTH.set = (g, x, y) => line(g, [[x - 16, y + 6], [x + 16, y + 6]], 7, FC);
RMOUTH.sad = (g, x, y) => line(g, qc([x - 18, y + 12], [x, y + 2], [x + 18, y + 12]), 6.5, FC);
FACES.worried    = { eyes: ["dot", "dot"],   brows: [[-14, 2, 5], [-14, 2, 5]],  mouth: "squiggle" };
FACES.determined = { eyes: ["half", "half"], brows: [[7, -4, 2], [7, -4, 2]],    mouth: "set" };
FACES.focused    = { eyes: ["dot", "dot"],   brows: [[5, -2, 3], [5, -2, 3]],    mouth: "set" };
FACES.skeptic    = { eyes: ["half", "dot"],  brows: [[6, -2, 2], [-10, -14, 8]], mouth: "flat" };
FACES.hopeful    = { eyes: ["dot", "dot"],   brows: [[-8, -4, 8], [-8, -4, 8]],  mouth: "smile" };
FACES.somber     = { eyes: ["dot", "dot"],   brows: [[-12, 5, 3], [-12, 5, 3]],  mouth: "sad" };

const pants = (g, b, c) => { g.fillStyle = c; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 70); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3); };

// ---------- outfits ----------
// barong tagalog: sheer cream shirt with embroidered front panel and buttons
OUTFIT.barong = (g, b, o) => { const c = o.top ?? "#f4eedc"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  g.fillStyle = "rgba(160,140,110,0.18)"; g.fillRect(b.x0 - 20, b.y0 + 30, b.w + 40, b.h);   // undershirt showing through
  P(g, [[b.cx - 30, b.y0 + 4], [b.cx + 30, b.y0 + 4], [b.cx + 24, b.y0 + 150], [b.cx - 24, b.y0 + 150]]); fillLine(g, mulc(c, 0.97), 2);
  for (let i = 0; i < 7; i++) { const y = b.y0 + 18 + i * 19; for (const s of [-1, 1]) line(g, qc([b.cx + s * 6, y], [b.cx + s * 18, y - 8], [b.cx + s * 24, y + 4]), 1.8, "#b9a982"); }
  for (let i = 0; i < 4; i++) ell(g, b.cx, b.y0 + 30 + i * 32, 4, 4, "#e8e0c6", 2);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 2], [b.cx + s * 34, b.y0 - 8], [b.cx + s * 22, b.y0 + 18]]); fillLine(g, c, 2.5); }
  pants(g, b, o.pants ?? "#24232a"); };
// navy suit, red tie, lanyard badge
OUTFIT.suit_lanyard = (g, b, o) => { OUTFIT.suit(g, b, { ...o, top: o.top ?? "#22314f", tie: o.tie ?? "#b4302f" });
  for (const s of [-1, 1]) line(g, [[b.cx + s * 26, b.y0], [b.cx + s * 8, b.y0 + 120]], 3, "#3a7bd5");
  P(g, [[b.cx - 14, b.y0 + 118], [b.cx + 14, b.y0 + 118], [b.cx + 14, b.y0 + 150], [b.cx - 14, b.y0 + 150]]); fillLine(g, "#f6f3ee", 2.5); line(g, [[b.cx - 8, b.y0 + 130], [b.cx + 8, b.y0 + 130]], 2.5, "#3a7bd5"); };
// farmer: faded work shirt with rolled sleeves and a towel over the shoulder
OUTFIT.farmer = (g, b, o) => { const c = o.top ?? "#c9b48a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 4], [b.cx + s * 32, b.y0 - 8], [b.cx + s * 22, b.y0 + 22]]); fillLine(g, mulc(c, 1.1), 2.5); P(g, [[b.cx + s * 18, b.y0 + 56], [b.cx + s * 48, b.y0 + 56], [b.cx + s * 48, b.y0 + 82], [b.cx + s * 18, b.y0 + 82]]); fillLine(g, mulc(c, 0.92), 2); }
  for (const k of [40, 80, 120]) ell(g, b.cx, b.y0 + k, 4, 4, "#f2ead6", 2);
  P(g, [[b.cx + 20, b.y0 - 20], [b.cx + 70, b.y0 - 20], [b.cx + 76, b.y0 + 70], [b.cx + 40, b.y0 + 74]]); fillLine(g, "#e8eef0", 2.5); for (let i = 0; i < 3; i++) line(g, [[b.cx + 44, b.y0 + 10 + i * 20], [b.cx + 72, b.y0 + 12 + i * 20]], 2, "#d14b4b");
  pants(g, b, o.pants ?? "#4a5a6a"); g.fillStyle = "rgba(110,80,50,0.25)"; g.fillRect(b.x0 - 20, b.y1 - 20, b.w + 40, 40); };
// fisherwoman: striped top, rubber apron
OUTFIT.fisher = (g, b, o) => { const c = o.top ?? "#3f7fa8"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let i = 0; i < 8; i++) { g.fillStyle = "#f2efe6"; g.fillRect(b.x0 - 20, b.y0 + i * 28, b.w + 40, 10); }
  P(g, [[b.cx - 46, b.y0 + 50], [b.cx + 46, b.y0 + 50], [b.cx + 58, b.y1 + 20], [b.cx - 58, b.y1 + 20]]); fillLine(g, o.apron ?? "#e8a23a", 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 42, b.y0 + 52], [b.cx + s * 34, b.y0 - 10]], 6, o.apron ?? "#e8a23a"); };
// tech worker: hoodie with a lanyard
OUTFIT.hoodie_badge = (g, b, o) => { OUTFIT.hoodie(g, b, { ...o, top: o.top ?? "#5b4a9e", print: null }); line(g, qc([b.cx - 26, b.y0 + 8], [b.cx, b.y0 + 90], [b.cx + 26, b.y0 + 8]), 3, "#f2c14e");
  P(g, [[b.cx - 12, b.y0 + 86], [b.cx + 12, b.y0 + 86], [b.cx + 12, b.y0 + 114], [b.cx - 12, b.y0 + 114]]); fillLine(g, "#f6f3ee", 2.5); };
// senator: blazer over a blouse, pearl necklace
OUTFIT.blazer = (g, b, o) => { OUTFIT.suit(g, b, { ...o, top: o.top ?? "#8a2f45", shirt: "#f6efe6", tie: null });
  for (let i = -4; i <= 4; i++) ell(g, b.cx + i * 7, b.y0 + 14 + Math.abs(i) * -1.2 + 12 - Math.abs(i) * 0.5, 4, 4, "#fbf8f0", 1.5); };
// elderly resident: house dress (duster) with flower print
OUTFIT.duster = (g, b, o) => { const c = o.top ?? "#d97a8a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let j = 0; j < 7; j++) for (let i = -3; i <= 3; i++) { const x = b.cx + i * 26 + (j % 2) * 13, y = b.y0 + 14 + j * 30; ell(g, x, y, 6, 6, "#fbe9a8", 0); ell(g, x, y, 2.5, 2.5, "#c0392b", 0); }
  P(g, [[b.cx - 22, b.y0 + 2], [b.cx + 22, b.y0 + 2], [b.cx, b.y0 + 30]]); fillLine(g, mulc(c, 0.85), 2.5); };
// surveyor: lime field vest over a grey shirt
OUTFIT.survey_vest = (g, b, o) => { g.fillStyle = "#7f8a94"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 12, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 - 30], [b.cx + s * 12, b.y1 - 30]]); fillLine(g, "#cde23a", 3);
    P(g, [[b.cx + s * 22, b.y0 + 90], [b.cx + s * 50, b.y0 + 90], [b.cx + s * 50, b.y0 + 120], [b.cx + s * 22, b.y0 + 120]]); fillLine(g, "#b8cc2e", 2); }
  line(g, [[b.x0 - 20, b.y0 + 64], [b.x1 + 20, b.y0 + 64]], 8, "#eef2f4"); pants(g, b, "#5a4a3a"); };
// taho vendor: white undershirt + basketball shorts
OUTFIT.vendor = (g, b, o) => { g.fillStyle = "#f4f2ec"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); line(g, qc([b.cx - 30, b.y0 - 4], [b.cx, b.y0 + 30], [b.cx + 30, b.y0 - 4]), 3);
  pants(g, b, "#2f6fb5"); for (const s of [-1, 1]) line(g, [[b.cx + s * 50, b.y1 - 40], [b.cx + s * 50, b.y1 + 20]], 5, "#f4f2ec"); };

// ---------- hats & hair ----------
// salakot: wide conical woven hat, sitting on the crown (raised so the brows show)
HATS.salakot = (g, cx, cy, o) => { const c = o.hatCol ?? "#d9b46a"; g.save(); g.translate(cx, cy - 72);
  const cone = [[-150, 0], [0, -84], [150, 0], ...qc([150, 0], [0, 22], [-150, 0])]; softShade(g, cone, 0, -30, 150, c, mulc(c, [0.78, 0.7, 0.55]));
  clip(g, cone, () => { for (let i = -7; i <= 7; i++) line(g, [[i * 22, 10], [0, -84]], 1.8, mulc(c, 0.72)); for (let k = 1; k < 4; k++) line(g, qc([-150 + k * 36, 4 - k * 20], [0, 16 - k * 22], [150 - k * 36, 4 - k * 20]), 1.8, mulc(c, 0.75)); });
  inkRing(g, cone, 9, 0.3, Math.PI * 0.5, FC); ell(g, 0, -86, 8, 6, mulc(c, 0.7), 3); g.restore(); };
// bucket hat (raised)
HATS.buckethat = (g, cx, cy, o) => { const c = o.hatCol ?? "#5f8a5a"; g.save(); g.translate(cx, cy - 66);
  const br = sup(0, 0, 128, 22, 2, 2); softShade(g, br, 0, 0, 120, mulc(c, 0.9), mulc(c, 0.65)); inkRing(g, br, 8, 0.3, Math.PI * 0.5, FC);
  const top = [[-86, -2], ...qc([-86, -2], [-92, -92], [0, -92]), ...qc([0, -92], [92, -92], [86, -2])]; softShade(g, top, 0, -50, 90, c, mulc(c, 0.7)); clip(g, top, () => line(g, [[-90, -20], [90, -20]], 3, mulc(c, 0.75))); inkRing(g, top, 9, 0.3, Math.PI * 0.5, FC); g.restore(); };
// side-part hair, bob, grey bun (hair styles drawn on top like the kit's "hair")
HATS.sidepart = (g, cx, cy, o) => { const c = o.hair ?? "#2b211c"; const pts = [[cx - 99, cy - 20], ...qc([cx - 99, cy - 20], [cx - 108, cy - 118], [cx - 30, cy - 120]), ...qc([cx - 30, cy - 120], [cx + 100, cy - 124], [cx + 99, cy - 30]), ...qc([cx + 99, cy - 30], [cx + 40, cy - 80], [cx - 34, cy - 74]), ...qc([cx - 34, cy - 74], [cx - 70, cy - 60], [cx - 99, cy - 20])];
  softShade(g, pts, cx, cy - 80, 100, c, mulc(c, 0.7)); P(g, pts); fillLine(g, null); line(g, qc([cx - 34, cy - 116], [cx - 36, cy - 96], [cx - 34, cy - 76]), 3, mulc(c, 1.6)); };
HATS.bob = (g, cx, cy, o) => { const c = o.hair ?? "#1e1714"; const pts = [[cx - 112, cy + 30], ...qc([cx - 112, cy + 30], [cx - 120, cy - 126], [cx, cy - 122]), ...qc([cx, cy - 122], [cx + 120, cy - 126], [cx + 112, cy + 30]), [cx + 92, cy + 30], ...qc([cx + 92, cy + 30], [cx + 70, cy - 70], [cx, cy - 72]), ...qc([cx, cy - 72], [cx - 70, cy - 70], [cx - 92, cy + 30])];
  softShade(g, pts, cx, cy - 60, 110, c, mulc(c, 0.7)); P(g, pts); fillLine(g, null); };
HATS.greybun = (g, cx, cy, o) => { HATS.hair(g, cx, cy, { ...o, hair: o.hair ?? "#c9c4bc" }); ell(g, cx, cy - 122, 34, 26, o.hair ?? "#c9c4bc", 6); };
HATS.towelhead = (g, cx, cy, o) => { const c = "#f2efe6"; const s = [[cx - 104, cy - 10], ...qc([cx - 104, cy - 10], [cx - 110, cy - 130], [cx, cy - 128]), ...qc([cx, cy - 128], [cx + 110, cy - 130], [cx + 104, cy - 10]), ...qc([cx + 104, cy - 10], [cx + 80, cy - 74], [cx, cy - 78]), ...qc([cx, cy - 78], [cx - 80, cy - 74], [cx - 104, cy - 10])]; softShade(g, s, cx, cy - 80, 110, c, mulc(c, 0.82)); clip(g, s, () => { for (let i = 0; i < 3; i++) line(g, [[cx - 120, cy - 100 + i * 10], [cx + 120, cy - 100 + i * 10]], 2.5, "#3f7fa8"); }); inkRing(g, s, 9, 0.3, Math.PI * 0.5, FC); };

// ---------- props ----------
PROPS.ricebundle = (g, x, y) => { for (let i = -5; i <= 5; i++) line(g, qc([x, y + 30], [x + i * 4, y - 20], [x + i * 9, y - 60]), 2.5, "#c9a43a"); for (let i = -5; i <= 5; i++) ell(g, x + i * 9, y - 62, 4, 7, "#e8c95a", 1.5); line(g, [[x - 10, y + 6], [x + 10, y + 6]], 6, "#8a5a2a"); };
PROPS.net = (g, x, y) => { const pts = [[x - 40, y - 30], [x + 40, y - 30], [x + 30, y + 50], [x - 30, y + 50]]; P(g, pts); fillLine(g, "rgba(120,160,150,0.25)", 3.5); clip(g, pts, () => { for (let i = -6; i <= 6; i++) { line(g, [[x + i * 10, y - 40], [x + i * 10 + 30, y + 60]], 1.5, "#4a6a60"); line(g, [[x + i * 10, y - 40], [x + i * 10 - 30, y + 60]], 1.5, "#4a6a60"); } }); for (let i = 0; i < 4; i++) ell(g, x - 30 + i * 20, y - 30, 4, 4, "#e8a23a", 1.5); };
PROPS.laptop = (g, x, y) => { P(g, [[x - 36, y - 30], [x + 36, y - 30], [x + 36, y + 14], [x - 36, y + 14]]); fillLine(g, "#2a2d36", 3.5); P(g, [[x - 30, y - 25], [x + 30, y - 25], [x + 30, y + 9], [x - 30, y + 9]]); fillLine(g, "#7cc4ff", 0); P(g, [[x - 44, y + 14], [x + 44, y + 14], [x + 38, y + 24], [x - 38, y + 24]]); fillLine(g, "#9aa3ad", 3); };
PROPS.mic = (g, x, y) => { line(g, [[x, y + 30], [x + 4, y - 10]], 9); line(g, [[x, y + 30], [x + 4, y - 10]], 5, "#3b3f52"); ell(g, x + 5, y - 22, 13, 15, "#2a2d36", 3.5); for (let i = -1; i <= 1; i++) line(g, [[x - 4 + 0, y - 28 + i * 6], [x + 14, y - 28 + i * 6]], 1.5, "#6a6f80"); };
PROPS.fan = (g, x, y) => { for (let i = -4; i <= 4; i++) line(g, [[x, y + 20], [x + i * 9, y - 34]], 2, "#8a5a2a"); P(g, [...qc([x - 40, y - 28], [x, y - 52], [x + 40, y - 28]), [x + 10, y + 10], [x - 10, y + 10]]); fillLine(g, "#e8d0a0", 3); };
PROPS.tripod = (g, x, y) => { line(g, [[x, y - 40], [x - 34, y + 150]], 5); line(g, [[x, y - 40], [x + 30, y + 150]], 5); line(g, [[x, y - 40], [x + 4, y + 150]], 5); P(g, [[x - 18, y - 64], [x + 18, y - 64], [x + 18, y - 40], [x - 18, y - 40]]); fillLine(g, "#f2c14e", 3); ell(g, x + 22, y - 52, 8, 7, "#3b3f52", 2.5); };
PROPS.pingga = (g, x0, y) => { const x = x0 - 95;   // pole rests across the shoulder: centre it on the body, a bucket each side
  line(g, [[x - 120, y - 6], [x + 120, y - 6]], 7, "#8a5a2a"); for (const s of [-1, 1]) { line(g, [[x + s * 110, y - 6], [x + s * 110, y + 40]], 2, FC); P(g, [[x + s * 110 - 34, y + 40], [x + s * 110 + 34, y + 40], [x + s * 110 + 28, y + 110], [x + s * 110 - 28, y + 110]]); fillLine(g, "#d9dde2", 3.5); ell(g, x + s * 110, y + 40, 34, 8, "#c9cdd2", 3); } };
PROPS.resume = (g, x, y) => { P(g, [[x - 26, y - 36], [x + 26, y - 36], [x + 26, y + 36], [x - 26, y + 36]]); fillLine(g, "#fff", 3.5); g.fillStyle = FC; g.font = "bold 11px sans-serif"; g.textAlign = "center"; g.fillText("RESUME", x, y - 20); for (let i = 0; i < 5; i++) line(g, [[x - 18, y - 8 + i * 9], [x + 18, y - 8 + i * 9]], 2, "#8a8a9a"); };
PROPS.folder = (g, x, y) => { P(g, [[x - 34, y - 26], [x + 34, y - 26], [x + 34, y + 30], [x - 34, y + 30]]); fillLine(g, "#e8c98a", 3.5); g.fillStyle = FC; g.font = "bold 12px sans-serif"; g.textAlign = "center"; g.fillText("DRAFT", x, y + 4); line(g, [[x - 24, y + 14], [x + 24, y + 14]], 2, "#b09060"); };

export const CAST = {
  ph_official: { name: "Philippine official", o: { outfit: "barong", hat: "sidepart", hair: "#1e1714", glasses: "round" }, opts: { expr: "focused", L: "hold", propL: "folder", R: "point" } },
  us_official: { name: "American official", o: { outfit: "suit_lanyard", hat: "sidepart", hair: "#8a6a4a" }, opts: { expr: "smile", L: "hip", R: "wave" } },
  farmer:      { name: "Farmer", o: { outfit: "farmer", hat: "salakot", moustache: "#2b211c" }, opts: { expr: "worried", L: "hold", propL: "ricebundle", R: "hang" } },
  fisher:      { name: "Fisherwoman", o: { outfit: "fisher", hat: "buckethat", hatCol: "#5f8a5a", shoes: "#f2c14e" }, opts: { expr: "skeptic", L: "hang", R: "hold", propR: "net" } },
  tech:        { name: "Tech worker", o: { outfit: "hoodie_badge", hat: "bob", hair: "#2b211c" }, opts: { expr: "hopeful", L: "hold", propL: "laptop", R: "thumb" } },
  senator:     { name: "Senator", o: { outfit: "blazer", hat: "bob", hair: "#3a2a22" }, opts: { expr: "skeptic", L: "hip", R: "holdUp", propR: "mic" } },
  lola:        { name: "Resident (lola)", o: { outfit: "duster", hat: "greybun", kid: false, glasses: "round" }, opts: { expr: "somber", L: "hang", R: "hold", propR: "fan" } },
  surveyor:    { name: "Surveyor", o: { outfit: "survey_vest", hat: "towelhead" }, opts: { expr: "focused", L: "hold", propL: "tripod", R: "hang" } },
  vendor:      { name: "Taho vendor", o: { outfit: "vendor", hat: "cap", hatCol: "#c0392b" }, opts: { expr: "grin", L: "hang", R: "staff", propR: "pingga" } },
  jobseeker:   { name: "Job seeker", o: { outfit: "school", top: "#f6f3ee", tie: "#24365e", pants: "#2b2f3d", hat: "hair", hair: "#1e1714" }, opts: { expr: "hopeful", L: "hang", R: "holdUp", propR: "resume" } },
};
export const SHEET_FACES = ["focused", "hopeful", "skeptic", "worried", "determined", "somber", "smile", "shock", "neutral"];
