'use strict';
/* Base helpers: maths, easing, text, cache. (The drawings of this film are in art.js.) */

const W = 1080, H = 1920, FPS = 30;
const C = {
  ink: '#0b100e', night: '#101915', cream: '#f6eedd', amber: '#f2b45a', amberDeep: '#d98a3a',
  soilTop: '#5a3d2a', soilDeep: '#241811', leaf: '#6f9a62', leafDark: '#1d3327', water: '#7cc6dc',
  ant: '#1a100b', muted: '#a9b8ae', red: '#c8553d', green: '#9ad0a3', ice: '#b9d4e3', sil: '#15100d'
};
const F_DISPLAY = "'Fraunces'", F_UI = "'Inter'";
const SAFE = { top: 269, bottom: 1248, side: 65 };          // text-safe band used for every essential label
const CAP_Y = 1150;                                           // caption centre line

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const easeOut = t => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
const easeIn = t => { t = clamp(t); return t * t * t; };
const easeInOut = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const easeOutBack = t => { t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const vis = (t, a, d = 0.35) => smooth(ramp(t, a, a + d));                    // fade in starting at a
const win = (t, a, b, d = 0.35) => vis(t, a, d) * (1 - vis(t, b - d, d));     // visible between a and b
function mulberry(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; };


const _cache = {};
function cached(key, w, h, fn) {
  if (!_cache[key]) { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); _cache[key] = c; }
  return _cache[key];
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function setFont(g, size, weight = 600, family = F_UI, italic = false) { g.font = `${italic ? 'italic ' : ''}${weight} ${size}px ${family}, sans-serif`; }
function txt(g, s, x, y, o = {}) {
  g.save(); setFont(g, o.size || 48, o.weight || 600, o.family || F_UI, o.italic);
  g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'alphabetic';
  g.globalAlpha *= (o.alpha === undefined ? 1 : o.alpha);
  g.letterSpacing = (o.track || 0) + 'px';
  if (o.shadow) { g.shadowColor = o.shadow; g.shadowBlur = o.blur || 18; g.shadowOffsetY = o.dy || 2; }
  g.fillStyle = o.color || C.cream; g.fillText(s, x, y); g.restore();
}
function txtW(g, s, o = {}) { g.save(); setFont(g, o.size || 48, o.weight || 600, o.family || F_UI, o.italic); g.letterSpacing = (o.track || 0) + 'px'; const w = g.measureText(s).width; g.restore(); return w; }
function vgrad(g, y0, y1, stops) { const gr = g.createLinearGradient(0, y0, 0, y1); stops.forEach(s => gr.addColorStop(s[0], s[1])); return gr; }

