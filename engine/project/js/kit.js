'use strict';
/* Kit: building blocks shared by the stations (cards with entrances, stamps, source strips, ink-in words, stickers, maps, pins). */
const HEAD = { size: 100, weight: 400, family: F_HEAD, track: 1 };
let _m = null; const MX = () => _m || (_m = document.createElement('canvas').getContext('2d'));
const capH = s => { MX().font = `400 ${s}px ${F_HEAD}`; return MX().measureText('H').actualBoundingBoxAscent; };
const wAt = (str, s) => txtW(MX(), str, { ...HEAD, size: s });
const fit = (str, target, max) => Math.min(max, 100 * target / wAt(str, 100));
const INK = { doc: '#1c6a48', acct: '#a85f12', unknown: '#cf3a24' };
const EVTEXT = { doc: 'DOCUMENTED', acct: 'HIS ACCOUNT', unknown: 'UNKNOWN' };

/* short chalk dashes that fly out from the corners when a card lands */
function impact(g, x, y, w, h, rot, t, t0, k = 1) {
  const p = ramp(t, t0, t0 + 0.28); if (p <= 0 || p >= 1) return;
  g.save(); g.translate(x, y); g.rotate(rot);
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    const cx = sx * (w / 2 + 6), cy = sy * (h / 2 + 6), a0 = Math.atan2(sy, sx);
    g.save(); g.strokeStyle = P.chalk; g.lineWidth = 5; g.lineCap = 'round'; g.globalAlpha *= (1 - p) * 0.9; g.beginPath();
    for (const da of [-0.5, 0, 0.5]) { const a = a0 + da, r0 = 10 + p * 46 * k, r1 = r0 + 26 * k * (1 - p * 0.5); g.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); g.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); }
    g.stroke(); g.restore();
  }
  g.restore();
}

/* words that sit on the card as a pale ghost and are inked in when spoken */
function inkWord(g, o, t) {
  if (o.ghost !== 0) txt(g, o.w, o.x, o.y, { ...HEAD, size: o.s, color: P.ink, alpha: o.ghost || 0.16 });
  if (t < o.t) return;
  const k = 1 - easeOut(ramp(t, o.t, o.t + 0.22)), sc = 1 + k * 0.14, cx = o.x + o.wd / 2, cy = o.y - o.s * 0.35;
  g.save(); g.translate(cx, cy); g.scale(sc, sc); g.rotate(-k * 0.025); g.translate(-cx, -cy);
  txt(g, o.w, o.x, o.y, { ...HEAD, size: o.s, color: o.color || P.ink, alpha: clamp((t - o.t) / 0.05) }); g.restore();
}
/* a line of words, each with its own ink time. times: one number (all together) or one per word. Returns the line width. */
function inkLine(g, str, x, y, size, times, t, o = {}) {
  const words = str.split(' '); let cx = x;
  words.forEach((w, i) => { const wd = wAt(w, size); inkWord(g, { w, x: cx, y, s: size, t: Array.isArray(times) ? times[Math.min(i, times.length - 1)] : times, color: o.colors ? o.colors[i] : o.color, wd, ghost: o.ghost }, t); cx += wAt(w + ' ', size); });
  return cx - x;
}

/* cards with an entrance. kind 'slam': falls onto the desk and lands at t0. kind 'slide': springs in from a direction just before t0. */
function mkCard(o) {
  o.bmp = cardBmp(o.key, o.w, o.h, { fill: o.fill, res: o.res, torn: o.torn, r: o.r }, o.paint); o.rot = o.rot || 0;
  if (o.t0 !== undefined && !o.silent) { if (o.kind === 'slam') { ev(o.t0, o.big ? 'slapbig' : 'slap'); hit(o.t0, o.big ? 0.022 : 0.014); } else { ev(o.t0, 'pop'); hit(o.t0, 0.009); } }
  return o;
}
function showCard(g, c, t, fn) {
  let tr;
  if (c.kind === 'slam') { impact(g, c.x, c.y, c.w, c.h, c.rot, t, c.t0, c.big ? 1 : 0.7); const s = slam(t, c.t0, 0.14); if (!s) return false; tr = [c.x, c.y, c.rot + s.rot, s.sc, s.lift, s.a]; }
  else if (c.kind === 'still') { tr = [c.x, c.y, c.rot, 1, 0, 1]; }
  else { const p = popIn(t, c.t0 - 0.05, 0.34); if (!p) return false; const f = c.from || [0, 70, 0.2]; tr = [c.x + f[0] * p.k, c.y + f[1] * p.k, c.rot + f[2] * p.k, 0.55 + 0.45 * p.sc, p.k * 0.6, p.a]; }
  if (c.push && t > c.push.t) { const u = easeOutBack(ramp(t, c.push.t, c.push.t + 0.36)); tr[0] += (c.push.dx || 0) * u; tr[1] += (c.push.dy || 0) * u; tr[2] += (c.push.rot || 0) * u; }
  if (!drawCard(g, c.bmp, c.w, c.h, tr[0], tr[1], tr[2] + Math.sin(t * 0.85 + c.x * 0.013 + c.y * 0.007) * 0.002, tr[3], tr[4], tr[5])) return false;
  if (c.tapes) for (const tp of c.tapes) tape(g, tp[0], tp[1], tp[2] || 130, tp[3] || 40, tp[4] || 0, tp[5] ? P.tapeB : P.tape);
  if (fn) fn(g);
  g.restore(); return true;
}
function slideCard(g, bmp, w, h, x, y, rot, t, t0, from) {
  const pi = popIn(t, t0 - 0.05, 0.34); if (!pi) return false;
  return drawCard(g, bmp, w, h, x + from[0] * pi.k, y + from[1] * pi.k, rot + from[2] * pi.k + Math.sin(t * 0.85 + x) * 0.0022, 0.55 + 0.45 * pi.sc, pi.k * 0.6, pi.a);
}

