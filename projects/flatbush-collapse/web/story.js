// Flatbush collapse: the timeline (see ../TIMELINE.md). Times are seconds from the tightened voice; 30 fps.
// Exports for the Blender exporter: TOTAL, SHOTS, XF, shotAt, camAt, dofAt, actorsAt (+ extrasAt for this project's set cues).
import { CAST } from './cast_data.js';
export const FPS = 30, TOTAL = 1970, XF = 8;
const F = (t) => Math.round(t * FPS);
const q = (v, s) => Math.round(v / s) * s;                         // quantise (never coarser than 0.02 for motion)
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const lerp = (a, b, u) => a + (b - a) * u, lerp3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
const hash = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const SW = 0.16;   // sidewalk height

// ---------- shots: [id, t0, t1, set, cues, camera keys [t, pos, look, fov, roll], actors] ----------
// actor: { who, s, path: [[t, x, y, z], ...], poses: [[t, {expr, L, R, propL, propR, talk, look, pose, headTilt}], ...] }
const A = (who, path, poses, s = 1.15) => ({ who, path, poses, s });
const at = (x, y, z) => [[0, x, y, z]];
const DIG = (t0, t1, prop = 'shovel', side = 'R') => { const out = []; for (let t = t0, k = 0; t < t1; t += 0.45, k++) out.push([t, { [side]: k % 2 ? 'hold' : 'holdUp', ['prop' + side]: prop, expr: 'determined' }]); return out; };
const S = [
  ['s01', 0.00, 1.90, 'street', { look: 'day', crack: [-0.5, 2.3] },
    [[0.00, [6.6, 2.7, 2.8], [3.8, 3.0, -2.8], 48, -2], [1.90, [6.0, 3.0, 1.8], [3.6, 3.5, -3.2], 46, 1]],
    [A('engineer', at(4.5, SW, -0.9), [[0, { expr: 'think', L: 'hold', propL: 'tablet', look: -0.6 }], [1.1, { expr: 'focused', R: 'holdUp', propR: 'tablet', L: 'hang', propL: null, look: -0.8 }]])]],
  ['s02', 1.90, 4.00, 'street', { look: 'day', crack: [-0.5, 2.3], flash: [2.3, [4.55, 2.05, -0.95]] },
    [[1.90, [6.0, 3.0, 1.8], [3.6, 3.5, -3.2], 46, 1], [2.45, [6.6, 2.0, 2.6], [4.0, 2.6, -2.8], 50, -1], [4.00, [7.2, 1.9, 3.0], [3.9, 2.9, -3.2], 50, -1.5]],
    [A('engineer', at(4.5, SW, -0.9), [[1.9, { expr: 'focused', R: 'holdUp', propR: 'tablet', look: -0.8 }], [2.5, { expr: 'worried', R: 'holdUp', propR: 'tablet', look: -1 }], [3.2, { expr: 'think', R: 'hold', propR: 'tablet', L: 'chin', look: -0.6 }]])]],
  ['s03', 4.00, 6.20, 'street', { look: 'day' },
    [[4.00, [6.8, 1.9, 3.4], [3.0, 3.0, -2.5], 52, 0], [4.50, [3.0, 2.6, 9.5], [0.5, 4.6, -2.0], 56, 1], [5.30, [2.0, 2.8, 10.0], [0.4, 4.8, -2.0], 56, -0.5], [6.20, [1.2, 2.9, 10.5], [0.2, 4.9, -2.0], 56, 1]],
    [A('neighbor1', [[4.0, -4.0, SW, -0.6], [6.2, 0.6, SW, -0.6]], [[4.0, { expr: 'neutral', L: 'hold', propL: 'bag', look: 0.6 }], [5.0, { expr: 'smile', L: 'hold', propL: 'bag', look: 0.2 }], [5.7, { expr: 'neutral', L: 'hold', propL: 'bag', look: 0.6 }]]),
     A('engineer', at(4.5, SW, -0.9), [[4.0, { expr: 'think', R: 'hold', propR: 'tablet', look: -0.4 }]])]],
  ['s04', 6.20, 7.10, 'street', { look: 'day' },
    [[6.20, [1.2, 2.9, 10.5], [1.0, 4.9, -2.0], 56, 1], [6.55, [10.5, 2.6, 4.2], [13.4, 3.3, -0.3], 34, 2], [7.10, [10.7, 2.7, 4.0], [13.4, 3.35, -0.3], 32, 2.5]],
    [A('worker2', [[6.2, 11.0, SW, -0.6], [7.1, 12.2, SW, -0.6]], [[6.2, { expr: 'neutral', L: 'hold', propL: 'crowbar', look: 0.5 }]])]],
  ['s05', 7.10, 9.60, 'street', { look: 'night', state: 'collapsed', responders: true },
    [[7.10, [1.4, 2.3, 11.0], [1.5, 2.8, 0.0], 58, 0], [8.10, [1.5, 2.0, 9.8], [1.6, 2.6, 0.0], 58, -1], [9.60, [1.5, 1.85, 9.0], [1.6, 2.5, 0.0], 58, -1.5]],
    [A('neighbor2', at(0.2, 0, 2.6), [[7.1, { expr: 'neutral', look: 0.4 }], [7.6, { expr: 'shock', R: 'mouth', look: 0.6 }], [8.8, { expr: 'somber', R: 'hang', look: 0.5 }]]),
     A('neighbor1', at(-0.6, 0, 3.1), [[7.1, { expr: 'somber', L: 'hold', propL: 'bag', look: 0.5 }], [8.4, { expr: 'grief', L: 'hold', propL: 'bag', R: 'mouth', look: 0.4 }]]),
     A('captain', at(3.6, 0, 1.4), [[7.1, { expr: 'determined', R: 'point', look: 0.8 }], [8.6, { expr: 'focused', R: 'hang', L: 'hip', look: 0.4 }]])]],
  ['s06', 9.60, 11.00, 'street', { look: 'day' },
    [[9.60, [5.0, 1.7, 5.0], [6.0, 1.6, -1.2], 50, -1], [10.0, [6.2, 1.7, 4.0], [6.9, 1.6, -1.2], 48, 0.5], [11.0, [6.9, 1.75, 3.6], [7.6, 1.65, -1.2], 48, 1]],
    [A('worker1', [[9.6, 5.4, SW, -0.8], [11.0, 7.8, SW, -0.9]], [[9.6, { expr: 'neutral', R: 'hold', propR: 'shovel', look: 0.6 }], [10.5, { expr: 'focused', R: 'hold', propR: 'shovel', look: 0.8 }]]),
     A('worker2', at(8.6, SW, -0.7), [[9.6, { expr: 'neutral', L: 'hold', propL: 'crowbar', look: -0.5 }]])]],
  ['s07', 11.00, 12.80, 'street', { look: 'day', boom: 'dig' },
    [[11.0, [8.0, 2.4, 0.8], [8.6, 1.6, -3.0], 52, 0], [11.6, [8.4, 4.8, -0.6], [8.4, -2.6, -8.5], 56, 1], [12.8, [8.6, 5.0, -1.0], [8.2, -3.2, -9.5], 56, 1.5]],
    [A('worker1', at(10.6, -4.27, -6.2), DIG(11.0, 12.8)), A('worker3', at(6.4, -4.27, -11.2), DIG(11.2, 12.8, null, 'L'))]],
  ['s08', 12.80, 14.60, 'street', { look: 'day', boom: 'dig' },
    [[12.8, [8.6, 5.0, -1.0], [8.4, -2.5, -9.0], 56, 1], [13.3, [11.0, 1.9, 3.6], [11.4, 1.6, -1.2], 48, -0.5], [14.6, [10.4, 1.8, 3.2], [10.8, 1.6, -1.2], 48, -1]],
    [A('worker2', [[12.8, 13.2, SW, -0.7], [14.6, 10.2, SW, -0.7]], [[12.8, { expr: 'neutral', L: 'hold', propL: 'crowbar', look: -0.6 }], [13.9, { expr: 'smile', L: 'hold', propL: 'crowbar', look: 0.3 }]])]],
  ['s09', 14.60, 16.40, 'street', { look: 'day', boom: 'dig' },
    [[14.6, [0.5, 1.7, 3.2], [0.8, 1.6, -1.0], 48, -1], [15.4, [2.6, 1.7, 3.1], [3.0, 1.65, -1.0], 48, 0], [16.4, [5.0, 1.7, 3.0], [5.4, 1.7, -1.0], 48, 1]],
    [A('inspector', [[14.6, -0.5, SW, -0.7], [16.3, 5.6, SW, -0.9]], [[14.6, { expr: 'stern', R: 'holdUp', propR: 'notice', look: 0.6 }], [15.5, { expr: 'focused', R: 'holdUp', propR: 'notice', look: 0.9 }]])]],
  ['s10', 16.40, 18.20, 'street', { look: 'day', boom: 'stop', notice: 16.5 },
    [[16.4, [6.0, 1.8, 3.4], [6.6, 1.7, -1.3], 46, 0], [16.8, [6.6, 1.75, 2.0], [6.65, 1.7, -1.3], 44, 1], [18.2, [6.7, 1.8, 1.8], [6.7, 1.72, -1.3], 44, 1.5]],
    [A('inspector', at(6.3, SW, -1.0), [[16.4, { expr: 'stern', R: 'holdUp', propR: 'notice', look: 0.8 }], [16.5, { expr: 'stern', R: 'point', look: 0.8 }], [17.3, { expr: 'focused', R: 'hip', L: 'hang', look: 0.3 }]]),
     A('worker2', at(7.45, SW, -0.5), [[16.4, { expr: 'neutral', L: 'hold', propL: 'crowbar', look: -0.6 }], [16.7, { expr: 'shock', L: 'hold', propL: 'crowbar', look: -0.8 }], [17.5, { expr: 'think', L: 'hold', propL: 'crowbar', R: 'chin', look: -0.4 }]])]],
  ['s11', 18.20, 20.60, 'street', { look: 'day', boom: 'stop', notice: 0 },
    [[18.2, [6.6, 1.7, 1.6], [6.9, 1.7, -1.5], 44, 1], [18.8, [4.0, 1.5, 6.5], [2.0, 4.5, -2.0], 58, -0.5], [19.7, [3.6, 1.5, 6.7], [1.8, 4.8, -2.0], 58, 0.5], [20.6, [3.4, 1.5, 6.8], [1.6, 5.0, -2.0], 58, -1]],
    [A('neighbor1', at(1.2, SW, -0.8), [[18.2, { expr: 'neutral', L: 'hold', propL: 'bag', look: -0.2, headTilt: -8 }], [19.0, { expr: 'worried', L: 'hold', propL: 'bag', look: -0.5, headTilt: -10 }]]),
     A('tenant', at(-0.3, 0.67, -1.45), [[18.2, { expr: 'neutral', look: 0.5 }], [19.4, { expr: 'worried', look: 0.7, headTilt: 6 }]]),
     A('inspector', at(6.3, SW, -1.0), [[18.2, { expr: 'focused', R: 'hip', look: -0.6 }]])]],
  ['s12', 20.60, 23.50, 'street', { look: 'day', boom: 'stop', notice: 0 },
    [[20.6, [4.6, 1.8, 1.8], [6.3, 1.7, -1.0], 44, -1], [21.1, [5.6, 1.75, 2.4], [6.3, 1.75, -1.0], 42, 0], [22.3, [7.0, 1.8, 2.3], [6.4, 1.75, -1.0], 42, 1], [23.5, [8.2, 1.8, 1.6], [6.3, 1.7, -1.0], 44, 1.5]],
    [A('inspector', at(6.3, SW, -1.0), [[20.6, { expr: 'stern', R: 'hip', L: 'hold', propL: 'clipboard', look: 0.4 }], [21.6, { expr: 'stern', R: 'holdUp', propR: 'finepaid', L: 'hold', propL: 'clipboard', look: 0.6 }], [22.4, { expr: 'neutral', R: 'holdUp', propR: 'finepaid', look: 0.2 }], [23.0, { expr: 'focused', R: 'hang', L: 'hold', propL: 'clipboard', look: -0.3 }]]),
     A('worker2', at(8.0, SW, -0.8), [[20.6, { expr: 'think', L: 'hold', propL: 'crowbar', look: -0.6 }], [22.2, { expr: 'neutral', L: 'hold', propL: 'crowbar', look: -0.4 }]])]],
  ['s13', 23.50, 25.60, 'street', { look: 'day', boom: 'dig', notice: [0, 24.0] },
    [[23.5, [7.6, 2.0, 1.4], [7.2, 1.6, -1.5], 46, 0], [24.1, [8.4, 4.9, -0.8], [8.0, -2.8, -9.0], 56, 1], [25.6, [8.0, 5.2, -1.2], [7.6, -2.6, -9.2], 56, 1.5]],
    [A('worker1', at(10.6, -4.27, -6.2), [[23.5, { expr: 'neutral', R: 'hold', propR: 'shovel' }], ...DIG(24.8, 25.6)]), A('worker3', at(6.4, -4.27, -11.2), [[23.5, { expr: 'neutral' }], ...DIG(24.9, 25.6, null, 'L')])]],
  ['s14', 25.60, 27.00, 'street', { look: 'dusk' },
    [[25.6, [0.4, 1.9, 7.0], [0.1, 1.8, -2.0], 50, -1], [26.6, [0.05, 1.85, -1.2], [0.0, 1.8, -3.0], 50, 0], [27.0, [0.03, 1.85, -1.5], [0.0, 1.8, -3.0], 50, 0]],
    [A('neighbor2', [[25.6, -3.5, SW, -0.6], [27.0, -1.2, SW, -0.6]], [[25.6, { expr: 'neutral', R: 'hold', propR: 'phone', look: 0.4 }]])], 14],
  ['s15', 27.00, 28.20, 'hall', { look: 'hall' },
    [[27.0, [60.6, 1.8, -2.8], [61.0, 1.6, 1.5], 56, 0], [28.2, [59.8, 1.65, -2.6], [61.1, 1.5, 0.6], 56, 1]],
    [A('tenant', [[27.0, 61.0, 0, 1.8], [28.1, 61.2, 0, -1.6]], [[27.0, { expr: 'neutral', look: -0.3 }], [27.7, { expr: 'worried', look: 0.6 }]])]],
  ['s16', 28.20, 30.00, 'hall', { look: 'hall', hallcrack: [28.66, 29.2], flash: [28.35, [61.4, 1.75, -2.75]] },
    [[28.2, [59.8, 1.8, 0.4], [61.3, 1.6, -2.8], 50, 0], [30.0, [60.0, 1.8, 0.0], [61.4, 1.7, -3.0], 50, 1.5]],
    [A('tenant', at(61.15, 0, -2.5), [[28.2, { expr: 'focused', R: 'holdUp', propR: 'phone', look: 0.8 }], [29.2, { expr: 'worried', R: 'holdUp', propR: 'phone', look: 0.9 }]])]],
  ['s17', 30.00, 31.90, 'hall', { look: 'hall', hallcrack: [0, 0.01] },
    [[30.0, [60.3, 1.6, -1.0], [61.1, 1.5, -2.5], 50, 0], [31.0, [60.0, 1.6, -0.4], [61.1, 1.5, -2.45], 52, -0.5], [31.9, [59.6, 1.6, 0.2], [61.0, 1.5, -2.4], 54, -1]],
    [A('tenant', at(61.15, 0, -2.5), [[30.0, { expr: 'worried', R: 'mouth', propR: 'phone', talk: 1, look: -0.4 }], [31.4, { expr: 'somber', R: 'mouth', propR: 'phone', look: -0.2 }]])]],
  ['s18', 31.90, 34.10, 'street', { look: 'night' },
    [[31.9, [0.6, 1.8, 4.0], [0.0, 2.6, -2.0], 52, 0], [32.9, [1.0, 2.1, 8.0], [1.0, 3.8, -2.2], 56, 0.5], [34.1, [1.6, 2.4, 12.0], [2.0, 4.6, -2.5], 58, 1]],
    [A('neighbor2', [[31.9, 4.2, SW, -0.6], [34.1, -2.2, SW, -0.6]], [[31.9, { expr: 'neutral', R: 'hold', propR: 'phone', look: -0.4 }], [33.2, { expr: 'smile', look: -0.6 }]])]],
  ['s19', 34.10, 37.70, 'street', { look: 'night', collapse: [35.4, 36.9], shake: [35.6, 0.09] },
    [[34.1, [1.0, 2.6, 13.5], [3.0, 4.2, -3.0], 60, 0], [35.3, [0.9, 2.65, 13.8], [3.0, 4.0, -3.0], 60, 0.5], [36.6, [0.8, 2.7, 14.2], [3.2, 3.2, -3.5], 60, -1], [37.7, [0.6, 2.8, 14.5], [3.0, 3.0, -3.5], 60, -1.5]],
    [A('neighbor2', at(2.0, 0, 8.6), [[34.1, { expr: 'neutral', R: 'hold', propR: 'phone', look: 0.4 }], [35.8, { expr: 'shock', R: 'holdUp', propR: 'phone', look: 0.8 }], [36.9, { expr: 'shock', R: 'mouth', look: 0.8 }]]),
     A('neighbor1', at(3.0, 0, 8.9), [[34.1, { expr: 'neutral', L: 'hold', propL: 'bag', look: 0.3 }], [36.0, { expr: 'shock', L: 'hold', propL: 'bag', look: 0.8 }], [36.6, { expr: 'nervous', R: 'mouth', L: 'hold', propL: 'bag', look: 0.8 }]])]],
  ['s20', 37.70, 40.00, 'street', { look: 'night', state: 'collapsed', dust: 1 },
    [[37.7, [5.5, 1.8, 5.0], [6.0, 1.6, -1.0], 50, 0], [38.9, [5.6, 1.75, 4.0], [6.1, 1.6, -1.1], 50, 1.5], [40.0, [5.8, 1.7, 3.2], [6.2, 1.6, -1.2], 50, 2]],
    [A('worker1', at(5.0, SW, -0.5), [[37.7, { expr: 'shock', look: -0.6 }], [39.0, { expr: 'nervous', look: -0.8 }], [39.86, { expr: 'determined', R: 'point', look: -0.9 }]]),
     A('worker2', at(6.1, SW, -0.3), [[37.7, { expr: 'shock', L: 'mouth', look: -0.5 }], [39.0, { expr: 'worried', look: -0.7 }], [39.9, { expr: 'determined', look: -0.9 }]]),
     A('worker3', at(7.1, SW, -0.6), [[37.7, { expr: 'shock', look: -0.4 }], [39.2, { expr: 'grief', look: -0.6 }], [39.95, { expr: 'determined', look: -0.9 }]])]],
  ['s21', 40.00, 42.80, 'street', { look: 'night', state: 'collapsed', dust: 0.7 },
    [[40.0, [7.8, 1.6, 3.0], [4.0, 1.7, -1.5], 52, 0], [41.2, [6.7, 1.65, 3.2], [3.6, 1.75, -1.6], 52, -1], [42.8, [5.6, 1.7, 3.4], [3.2, 1.8, -1.8], 52, -1.5]],
    [A('worker1', [[40.0, 4.6, 0.3, 0.6], [40.8, 3.4, 1.2, -0.2]], [[40.0, { expr: 'determined', R: 'hold', propR: 'shovel' }], ...DIG(41.0, 42.8)]),
     A('worker2', [[40.0, 6.0, 0.2, 0.7], [40.9, 4.8, 1.0, -0.4]], [[40.0, { expr: 'determined', L: 'hold', propL: 'crowbar' }], ...DIG(41.1, 42.8, 'crowbar', 'L')]),
     A('worker3', [[40.0, 2.2, 0.2, 0.8], [41.0, 2.0, 0.9, 0.0]], [[40.0, { expr: 'determined' }], ...DIG(41.2, 42.8, null, 'R')])]],
  ['s22', 42.80, 44.80, 'street', { look: 'night', state: 'collapsed', responders: true, dust: 0.5 },
    [[42.8, [0.0, 2.0, 11.0], [1.4, 1.8, 3.0], 52, 0], [43.7, [1.0, 2.05, 11.1], [1.6, 1.85, 2.8], 52, 0.5], [44.8, [2.0, 2.1, 11.2], [1.8, 1.9, 2.6], 52, 1]],
    [A('captain', at(0.6, 0, 5.6), [[42.8, { expr: 'determined', R: 'point', look: 0.7, talk: 1 }], [43.9, { expr: 'focused', R: 'hip', L: 'point', look: 0.5 }]]),
     A('fire3', at(2.0, 0.9, 0.4), [[42.8, { expr: 'focused', L: 'holdUp', propL: 'flashlight', look: -0.6 }], [43.5, { expr: 'worried', L: 'up', propL: 'flashlight', look: 0.6 }], [44.2, { expr: 'focused', L: 'holdUp', propL: 'flashlight', look: -0.2 }]]),
     A('fire2', [[42.8, 2.8, 0.6, 0.8], [44.8, 3.4, 1.2, 0.0]], [[42.8, { expr: 'determined', R: 'hold', propR: 'halligan', look: 0.4 }]])]],
  ['s23', 44.80, 46.60, 'street', { look: 'night', state: 'collapsed', responders: true },
    [[44.8, [5.0, 2.2, 10.5], [8.0, 1.6, 3.0], 54, 0], [45.6, [5.6, 2.1, 10.2], [8.4, 1.6, 3.0], 54, 1], [46.6, [6.2, 2.2, 10.0], [8.8, 1.6, 3.0], 54, 1.5]],
    [A('emt', [[44.8, 6.0, 0, 2.6], [46.6, 9.4, 0, 3.2]], [[44.8, { expr: 'focused', L: 'hold', propL: 'medbag', look: 0.7 }]])]],
  ['s24', 46.60, 48.20, 'street', { look: 'night', state: 'collapsed', responders: true },
    [[46.6, [7.4, 1.5, 10.0], [9.0, 1.15, 6.0], 48, 0], [47.4, [7.5, 1.5, 9.8], [9.0, 1.15, 6.0], 48, -0.5], [48.2, [7.6, 1.5, 9.6], [9.0, 1.15, 6.0], 48, -1]],
    [A('fire2', at(8.6, 0.45, 5.9), [[46.6, { pose: 'sit', expr: 'somber', look: 0.3 }], [47.5, { pose: 'sit', expr: 'grief', R: 'chin', look: 0.1 }]]),
     A('emt', at(9.5, 0, 6.3), [[46.6, { expr: 'focused', L: 'hold', propL: 'medbag', look: -0.7 }], [47.3, { expr: 'somber', L: 'hold', propL: 'medbag', R: 'point', look: -0.8 }]])]],
  ['s25', 48.20, 49.80, 'street', { look: 'night', state: 'collapsed', responders: true, slowflash: 1 },
    [[48.2, [2.4, 1.6, 7.0], [2.8, 2.1, -2.0], 54, 0], [49.8, [2.6, 1.6, 6.2], [2.8, 2.1, -2.0], 54, -0.5]],
    [A('neighbor1', at(2.4, 0, 1.8), [[48.2, { expr: 'somber', look: 0.4 }], [48.9, { expr: 'grief', R: 'mouth', look: 0.3 }]])]],
  ['s26', 49.80, 51.30, 'street', { look: 'night', state: 'collapsed', responders: true, memorial: 0, slowflash: 1 },
    [[49.8, [13.3, 0.75, 2.2], [13.6, 0.85, -1.2], 50, 0], [51.3, [13.35, 0.75, 1.8], [13.6, 0.9, -1.2], 50, 1]],
    [A('neighbor2', at(13.95, SW, -1.75), [[49.8, { expr: 'somber', R: 'hold', propR: 'flowers', look: -0.5 }], [50.6, { expr: 'grief', R: 'hang', look: -0.6 }]])]],
  ['s27', 51.30, 54.10, 'street', { look: 'night', state: 'collapsed', responders: true, memorial: 0 },
    [[51.3, [12.6, 1.8, 2.2], [11.0, 1.6, -1.0], 46, 0], [52.5, [11.0, 1.85, 2.8], [11.0, 1.6, -1.0], 46, 1], [53.2, [10.0, 1.9, 2.6], [10.9, 1.6, -1.0], 44, 0], [54.1, [9.4, 1.9, 2.4], [11.0, 1.6, -1.0], 46, -1]],
    [A('inspector', at(11.0, SW, -0.9), [[51.3, { expr: 'think', L: 'holdUp', propL: 'flashlight', look: -0.7 }], [52.4, { expr: 'stern', L: 'holdUp', propL: 'flashlight', look: -0.9 }], [53.3, { expr: 'think', L: 'hold', propL: 'flashlight', R: 'chin', look: -0.4 }]])]],
  ['s28', 54.10, 56.90, 'street', { look: 'night', state: 'collapsed', responders: true, memorial: 0 },
    [[54.1, [10.5, 1.7, 5.0], [9.8, 1.6, 1.4], 48, 0], [55.4, [8.0, 1.7, 5.1], [7.4, 1.6, 1.4], 48, 1], [56.9, [5.4, 1.7, 5.2], [5.0, 1.6, 1.4], 48, 0]],
    [A('inspector', [[54.1, 10.0, 0, 1.4], [56.9, 5.0, 0, 1.4]], [[54.1, { expr: 'stern', R: 'hold', propR: 'casefile', look: -0.7 }], [55.6, { expr: 'focused', R: 'hold', propR: 'casefile', look: -0.9 }]]),
     A('captain', at(4.4, 0, 1.6), [[54.1, { expr: 'somber', L: 'hip', look: 0.6 }]])]],
  ['s29', 56.90, 58.90, 'street', { look: 'day', crack: [56.4, 58.2] },
    [[56.9, [6.6, 2.7, 2.8], [3.8, 3.0, -2.8], 48, 0], [57.9, [6.3, 2.85, 2.3], [3.7, 3.25, -3.0], 47, 0.5], [58.9, [6.0, 3.0, 1.8], [3.6, 3.5, -3.2], 46, 1]],
    [A('engineer', at(4.5, SW, -0.9), [[56.9, { expr: 'think', R: 'hold', propR: 'tablet', look: -0.6 }], [57.8, { expr: 'worried', R: 'hold', propR: 'tablet', L: 'chin', look: -0.8 }]])]],
  ['s30', 58.90, 61.80, 'street', { look: 'night', state: 'collapsed', responders: true },
    [[58.9, [1.0, 1.8, 6.2], [-1.6, 3.6, -1.6], 56, 0], [59.8, [1.3, 1.85, 6.8], [-1.8, 4.2, -1.8], 56, -0.5], [60.8, [1.5, 1.9, 7.1], [-2.0, 4.6, -2.0], 56, -1], [61.8, [1.6, 1.9, 7.2], [-2.0, 4.8, -2.0], 56, -1]],
    [A('inspector', at(-1.0, SW, -0.6), [[58.9, { expr: 'think', L: 'holdUp', propL: 'flashlight', look: -0.5, headTilt: -6 }], [60.2, { expr: 'somber', L: 'holdUp', propL: 'flashlight', look: -0.6 }]]),
     A('captain', at(0.1, SW, -0.4), [[58.9, { expr: 'somber', look: -0.6, headTilt: -6 }], [59.9, { expr: 'think', R: 'chin', look: -0.7 }]])]],
  ['s31', 61.80, 64.00, 'records', { look: 'records' },
    [[61.8, [91.4, 1.6, 1.6], [90.5, 1.0, 0.0], 46, 0], [62.4, [90.85, 1.5, 1.75], [90.66, 0.97, -0.08], 54, 0.5], [64.0, [90.68, 1.45, 1.65], [90.68, 0.95, -0.1], 56, 1]], [], 12],
  ['s32', 64.00, 65.64, 'records', { look: 'records' },
    [[64.0, [90.68, 1.45, 1.65], [90.68, 0.95, -0.1], 56, 1], [64.6, [89.6, 1.55, 2.0], [91.6, 1.4, -0.3], 50, 0], [65.64, [88.3, 1.7, 3.0], [92.5, 1.8, -0.5], 58, -0.5]], []],
];
export const SHOTS = S.map(([id, t0, t1, set, cue, keys, actors, xf]) => ({ id, a: F(t0), b: Math.min(TOTAL - 1, F(t1) - 1), t0, t1, set, cue, keys, actors, xf: xf ?? XF }));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const shotById = (sid) => SHOTS.find((s) => s.id === sid);

