'use strict';
/* Desk look: cutting mat, paper cards with shadows, tape, die-cut stickers, rubber stamps,
   marker strokes that "boil", highlighter, handwriting that writes on. Everything is a pure function of time. */
const P = {
  mat: '#1d4f3c', grid: 'rgba(220,245,230,0.075)', gridBold: 'rgba(220,245,230,0.15)',
  paper: '#f6eedd', white: '#fffaf0', note: '#f7d98a', ink: '#17130f', amber: '#f2b45a', red: '#e2452c', chalk: '#fdf8ea',
  tape: 'rgba(242,206,120,0.88)', tapeB: 'rgba(176,212,196,0.85)', land: '#2f5d49', sea: '#cfe1d8'
};
const F_HEAD = "'Anton'", F_HAND = "'Caveat'", F_MONO = "'IBM Plex Mono'";
const STAGE = { x: 540, y: 815 };                        // screen point that the camera centre maps to

const easeWhip = t => { t = clamp(t); return t < .5 ? 16 * t * t * t * t * t : 1 - Math.pow(-2 * t + 2, 5) / 2; };
const boil = t => Math.floor(t * 8) % 4;                // hand-drawn lines are redrawn 8 times a second

/* ---------- mat ---------- */
function matTile() {
  return cached('matTile', 300, 300, (g, w, h) => {
    g.fillStyle = P.mat; g.fillRect(0, 0, w, h);
    const r = mulberry(5);
    for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '0,0,0'},${0.02 + r() * 0.04})`; g.fillRect(r() * w, r() * h, 1.6, 1.6); }
    g.strokeStyle = P.grid; g.lineWidth = 1.5; g.beginPath();
    for (let k = 60; k < 300; k += 60) { g.moveTo(k, 0); g.lineTo(k, h); g.moveTo(0, k); g.lineTo(w, k); } g.stroke();
    g.strokeStyle = P.gridBold; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, h); g.moveTo(w, 0); g.lineTo(w, h); g.moveTo(0, 0); g.lineTo(w, 0); g.moveTo(0, h); g.lineTo(w, h); g.stroke();
  });
}
function applyCam(g, cam) { g.translate(STAGE.x + (cam.sx || 0), STAGE.y + (cam.sy || 0)); g.scale(cam.z, cam.z); g.rotate(cam.r || 0); g.translate(-cam.x, -cam.y); }
function drawMat(g, cam) {
  g.save(); applyCam(g, cam); g.fillStyle = g.createPattern(matTile(), 'repeat');
  const hw = 760 / cam.z, hh = 1500 / cam.z; g.fillRect(cam.x - hw, cam.y - hh, 2 * hw, 2 * hh); g.restore();
  g.drawImage(cached('matLight', W, H, v => {
    let gr = v.createRadialGradient(W * 0.44, H * 0.30, 80, W * 0.5, H * 0.40, H * 0.75);
    gr.addColorStop(0, 'rgba(255,255,230,0.16)'); gr.addColorStop(0.45, 'rgba(255,255,230,0.03)'); gr.addColorStop(1, 'rgba(0,12,6,0.52)');
    v.fillStyle = gr; v.fillRect(0, 0, W, H);
  }), 0, 0);
}

/* ---------- paper ---------- */
function paperTile() {
  return cached('paperTile', 256, 256, (g, w, h) => {
    const id = g.createImageData(w, h), r = mulberry(77);
    for (let p = 0; p < w * h; p++) { const v = 208 + r() * 47; id.data[p * 4] = id.data[p * 4 + 1] = id.data[p * 4 + 2] = v; id.data[p * 4 + 3] = 255; }
    g.putImageData(id, 0, 0);
    g.strokeStyle = 'rgba(110,90,60,0.13)'; g.lineWidth = 1;
    for (let i = 0; i < 80; i++) { const x = r() * w, y = r() * h, a = r() * 6.28, l = 5 + r() * 16; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  });
}
/* A card bitmap: paper, texture, soft edge. paint(g, w, h) draws the static content with the origin at the card centre. */
function cardBmp(key, w, h, o, paint) {
  const m = 6, rad = o.r === undefined ? 7 : o.r, res = o.res || 1;
  const bmp = cached('card:' + key, (w + 2 * m) * res, (h + 2 * m) * res, g => {
    g.scale(res, res); g.translate(m + w / 2, m + h / 2);
    const shape = () => { if (o.torn) tornPath(g, w, h, o.torn); else rr(g, -w / 2, -h / 2, w, h, rad); };
    shape(); g.fillStyle = o.fill || P.paper; g.fill();
    g.save(); shape(); g.clip();
    g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.6; g.fillStyle = g.createPattern(paperTile(), 'repeat'); g.fillRect(-w / 2, -h / 2, w, h);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    const gr = g.createLinearGradient(0, -h / 2, 0, h / 2); gr.addColorStop(0, 'rgba(255,255,255,0.14)'); gr.addColorStop(1, 'rgba(70,45,10,0.10)'); g.fillStyle = gr; g.fillRect(-w / 2, -h / 2, w, h);
    if (paint) paint(g, w, h);
    g.restore();
    shape(); g.strokeStyle = 'rgba(40,30,15,0.20)'; g.lineWidth = 1.2; g.stroke();
  });
  bmp._res = res; return bmp;
}
function tornPath(g, w, h, seed) {                       // straight sides, torn top and bottom
  const r = mulberry(seed), n = 26; g.beginPath(); g.moveTo(-w / 2, -h / 2 + 6);
  for (let i = 1; i <= n; i++) g.lineTo(-w / 2 + w * i / n, -h / 2 + r() * 9);
  g.lineTo(w / 2, h / 2 - 6);
  for (let i = n - 1; i >= 0; i--) g.lineTo(-w / 2 + w * i / n, h / 2 - r() * 9);
  g.closePath();
}
function shadowBmp(w, h) {
  const W2 = Math.ceil(w / 20) * 20, H2 = Math.ceil(h / 20) * 20, pad = 70;
  return cached(`sh:${W2}x${H2}`, W2 + 2 * pad, H2 + 2 * pad, g => { g.filter = 'blur(17px)'; g.fillStyle = 'rgba(0,0,0,0.62)'; g.fillRect(pad, pad, W2, H2); });
}
/* Draws shadow and card, leaves the context in the card's local frame. Call g.restore() afterwards. Returns false if nothing was drawn. */
function drawCard(g, bmp, w, h, x, y, rot, sc = 1, lift = 0, alpha = 1) {
  if (alpha <= 0.001 || sc <= 0.001) return false;
  g.save(); g.translate(x, y); g.rotate(rot);
  const sh = shadowBmp(w, h), d = 6 + lift * 40;
  g.save(); g.globalAlpha *= alpha * (0.66 - lift * 0.3); g.translate(d * 0.55, d); g.scale(sc * (1 + lift * 0.06), sc * (1 + lift * 0.06)); g.drawImage(sh, -sh.width / 2, -sh.height / 2); g.restore();
  g.scale(sc, sc); g.globalAlpha *= alpha; const bw = bmp.width / (bmp._res || 1), bh = bmp.height / (bmp._res || 1); g.drawImage(bmp, -bw / 2, -bh / 2, bw, bh);
  return true;
}
function tape(g, x, y, w, h, ang, color = P.tape) {
  g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = color; g.beginPath();
  const n = 5, zz = 5; g.moveTo(-w / 2, -h / 2);
  g.lineTo(w / 2, -h / 2); for (let i = 1; i <= n; i++) g.lineTo(w / 2 + (i % 2 ? zz : 0), -h / 2 + h * i / n);
  g.lineTo(-w / 2, h / 2); for (let i = n - 1; i >= 0; i--) g.lineTo(-w / 2 - (i % 2 ? zz : 0), -h / 2 + h * i / n);
  g.closePath(); g.shadowColor = 'rgba(0,0,0,0.25)'; g.shadowBlur = 5; g.shadowOffsetY = 2; g.fill();
  g.shadowColor = 'transparent'; g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(-w / 2, -h / 2, w, h * 0.3); g.restore();
}
/* small label: dark or coloured strip with caps text, origin at its left centre */
function labelStrip(g, s, x, y, o = {}) {
  const size = o.size || 26, fam = o.family || F_MONO, wt = o.weight || 600, tr = o.track === undefined ? 2 : o.track, px = o.px || 14, py = o.py || 8;
  const tw = txtW(g, s, { size, weight: wt, family: fam, track: tr }), w = tw + 2 * px - tr, h = size + 2 * py;
  g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.fillStyle = o.bg || P.ink; rr(g, 0, -h / 2, w, h, o.r === undefined ? 4 : o.r); g.fill();
  txt(g, s, px, size * (o.dy === undefined ? 0.36 : o.dy), { size, weight: wt, family: fam, track: tr, color: o.color || P.paper }); g.restore(); return w;
}

/* ---------- stickers and stamps ---------- */
function stickerBmp(key, w, h, border, paint) {         // paint(g, w, h) draws the art inside 0..w, 0..h
  const pad = border + 16;
  return cached('stk:' + key, w + 2 * pad, h + 2 * pad, (g, cw, ch) => {
    const a = document.createElement('canvas'); a.width = cw; a.height = ch; const ag = a.getContext('2d'); ag.translate(pad, pad); paint(ag, w, h);
    const o = document.createElement('canvas'); o.width = cw; o.height = ch; const og = o.getContext('2d');
    for (let k = 1; k <= 2; k++) for (let i = 0; i < 28; i++) { const an = i / 28 * Math.PI * 2; og.drawImage(a, Math.cos(an) * border * k / 2, Math.sin(an) * border * k / 2); }
    og.globalCompositeOperation = 'source-in'; og.fillStyle = P.white; og.fillRect(0, 0, cw, ch);
    g.save(); g.shadowColor = 'rgba(0,0,0,0.42)'; g.shadowBlur = 9; g.shadowOffsetY = 5; g.shadowOffsetX = 3; g.drawImage(o, 0, 0); g.restore();
    g.drawImage(a, 0, 0);
  });
}
function stampBmp(key, s, o = {}) {                     // every measure is proportional to the letter size, so a stamp can be built larger for close-ups
  const size = o.size || 56, u = size / 56, px = 24 * u, py = 14 * u, col = o.color || P.red;
  const m = document.createElement('canvas').getContext('2d'); const tw = txtW(m, s, { size, weight: 400, family: F_HEAD, track: 2 * u }) - 2 * u;
  const w = Math.ceil(tw + 2 * px), h = Math.ceil(size * 0.86 + 2 * py), pad = Math.ceil(10 * u);
  const bmp = cached('stamp:' + key, w + 2 * pad, h + 2 * pad, g => {
    g.translate(pad, pad); g.strokeStyle = col; g.lineWidth = 6 * u; rr(g, 3 * u, 3 * u, w - 6 * u, h - 6 * u, 9 * u); g.stroke(); g.lineWidth = 1.8 * u; rr(g, 12 * u, 12 * u, w - 24 * u, h - 24 * u, 4 * u); g.stroke();
    txt(g, s, px, py + size * 0.80, { size, weight: 400, family: F_HEAD, track: 2 * u, color: col });
    const r = mulberry(o.seed || 9); g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 230; i++) { g.globalAlpha = 0.2 + r() * 0.6; g.beginPath(); g.arc(r() * w, r() * h, (0.5 + r() * 1.7) * u, 0, 7); g.fill(); }
    g.globalAlpha = 0.4; g.lineWidth = 1.6 * u; for (let i = 0; i < 3; i++) { const y = r() * h; g.beginPath(); g.moveTo(r() * w * 0.4, y); g.lineTo(w * (0.5 + r() * 0.5), y + (r() - 0.5) * 14 * u); g.stroke(); }
  });
  return { bmp, w, h };
}
/* stamp slam: comes down fast, lands at t0, shivers. */
function drawStamp(g, st, x, y, rot, t, t0) {
  const a = t0 - 0.11; if (t < a) return;
  const p = ramp(t, a, t0), sc = 1 + (1 - easeIn(p)) * 1.6, dt = t - t0, wob = dt > 0 ? Math.exp(-dt * 15) * Math.sin(dt * 46) * 0.035 : 0;
  g.save(); g.translate(x, y); g.rotate(rot + wob); g.scale(sc * (st.k || 1), sc * (st.k || 1)); g.globalAlpha *= clamp(p * 2.5) * 0.97; g.globalCompositeOperation = 'multiply';
  g.drawImage(st.bmp, -st.bmp.width / 2, -st.bmp.height / 2); g.restore();
}

/* ---------- marker strokes ---------- */
function bez(p0, p1, p2, p3, n = 48) { const o = []; for (let i = 0; i <= n; i++) { const u = i / n, v = 1 - u; o.push([v * v * v * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u * u * u * p3[0], v * v * v * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u * u * u * p3[1]]); } return o; }
function ellipsePts(cx, cy, rx, ry, turns = 1.14, a0 = -2.3, n = 84, grow = 0.07) { const o = []; for (let i = 0; i <= n; i++) { const u = i / n, a = a0 + u * turns * Math.PI * 2, k = 1 - grow + grow * 2 * u; o.push([cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]); } return o; }
function linePts(x0, y0, x1, y1, n = 16, wave = 0) { const o = []; for (let i = 0; i <= n; i++) { const u = i / n; o.push([lerp(x0, x1, u), lerp(y0, y1, u) + Math.sin(u * Math.PI * 3) * wave]); } return o; }
function marker(g, pts, p, o = {}) {
  if (p <= 0) return null;
  const jit = o.jit === undefined ? 1.6 : o.jit, seed = o.seed || 0, J = pts.map((q, i) => [q[0] + noise(i * 0.83 + seed * 17.3) * jit, q[1] + noise(i * 0.83 + 50 + seed * 11.9) * jit]);
  let tot = 0; for (let i = 1; i < J.length; i++) tot += Math.hypot(J[i][0] - J[i - 1][0], J[i][1] - J[i - 1][1]);
  const lim = tot * clamp(p); let acc = 0, end = J[0];
  g.save(); g.strokeStyle = o.color || P.red; g.lineWidth = o.w || 9; g.lineCap = 'round'; g.lineJoin = 'round'; g.globalAlpha *= (o.alpha === undefined ? 0.95 : o.alpha);
  if (o.multiply) g.globalCompositeOperation = 'multiply';
  g.beginPath(); g.moveTo(J[0][0], J[0][1]);
  for (let i = 1; i < J.length; i++) {
    const seg = Math.hypot(J[i][0] - J[i - 1][0], J[i][1] - J[i - 1][1]);
    if (acc + seg >= lim) { const u = seg > 0 ? (lim - acc) / seg : 0; end = [lerp(J[i - 1][0], J[i][0], u), lerp(J[i - 1][1], J[i][1], u)]; g.lineTo(end[0], end[1]); acc = lim; break; }
    g.lineTo(J[i][0], J[i][1]); acc += seg; end = J[i];
  }
  g.stroke(); g.restore(); return end;
}
function arrowHead(g, pts, p, o = {}) {                 // two short strokes at the end of a path
  if (p <= 0) return; const n = pts.length, a = pts[n - 1], b = pts[n - 4], ang = Math.atan2(a[1] - b[1], a[0] - b[0]), L = o.len || 46;
  for (const s of [-1, 1]) marker(g, linePts(a[0], a[1], a[0] - Math.cos(ang + s * 0.5) * L, a[1] - Math.sin(ang + s * 0.5) * L, 6), p, o);
}
function highlight(g, x, y, w, h, p, color = P.amber, seed = 3) {
  if (p <= 0) return; const ww = w * clamp(p), r = mulberry(seed), n = 9;
  g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = color; g.globalAlpha *= 0.92; g.beginPath(); g.moveTo(x - 7, y + r() * 6);
  for (let i = 1; i <= n; i++) g.lineTo(x + ww * i / n, y + (r() - 0.5) * 8);
  g.lineTo(x + ww + 9, y + h * 0.45);
  for (let i = n; i >= 0; i--) g.lineTo(x + ww * i / n, y + h + (r() - 0.5) * 8);
  g.closePath(); g.fill(); g.restore();
}
/* handwriting that appears from left to right; returns the full width */
function handWrite(g, s, x, y, o, p) {
  const size = o.size || 80, w = txtW(g, s, { size, weight: 700, family: F_HAND });
  if (p <= 0) return w;
  g.save(); g.translate(x, y); g.rotate(o.rot || 0);
  if (p < 1) { g.beginPath(); g.rect(-12, -size * 1.15, (w + 24) * p, size * 1.7); g.clip(); }
  txt(g, s, 0, 0, { size, weight: 700, family: F_HAND, color: o.color || P.ink, shadow: o.shadow, blur: o.blur, dy: o.dy }); g.restore(); return w;
}
/* small burst used when something pops or vanishes */
function poof(g, x, y, p, o = {}) {
  if (p <= 0 || p >= 1) return; const n = o.n || 7, r0 = (o.r || 26) * (0.5 + p), r1 = r0 + (o.len || 18) * (1 - p * 0.6);
  g.save(); g.strokeStyle = o.color || P.ink; g.lineWidth = o.w || 4; g.lineCap = 'round'; g.globalAlpha *= 1 - p * p;
  g.beginPath(); for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + (o.a0 || 0.3); g.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0 * 0.8); g.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1 * 0.8); } g.stroke(); g.restore();
}
/* entrances */
function slam(t, t0, d = 0.14) {                         // falls onto the desk, lands at t0
  const a = t0 - d; if (t < a) return null;
  const p = ramp(t, a, t0), fall = 1 - easeIn(p), dt = t - t0, wob = dt > 0 ? Math.exp(-dt * 13) * Math.sin(dt * 40) * 0.016 : 0;
  return { sc: 1 + fall * 0.5 - wob, lift: fall, a: clamp(p * 3), rot: fall * 0.10 + wob * 1.5 };
}
function popIn(t, t0, d = 0.3) {                         // springs up from nothing, starts at t0
  if (t < t0) return null; const p = ramp(t, t0, t0 + d); return { sc: easeOutBack(p), a: clamp(p * 4), k: 1 - easeOut(p) };
}

function mixHex(a, b, u) { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); return `rgb(${lerp(pa >> 16, pb >> 16, u) | 0},${lerp((pa >> 8) & 255, (pb >> 8) & 255, u) | 0},${lerp(pa & 255, pb & 255, u) | 0})`; }