/* stamps. evStamp makes one of the three evidence stamps and registers its sound and camera reaction. */
function mkStamp(text, o = {}) { const res = o.res || 1, st = stampBmp(text + '|' + (o.size || 56) + '|' + (o.color || '') + '|' + res, text, { ...o, size: (o.size || 56) * res }); const r = { bmp: st.bmp, w: st.w / res, h: st.h / res, t0: o.t0, k: 1 / res }; if (o.t0 !== undefined) { ev(o.t0, 'stamp'); hit(o.t0, o.hit || 0.02); } return r; }
function evStamp(kind, t0, size = 50, res = 1) { return mkStamp(EVTEXT[kind], { color: INK[kind], size, t0, seed: 5 + kind.length, res }); }
function putStamp(g, st, x, y, rot, t) { drawStamp(g, st, x, y, rot, t, st.t0); }

/* small white paper strip with a source line; origin at its left centre; pops in at t0 */
function sourceStrip(g, s, x, y, t, t0, o = {}) {
  if (t < t0) return 0; const size = o.size || 20, f = { size, weight: 600, family: F_MONO, track: 0.5 }, tw = txtW(g, s, f), w = tw + 28, h = size + 18, p = easeOutBack(ramp(t, t0, t0 + 0.25));
  g.save(); g.translate(x, y); g.rotate((o.rot || 0) + (1 - p) * 0.1); g.scale(p, p); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(2, -h / 2 + 3, w, h); g.fillStyle = P.white; g.fillRect(0, -h / 2, w, h);
  txt(g, s, 14, size * 0.35, { ...f, color: P.ink, alpha: 0.88 }); g.restore(); return w;
}
/* generic pop: draws fn at (x, y) with a springy scale from t0 */
function popAt(g, x, y, t, t0, fn, o = {}) {
  if (t < t0) return false; const p = ramp(t, t0, t0 + (o.d || 0.28)), sc = easeOutBack(p) * (o.s || 1);
  g.save(); g.translate(x, y); g.rotate((o.rot || 0) + (1 - easeOut(p)) * (o.spin === undefined ? 0.3 : o.spin)); g.scale(sc, sc); g.globalAlpha *= clamp(p * 4); fn(g, p); g.restore(); return true;
}
function drawSticker(g, bmp, x, y, t, t0, o = {}) {
  return popAt(g, x, y, t, t0, () => { const b = 1 + Math.sin(t * 2.1 + x * 0.01) * 0.012; g.scale(b * (o.flip ? -1 : 1), b); g.rotate(Math.sin(t * 1.3 + y * 0.01) * 0.012); g.drawImage(bmp, -bmp.width / 2, -bmp.height / 2); }, o);
}
/* chapter badge: a die-cut label */
function badgeBmp(label, color) {
  const s = 46, w = Math.ceil(wAt(label, s) + 11 * 2 + 44), h = 82;
  return stickerBmp('badge:' + label, w, h, 7, g => { g.fillStyle = color; rr(g, 0, 0, w, h, 18); g.fill(); g.strokeStyle = 'rgba(255,250,240,0.55)'; g.lineWidth = 2.5; rr(g, 7, 7, w - 14, h - 14, 12); g.stroke(); txt(g, label, 30, 58, { ...HEAD, size: s, color: P.white, track: 2 }); });
}
/* handwriting with its own clock */
function chalk(g, s, x, y, size, t, t0, d, o = {}) { return handWrite(g, s, x, y, { size, color: o.color || P.chalk, rot: o.rot }, ramp(t, t0, t0 + d)); }

