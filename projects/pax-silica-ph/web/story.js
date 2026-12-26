// Pax Silica (Philippines): the timeline (see ../TIMELINE.md). Times are seconds from the tightened voice; 30 fps.
// Exports for the Blender exporter: TOTAL, SHOTS, XF, shotAt, camAt, dofAt, actorsAt (+ extrasAt for this project's set cues).
import { CAST } from './cast_data.js';
export const FPS = 30, TOTAL = 2201, XF = 8;
const F = (t) => Math.round(t * FPS);
const q = (v, s) => Math.round(v / s) * s;                         // quantise (never coarser than 0.02 for motion)
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const lerp = (a, b, u) => a + (b - a) * u, lerp3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
const hash = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const SW = 0.16;   // sidewalk height

// ---------- shots: [id, t0, t1, set, cues, camera keys [t, pos, look, fov, roll], actors, xf] ----------
const A = (who, path, poses, s = 1.15) => ({ who, path, poses, s });
const at = (x, y, z) => [[0, x, y, z]];
const R = 90;   // room x offset
const GROUP = [['farmer', 7.4, -3.0], ['fisher', 8.2, -2.8], ['jobseeker', 9.0, -3.1], ['tech', 9.8, -2.8], ['ph_official', 10.6, -3.0], ['us_official', 11.4, -2.9], ['senator', 12.2, -3.1]];
const ARGUE = (t0, t1) => GROUP.map(([w, x, z], i) => A(w, at(x, 0, z), [[t0, { expr: ['worried', 'skeptic', 'hopeful', 'hopeful', 'focused', 'smile', 'skeptic'][i], look: (i % 2 ? -0.6 : 0.6), talk: i % 2 }], [t0 + 1.0 + i * 0.15, { expr: ['determined', 'worried', 'focused', 'skeptic', 'determined', 'focused', 'worried'][i], L: ['hold', 'hang', 'hang', 'hold', 'hold', 'hip', 'hip'][i], R: ['point', 'hold', 'holdUp', 'thumb', 'point', 'wave', 'holdUp'][i], propL: [ 'ricebundle', null, null, 'laptop', 'folder', null, null][i], propR: [null, 'net', 'resume', null, null, null, 'mic'][i], look: (i % 2 ? 0.7 : -0.7), talk: (i + 1) % 2 }]]));
const S = [
  ['s01', 0.00, 2.00, 'room', { look: 'room' }, [[0.0, [R - 1.8, 1.7, 6.2], [R - 3.3, 1.5, 3.2], 50, -1], [2.0, [R - 2.4, 1.65, 5.4], [R - 3.35, 1.55, 3.3], 50, 0.5]],
    [A('ph_official', at(R - 3.4, 0, 3.4), [[0, { expr: 'focused', L: 'hold', propL: 'folder', talk: 1, look: 0.4 }], [1.2, { expr: 'skeptic', L: 'hold', propL: 'folder', R: 'point', talk: 1, look: 0.6 }]])]],
  ['s02', 2.00, 4.30, 'room', { look: 'room' }, [[2.0, [R - 2.8, 1.7, 7.0], [R - 3.0, 1.5, 3.5], 52, 0], [4.3, [R - 2.4, 1.7, 6.6], [R - 2.9, 1.5, 3.5], 52, 1]],
    [A('ph_official', at(R - 3.4, 0, 3.4), [[2.0, { expr: 'skeptic', L: 'hold', propL: 'folder', look: 0.8 }], [3.3, { expr: 'shock', L: 'hold', propL: 'folder', look: 0.8 }]]),
     A('us_official', [[2.0, R - 1.0, 0, 4.4], [3.2, R - 2.4, 0, 3.6]], [[2.0, { expr: 'smile', R: 'wave', look: -0.6 }], [3.3, { expr: 'smile', R: 'point', L: 'hip', talk: 1, look: -0.8 }]])]],
  ['s03', 4.30, 5.60, 'room', { look: 'room' }, [[4.3, [R - 4.0, 1.45, 3.0], [R - 4.3, 0.82, 2.2], 44, 0], [5.6, [R - 4.1, 1.3, 2.8], [R - 4.3, 0.82, 2.2], 44, 1]],
    [A('us_official', at(R - 3.1, 0, 1.4), [[4.3, { expr: 'smile', R: 'point', look: -0.6 }]])]],
  ['s04', 5.60, 8.40, 'site', { look: 'day' }, [[5.6, [12.6, 1.2, -2.6], [12.6, 1.0, -5.4], 40, 0], [6.2, [10.0, 4.5, 6.0], [9.0, 1.5, -14.0], 58, 0.5], [7.3, [9.2, 5.0, 6.5], [9.0, 1.2, -15.0], 58, 1], [8.4, [8.5, 5.5, 7.0], [9.0, 1.0, -16.0], 58, 1]],
    [A('surveyor', at(11.0, 0, -8.5), [[5.6, { expr: 'focused', L: 'hold', propL: 'tripod', look: 0.3 }], [7.0, { expr: 'focused', L: 'hold', propL: 'tripod', R: 'point', look: -0.4 }]])]],
  ['s05', 8.40, 10.60, 'room', { look: 'room' }, [[8.4, [R - 0.8, 1.7, -0.6], [R - 1.7, 1.6, -3.9], 50, 0], [10.6, [R - 1.2, 1.65, -1.0], [R - 1.8, 1.65, -3.9], 50, -1]],
    [A('us_official', at(R - 1.6, 0, -3.8), [[8.4, { expr: 'neutral', L: 'hip', look: 0.4 }], [9.4, { expr: 'smile', L: 'hip', R: 'wave', talk: 1, look: 0.6 }]])]],
  ['s06', 10.60, 12.90, 'room', { look: 'room' }, [[10.6, [R - 1.4, 1.7, 0.2], [R - 2.15, 1.55, -3.7], 52, 0], [12.9, [R - 1.8, 1.7, 0.0], [R - 2.15, 1.55, -3.7], 52, 1]],
    [A('us_official', at(R - 1.6, 0, -3.8), [[10.6, { expr: 'smile', L: 'up', R: 'up', talk: 1, look: -0.5 }], [11.6, { expr: 'neutral', L: 'hang', R: 'hip', look: -0.6 }]]),
     A('ph_official', at(R - 2.7, 0, -3.5), [[10.6, { expr: 'skeptic', L: 'hold', propL: 'folder', look: 0.7 }], [11.8, { expr: 'skeptic', L: 'hold', propL: 'folder', R: 'chin', look: 0.8 }]])]],
  ['s07', 12.90, 15.20, 'site', { look: 'day' }, [[12.9, [4.0, 0.9, -5.0], [8.0, 0.8, -16.0], 52, 0], [14.0, [4.7, 0.95, -6.6], [8.5, 0.85, -17.0], 52, 1], [15.2, [5.5, 1.0, -8.5], [9.0, 0.9, -18.0], 52, 1.5]],
    [A('surveyor', at(7.4, 0, -12.5), [[12.9, { expr: 'focused', L: 'hold', propL: 'tripod', look: -0.4 }]])]],
  ['s08', 15.20, 17.50, 'site', { look: 'day', jeep: [15.2, -6.0] }, [[15.2, [1.0, 1.6, 9.0], [1.5, 1.6, 1.0], 52, -1], [16.3, [1.8, 1.65, 9.0], [2.3, 1.65, 1.0], 52, 0], [17.5, [2.5, 1.7, 9.0], [3.0, 1.7, 1.0], 52, 1]],
    [A('vendor', [[15.2, 4.2, 0, -0.5], [17.5, 1.4, 0, -0.5]], [[15.2, { expr: 'grin', R: 'staff', propR: 'pingga', look: 0.4, talk: 1 }]])]],
  ['s09', 17.50, 19.90, 'site', { look: 'day' }, [[17.5, [3.0, 1.7, 9.0], [3.0, 1.7, 1.0], 52, 1], [18.1, [14.0, 1.75, 1.0], [40.0, 4.5, -50.0], 36, 0], [19.9, [14.4, 1.8, 0.8], [42.0, 5.0, -52.0], 36, 1]],
    [A('farmer', at(16.6, 0, -4.4), [[17.5, { expr: 'neutral', L: 'hold', propL: 'ricebundle', look: 0.8 }], [18.8, { expr: 'skeptic', L: 'hold', propL: 'ricebundle', R: 'point', look: 0.9 }]])]],
  ['s10', 19.90, 22.10, 'room', { look: 'room' }, [[19.9, [R - 2.2, 2.6, -2.6], [R - 2.2, 2.7, -4.97], 40, 0], [20.5, [R - 2.2, 2.3, -2.2], [R - 2.2, 2.5, -5.0], 42, 0], [22.1, [R - 0.7, 1.9, 4.4], [R - 1.6, 1.1, -0.6], 52, 1]],
    [A('us_official', at(R - 1.2, 0, 0.9), [[19.9, { expr: 'smile', L: 'hip', R: 'wave', look: 0.2 }]])]],
  ['s11', 22.10, 24.80, 'room', { look: 'room' }, [[22.1, [R - 0.7, 1.9, 4.4], [R - 1.6, 1.1, -0.6], 52, 1], [23.4, [R - 1.9, 1.9, 4.5], [R - 1.7, 1.1, -0.6], 52, 0], [24.8, [R - 3.0, 1.9, 4.2], [R - 1.8, 1.1, -0.6], 52, -1]],
    [A('us_official', at(R - 1.2, 0, 0.9), [[22.1, { expr: 'smile', L: 'hip', R: 'point', talk: 1, look: -0.4 }], [23.6, { expr: 'smile', L: 'up', R: 'up', look: 0.2 }]])]],
  ['s12', 24.80, 27.60, 'room', { look: 'room' }, [[24.8, [R - 2.1, 1.35, -0.6], [R - 2.2, 0.92, -1.2], 40, 0], [25.4, [R - 1.8, 1.5, -0.2], [R - 2.2, 0.95, -1.2], 44, 0.5], [27.6, [R - 1.2, 1.8, 0.6], [R - 2.1, 1.0, -1.3], 50, 1]],
    [A('us_official', at(R - 3.4, 0, -0.2), [[24.8, { expr: 'focused', L: 'hold', propL: null, R: 'point', look: 0.6 }]])]],
  ['s13', 27.60, 29.90, 'room', { look: 'room' }, [[27.6, [R - 0.4, 1.25, -0.6], [R - 1.0, 0.92, -1.62], 40, 0], [29.9, [R - 0.1, 1.4, -0.9], [R - 1.0, 0.95, -1.65], 40, 1]],
    []],
  ['s14', 29.90, 32.20, 'room', { look: 'room' }, [[29.9, [R - 1.2, 1.6, 1.2], [R - 0.1, 1.35, -2.3], 50, 0], [32.2, [R - 0.9, 1.6, 0.9], [R - 0.05, 1.4, -2.3], 50, 1]],
    [A('ph_official', at(R - 0.1, 0, -2.6), [[29.9, { expr: 'neutral', L: 'hold', propL: 'folder', look: -0.3 }], [30.6, { expr: 'hopeful', L: 'hold', propL: 'folder', R: 'wave', look: -0.4 }]]),
     A('us_official', at(R + 0.2, 0, -2.0), [[29.9, { expr: 'smile', R: 'thumb', look: -0.7 }]])]],
  ['s15', 32.20, 35.60, 'site', { look: 'day', future: [32.8, 35.4] }, [[32.2, [9.0, 1.7, 1.0], [10.0, 2.5, -14.0], 56, 0], [33.0, [8.0, 4.0, 3.0], [10.0, 3.0, -16.0], 56, 0.5], [34.4, [7.8, 4.6, 3.5], [10.0, 3.0, -17.0], 56, 1], [35.6, [7.5, 5.0, 4.0], [10.0, 3.0, -18.0], 56, 1]],
    [A('tech', at(8.4, 0, -2.6), [[32.2, { expr: 'neutral', L: 'hold', propL: 'laptop', look: 0.3 }], [33.6, { expr: 'hopeful', L: 'hold', propL: 'laptop', R: 'thumb', look: 0.4 }]]), A('jobseeker', at(9.4, 0, -2.9), [[32.2, { expr: 'shock', R: 'holdUp', propR: 'resume', look: 0.5 }], [34.0, { expr: 'hopeful', R: 'holdUp', propR: 'resume', look: 0.3 }]])]],
  ['s16', 35.60, 38.10, 'site', { look: 'day', future: 1 }, [[35.6, [9.4, 1.3, -4.6], [10.6, 1.2, -7.8], 48, 0], [36.8, [9.6, 1.28, -4.75], [10.6, 1.2, -7.8], 48, 1], [38.1, [9.8, 1.25, -4.9], [10.6, 1.2, -7.8], 48, 1]],
    [A('surveyor', at(10.6, 0, -7.6), [[35.6, { expr: 'focused', L: 'hold', propL: 'tripod', look: -0.3 }], [36.5, { expr: 'determined', L: 'hold', propL: 'tripod', R: 'point', look: 0.3 }]])]],
  ['s17', 38.10, 40.00, 'site', { look: 'day', future: 1 }, [[38.1, [9.3, 1.6, 1.4], [9.1, 1.9, -6.0], 52, 0], [40.0, [9.0, 1.6, 0.9], [9.1, 1.9, -6.0], 52, 1]],
    [A('jobseeker', at(8.6, 0, -2.8), [[38.1, { expr: 'hopeful', R: 'holdUp', propR: 'resume', look: 0.3, talk: 1 }]]), A('tech', at(9.6, 0, -3.0), [[38.1, { expr: 'smile', L: 'hold', propL: 'laptop', R: 'thumb', look: -0.3 }]])]],
  ['s18', 40.00, 43.30, 'room', { look: 'room' }, [[40.0, [R - 1.7, 1.5, 1.2], [R - 0.2, 1.15, -2.3], 50, 0], [41.6, [R - 1.55, 1.5, 1.0], [R - 0.15, 1.15, -2.3], 50, 0.5], [43.3, [R - 1.4, 1.5, 0.8], [R - 0.1, 1.15, -2.3], 50, 1]],
    [A('ph_official', at(R + 0.6, 0, -3.0), [[40.0, { expr: 'hopeful', L: 'hold', propL: 'folder', look: -0.4 }], [41.8, { expr: 'smile', L: 'hold', propL: 'folder', R: 'point', look: -0.6 }]])]],
  ['s19', 43.30, 46.20, 'site', { look: 'day' }, [[43.3, [-20.6, 1.6, 2.6], [-21.6, 1.5, -4.0], 50, 0], [44.7, [-20.9, 1.6, 2.3], [-21.6, 1.5, -4.0], 50, -0.5], [46.2, [-21.2, 1.6, 2.0], [-21.6, 1.5, -4.0], 50, -1]],
    [A('farmer', at(-22.4, 0.22, -4.0), [[43.3, { expr: 'neutral', L: 'hold', propL: 'ricebundle', look: 0.3 }], [44.6, { expr: 'skeptic', L: 'hold', propL: 'ricebundle', look: 0.5 }]]), A('fisher', at(-21.0, 0, -3.0), [[43.3, { expr: 'skeptic', R: 'hold', propR: 'net', look: -0.4 }], [45.0, { expr: 'worried', R: 'hold', propR: 'net', look: -0.6 }]])]],
  ['s20', 46.20, 49.40, 'site', { look: 'day', future: [46.4, 48.4] }, [[46.2, [-24.5, 1.6, 0.6], [-22.4, 1.5, -4.0], 50, 0], [47.0, [-24.4, 1.7, 0.5], [-6.0, 2.4, -12.0], 52, 0.5], [49.4, [-24.2, 1.8, 0.4], [0.0, 2.8, -16.0], 52, 1]],
    [A('farmer', at(-22.4, 0.22, -4.0), [[46.2, { expr: 'worried', L: 'hold', propL: 'ricebundle', R: 'point', look: 0.8 }], [48.0, { expr: 'somber', L: 'hold', propL: 'ricebundle', look: 0.5 }]])]],
  ['s21', 49.40, 52.20, 'site', { look: 'day' }, [[49.4, [-7.6, 1.9, 1.4], [-9.0, 2.2, -4.2], 50, 0], [50.8, [-9.1, 1.9, 1.5], [-9.0, 2.15, -4.2], 50, 0], [52.2, [-10.6, 1.9, 1.3], [-9.0, 2.1, -4.2], 50, -1]],
    [A('lola', at(-9.3, 1.31, -4.1), [[49.4, { expr: 'somber', R: 'hold', propR: 'fan', look: 0.3 }], [50.6, { expr: 'worried', R: 'holdUp', propR: 'fan', look: 0.5 }]]), A('vendor', [[49.4, -13.5, 0, -0.4], [52.2, -6.5, 0, -0.4]], [[49.4, { expr: 'grin', R: 'staff', propR: 'pingga', talk: 1, look: 0.3 }]])]],
  ['s22', 52.20, 54.70, 'room', { look: 'room' }, [[52.2, [R + 2.8, 1.6, 4.0], [R + 3.4, 1.5, 0.5], 46, 0], [53.4, [R + 3.2, 1.6, 3.9], [R + 3.4, 1.52, 0.5], 46, 0.5], [54.7, [R + 3.6, 1.6, 3.8], [R + 3.4, 1.55, 0.5], 46, 1]],
    [A('senator', at(R + 3.4, 0, 0.35), [[52.2, { expr: 'skeptic', R: 'holdUp', propR: 'mic', talk: 1, look: 0.2 }], [53.5, { expr: 'determined', R: 'holdUp', propR: 'mic', L: 'point', talk: 1, look: 0.4 }]])]],
  ['s23', 54.70, 58.60, 'site', { look: 'day' }, [[54.7, [-8.6, 1.7, 2.4], [-9.0, 1.6, -3.4], 52, 0], [56.6, [-9.4, 1.7, 2.0], [-9.05, 1.6, -3.4], 52, 0.5], [58.6, [-9.8, 1.65, 1.8], [-9.1, 1.6, -3.4], 52, 1]],
    [A('ph_official', at(-8.2, 0, -3.2), [[54.7, { expr: 'focused', L: 'hold', propL: 'folder', R: 'point', talk: 1, look: -0.6 }], [56.4, { expr: 'smile', L: 'hold', propL: 'folder', R: 'wave', talk: 1, look: -0.7 }]]),
     A('farmer', at(-10.2, 0, -3.0), [[54.7, { expr: 'skeptic', L: 'hold', propL: 'ricebundle', look: 0.6 }]]), A('lola', at(-9.3, 1.31, -4.1), [[54.7, { expr: 'worried', R: 'hold', propR: 'fan', look: 0.5 }]])]],
  ['s24', 58.60, 61.00, 'site', { look: 'day' }, [[58.6, [-9.0, 1.9, 1.6], [-9.75, 2.0, -4.0], 50, 0], [61.0, [-9.0, 1.9, 1.2], [-9.75, 2.0, -4.0], 50, 1]],
    [A('lola', at(-9.3, 1.31, -4.1), [[58.6, { expr: 'somber', R: 'hold', propR: 'fan', look: 0.2 }], [59.6, { expr: 'hopeful', R: 'holdUp', propR: 'fan', look: 0.3 }]]), A('farmer', at(-10.2, 0, -3.0), [[58.6, { expr: 'skeptic', L: 'hold', propL: 'ricebundle', look: 0.4 }]])]],
  ['s25', 61.00, 63.20, 'room', { look: 'room' }, [[61.0, [R - 4.2, 1.6, 5.0], [R - 4.4, 1.2, 1.6], 60, 0], [63.2, [R - 3.8, 1.6, 4.8], [R - 4.4, 1.2, 1.6], 60, 1]],
    [A('us_official', at(R - 3.4, 0, 1.5), [[61.0, { expr: 'neutral', L: 'hip', look: -0.5 }]]), A('ph_official', at(R - 5.3, 0, 1.5), [[61.0, { expr: 'skeptic', L: 'hold', propL: 'folder', look: 0.5 }]])]],
  ['s26', 63.20, 65.30, 'room', { look: 'room' }, [[63.2, [R - 5.0, 1.7, 3.6], [R - 5.25, 1.55, 1.5], 46, 0], [65.3, [R - 4.7, 1.7, 3.4], [R - 5.25, 1.55, 1.5], 46, 1]],
    [A('ph_official', at(R - 5.3, 0, 1.5), [[63.2, { expr: 'determined', L: 'hold', propL: 'folder', R: 'point', talk: 1, look: 0.5 }], [64.6, { expr: 'determined', L: 'hold', propL: 'folder', look: 0.6 }]])]],
  ['s27', 65.30, 68.60, 'room', { look: 'room' }, [[65.3, [R - 4.1, 1.4, 2.9], [R - 4.3, 0.82, 2.2], 42, 0], [66.9, [R - 4.15, 1.32, 2.78], [R - 4.3, 0.82, 2.2], 42, 0.5], [68.6, [R - 4.2, 1.25, 2.65], [R - 4.3, 0.82, 2.2], 42, 1]], [], 10],
  ['s28', 68.60, 71.60, 'site', { look: 'dusk' }, [[68.6, [9.0, 1.8, 8.0], [9.5, 2.6, -6.0], 56, 0], [69.8, [8.8, 3.6, 8.8], [9.5, 2.0, -9.0], 56, 0.5], [71.6, [8.5, 6.0, 10.0], [9.5, 1.5, -12.0], 56, 1]], ARGUE(68.6, 71.6)],
  ['s29', 71.60, 73.38, 'site', { look: 'dusk' }, [[71.6, [9.8, 1.7, 2.6], [9.8, 1.6, -3.0], 58, 0], [72.4, [9.8, 2.0, 4.5], [9.8, 1.7, -3.0], 58, 0.5], [73.38, [9.8, 2.4, 6.5], [9.8, 1.8, -3.0], 58, 1]], ARGUE(71.6, 73.38)],
];
export const SHOTS = S.map(([id, t0, t1, set, cue, keys, actors, xf]) => ({ id, a: F(t0), b: Math.min(TOTAL - 1, F(t1) - 1), t0, t1, set, cue, keys, actors, xf: xf ?? XF, orbit: { s20: 6 }[id] }));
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
    out.push({ key, x: p[0], y: p[1], z: p[2], s: ac.s, draw: ({ g }) => { g.translate(300, 975); T.rick(g, o, opts); } });
  });
  return out;
};

// ---------- set cues for Blender (lighting look, the planned park rising, the jeepney) ----------
const ramp = (r, t) => (Array.isArray(r) ? Math.max(0, Math.min(1, (t - r[0]) / Math.max(0.001, r[1] - r[0]))) : (r || 0));
export const extrasAt = (f, sid) => {
  const S_ = shotById(sid), c = S_.cue, t = f / FPS, e = { look: c.look };
  e.future = ease(ramp(c.future, t));
  if (c.jeep) e.jeep = c.jeep[1] + (t - c.jeep[0]) * 6.6;
  return e;
};
