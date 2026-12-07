'use strict';
/* Core of the desk film. One continuous desk, no cuts. Everything is a pure function of time and every cue comes from the voice timing.
   Station files register: cue times (T), camera shots, sound events, hits (camera reactions) and a draw function. */
const TM = window.TIMING, LN = {}; TM.lines.forEach(l => LN[l.id] = l);
const nrm = s => s.toLowerCase().replace(/[^a-z0-9']/g, '');
const S = id => LN[id].start, E = id => LN[id].end;
function cue(id, word, nth = 0) { const k = nrm(word); let c = 0; for (const w of LN[id].words) if (nrm(w.w).startsWith(k)) { if (c === nth) return w.s; c++; } throw new Error('cue ' + id + ' ' + word); }
const DUR = TM.duration, FRAMES = Math.round(DUR * FPS);
const T = {}, K = {};
const HITS = [], EVENTS = [], SHOTS = [], STATIONS = [], BUILDERS = [], CHAPTERS = [], CHECKS = [];
const ev = (t, type, d = 0) => { EVENTS.push({ t: +(+t).toFixed(3), type, d: +(+d).toFixed(3) }); };
const hit = (t, a) => { HITS.push({ t, a }); };
const shot = (t, x, y, z, e = 'lin') => { SHOTS.push({ t, x, y, z, e }); };
const station = o => { STATIONS.push(o); };
const chapter = (t, label) => { CHAPTERS.push({ t, label }); };
const check = (t, text, note) => { CHECKS.push({ t: +(+t).toFixed(2), text, note: note || '' }); };     // labels to read back from the encoded film

/* rows of the board (world y of each row centre) and the four columns used below the first row */
const ROW = [0, 1900, 3800, 5700, 7600], COL = [-60, 1040, 2140, 3240];

/* ---------- camera ---------- */
function camAt(t) {
  let k = 0; while (k < SHOTS.length - 2 && t >= SHOTS[k + 1].t) k++;
  const a = SHOTS[k], b = SHOTS[k + 1], u = ramp(t, a.t, b.t), e = b.e === 'whip' ? easeWhip(u) : b.e === 'io' ? easeInOut(u) : b.e === 'out' ? easeOut(u) : u;
  const cam = { x: lerp(a.x, b.x, e), y: lerp(a.y, b.y, e), z: Math.exp(lerp(Math.log(a.z), Math.log(b.z), e)), r: Math.sin(t * 0.55) * 0.0022, sx: 0, sy: 0 };
  for (const h of HITS) { const dt = t - h.t; if (dt >= 0 && dt < 0.7) { const d = Math.exp(-dt * 11); cam.z *= 1 + h.a * d; cam.sx += Math.sin(dt * 52) * h.a * 240 * d; cam.sy += Math.cos(dt * 44) * h.a * 320 * d; } }
  return cam;
}
function inView(cam, b, m = 90) { const hw = (540 + m) / cam.z, up = (745 + m) / cam.z, dn = (1175 + m) / cam.z; return b[2] > cam.x - hw && b[0] < cam.x + hw && b[3] > cam.y - up && b[1] < cam.y + dn; }

/* ---------- desk prop: a wooden ruler under each row, it slides past when the camera moves ---------- */
function drawProps(g, cam) {
  return;   /* the ruler is switched off: it sat in the area the apps cover and added nothing */
  const half = 720 / cam.z, xa = Math.floor((cam.x - half) / 100) * 100, xb = cam.x + half, h = 96, far = cam.z < 0.6;
  for (const ry of ROW) {
    const y0 = ry + 806; if (!inView(cam, [xa, y0, xb, y0 + h], 40)) continue;
    g.save(); g.fillStyle = 'rgba(0,0,0,0.33)'; g.fillRect(xa, y0 + 9, xb - xa, h);
    const gr = g.createLinearGradient(0, y0, 0, y0 + h); gr.addColorStop(0, '#ecd08e'); gr.addColorStop(0.55, '#dfbd73'); gr.addColorStop(1, '#c79f55');
    g.fillStyle = gr; g.fillRect(xa, y0, xb - xa, h); g.fillStyle = 'rgba(255,255,255,0.25)'; g.fillRect(xa, y0, xb - xa, 4);
    g.strokeStyle = 'rgba(23,19,15,0.8)'; g.lineWidth = far ? 4 : 2; g.beginPath();
    for (let x = xa; x <= xb; x += far ? 100 : 20) { const big = Math.round(x / 20) % 5 === 0; g.moveTo(x, y0); g.lineTo(x, y0 + (big ? 36 : 19)); }
    g.stroke();
    if (!far) for (let x = xa; x <= xb; x += 100) txt(g, String(Math.round(x / 100) + 10), x + 7, y0 + 66, { size: 23, weight: 600, family: F_MONO, color: P.ink, alpha: 0.72 });
    g.restore();
  }
}

/* ---------- screen layer: series chip with the current chapter, captions with a moving word highlight ---------- */
const SERIES = (window.STORY && window.STORY.series) || 'WHAT IF?';
const CHIP_TEXT = (window.STORY && window.STORY.chip) || SERIES;      // the news kind shows its date here
let CHIP_OUT = 1e9;                                       // the chip fades from this time on (set for the last wide shot)
function drawChip(g, t) {
  const ca = 1 - ramp(t, CHIP_OUT, CHIP_OUT + 0.35); if (ca <= 0) return;
  let lab = ''; for (const c of CHAPTERS) if (t >= c.t) lab = c.label;
  g.save(); g.globalAlpha = ca; g.translate(64, 232); g.rotate(-0.012);
  const w = labelStrip(g, CHIP_TEXT, 0, 0, { family: F_HEAD, weight: 400, size: 30, track: 2, px: 14, py: 8, bg: P.amber, color: P.ink, dy: 0.40 });
  if (lab) { const cur = CHAPTERS.filter(c => t >= c.t).pop(), k = 1 - easeOut(ramp(t, cur.t, cur.t + 0.25)); g.translate(w + 8 + k * 30, 0); g.globalAlpha = ca * (1 - k); labelStrip(g, lab, 0, 0, { size: 19, px: 12, py: 13, bg: 'rgba(15,22,18,0.9)', color: P.paper, track: 2.5 }); }
  g.restore();
}
const CAPC = { y: 1345, size: 46, lh: 62 };
let _capIdx = 0;
function drawCaptions(g, t) {
  const C_ = TM.captions; if (_capIdx >= C_.length || t < C_[_capIdx].start || t >= C_[_capIdx].end) { _capIdx = C_.findIndex(c => t >= c.start && t < c.end); if (_capIdx < 0) { _capIdx = 0; return; } }
  const c = C_[_capIdx];
  const o = { size: CAPC.size, weight: 700, family: F_UI }, sp = txtW(g, ' ', o), n = c.lines.length;
  const rows = c.lines.map((_, li) => c.words.filter(w => w.line === li));
  const widths = rows.map(r => r.reduce((a, w) => a + txtW(g, w.w, o), 0) + sp * (r.length - 1)), mw = Math.max(...widths);
  const a = ramp(t, c.start, c.start + 0.07), dy = (1 - easeOut(a)) * 10, top = CAPC.y - n * CAPC.lh / 2;
  g.save(); g.globalAlpha = a; g.translate(0, dy);
  g.fillStyle = 'rgba(12,18,15,0.9)'; rr(g, 540 - mw / 2 - 30, top - 12, mw + 60, n * CAPC.lh + 24, 18); g.fill();
  const pos = []; rows.forEach((r, li) => { let x = 540 - widths[li] / 2; r.forEach(w => { const ww = txtW(g, w.w, o); pos.push({ w, x, ww, y: top + li * CAPC.lh + CAPC.lh * 0.72 }); x += ww + sp; }); });
  let cur = 0; pos.forEach((p, i) => { if (t >= p.w.s) cur = i; });
  let pill = null;
  if (t >= pos[0].w.s - 0.03) {
    const p = pos[cur], q = pos[Math.max(0, cur - 1)], u = cur > 0 && p.y === q.y ? easeOut(ramp(t, p.w.s, p.w.s + 0.09)) : 1;
    pill = { x: lerp(q.x, p.x, u) - 9, w: lerp(q.ww, p.ww, u) + 18, y: p.y };
    g.fillStyle = P.amber; rr(g, pill.x, p.y - CAPC.size * 0.82, pill.w, CAPC.size * 1.12, 9); g.fill();
  }
  pos.forEach(p => { const on = pill && p.y === pill.y && Math.min(p.x + p.ww, pill.x + pill.w) - Math.max(p.x, pill.x) > p.ww * 0.6; txt(g, p.w.w, p.x, p.y, { ...o, color: on ? P.ink : C.cream }); });
  g.restore();
}
function drawGuides(g) { g.save(); g.strokeStyle = 'rgba(0,255,255,0.8)'; g.lineWidth = 2; g.setLineDash([10, 8]); g.strokeRect(65, 250, 950, 1180); g.strokeStyle = 'rgba(255,0,255,0.7)'; g.strokeRect(65, 250, 950, 990); g.restore(); }

/* ---------- frame ---------- */
const cv = document.getElementById('c'), G = cv.getContext('2d');
let OVERLAY = null;                                       // optional screen-space layer set by the last station file (end card)
function drawScene(g, t) {
  const cam = camAt(t); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  drawMat(g, cam);
  g.save(); applyCam(g, cam); drawProps(g, cam);
  for (const s of STATIONS) if (t >= s.from - 0.6 && inView(cam, s.box)) s.draw(g, t, cam);
  g.restore();
}
let _acc = null;
function camSpeed(t) { const a = camAt(t - 0.5 / FPS), b = camAt(t + 0.5 / FPS); return Math.hypot(b.x - a.x, b.y - a.y) * b.z + Math.abs(Math.log(b.z / a.z)) * 520; }
function renderFrame(t) {
  const g = G, speed = camSpeed(t);
  if (speed < 28) drawScene(g, t);
  else {
    if (!_acc) { _acc = document.createElement('canvas'); _acc.width = W; _acc.height = H; }
    const ag = _acc.getContext('2d'), n = Math.min(16, Math.max(4, Math.round(speed / 14)));
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over';
    for (let i = 0; i < n; i++) { drawScene(ag, t + ((i + 0.5) / n - 0.5) * 0.55 / FPS); g.globalAlpha = 1 / (i + 1); g.drawImage(_acc, 0, 0); }
    g.globalAlpha = 1;
  }
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  if (OVERLAY) OVERLAY(g, t);
  drawChip(g, t); drawCaptions(g, t);
  g.save(); g.globalCompositeOperation = 'overlay'; g.globalAlpha = 0.05; g.drawImage(grain(Math.floor(t * FPS / 2) % 4), 0, 0, W, H); g.restore();
  if (window.GUIDES) drawGuides(g);
}
function grain(i) { return cached('grain' + i, 270, 480, (g, w, h) => { const id = g.createImageData(w, h), r = mulberry(1000 + i); for (let p = 0; p < w * h; p++) { const v = 128 + (r() - 0.5) * 120; id.data[p * 4] = id.data[p * 4 + 1] = id.data[p * 4 + 2] = v; id.data[p * 4 + 3] = 255; } g.putImageData(id, 0, 0); }); }

async function boot() {
  await Promise.all(["400 40px Anton", "700 40px Caveat", "500 20px 'IBM Plex Mono'", "600 20px 'IBM Plex Mono'", "700 40px Inter", "800 40px Inter"].map(f => document.fonts.load(f)));
  BUILDERS.forEach(b => b());
  SHOTS.sort((a, b) => a.t - b.t); HITS.sort((a, b) => a.t - b.t); EVENTS.sort((a, b) => a.t - b.t); CHAPTERS.sort((a, b) => a.t - b.t);
  for (let i = 1; i < SHOTS.length; i++) if (SHOTS[i].t <= SHOTS[i - 1].t) SHOTS[i].t = SHOTS[i - 1].t + 0.001;
  window.EVENTS = EVENTS; window.CUES = T; window.DUR = DUR; window.FRAMES = FRAMES; window.SHOTS = SHOTS; window.CHECKS = CHECKS; window.READY = true;
  if (!window.__RENDER__) {
    const au = new Audio('audio/film_mix.mp3'); let t0 = null, playing = false; renderFrame(+(new URLSearchParams(location.search).get('t') || 0));
    document.body.addEventListener('click', () => { if (playing) return; playing = true; au.currentTime = 0; au.play().catch(() => { }); t0 = performance.now();
      const loop = () => { const t = isNaN(au.duration) || au.paused ? (performance.now() - t0) / 1000 : au.currentTime; renderFrame(Math.min(t, DUR - 0.01)); if (t < DUR) requestAnimationFrame(loop); else playing = false; }; loop(); });
  }
}
