// Kalabaw at si Hesus: the timeline (dialogue in Tagalog). Times are seconds from the tightened voice; 30 fps.
// Exports for the Blender exporter: TOTAL, SHOTS, XF, shotAt, camAt, dofAt, actorsAt (+ extrasAt for this project's set cues).
import { CAST } from './cast_data.js';
export const FPS = 30, TOTAL = 1679, XF = 8;
const F = (t) => Math.round(t * FPS);
const q = (v, s) => Math.round(v / s) * s;                         // quantise (never coarser than 0.02 for motion)
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const lerp = (a, b, u) => a + (b - a) * u, lerp3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
const hash = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const SW = 0.16;   // sidewalk height

// ---------- shots: [id, t0, t1, set, cues, camera keys [t, pos, look, fov, roll], actors, xf] ----------
const A = (who, path, poses, s = 1.15) => ({ who, path, poses, s });
const at = (x, y, z) => [[0, x, y, z]];
const D = 0.22;                   // top of the paddy dike
const KX = -20.6, HX = -19.3, KZ = -4.0;   // where the carabao and Jesus stand on the dike
const K = (poses, x = KX, y = D, z = KZ) => A('kalabaw', at(x, y, z), poses);
const H = (poses, x = HX, y = D, z = KZ) => A('hesus', at(x, y, z), poses);
const S = [
  ['s01', 0.00, 2.20, 'farm', { look: 'day', tractor: [0, -30, 0.5] }, [[0.0, [-18.6, 1.5, -0.2], [-23.0, 1.4, -12.0], 50, -1], [2.2, [-19.2, 1.55, -0.6], [-23.5, 1.4, -12.0], 50, 1]],
    [K([[0, { expr: 'worried', look: -0.8, talk: 1 }], [1.0, { expr: 'worried', R: 'point', look: -0.9, talk: 1 }]])]],
  ['s02', 2.20, 4.60, 'farm', { look: 'day', tractor: [0, -30, 0.5] }, [[2.2, [-19.8, 1.75, -1.4], [-20.6, 1.7, -4.0], 46, 0], [3.4, [-20.1, 1.75, -1.5], [-20.6, 1.7, -4.0], 46, 0.5], [4.6, [-20.4, 1.75, -1.6], [-20.6, 1.7, -4.0], 46, 1]],
    [K([[2.2, { expr: 'sad', look: 0.2 }], [3.2, { expr: 'worried', R: 'chin', look: 0.4, talk: 1 }]])]],
  ['s03', 4.60, 6.60, 'farm', { look: 'day' }, [[4.6, [-19.6, 1.7, 0.8], [-19.9, 1.6, -4.0], 52, 0], [5.6, [-19.8, 1.7, 0.6], [-19.95, 1.6, -4.0], 52, 0.5], [6.6, [-20.0, 1.7, 0.4], [-19.95, 1.6, -4.0], 52, 1]],
    [K([[4.6, { expr: 'sad', look: 0.6 }], [5.6, { expr: 'shock', look: 0.8 }]]), A('hesus', [[4.6, -17.0, 0, -3.2], [5.8, HX, D, KZ]], [[4.6, { expr: 'warm', R: 'wave', look: -0.6, talk: 1 }], [5.8, { expr: 'gentle', R: 'hang', look: -0.7, talk: 1 }]])]],
  ['s04', 6.60, 8.60, 'farm', { look: 'day', tractor: [6.6, -27, 0.5] }, [[6.6, [-19.8, 1.8, -0.9], [-20.0, 1.6, -4.0], 52, 0], [7.2, [-20.6, 4.2, -1.6], [-25.0, 1.0, -16.0], 56, 0.5], [8.6, [-21.0, 4.6, -2.0], [-26.0, 1.0, -18.0], 56, 1]],
    [H([[6.6, { expr: 'warm', R: 'point', look: -0.8, talk: 1 }]])]],
  ['s05', 8.60, 11.60, 'farm', { look: 'day' }, [[8.6, [-22.6, 1.2, -3.0], [-23.4, 0.8, -5.1], 46, 0], [9.6, [-22.0, 1.6, -1.2], [-22.8, 1.45, -4.8], 50, 0.5], [10.6, [-21.4, 1.7, -0.4], [-22.2, 1.7, -4.4], 52, 1], [11.6, [-21.0, 1.75, 0.0], [-21.9, 1.75, -4.3], 52, 1]],
    [H([[8.6, { expr: 'gentle', R: 'point', look: -0.7, talk: 1 }]], -21.4, D, -4.2), K([[8.6, { expr: 'neutral', look: -0.6 }], [10.0, { expr: 'gentle', look: 0.4 }]], -22.6, D, -4.0)]],
  ['s06', 11.60, 15.00, 'farm', { look: 'day' }, [[11.6, [-8.8, 2.1, -2.2], [-9.6, 1.85, -4.0], 44, 0], [12.8, [-9.1, 2.15, -2.0], [-9.6, 1.85, -4.0], 44, 0.5], [13.9, [-9.6, 2.2, -1.3], [-9.6, 1.9, -4.2], 48, 1], [15.0, [-9.9, 2.25, -1.0], [-9.7, 1.95, -4.2], 50, 1]],
    [H([[11.6, { expr: 'warm', R: 'point', look: 0.3, talk: 1 }]], -8.2, 0, -3.2), K([[11.6, { expr: 'hopeful', look: 0.5 }]], -10.8, 0, -3.0)]],
  ['s07', 15.00, 19.00, 'farm', { look: 'day', tractor: [15, -26, 0.6] }, [[15.0, [-20.8, 1.6, -1.2], [-20.6, 1.5, -4.0], 48, 0], [16.4, [-21.2, 1.62, -1.0], [-20.7, 1.5, -4.0], 48, -0.5], [17.8, [-21.5, 1.65, -0.6], [-21.0, 1.6, -5.0], 50, -1], [19.0, [-21.7, 1.65, -0.4], [-21.1, 1.6, -5.2], 50, -1]],
    [K([[15.0, { expr: 'sad', look: -0.6, talk: 1 }], [16.8, { expr: 'sad', R: 'point', look: -0.9, talk: 1 }], [18.0, { expr: 'worried', look: 0.3 }]])]],
  ['s08', 19.00, 22.00, 'farm', { look: 'day' }, [[19.0, [-19.0, 1.75, -1.4], [-19.3, 1.7, -3.9], 46, 0], [20.4, [-18.8, 1.75, -1.6], [-19.3, 1.7, -3.9], 46, 0.5], [22.0, [-18.7, 1.75, -1.7], [-19.3, 1.7, -3.9], 46, 1]],
    [H([[19.0, { expr: 'gentle', look: -0.5, talk: 1 }], [20.6, { expr: 'warm', L: 'hold', look: -0.6, talk: 1 }]])]],
  ['s09', 22.00, 25.00, 'farm', { look: 'day' }, [[22.0, [-19.0, 1.7, 0.2], [-19.95, 1.6, -4.0], 52, 0], [23.5, [-19.6, 1.7, 0.4], [-19.95, 1.6, -4.0], 52, 0.5], [25.0, [-20.4, 1.7, 0.3], [-19.95, 1.6, -4.0], 52, 1]],
    [H([[22.0, { expr: 'gentle', R: 'holdUp', look: -0.7, talk: 1 }], [23.6, { expr: 'warm', R: 'hang', look: -0.6, talk: 1 }]]), K([[22.0, { expr: 'sad', look: 0.6 }], [23.4, { expr: 'hopeful', look: 0.7 }]])]],
  ['s10', 25.00, 26.70, 'farm', { look: 'day' }, [[25.0, [-20.2, 1.7, -1.5], [-20.6, 1.7, -4.0], 46, 0], [26.7, [-20.5, 1.72, -1.6], [-20.6, 1.7, -4.0], 46, 1]],
    [K([[25.0, { expr: 'hopeful', R: 'chin', look: 0.6, talk: 1 }]])]],
  ['s11', 26.70, 30.20, 'farm', { look: 'day' }, [[26.7, [-22.2, 1.4, 1.4], [-23.4, 0.95, -0.8], 44, 0], [27.9, [-22.6, 1.38, 1.3], [-23.4, 0.95, -0.8], 44, 0.5], [29.0, [-23.0, 1.45, 1.5], [-23.4, 1.05, -0.8], 46, 1], [30.2, [-23.4, 1.5, 1.8], [-23.4, 1.1, -0.8], 48, 1]],
    [H([[26.7, { expr: 'warm', R: 'point', look: 0.5, talk: 1 }]], -22.0, 0, -1.4)]],
  ['s12', 30.20, 33.80, 'farm', { look: 'day' }, [[30.2, [-23.0, 1.7, 4.0], [-23.3, 1.5, -0.2], 52, 0], [31.4, [-23.3, 1.7, 4.1], [-23.3, 1.5, -0.2], 52, 0.5], [32.6, [-23.7, 1.7, 4.0], [-23.35, 1.5, -0.2], 52, 1], [33.8, [-24.0, 1.7, 3.9], [-23.35, 1.5, -0.2], 52, 1]],
    [H([[30.2, { expr: 'warm', L: 'hip', R: 'thumb', look: -0.7, talk: 1 }]], -22.75, 0, 0.1), K([[30.2, { expr: 'hopeful', R: 'holdUp', propR: 'milk', look: 0.6 }], [31.6, { expr: 'laugh', R: 'holdUp', propR: 'milk', look: 0.5 }]], -23.95, 0, 0.1)]],
  ['s13', 33.80, 35.20, 'farm', { look: 'day' }, [[33.8, [-24.0, 1.7, 2.6], [-24.3, 1.7, 0.1], 46, 0], [35.2, [-24.3, 1.72, 2.5], [-24.3, 1.7, 0.1], 46, 1]],
    [K([[33.8, { expr: 'shock', R: 'holdUp', propR: 'milk', look: 0.5, talk: 1 }]], -24.3, 0, 0.1)]],
  ['s14', 35.20, 38.70, 'farm', { look: 'day', birds: 1 }, [[35.2, [-19.4, 1.0, -0.4], [-21.0, 4.5, -10.0], 56, 0], [36.4, [-19.6, 1.05, -0.5], [-21.5, 5.0, -11.0], 56, 0.5], [37.6, [-19.8, 1.15, -0.4], [-21.5, 4.0, -10.0], 56, 1], [38.7, [-19.9, 1.2, -0.3], [-21.0, 3.5, -9.0], 56, 1]],
    [H([[35.2, { expr: 'warm', R: 'up', look: -0.4, headTilt: -6, talk: 1 }]]), K([[35.2, { expr: 'hopeful', look: -0.3, headTilt: -8 }]])]],
  ['s15', 38.70, 42.40, 'farm', { look: 'day', birds: 1 }, [[38.7, [-19.4, 1.7, 0.4], [-19.95, 1.8, -4.0], 52, 0], [40.0, [-19.9, 1.7, 0.6], [-19.95, 1.8, -4.0], 52, 0.5], [41.2, [-20.4, 1.72, 0.4], [-19.95, 1.8, -4.0], 52, 1], [42.4, [-20.7, 1.75, 0.3], [-19.95, 1.8, -4.0], 52, 1]],
    [H([[38.7, { expr: 'gentle', R: 'hang', look: -0.7, talk: 1 }], [40.8, { expr: 'warm', R: 'point', look: -0.8, talk: 1 }]]), K([[38.7, { expr: 'hopeful', look: 0.6 }], [41.4, { expr: 'warm', look: 0.7 }]])]],
  ['s16', 42.40, 45.00, 'farm', { look: 'day' }, [[42.4, [-21.4, 1.2, -2.6], [-22.2, 0.9, -4.9], 44, 0], [43.7, [-21.2, 1.3, -2.2], [-22.1, 0.95, -4.9], 46, 0.5], [45.0, [-20.8, 1.45, -1.6], [-21.6, 1.15, -4.7], 48, 1]],
    [H([[42.4, { expr: 'gentle', R: 'point', look: -0.6, talk: 1 }]], -20.6, D, -5.4)]],
  ['s17', 45.00, 48.20, 'farm', { look: 'day' }, [[45.0, [-20.0, 1.7, -1.0], [-20.0, 1.6, -4.0], 48, 0], [46.6, [-20.3, 1.7, -0.9], [-20.0, 1.6, -4.0], 48, 0.5], [48.2, [-20.6, 1.72, -0.8], [-20.0, 1.6, -4.0], 48, 1]],
    [H([[45.0, { expr: 'warm', R: 'hold', look: -0.7, talk: 1 }], [46.6, { expr: 'gentle', R: 'hold', L: 'wave', look: -0.6, talk: 1 }]], -19.5, D, -4.0), K([[45.0, { expr: 'sad', look: 0.6 }], [46.4, { expr: 'hopeful', look: 0.7 }]], -20.5, D, -4.0)]],
  ['s18', 48.20, 50.00, 'farm', { look: 'day' }, [[48.2, [-20.2, 1.7, -1.6], [-20.5, 1.7, -4.0], 46, 0], [50.0, [-20.5, 1.72, -1.7], [-20.5, 1.7, -4.0], 46, 1]],
    [K([[48.2, { expr: 'laugh', R: 'up', look: 0.5, talk: 1 }]], -20.5, D, -4.0)]],
  ['s19', 50.00, 51.00, 'farm', { look: 'day' }, [[50.0, [-19.3, 1.75, -1.6], [-19.5, 1.7, -4.0], 46, 0], [51.0, [-19.1, 1.75, -1.6], [-19.5, 1.7, -4.0], 46, 1]],
    [H([[50.0, { expr: 'warm', look: -0.6, talk: 1 }]], -19.5, D, -4.0)]],
  ['s20', 51.00, 55.96, 'farm', { look: 'sunrise', birds: 1, tractor: [51, -24, 0.4] }, [[51.0, [-19.6, 1.7, 0.4], [-20.0, 1.7, -4.0], 52, 0], [52.4, [-19.9, 2.2, 1.0], [-20.6, 1.8, -5.0], 54, 0.5], [54.0, [-20.2, 3.6, 2.6], [-21.8, 1.8, -7.0], 56, 1], [55.96, [-20.6, 5.0, 4.0], [-22.5, 1.6, -9.0], 58, 1]],
    [A('kalabaw', [[51.0, -20.6, D, -4.0], [52.6, -20.6, D, -4.0], [55.96, -23.4, D, -4.1]], [[51.0, { expr: 'determined', R: 'thumb', look: 0.4, talk: 1 }], [52.6, { expr: 'laugh', R: 'up', look: 0.2, talk: 1 }], [54.0, { expr: 'warm', look: -0.4 }]]),
     A('hesus', [[51.0, -19.3, D, -4.0], [52.6, -19.3, D, -4.0], [55.96, -22.1, D, -4.1]], [[51.0, { expr: 'warm', look: -0.6 }], [52.6, { expr: 'warm', R: 'wave', look: -0.4 }]])]],
];
export const SHOTS = S.map(([id, t0, t1, set, cue, keys, actors, xf]) => ({ id, a: F(t0), b: Math.min(TOTAL - 1, F(t1) - 1), t0, t1, set, cue, keys, actors, xf: xf ?? XF, orbit: { s01: 0, s04: 8, s14: 8, s20: 8 }[id] }));   // s01: no arc (it swung the camera through a power pole)
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const shotById = (sid) => SHOTS.find((s) => s.id === sid);