// ---------- camera: eased key-to-key moves + handheld noise + real shake on impacts ----------
export const camAt = (f, sid) => {
  const S_ = shotById(sid), t = f / FPS, K = S_.keys; let i = 0;
  while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const [ta, pa, la, fa, ra] = K[i], [tb, pb, lb, fb, rb] = K[Math.min(i + 1, K.length - 1)];
  const u = tb > ta ? ease((t - ta) / (tb - ta)) : 1;
  const pos = lerp3(pa, pb, u), look = lerp3(la, lb, u);
  const n = (k) => Math.sin(t * 1.3 + k) * 0.6 + Math.sin(t * 2.9 + k * 2) * 0.4;   // handheld
  pos[0] += 0.012 * n(1); pos[1] += 0.010 * n(2); look[0] += 0.010 * n(3); look[1] += 0.008 * n(4);
  const sh = S_.cue.shake; if (sh && t >= sh[0]) { const d = t - sh[0], a = sh[1] * Math.exp(-d * 4); pos[0] += a * Math.sin(d * 47); pos[1] += a * 0.7 * Math.sin(d * 61); }
  return { pos, look, fov: lerp(fa, fb, u), roll: lerp(ra, rb, u) + 0.6 * n(5) };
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

// ---------- set cues for Blender (lighting look, collapse, cracks, notice, memorial, flashes, dust) ----------
const ramp = (r, t) => (Array.isArray(r) ? Math.max(0, Math.min(1, (t - r[0]) / Math.max(0.001, r[1] - r[0]))) : 0);
export const extrasAt = (f, sid) => {
  const S_ = shotById(sid), c = S_.cue, t = f / FPS, e = { look: c.look, state: c.state || 'standing' };
  e.crack = c.crack ? ramp(c.crack, t) : 1; e.hallcrack = c.hallcrack ? ramp(c.hallcrack, t) : 1;
  if (c.collapse) { e.collapse = ease(ramp(c.collapse, t)); if (e.collapse >= 1) e.state = 'collapsed'; e.dust = e.collapse > 0.3 ? 1 : 0; }
  if (c.dust != null) e.dust = c.dust;
  e.responders = !!c.responders; e.boom = c.boom || 'idle';
  const nt = c.notice; e.notice = Array.isArray(nt) ? t < nt[1] : (nt === 0 ? true : nt ? t >= nt : false);
  const mm = c.memorial; e.memorial = mm === 0 ? true : mm ? t >= mm : false;
  if (c.flash) { const d = t - c.flash[0]; e.flash = d >= 0 && d < 0.25 ? [...c.flash[1], 1 - d / 0.25] : null; }
  e.slowflash = !!c.slowflash;
  return e;
};