/* map in a simple equirectangular window, drawn into a card bitmap. Returns the projector. */
function mapArt(g, x0, y0, w, h, lon0, lon1, latTop, latBot, o = {}) {
  const X = lon => x0 + (lon - lon0) / (lon1 - lon0) * w, Y = lat => y0 + (latTop - lat) / (latTop - latBot) * h;
  g.save(); rr(g, x0, y0, w, h, 6); g.clip(); g.fillStyle = o.sea || P.sea; g.fillRect(x0, y0, w, h);
  g.fillStyle = o.land || P.land; g.strokeStyle = 'rgba(23,19,15,0.5)'; g.lineWidth = o.lw || 1.3; g.lineJoin = 'round';
  for (const poly of window.LAND) {
    let any = false; for (const p of poly) if (p[0] >= lon0 - 4 && p[0] <= lon1 + 4 && p[1] >= latBot - 4 && p[1] <= latTop + 4) { any = true; break; }
    if (!any) continue; g.beginPath(); poly.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.closePath(); g.fill(); if (!o.noStroke) g.stroke();
  }
  g.restore(); rr(g, x0, y0, w, h, 6); g.strokeStyle = 'rgba(23,19,15,0.5)'; g.lineWidth = 2; g.stroke(); return { X, Y };
}
function drawPin(g, x, y, t, t0, o = {}) {
  const a = t0 - 0.16; if (t < a) return; const col = o.color || P.red, k = o.s || 1;
  const fall = 1 - easeIn(ramp(t, a, t0)), dt = t - t0, sq = dt > 0 ? Math.exp(-dt * 14) * Math.sin(dt * 34) * 0.2 : 0;
  for (const q of [0, 0.2]) { const rp = ramp(t, t0 + q, t0 + q + 0.65); if (rp > 0 && rp < 1) { g.save(); g.strokeStyle = col; g.lineWidth = 6 * (1 - rp) + 1; g.globalAlpha *= 1 - rp; g.beginPath(); g.ellipse(x, y, (14 + rp * 78) * k, (14 + rp * 78) * 0.55 * k, 0, 0, 7); g.stroke(); g.restore(); } }
  g.save(); g.translate(x, y); g.scale(k, k); g.fillStyle = `rgba(0,0,0,${0.32 * (1 - fall)})`; g.beginPath(); g.ellipse(5, 3, 16, 6, 0, 0, 7); g.fill();
  g.translate(0, -fall * 280); g.scale(1 + sq, 1 - sq);
  g.fillStyle = col; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-36, -42, -32, -88, 0, -88); g.bezierCurveTo(32, -88, 36, -42, 0, 0); g.closePath(); g.fill(); g.strokeStyle = P.ink; g.lineWidth = 4; g.lineJoin = 'round'; g.stroke();
  g.fillStyle = P.white; g.beginPath(); g.arc(0, -56, 12, 0, 7); g.fill(); g.restore();
}
/* number that counts between two values with an ease */
function countTo(t, t0, t1, a, b) { return lerp(a, b, easeOut(ramp(t, t0, t1))); }
/* dashed rounded outline, used for "missing" things */
function ghostBox(g, x, y, w, h, a = 0.55) { g.save(); g.globalAlpha *= a; g.strokeStyle = P.ink; g.lineWidth = 3; g.setLineDash([9, 8]); rr(g, x, y, w, h, 8); g.stroke(); g.restore(); }
/* small caption text in the UI face */
function ui(g, s, x, y, size, o = {}) { txt(g, s, x, y, { size, weight: o.weight || 700, family: F_UI, color: o.color || P.ink, alpha: o.alpha, align: o.align, track: o.track }); }
function mono(g, s, x, y, size, o = {}) { txt(g, s, x, y, { size, weight: o.weight || 600, family: F_MONO, color: o.color || P.ink, alpha: o.alpha === undefined ? 0.82 : o.alpha, align: o.align, track: o.track === undefined ? 1 : o.track }); }

/* camera helpers: stations call these in story order */
function hold(t, dz = 0.02) { const p = SHOTS[SHOTS.length - 1]; shot(Math.max(t, p.t + 0.02), p.x, p.y, p.z * (1 + dz)); }                 // stay, with a slow push
function whipTo(t, x, y, z = 1, d = 0.42) { hold(t - d); shot(t - 0.02, x, y, z, 'whip'); ev(t - d, 'whoosh', d); }                           // fast move that lands at t
function moveTo(t, x, y, z, d = 0.4, e = 'io') { hold(t - 0.02, 0.01); shot(t + d, x, y, z, e); ev(t, 'flick'); }                             // gentler move that starts at t