// ---------- camera: eased key-to-key moves + handheld noise + real shake on impacts ----------
export const camAt = (f, sid) => {
  const S_ = shotById(sid), t = f / FPS, K = S_.keys; let i = 0;
  while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const [ta, pa, la, fa, ra] = K[i], [tb, pb, lb, fb, rb] = K[Math.min(i + 1, K.length - 1)];
  const u = tb > ta ? ease((t - ta) / (tb - ta)) : 1;
  const pos = lerp3(pa, pb, u), look = lerp3(la, lb, u);
  // parallax pass (QA moving-area fix): every shot arcs ~30 deg (a shot can set its own 'orbit') around its subject, alternating direction, and alternately
  // pushes in or pulls back ~12%, so foreground and background slide past each other while the subject stays centred
  { const k = SHOTS.indexOf(S_), uu = Math.max(0, Math.min(1, (t - S_.t0) / (S_.t1 - S_.t0))), dir = k % 2 ? 1 : -1;
    const ang = (S_.orbit ?? 30) * Math.PI / 180 * (uu - 0.5) * dir, dk = k % 2 ? 0.88 + 0.24 * uu : 1.12 - 0.24 * uu;
    const vx = pos[0] - look[0], vz = pos[2] - look[2], c = Math.cos(ang), s_ = Math.sin(ang);
    pos[0] = look[0] + (vx * c - vz * s_) * dk; pos[2] = look[2] + (vx * s_ + vz * c) * dk; pos[1] = look[1] + (pos[1] - look[1]) * dk; }
  const n = (k) => Math.sin(t * 1.3 + k) * 0.6 + Math.sin(t * 2.9 + k * 2) * 0.4;   // handheld
  pos[0] += 0.03 * n(1); pos[1] += 0.022 * n(2); look[0] += 0.012 * n(3); look[1] += 0.01 * n(4);
  const sh = S_.cue.shake; if (sh && t >= sh[0]) { const d = t - sh[0], a = sh[1] * Math.exp(-d * 4); pos[0] += a * Math.sin(d * 47); pos[1] += a * 0.7 * Math.sin(d * 61); }
  return { pos, look, fov: lerp(fa, fb, u), roll: lerp(ra, rb, u) + 1.6 * n(5) };
};
export const dofAt = (f, sid) => { const C = camAt(f, sid); const d = Math.hypot(...C.pos.map((v, i) => v - C.look[i])); return { focus: Math.max(0.5, d), cinf: d < 3 ? 8 : 0 }; };

// ---------- actors: path + walk cycle, pose keys with arm blends, blinks, eye darts, talk flaps ----------
const posAt = (path, t) => { if (path.length === 1 || t <= path[0][0]) return path[0].slice(1); for (let i = 0; i < path.length - 1; i++) { const [ta, ...a] = path[i], [tb, ...b] = path[i + 1]; if (t <= tb) return lerp3(a, b, ease((t - ta) / (tb - ta))); } return path[path.length - 1].slice(1); };
const speedAt = (path, t) => { const a = posAt(path, t - 0.05), b = posAt(path, t + 0.05); return Math.hypot(b[0] - a[0], b[2] - a[2]) / 0.1; };
const poseAt = (poses, t) => { let k = 0; for (let i = 0; i < poses.length; i++) if (poses[i][0] <= t) k = i; const cur = { L: 'hang', R: 'hang', ...poses[k][1] }, prev = k > 0 ? { L: 'hang', R: 'hang', ...poses[k - 1][1] } : cur; return { cur, prev, since: t - poses[k][0] }; };
export const actorsAt = (f, T, sid) => {
  const S_ = shotById(sid), t = f / FPS, out = [];
  S_.actors.forEach((ac, idx) => {
    const p = posAt(ac.path, t), v = speedAt(ac.path, t), { cur, prev, since } = poseAt(ac.poses, t);
    const arm = (side) => (since < 0.3 && prev[side] !== cur[side]) ? { a: prev[side], b: cur[side], t: q(since / 0.3, 0.02) } : cur[side];
    const seed = idx * 7.3 + ac.who.length, blinkPh = (t + hash(seed) * 3) % 2.9;
    const opts = { pose: cur.pose || 'stand', expr: cur.expr || 'neutral', L: arm('L'), R: arm('R'), propL: cur.propL ?? null, propR: cur.propR ?? null,
      look: q((cur.look ?? 0) + (hash(Math.floor(t / 0.7) + seed) - 0.5) * 0.3, 0.1), blink: blinkPh < 0.1, headTilt: q(cur.headTilt ?? 0, 2) };
    if (cur.talk) opts.talk = q(0.5 + 0.5 * Math.sin(t * 22 + seed), 0.5);
    if (v > 0.15) opts.walk = q((t * 1.8 + hash(seed)) % 1, 0.05);
    const o = CAST[ac.who].o, key = JSON.stringify([ac.who, opts]);
    out.push({ key, x: p[0], y: p[1], z: p[2], s: ac.s, draw: ({ g }) => { g.translate(300, 975); T.rick(g, { ...o, _expr: opts.expr, _look: opts.look, _blink: opts.blink, _talk: opts.talk }, opts); } });
  });
  return out;
};

// ---------- set cues for Blender (look, tractor position, birds) ----------
export const extrasAt = (f, sid) => {
  const S_ = shotById(sid), c = S_.cue, t = f / FPS, e = { look: c.look };
  if (c.tractor) e.tractor = c.tractor[1] + (t - c.tractor[0]) * c.tractor[2];
  e.birds = c.birds || 0;
  return e;
};
