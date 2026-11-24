'use strict';
/* The portal to 2002 (GTA 6 Vice City portal easter egg, Nov 2026). Navy desk, dark cards with glowing numbers, drawn people with faces. */
P.mat = '#18213a'; P.grid = 'rgba(200,220,255,0.06)'; P.gridBold = 'rgba(200,220,255,0.13)';
const GREEN = '#63f5a2', GOLD = '#ffc64d', STEEL = '#ff8a3d', DARK = '#0c111b', PALE = '#cfd8ea';
function glow(g, s, x, y, size, col, a = 1) { if (a <= 0) return; g.save(); g.font = `400 ${size}px ${F_HEAD}`; g.textBaseline = 'alphabetic'; g.globalAlpha *= a; g.fillStyle = col; g.shadowColor = col; g.shadowBlur = size * 0.4; g.fillText(s, x, y); g.shadowBlur = size * 0.1; g.fillText(s, x, y); g.restore(); }
function glowW(s, size) { const m = MX(); m.font = `400 ${size}px ${F_HEAD}`; return m.measureText(s).width; }
function glowC(g, s, y, size, col, a, maxW) { let z = size; if (maxW) z = size * Math.min(1, maxW / glowW(s, size)); glow(g, s, -glowW(s, z) / 2, y, z, col, a); }

drawCaptions = function (g, t) {
  const c = TM.captions.find(c => t >= c.start && t < c.end); if (!c) return;
  const size = 60, lh = 78, font = `800 ${size}px ${F_UI}`; g.save(); g.font = font; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
  const sp = g.measureText(' ').width, n = c.lines.length, top = 1490 - n * lh / 2, a = ramp(t, c.start, c.start + 0.06); g.globalAlpha = a;
  c.lines.forEach((_, li) => {
    const ws = c.words.filter(w => w.line === li), widths = ws.map(w => g.measureText(w.w).width), tot = widths.reduce((p, q) => p + q, 0) + sp * (ws.length - 1); let x = 540 - tot / 2; const y = top + li * lh + lh * 0.74;
    ws.forEach((w, i) => {
      const cur = t >= w.s && t < w.e + 0.04, k = cur ? 1 + 0.08 * (1 - easeOut(ramp(t, w.s, w.s + 0.12))) : 1;
      g.save(); g.translate(x + widths[i] / 2, y - size * 0.34); g.scale(k, k); g.translate(-widths[i] / 2, size * 0.34);
      if (cur) { g.fillStyle = GOLD; rr(g, -12, -size * 0.92, widths[i] + 24, size * 1.2, 12); g.fill(); g.fillStyle = P.ink; g.fillText(w.w, 0, 0); }
      else { g.strokeStyle = 'rgba(8,10,18,0.95)'; g.lineWidth = 12; g.strokeText(w.w, 0, 0); g.fillStyle = t >= w.s ? '#ffffff' : 'rgba(255,255,255,0.72)'; g.fillText(w.w, 0, 0); }
      g.restore(); x += widths[i] + sp;
    });
  });
  g.restore();
};

/* ---------- a drawn person with a face. Origin at the centre of the head; the head is about 160 x 195 at s = 1. ----------
   o: skin, hair, cloth, style 'hood' | 'short' | 'long' | 'cap' | 'wig', expr 'calm' | 'smirk' | 'stern' | 'worried', look [-1..1], t (for blinking), seed */
function person(g, s, o) {
  const ink = P.ink, t = o.t || 0, sd = o.seed || 0, lw = 5;
  const st = () => { g.strokeStyle = ink; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); };
  g.save(); g.scale(s, s); g.rotate(Math.sin(t * 0.9 + sd) * 0.012);
  /* shoulders */
  g.fillStyle = o.cloth; g.beginPath(); g.moveTo(-200, 290); g.bezierCurveTo(-200, 170, -110, 150, -46, 128); g.lineTo(46, 128); g.bezierCurveTo(110, 150, 200, 170, 200, 290); g.closePath(); g.fill(); st();
  if (o.style === 'hood') { g.fillStyle = o.cloth; g.beginPath(); g.ellipse(0, -4, 124, 138, 0, 0, 7); g.fill(); st(); g.fillStyle = 'rgba(0,0,0,0.42)'; g.beginPath(); g.ellipse(0, 4, 98, 116, 0, 0, 7); g.fill(); }
  if (o.style === 'long') { g.fillStyle = o.hair; g.beginPath(); g.moveTo(-92, -30); g.bezierCurveTo(-120, 60, -110, 150, -84, 176); g.lineTo(84, 176); g.bezierCurveTo(110, 150, 120, 60, 92, -30); g.closePath(); g.fill(); st(); }
  if (o.style === 'wig') { g.fillStyle = '#e9e6dc'; g.beginPath(); g.moveTo(-96, -40); g.bezierCurveTo(-118, 30, -112, 90, -96, 120); g.lineTo(-58, 120); g.lineTo(-58, 0); g.lineTo(58, 0); g.lineTo(58, 120); g.lineTo(96, 120); g.bezierCurveTo(112, 90, 118, 30, 96, -40); g.closePath(); g.fill(); st(); }
  /* neck */
  g.fillStyle = o.skin; g.beginPath(); g.moveTo(-34, 60); g.lineTo(-34, 132); g.quadraticCurveTo(0, 156, 34, 132); g.lineTo(34, 60); g.closePath(); g.fill(); st();
  g.fillStyle = 'rgba(0,0,0,0.16)'; g.beginPath(); g.moveTo(-32, 84); g.quadraticCurveTo(0, 112, 32, 84); g.lineTo(32, 100); g.quadraticCurveTo(0, 124, -32, 100); g.closePath(); g.fill();
  if (o.collar) { g.fillStyle = o.collar; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(0, 150); g.lineTo(d * 58, 128); g.lineTo(d * 44, 196); g.closePath(); g.fill(); st(); } }
  if (o.bands) { g.fillStyle = '#fffaf0'; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(d * 3, 146); g.lineTo(d * 30, 146); g.lineTo(d * 34, 236); g.lineTo(d * 3, 236); g.closePath(); g.fill(); st(); } }
  if (o.style === 'hood') { g.strokeStyle = ink; g.lineWidth = 4; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(d * 20, 150); g.lineTo(d * 24, 230); g.stroke(); } }
  /* ears */
  if (o.style !== 'hood' && o.style !== 'long' && o.style !== 'wig') for (const d of [-1, 1]) { g.fillStyle = o.skin; g.beginPath(); g.ellipse(d * 80, 8, 14, 24, 0, 0, 7); g.fill(); st(); }
  /* head */
  g.fillStyle = o.skin; g.beginPath(); g.moveTo(-80, -20); g.bezierCurveTo(-84, -110, 84, -110, 80, -20); g.bezierCurveTo(80, 50, 46, 98, 0, 98); g.bezierCurveTo(-46, 98, -80, 50, -80, -20); g.closePath(); g.fill(); st();
  /* hair */
  g.fillStyle = o.hair;
  if (o.style === 'short' || o.style === 'cap') { g.beginPath(); g.moveTo(-84, -14); g.bezierCurveTo(-96, -128, 96, -128, 84, -14); g.bezierCurveTo(70, -52, 40, -62, 0, -58); g.bezierCurveTo(-40, -62, -70, -52, -84, -14); g.closePath(); g.fill(); st(); }
  if (o.style === 'hood') { g.beginPath(); g.moveTo(-80, -22); g.bezierCurveTo(-84, -112, 84, -112, 80, -22); g.bezierCurveTo(50, -40, 30, -70, -10, -52); g.bezierCurveTo(-40, -40, -62, -40, -80, -22); g.closePath(); g.fill(); st(); }
  if (o.style === 'long') { g.beginPath(); g.moveTo(-86, 10); g.bezierCurveTo(-100, -130, 100, -130, 86, 10); g.bezierCurveTo(70, -50, 20, -66, -30, -60); g.bezierCurveTo(-60, -54, -78, -30, -86, 10); g.closePath(); g.fill(); st(); }
  if (o.style === 'wig') { g.fillStyle = '#e9e6dc'; g.beginPath(); g.moveTo(-90, -6); g.bezierCurveTo(-104, -136, 104, -136, 90, -6); g.bezierCurveTo(70, -56, 40, -64, 0, -64); g.bezierCurveTo(-40, -64, -70, -56, -90, -6); g.closePath(); g.fill(); st();
    g.strokeStyle = 'rgba(23,19,15,0.45)'; g.lineWidth = 3; for (let r = 0; r < 3; r++) for (let i = -3; i <= 3; i++) { g.beginPath(); g.arc(i * 24 + (r % 2) * 12, -110 + r * 20 + Math.abs(i) * 5, 8, 0.3, 3.6); g.stroke(); } for (const d of [-1, 1]) for (let r = 0; r < 4; r++) { g.beginPath(); g.arc(d * 80, 20 + r * 26, 9, 0.3, 3.6); g.stroke(); } }
  if (o.style === 'cap') { g.fillStyle = '#1c2230'; g.beginPath(); g.moveTo(-96, -62); g.bezierCurveTo(-104, -150, 104, -150, 96, -62); g.closePath(); g.fill(); st();
    g.fillStyle = '#fffaf0'; g.fillRect(-94, -84, 188, 24); g.fillStyle = '#1c2230'; for (let i = 0; i < 8; i++) for (let r = 0; r < 2; r++) if ((i + r) % 2 === 0) g.fillRect(-94 + i * 23.5, -84 + r * 12, 23.5, 12); g.strokeStyle = ink; g.lineWidth = 4; g.strokeRect(-94, -84, 188, 24);
    g.fillStyle = '#0f131c'; g.beginPath(); g.moveTo(-98, -60); g.quadraticCurveTo(0, -30, 98, -60); g.quadraticCurveTo(0, -52, -98, -60); g.closePath(); g.fill(); st();
    g.fillStyle = '#c9ccd4'; g.beginPath(); g.arc(0, -108, 12, 0, 7); g.fill(); st(); }
  /* face */
  const e = o.expr || 'calm', lk = (o.look || 0) * 5 + Math.sin(t * 0.7 + sd * 2) * 2;
  const bl = ((t * 0.31 + sd * 0.37) % 1) < 0.035 ? 0.12 : 1, open = (e === 'wow' ? 1.3 : e === 'worried' ? 1.2 : e === 'stern' ? 0.72 : e === 'smirk' ? 0.85 : 1) * bl;
  for (const d of [-1, 1]) {
    const ex = d * 32, ey = -6;
    g.fillStyle = '#fffdf6'; g.beginPath(); g.ellipse(ex, ey, 16, 12 * open, 0, 0, 7); g.fill(); g.strokeStyle = ink; g.lineWidth = 3.5; g.stroke();
    if (bl > 0.5) { g.fillStyle = o.eye || '#3a2a1c'; g.beginPath(); g.arc(ex + lk, ey + (e === 'worried' ? 1 : 0), 7.5, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + lk + 2.5, ey - 3, 2.4, 0, 7); g.fill(); }
    g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.moveTo(ex - 17, ey - 9 * open + 2); g.quadraticCurveTo(ex, ey - 15 * open, ex + 17, ey - 9 * open + 2); g.stroke();
    /* brows */
    g.lineWidth = 7; g.strokeStyle = o.brow || o.hair; g.beginPath();
    const tilt = e === 'stern' ? -9 : e === 'worried' ? 10 : e === 'smirk' ? (d < 0 ? -2 : 7) : 0, by = ey - 30 + (e === 'wow' ? -8 : 0) + (e === 'smirk' && d > 0 ? -5 : 0);
    g.moveTo(ex - d * 19, by - d * 0 - tilt * 0.5 * -1 * 0 + (d * -1) * 0 - tilt * 0.5); g.quadraticCurveTo(ex, by - 5, ex + d * 19, by + tilt * 0.5); g.stroke();
  }
  g.strokeStyle = ink; g.lineWidth = 4; g.beginPath(); g.moveTo(-3, 2); g.quadraticCurveTo(-10, 30, 2, 34); g.quadraticCurveTo(8, 35, 10, 30); g.stroke();
  g.lineWidth = 5; g.beginPath();
  if (e === 'wow') { g.fillStyle = '#5a1f1f'; g.ellipse(0, 66, 14, 17, 0, 0, 7); g.fill(); }
  else if (e === 'happy') { g.fillStyle = '#fffdf6'; g.moveTo(-30, 54); g.quadraticCurveTo(0, 98, 30, 54); g.closePath(); g.fill(); }
  else if (e === 'smirk') { g.moveTo(-24, 62); g.quadraticCurveTo(4, 70, 30, 52); }
  else if (e === 'stern') { g.moveTo(-24, 66); g.quadraticCurveTo(0, 58, 24, 66); }
  else if (e === 'worried') { g.moveTo(-20, 68); g.quadraticCurveTo(0, 56, 20, 68); }
  else { g.moveTo(-22, 60); g.quadraticCurveTo(0, 68, 22, 60); }
  g.stroke();
  if (e === 'worried') { g.fillStyle = '#9fd4ff'; g.beginPath(); g.moveTo(66, -54); g.quadraticCurveTo(78, -34, 66, -30); g.quadraticCurveTo(54, -34, 66, -54); g.fill(); g.lineWidth = 3; g.stroke(); }
  g.fillStyle = 'rgba(226,69,44,0.18)'; for (const d of [-1, 1]) { g.beginPath(); g.ellipse(d * 48, 34, 16, 10, 0, 0, 7); g.fill(); }
  g.restore();
}

(() => {
  const R = ROW[0], XS = i => -60 + i * 1100, CY = R + 80, PINKN = '#ff5fa8', CYAN = '#5fe0ff';
  Object.assign(T, {
    h1: S('h1'), hPortal: cue('h1', 'portal'), h2002: cue('h1', '2002'), h2: S('h2'),
    a1: S('a1'), a2: S('a2'), aSwitch: cue('a2', 'switch'), aSound: cue('a2', 'sound'),
    b1: S('b1'), b2: S('b2'), b3: S('b3'), c1: S('c1'), c2: S('c2'), cNight: cue('c2', 'night'),
    d1: S('d1'), dPurple: cue('d1', 'purple'), dOpens: cue('d1', 'opens'),
    e1: S('e1'), eInside: cue('e1', 'inside'), eOriginal: cue('e1', 'original'), e2: S('e2'), eShirt: cue('e2', 'shirt'), eBike: cue('e2', 'bike'),
    f1: S('f1'), fWalk: cue('f1', 'walk'), g1: S('g1')
  });
  T.follow = T.g1 - 0.25; T.fClick = T.g1 + 0.12;
  const ST = [0, T.a1, T.b1, T.c1, T.d1, T.e1, T.e2, T.f1];
  shot(0, XS(0), R - 50, 1.0); moveTo(0.1, XS(0), R - 50, 1.05, T.h2 + 1.2);
  for (let i = 1; i < 8; i++) whipTo(ST[i], XS(i), R - 50, 1.0);
  hold(DUR, 0.025);
  chapter(0, 'THE PORTAL TO 2002');
  [[T.hPortal, 0.02], [T.h2002, 0.04], [T.h2, 0.02], [T.aSwitch, 0.03], [T.b2, 0.02], [T.b3 + 0.3, 0.03], [T.c2, 0.03], [T.dOpens, 0.04], [T.eInside, 0.05], [T.eShirt, 0.02], [T.eBike, 0.02], [T.fWalk, 0.02], [T.fClick, 0.04]].forEach(h => hit(h[0], h[1]));
  ev(T.hPortal, 'thud'); ev(T.h2002, 'ding'); ev(T.h2, 'stamp'); ev(T.aSwitch, 'click'); ev(T.aSwitch + 0.05, 'thud'); ev(T.aSound, 'ding'); for (let i = 0; i < 17; i++) ev(T.b1 + 0.2 + i * 0.2, 'tick'); ev(T.b3 + 0.3, 'stamp');
  ev(T.c1 + 0.3, 'blink'); ev(T.c1 + 0.7, 'blink'); ev(T.c2 - 0.1, 'ding'); ev(T.dPurple - 0.3, 'scratch', 0.8); ev(T.dOpens, 'thud'); ev(T.e1, 'scratch', 1.0); ev(T.eInside, 'stamp'); ev(T.eInside + 0.1, 'ding');
  ev(T.eShirt - 0.4, 'pop'); ev(T.eBike - 0.4, 'pop'); ev(T.fWalk, 'ding'); ev(T.follow, 'thud'); ev(T.fClick, 'click'); ev(T.fClick + 0.04, 'click'); ev(T.fClick + 0.45, 'ding');

  const NPC = { skin: '#e2b48c', hair: '#3b2a20', cloth: '#2aa6a0', style: 'short', collar: '#ffd9a0', seed: 1, pants: '#3a4050' };
  const CLONE = { skin: '#8d5a3c', hair: '#17130f', cloth: '#c9772e', style: 'short', seed: 7, pants: '#22304f', expr: 'calm' };
  function bubble(g, s, col = P.white, size = 60, flip = false) { const w = wAt(s, size) + 56, h = size + 40, d = flip ? -1 : 1; g.fillStyle = col; g.strokeStyle = P.ink; g.lineWidth = 5; g.beginPath(); g.moveTo(d * (-w / 2 + 30), h / 2 - 3); g.lineTo(d * (-w / 2 + 18), h / 2 + 34); g.lineTo(d * (-w / 2 + 70), h / 2 - 3); g.closePath(); g.fill(); g.stroke(); rr(g, -w / 2, -h / 2, w, h, 22); g.fill(); g.stroke(); g.beginPath(); g.moveTo(d * (-w / 2 + 33), h / 2 - 3); g.lineTo(d * (-w / 2 + 67), h / 2 - 3); g.strokeStyle = col; g.lineWidth = 7; g.stroke(); txt(g, s, 0, capH(size) / 2, { ...HEAD, size, color: P.ink, align: 'center' }); }
  function redTag(g, s, z) { const w = wAt(s, z) + 50; g.fillStyle = P.red; rr(g, -w / 2, -z * 0.82, w, z * 1.64, 12); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 5; g.stroke(); txt(g, s, 0, capH(z) / 2, { ...HEAD, size: z, color: P.white, align: 'center' }); }
  function badge(g, kind, extra) { const th = kind === 'theory', s = th ? "PLAYERS' THEORY" : 'REALLY IN THE GAME'; g.save(); g.translate(-470, -560); const w = wAt(s, 30) + 70; g.fillStyle = th ? GOLD : GREEN; rr(g, 0, 0, w, 54, 27); g.fill(); g.strokeStyle = P.ink; g.lineWidth = 4; g.stroke(); txt(g, (th ? '? ' : '✓ ') + s, 22, 38, { ...HEAD, size: 30, color: P.ink }); g.restore(); }
  function band(g, y, lines, size, cols) { const h = lines.length * size * 1.08 + 40; g.fillStyle = 'rgba(8,10,18,0.78)'; g.fillRect(-500, y, 1000, h); lines.forEach((s, i) => glowC(g, s, y + 26 + size * 0.86 + i * size * 1.08, size, cols[i] || '#fff', 1, 920)); }
  function sky(g, t, night) { const gr = g.createLinearGradient(0, -600, 0, 300); if (night) { gr.addColorStop(0, '#070b1f'); gr.addColorStop(1, '#3a1c6e'); } else { gr.addColorStop(0, '#2b1055'); gr.addColorStop(0.55, '#d53a9d'); gr.addColorStop(1, '#ff9a5a'); } g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200);
    if (night) { const r = mulberry(5); for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + 0.7 * Math.abs(Math.sin(t * 2 + i))})`; g.beginPath(); g.arc((r() - 0.5) * 1000, -600 + r() * 700, r() * 2.2 + 0.6, 0, 7); g.fill(); } }
    else { g.save(); g.beginPath(); g.arc(0, 40, 230, 0, 7); g.clip(); const sg = g.createLinearGradient(0, -190, 0, 270); sg.addColorStop(0, '#ffe66d'); sg.addColorStop(1, '#ff5fa8'); g.fillStyle = sg; g.fillRect(-240, -200, 480, 480); g.fillStyle = '#d53a9d'; for (let i = 0; i < 6; i++) g.fillRect(-240, 70 + i * 34 + ((t * 10) % 34), 480, 6 + i * 2); g.restore(); } }
  function skyline(g, t, y, seed, col, lit) { const r = mulberry(seed); let x = -520; while (x < 520) { const w = 50 + r() * 70, h = 80 + r() * 260; g.fillStyle = col; g.fillRect(x, y - h, w, h + 400); if (lit) for (let yy = y - h + 14; yy < y - 10; yy += 26) for (let xx = x + 8; xx < x + w - 12; xx += 20) { if (r() < 0.45) { g.fillStyle = (Math.floor(t * 0.7 + xx + yy) % 9 === 0) ? PINKN : 'rgba(255,214,120,0.9)'; g.fillRect(xx, yy, 9, 12); } } x += w + 4; } }
  function road(g, t, y) { g.fillStyle = '#1b1f2a'; g.fillRect(-500, y, 1000, 700); g.fillStyle = '#4a5166'; g.fillRect(-500, y, 1000, 16); g.fillStyle = GOLD; for (let i = 0; i < 9; i++) { const x = -560 + ((i * 140 + t * 60) % 1260); g.fillRect(x, y + 190, 80, 10); } }
  function palm(g, t, s, sd, col = '#1d0f3a') { g.save(); g.scale(s, s); g.strokeStyle = col; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(14, -90, 0, -180); g.stroke(); g.translate(0, -180); g.fillStyle = col; for (let i = 0; i < 7; i++) { g.save(); g.rotate(-2.8 + i * 0.42 + Math.sin(t * 1.6 + sd + i) * 0.07); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(50, -26, 104, 8); g.quadraticCurveTo(50, 2, 0, 0); g.closePath(); g.fill(); g.restore(); } g.restore(); }
  function hud(g, t) { g.save(); g.translate(390, -470); g.fillStyle = 'rgba(8,10,18,0.7)'; g.beginPath(); g.arc(0, 0, 74, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 5; g.stroke(); g.save(); g.clip(); g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 8; g.beginPath(); g.moveTo(-80, 20); g.lineTo(80, -10); g.moveTo(-10, -80); g.lineTo(20, 80); g.stroke(); g.restore(); g.fillStyle = GREEN; g.beginPath(); g.moveTo(0, -14); g.lineTo(10, 10); g.lineTo(-10, 10); g.closePath(); g.fill(); g.fillStyle = P.red; g.beginPath(); g.arc(30 * Math.cos(t), 30 * Math.sin(t), 6, 0, 7); g.fill(); g.restore(); }
  function walker(g, s, t, o) { const ph = o.walk ? t * 7 + (o.ph || 0) : 0, sw = o.walk ? Math.sin(ph) : 0; g.save(); g.scale(s, s); g.translate(0, o.walk ? -Math.abs(Math.cos(ph)) * 12 : 0);
    for (const d of [-1, 1]) { g.save(); g.translate(d * 50, 520); g.rotate(d * sw * 0.5); g.lineCap = 'round'; g.strokeStyle = P.ink; g.lineWidth = 78; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 240); g.stroke(); g.strokeStyle = o.pants; g.lineWidth = 66; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 240); g.stroke(); g.fillStyle = '#12151d'; g.beginPath(); g.ellipse(14, 276, 56, 26, 0, 0, 7); g.fill(); g.restore(); }
    g.fillStyle = o.cloth; g.strokeStyle = P.ink; g.lineWidth = 6; rr(g, -160, 230, 320, 320, 44); g.fill(); g.stroke();
    for (const d of [-1, 1]) { g.save(); g.translate(d * 170, 250); g.rotate(-d * sw * 0.55 + (o.armUp && d === 1 ? -2.5 + Math.sin(t * 6) * 0.2 : d * 0.08)); g.lineCap = 'round'; g.strokeStyle = P.ink; g.lineWidth = 62; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 210); g.stroke(); g.strokeStyle = o.cloth; g.lineWidth = 50; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 210); g.stroke(); g.fillStyle = o.skin; g.strokeStyle = P.ink; g.lineWidth = 5; g.beginPath(); g.arc(0, 236, 30, 0, 7); g.fill(); g.stroke(); g.restore(); }
    person(g, 1, { ...o, t }); g.restore(); }
  function diamond(g, t, y) { const bob = Math.sin(t * 4) * 8; g.fillStyle = GREEN; g.strokeStyle = P.ink; g.lineWidth = 4; g.save(); g.shadowColor = GREEN; g.shadowBlur = 24; g.beginPath(); g.moveTo(0, y + bob); g.lineTo(26, y - 36 + bob); g.lineTo(0, y - 72 + bob); g.lineTo(-26, y - 36 + bob); g.closePath(); g.fill(); g.restore(); g.stroke(); }
  function glitch(g, t) { if ((t % 1.9) < 0.13) { g.fillStyle = 'rgba(0,255,255,0.32)'; g.fillRect(-500, -120 + ((t * 977) % 300), 1000, 30); g.fillStyle = 'rgba(255,0,200,0.28)'; g.fillRect(-500, 150 - ((t * 613) % 260), 1000, 20); } g.fillStyle = 'rgba(0,0,0,0.07)'; for (let y = -600; y < 600; y += 8) g.fillRect(-500, y, 1000, 3); }
  function grid(g, t, w, h) { g.fillStyle = '#020409'; g.fillRect(-w / 2, -h / 2, w, h); g.strokeStyle = GREEN; g.lineWidth = 3; g.save(); g.shadowColor = GREEN; g.shadowBlur = 10; for (let i = -6; i <= 6; i++) { g.beginPath(); g.moveTo(i * 12, 0); g.lineTo(i * w / 6, h / 2); g.moveTo(i * 12, 0); g.lineTo(i * w / 6, -h / 2); g.stroke(); } for (let i = 0; i < 7; i++) { const u = ((i / 7 + t * 0.12) % 1), yy = u * u * h / 2; g.beginPath(); g.moveTo(-w / 2, yy); g.lineTo(w / 2, yy); g.moveTo(-w / 2, -yy); g.lineTo(w / 2, -yy); g.stroke(); } g.restore(); }
  function house(g, small) { g.strokeStyle = P.ink; g.lineWidth = small ? 3 : 5; g.lineJoin = 'round'; g.fillStyle = '#f3e6c4'; g.fillRect(-210, -60, 420, 170); g.strokeRect(-210, -60, 420, 170); g.fillStyle = '#c4573a'; g.beginPath(); g.moveTo(-236, -60); g.lineTo(-170, -130); g.lineTo(170, -130); g.lineTo(236, -60); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#6e452b'; g.fillRect(-150, 10, 54, 100); g.strokeRect(-150, 10, 54, 100); g.fillStyle = '#9fd4ff'; g.fillRect(-70, 0, 70, 56); g.strokeRect(-70, 0, 70, 56); g.fillStyle = '#d8d2c2'; g.fillRect(40, -20, 140, 130); g.strokeRect(40, -20, 140, 130); }
  function ufo(g, t, s) { g.save(); g.scale(s, s); g.translate(Math.sin(t * 1.3) * 14, Math.sin(t * 2.6) * 6); const a = 0.25 + 0.2 * Math.sin(t * 8); g.fillStyle = `rgba(126,232,168,${a})`; g.beginPath(); g.moveTo(-18, 10); g.lineTo(18, 10); g.lineTo(70, 190); g.lineTo(-70, 190); g.closePath(); g.fill(); g.fillStyle = '#9fd4ff'; g.strokeStyle = P.ink; g.lineWidth = 3; g.beginPath(); g.ellipse(0, -8, 24, 20, 0, Math.PI, 0); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#c9ccd4'; g.beginPath(); g.ellipse(0, 0, 60, 16, 0, 0, 7); g.fill(); g.stroke(); for (let i = 0; i < 5; i++) { g.fillStyle = (Math.floor(t * 5) + i) % 2 ? GOLD : P.red; g.beginPath(); g.arc(-40 + i * 20, 2, 4.5, 0, 7); g.fill(); } g.restore(); }
  function giant(g, t, col, letter, name, tL, tN) { g.fillStyle = '#12082b'; g.beginPath(); g.ellipse(0, -250, 105, 125, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(-250, 420); g.bezierCurveTo(-250, -60, -120, -110, 0, -120); g.bezierCurveTo(120, -110, 250, -60, 250, 420); g.closePath(); g.fill();
    for (const d of [-1, 1]) { g.fillStyle = '#fff'; g.save(); g.shadowColor = col; g.shadowBlur = 20; g.beginPath(); g.ellipse(d * 38, -260, 16, 9, 0, 0, 7); g.fill(); g.restore(); }
    if (t >= tL) { const k = 1 + 0.25 * (1 - easeOut(ramp(t, tL, tL + 0.3))); g.save(); g.translate(0, 60); g.scale(k, k); glow(g, letter, -glowW(letter, 240) / 2, 0, 240, col, 1); g.restore(); }
    g.save(); g.translate(0, 200); g.fillStyle = '#2a2140'; g.strokeStyle = col; g.lineWidth = 5; g.save(); g.shadowColor = col; g.shadowBlur = 18 + 10 * Math.sin(t * 6); rr(g, -90, -34, 180, 68, 30); g.fill(); g.stroke(); g.restore(); g.fillStyle = col; g.beginPath(); g.arc(-50, 0, 12, 0, 7); g.arc(50 + Math.sin(t * 9) * 5, Math.cos(t * 9) * 5, 12, 0, 7); g.fill(); g.restore();
 }
  function waves(g, t, y, col, ph) { g.fillStyle = col; g.beginPath(); g.moveTo(-500, 700); for (let x = -500; x <= 500; x += 20) g.lineTo(x, y + Math.sin(x * 0.03 + t * 2 + ph) * 12); g.lineTo(500, 700); g.closePath(); g.fill(); }
  function scene(g, fn) { g.save(); rr(g, -500, -600, 1000, 1200, 26); g.clip(); fn(); g.restore(); g.strokeStyle = '#0c111b'; g.lineWidth = 10; rr(g, -500, -600, 1000, 1200, 26); g.stroke(); }

  const PL = { skin: '#c68f5e', hair: '#17130f', cloth: '#1c2230', style: 'short', seed: 1, pants: '#3d5a80' };
  const PURP = '#c44dff';
  function tagBadge(g, s, col) { g.save(); g.translate(-470, -560); const w = wAt(s, 30) + 44; g.fillStyle = col; rr(g, 0, 0, w, 54, 27); g.fill(); g.strokeStyle = P.ink; g.lineWidth = 4; g.stroke(); txt(g, s, 22, 38, { ...HEAD, size: 30, color: P.ink }); g.restore(); }
  function bolt(g, x0, y0, x1, y1, seed, col = '#e9d6ff', w = 6) { const r = mulberry(seed); g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.lineCap = 'round'; g.shadowColor = PURP; g.shadowBlur = 24; g.beginPath(); g.moveTo(x0, y0); const n = 7; for (let i = 1; i <= n; i++) { const u = i / n, j = i < n ? 1 : 0; g.lineTo(x0 + (x1 - x0) * u + (r() - 0.5) * 80 * j, y0 + (y1 - y0) * u + (r() - 0.5) * 80 * j); } g.stroke(); g.restore(); }
  function portal(g, t, rad, open) { if (open <= 0) return; const r = rad * open; g.save(); const gr = g.createRadialGradient(0, 0, r * 0.1, 0, 0, r); gr.addColorStop(0, '#ffb3f0'); gr.addColorStop(0.45, '#7a1fa8'); gr.addColorStop(1, 'rgba(40,0,70,0.9)'); g.fillStyle = gr; g.beginPath(); g.ellipse(0, 0, r * 0.82, r, 0, 0, 7); g.fill();
    for (let i = 0; i < 5; i++) { g.save(); g.rotate(t * (1.2 + i * 0.35) * (i % 2 ? 1 : -1)); g.strokeStyle = ['#ff7bf2', PURP, '#8f6bff', '#ffffff', PURP][i]; g.lineWidth = 9 - i; g.shadowColor = PURP; g.shadowBlur = 30; g.beginPath(); g.ellipse(0, 0, r * (0.84 + i * 0.03), r * (1.0 + i * 0.02), 0, 0.3 * i, Math.PI * (1.4 + 0.1 * i)); g.stroke(); g.restore(); }
    const rs = mulberry(3); for (let i = 0; i < 24; i++) { const a = rs() * 7 + t * (0.5 + rs()), d = r * (0.2 + rs() * 0.75); g.fillStyle = `rgba(255,255,255,${0.4 + 0.6 * Math.abs(Math.sin(t * 5 + i))})`; g.beginPath(); g.arc(Math.cos(a) * d * 0.82, Math.sin(a) * d, 3 + rs() * 4, 0, 7); g.fill(); }
    const sd = Math.floor(t * 9); for (let i = 0; i < 3; i++) { const a = (sd * 2.3 + i * 2.1) % 6.28; bolt(g, Math.cos(a) * r * 0.8, Math.sin(a) * r, Math.cos(a) * r * 1.9, Math.sin(a) * r * 1.7 - 60, sd * 7 + i); } g.restore(); }
  function night(g, t) { const gr = g.createLinearGradient(0, -600, 0, 400); gr.addColorStop(0, '#05060f'); gr.addColorStop(1, '#241238'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); const r = mulberry(5); for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + 0.7 * Math.abs(Math.sin(t * 2 + i))})`; g.beginPath(); g.arc((r() - 0.5) * 1000, -600 + r() * 600, r() * 2 + 0.6, 0, 7); g.fill(); } }
  function ground(g, y, col = '#15161f') { g.fillStyle = col; g.fillRect(-500, y, 1000, 800); g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(-500, y, 1000, 10); }
  function plant(g, t) { g.fillStyle = '#1c1d2b'; g.strokeStyle = '#000'; g.lineWidth = 5; for (const [x, w, h] of [[-330, 220, 360], [300, 240, 420]]) { g.beginPath(); g.moveTo(x - w / 2, 0); g.quadraticCurveTo(x - w * 0.28, -h * 0.5, x - w * 0.36, -h); g.lineTo(x + w * 0.36, -h); g.quadraticCurveTo(x + w * 0.28, -h * 0.5, x + w / 2, 0); g.closePath(); g.fill(); g.stroke(); for (let i = 0; i < 4; i++) { const ph = (t * 0.25 + i / 4) % 1; g.fillStyle = `rgba(200,200,220,${0.25 * (1 - ph)})`; g.beginPath(); g.arc(x + Math.sin(ph * 5 + i) * 30, -h - ph * 260, 50 + ph * 70, 0, 7); g.fill(); } g.fillStyle = '#1c1d2b'; } g.fillRect(-120, -260, 240, 260); g.strokeRect(-120, -260, 240, 260); g.fillStyle = GOLD; for (let i = 0; i < 6; i++) g.fillRect(-100 + (i % 3) * 70, -230 + Math.floor(i / 3) * 70, 40, 26); g.fillStyle = P.red; g.fillRect(-60, -330, 120, 60); txt(g, '2', 0, -284, { ...HEAD, size: 50, color: '#fff', align: 'center' }); }
  function retro(g, t) { const B = 40; const px = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x / B) * B, Math.round(y / B) * B, Math.round(w / B) * B, Math.round(h / B) * B); };
    for (let i = 0; i < 16; i++) px(-520, -600 + i * 60, 1040, 60, ['#3a2a8a', '#5a35a0', '#8a3fae', '#c44da8', '#f06a9a', '#ff8f8a', '#ffb07a', '#ffd27a'][Math.min(7, Math.floor(i / 2))]);
    px(120, -200, 240, 240, '#fff2a8'); px(160, -240, 160, 320, '#fff2a8');
    const bl = [[-480, 300, '#2a1c5a'], [-360, 440, '#3a2470'], [-200, 260, '#2a1c5a'], [-80, 380, '#45308a'], [80, 240, '#2a1c5a'], [240, 480, '#3a2470'], [400, 320, '#2a1c5a']]; bl.forEach(([x, h, c], i) => { px(x, 280 - h, 120, h, c); for (let yy = 280 - h + 40; yy < 240; yy += 80) for (let xx = x + 40; xx < x + 120; xx += 80) if ((xx + yy + i) % 160 === 0 || (Math.floor(t * 2) + xx + yy) % 280 === 0) px(xx, yy, 40, 40, '#ffe066'); });
    px(-520, 280, 1040, 400, '#1a1438'); for (let i = 0; i < 8; i++) px(-520 + ((i * 160 + Math.floor(t * 6) * 40) % 1120), 400, 80, 40, '#ffe066');
    px(-440, 40, 40, 240, '#0f0a26'); [[-520, 0], [-480, -40], [-440, -40], [-400, -40], [-360, 0], [-560, 40], [-320, 40]].forEach(([x, y]) => px(x, y, 40, 40, '#0f0a26'));
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 2; for (let x = -480; x < 500; x += B) { g.beginPath(); g.moveTo(x, -600); g.lineTo(x, 600); g.stroke(); } for (let y = -560; y < 600; y += B) { g.beginPath(); g.moveTo(-500, y); g.lineTo(500, y); g.stroke(); } }
  function pixelGuy(g, t) { const B = 30, c = (x, y, w, h, col) => { g.fillStyle = col; g.fillRect(x * B, y * B, w * B, h * B); }; const s = Math.floor(t * 5) % 2; c(-1, -8, 2, 2, '#d9a57e'); c(-1, -9, 2, 1, '#2a2019'); c(-2, -6, 4, 4, '#3aa0d8'); c(-3, -6, 1, 3, '#d9a57e'); c(2, -6, 1, 3, '#d9a57e'); c(-2, -2, 4, 1, '#22304f'); c(-2 + s, -1, 1, 3, '#22304f'); c(1 - s, -1, 1, 3, '#22304f'); }
  function shirt(g) { g.fillStyle = '#3aa0d8'; g.strokeStyle = P.ink; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-60, -130); g.lineTo(-170, -90); g.lineTo(-210, 10); g.lineTo(-140, 40); g.lineTo(-120, -10); g.lineTo(-120, 150); g.lineTo(120, 150); g.lineTo(120, -10); g.lineTo(140, 40); g.lineTo(210, 10); g.lineTo(170, -90); g.lineTo(60, -130); g.lineTo(0, -80); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#bfe6ff'; for (const [x, y, a] of [[-70, 20, 0.5], [60, 80, -0.6], [-40, 110, 1.2], [70, -20, 2], [-150, -30, 0.3], [150, -40, -0.3]]) { g.save(); g.translate(x, y); g.rotate(a); for (let i = 0; i < 4; i++) { g.rotate(0.5); g.beginPath(); g.ellipse(16, 0, 18, 6, 0, 0, 7); g.fill(); } g.restore(); } g.strokeStyle = P.ink; g.lineWidth = 4; g.beginPath(); g.moveTo(0, -80); g.lineTo(0, 150); g.stroke(); }
  function bike(g, t) { g.strokeStyle = P.ink; g.lineWidth = 6; for (const x of [-130, 130]) { g.fillStyle = '#12151d'; g.beginPath(); g.arc(x, 60, 62, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#c9ccd4'; g.beginPath(); g.arc(x, 60, 26, 0, 7); g.fill(); g.save(); g.translate(x, 60); g.rotate(t * 6); g.strokeStyle = '#3a4050'; g.lineWidth = 4; for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 4); g.beginPath(); g.moveTo(-26, 0); g.lineTo(26, 0); g.stroke(); } g.restore(); g.strokeStyle = P.ink; g.lineWidth = 6; } g.fillStyle = P.red; g.beginPath(); g.moveTo(-110, 20); g.lineTo(-60, -50); g.lineTo(60, -60); g.lineTo(110, -10); g.lineTo(60, 30); g.lineTo(-40, 40); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#12151d'; rr(g, -90, -70, 110, 26, 12); g.fill(); g.stroke(); g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); g.moveTo(110, -10); g.lineTo(150, -90); g.lineTo(110, -100); g.stroke(); g.beginPath(); g.moveTo(130, 60); g.lineTo(110, -10); g.stroke(); }
  function phone(g, t, fn) { g.fillStyle = '#12151d'; g.strokeStyle = '#3a4050'; g.lineWidth = 8; rr(g, -300, -420, 600, 840, 60); g.fill(); g.stroke(); g.fillStyle = '#1f2433'; rr(g, -270, -380, 540, 760, 36); g.fill(); g.save(); rr(g, -270, -380, 540, 760, 36); g.clip(); fn(); g.restore(); }

  BUILDERS.push(() => {
    K.sc = []; for (let i = 0; i < 8; i++) K.sc.push(mkCard({ key: 'sc' + i, w: 1000, h: 1200, x: XS(i), y: CY, rot: 0, kind: 'still', fill: DARK, r: 26 }));
    K.follow = mkCard({ key: 'follow', w: 960, h: 480, x: XS(7), y: CY + 250, rot: 0.004, kind: 'slam', big: true, t0: T.follow, fill: DARK, tapes: [[-422, -242, 140, 42, -0.3], [428, -240, 140, 42, 0.3, 1]] });
  });
  const SC = [
    (g, t) => { night(g, t); ground(g, 330); g.save(); g.translate(0, 330); g.scale(0.9, 0.9); plant(g, t); g.restore();
      g.save(); g.translate(120, 40); portal(g, t, 260, 1); g.restore(); const sd = Math.floor(t * 7); bolt(g, -500, -200 + (sd % 3) * 40, -150, -100, sd, '#fff', 5); bolt(g, 500, -420, 330, -120, sd + 9, '#fff', 5);
      g.save(); g.translate(-250, 60); walker(g, 0.5, t, { ...PL, expr: t >= T.h2002 ? 'wow' : 'worried', look: 1 }); g.restore();
      const k = 1 + 0.07 * (1 - easeOut(ramp(t, T.h2002, T.h2002 + 0.3))); g.save(); g.translate(0, -440); g.scale(k, k); g.translate(0, 440); band(g, -590, ['A PORTAL IN GTA 6', 'SENDS YOU TO 2002?'], 100, ['#fff', GOLD]); g.restore();
      if (t >= T.h2) popAt(g, 0, 420, t, T.h2, () => { g.rotate(-0.03); redTag(g, 'A PLAYER JUST FOUND IT', 60); }, { spin: 0.1 }); },
    (g, t) => { night(g, t); ground(g, 380);
      g.save(); g.translate(-220, 380); g.strokeStyle = '#8a8fa0'; g.lineWidth = 8; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-90, 0); g.lineTo(0, -700); g.lineTo(90, 0); g.stroke(); g.lineWidth = 5; for (let i = 0; i < 7; i++) { const y = -i * 95, w = 90 * (1 - i / 7.4); g.beginPath(); g.moveTo(-w, y); g.lineTo(w * 0.86, y - 95); g.moveTo(w, y); g.lineTo(-w * 0.86, y - 95); g.stroke(); }
      const on = t >= T.aSwitch; g.fillStyle = (Math.floor(t * 3) % 2) ? P.red : '#5a1f1f'; g.save(); g.shadowColor = P.red; g.shadowBlur = 30; g.beginPath(); g.arc(0, -712, 16, 0, 7); g.fill(); g.restore();
      if (on) for (let i = 0; i < 3; i++) { const ph = ((t - T.aSwitch) * 0.9 + i / 3) % 1; g.strokeStyle = `rgba(255,198,77,${1 - ph})`; g.lineWidth = 8; g.beginPath(); g.arc(0, -700, 40 + ph * 260, -0.9, 0.9); g.stroke(); g.beginPath(); g.arc(0, -700, 40 + ph * 260, Math.PI - 0.9, Math.PI + 0.9); g.stroke(); } g.restore();
      g.save(); g.translate(230, 60); g.fillStyle = '#2a2d3a'; g.strokeStyle = P.ink; g.lineWidth = 6; rr(g, -150, -210, 300, 420, 20); g.fill(); g.stroke(); g.fillStyle = '#12151d'; rr(g, -30, -130, 60, 260, 30); g.fill(); const u = easeOutBack(ramp(t, T.aSwitch - 0.15, T.aSwitch + 0.15)), ly = 90 - u * 180; g.strokeStyle = '#c9ccd4'; g.lineWidth = 22; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, ly); g.stroke(); g.fillStyle = on ? GREEN : P.red; g.save(); g.shadowColor = g.fillStyle; g.shadowBlur = 30; g.beginPath(); g.arc(0, ly, 36, 0, 7); g.fill(); g.restore(); g.stroke(); txt(g, on ? 'ON' : 'OFF', 0, 190, { ...HEAD, size: 50, color: on ? GREEN : P.red, align: 'center' }); g.restore();
      if (t >= T.aSound) for (let i = 0; i < 5; i++) { const ph = ((t - T.aSound) * 0.5 + i / 5) % 1; g.save(); g.globalAlpha *= 1 - ph; txt(g, i % 2 ? '♪' : '♫', 60 + i * 80 + Math.sin(ph * 6 + i) * 20, -100 - ph * 300, { ...HEAD, size: 90, color: GOLD, align: 'center' }); g.restore(); }
      band(g, -520, ['A SWITCH', 'IN A RADIO TOWER'], 96, ['#fff', GOLD]); tagBadge(g, 'STEP 1', GREEN); },
    (g, t) => { g.fillStyle = '#101826'; g.fillRect(-500, -600, 1000, 1200); g.strokeStyle = 'rgba(95,224,255,0.25)'; g.lineWidth = 10; for (let i = -4; i <= 4; i++) { g.beginPath(); g.moveTo(i * 130, -600); g.lineTo(i * 130 + 80, 600); g.stroke(); g.beginPath(); g.moveTo(-500, i * 120); g.lineTo(500, i * 120 - 60); g.stroke(); }
      const code = 'LIFEISPASSINGMEBY', r = mulberry(19), n = Math.floor(code.length * ramp(t, T.b1 + 0.2, T.b2 + 0.9));
      for (let i = 0; i < code.length; i++) { const x = -410 + r() * 820, y = -230 + r() * 480; if (i < n) { const u = easeOutBack(ramp(t, T.b1 + 0.2 + (T.b2 + 0.7 - T.b1) * i / code.length, T.b1 + 0.45 + (T.b2 + 0.7 - T.b1) * i / code.length)); g.save(); g.translate(x, y); g.scale(u, u); g.fillStyle = '#2a2d3a'; g.strokeStyle = GOLD; g.lineWidth = 4; g.save(); g.shadowColor = GOLD; g.shadowBlur = 20; g.fillRect(-34, -34, 68, 68); g.strokeRect(-34, -34, 68, 68); g.restore(); txt(g, code[i], 0, 20, { ...HEAD, size: 54, color: GOLD, align: 'center' }); g.restore(); } else { g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(x - 24, y - 24, 48, 48); } }
      g.fillStyle = 'rgba(8,10,18,0.86)'; g.fillRect(-500, 270, 1000, 190); const full = 'LIFE IS PASSING ME BY', m = Math.floor(full.length * ramp(t, T.b2 - 0.1, T.b2 + 1.3)); glow(g, full.slice(0, m), -glowW(full, 88) / 2, 395, 88, GREEN, 1);
      band(g, -520, ['SIGNS ON THE MAP', 'SPELL A CODE'], 96, ['#fff', GOLD]); if (t >= T.b3) popAt(g, 150, 190, t, T.b3 + 0.3, () => { g.rotate(-0.05); redTag(g, 'A CHEAT CODE FROM 2002', 52); }, { spin: 0.12 }); tagBadge(g, 'STEP 2', GREEN); },
    (g, t) => { night(g, t); g.save(); g.translate(0, 20); g.rotate(-0.03 + Math.sin(t * 2) * 0.01); phone(g, t, () => { g.fillStyle = '#2a3145'; g.fillRect(-270, -380, 540, 110); txt(g, 'UNKNOWN', 0, -310, { ...HEAD, size: 46, color: '#fff', align: 'center' });
        if (t < T.c2 - 0.1) { g.fillStyle = '#3a4259'; rr(g, -230, -200, 190, 90, 40); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = `rgba(255,255,255,${0.4 + 0.6 * Math.abs(Math.sin(t * 6 - i))})`; g.beginPath(); g.arc(-180 + i * 46, -155, 13, 0, 7); g.fill(); } }
        else popAt(g, -10, -90, t, T.c2 - 0.1, () => { g.fillStyle = GREEN; rr(g, -220, -150, 460, 300, 40); g.fill(); g.strokeStyle = P.ink; g.lineWidth = 5; g.stroke(); txt(g, 'COME TO', -180, -70, { ...HEAD, size: 70, color: P.ink }); txt(g, 'REACTOR 2', -180, 20, { ...HEAD, size: 86, color: P.ink }); txt(g, '7 PM TO 6 AM', -180, 100, { ...HEAD, size: 60, color: '#12351f' }); }, { spin: 0.06 });
        g.fillStyle = 'rgba(255,255,255,0.1)'; rr(g, -230, 250, 460, 80, 40); g.fill(); }); g.restore();
      if (t >= T.cNight - 0.2) popAt(g, 330, -330, t, T.cNight - 0.2, () => { g.fillStyle = '#fff2a8'; g.save(); g.shadowColor = '#fff2a8'; g.shadowBlur = 40; g.beginPath(); g.arc(0, 0, 70, 0, 7); g.fill(); g.restore(); g.fillStyle = '#0b0c18'; g.beginPath(); g.arc(28, -16, 60, 0, 7); g.fill(); }, { spin: 0.2 });
      band(g, -560, ['A TEXT ARRIVES'], 96, ['#fff']); tagBadge(g, 'STEP 3', GREEN); },
    (g, t) => { night(g, t); ground(g, 330); g.save(); g.translate(0, 330); plant(g, t); g.restore();
      const op = easeOutBack(ramp(t, T.dPurple - 0.3, T.dOpens + 0.3)); g.save(); g.translate(0, 80); portal(g, t, 250, op); g.restore(); if (op > 0.2) { const sd = Math.floor(t * 8); bolt(g, -500, -300, -200, -40, sd, '#fff', 5); bolt(g, 500, -360, 220, -60, sd + 5, '#fff', 5); }
      g.save(); g.translate(-330, 130); walker(g, 0.36, t, { ...PL, expr: op > 0.5 ? 'wow' : 'calm', look: 1 }); g.restore();
      band(g, -520, ['AT THE POWER STATION', 'A PORTAL OPENS'], 92, ['#fff', PURP]); tagBadge(g, 'STEP 4', GREEN); },
    (g, t) => { const u = easeOut(ramp(t, T.e1, T.eInside + 0.3)), sx = -500 + 1000 * u; retro(g, t); g.save(); g.translate(120, 250); pixelGuy(g, t); g.restore();
      g.save(); g.beginPath(); g.rect(sx, -600, 1000, 1200); g.clip(); night(g, t); ground(g, 330); g.save(); g.translate(0, 330); plant(g, t); g.restore(); g.save(); g.translate(-100, 20); walker(g, 0.44, t, { ...PL, expr: 'wow', look: -1, walk: true }); g.restore(); g.restore();
      if (u < 1) { g.save(); g.translate(sx, 0); g.strokeStyle = '#fff'; g.lineWidth = 10; g.shadowColor = PURP; g.shadowBlur = 50; g.beginPath(); g.moveTo(0, -600); g.lineTo(0, 600); g.stroke(); g.restore(); const sd = Math.floor(t * 9); bolt(g, sx, -300, sx + 160, -100, sd); bolt(g, sx, 100, sx - 160, 260, sd + 3); }
      const k = 1 + 0.3 * (1 - easeOut(ramp(t, T.eInside, T.eInside + 0.3))); if (t >= T.eInside - 0.2) { g.save(); g.translate(-200, -250); g.scale(k, k); g.fillStyle = 'rgba(8,10,18,0.8)'; g.fillRect(-250, -130, 500, 230); glow(g, '2002', -glowW('2002', 190) / 2, 60, 190, '#ffe066', 1); g.restore(); }
      if (t >= T.eOriginal) popAt(g, 0, 400, t, T.eOriginal, () => { g.rotate(-0.03); redTag(g, 'THE ORIGINAL VICE CITY', 60); }, { spin: 0.1 }); tagBadge(g, 'THE OTHER SIDE', PURP); },
    (g, t) => { const gr = g.createLinearGradient(0, -600, 0, 600); gr.addColorStop(0, '#3a2a8a'); gr.addColorStop(1, '#f06a9a'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); for (let i = 0; i < 12; i++) { g.save(); g.rotate(i * Math.PI / 6 + t * 0.2); g.fillStyle = 'rgba(255,255,255,0.06)'; g.beginPath(); g.moveTo(0, 0); g.lineTo(-90, -1000); g.lineTo(90, -1000); g.closePath(); g.fill(); g.restore(); }
      if (t >= T.eShirt - 0.4) popAt(g, -230, -30 + Math.sin(t * 3) * 10, t, T.eShirt - 0.4, () => { g.rotate(-0.08); g.scale(1.25, 1.25); shirt(g); }, { spin: 0.15 });
      if (t >= T.eBike - 0.4) popAt(g, 240, 40 + Math.sin(t * 3 + 1) * 10, t, T.eBike - 0.4, () => { g.rotate(0.05); g.scale(1.15, 1.15); bike(g, t); }, { spin: 0.15 });
      if (t >= T.eShirt - 0.2) labelStrip(g, 'HIS SHIRT', -400, 200, { size: 52, bg: GOLD, color: P.ink, family: F_HEAD, weight: 400, py: 12, px: 16, dy: 0.4 }); if (t >= T.eBike - 0.2) labelStrip(g, 'HIS BIKE', 110, 200, { size: 52, bg: GOLD, color: P.ink, family: F_HEAD, weight: 400, py: 12, px: 16, dy: 0.4 });
      band(g, -520, ['YOU LEAVE WITH', "TOMMY VERCETTI'S..."], 92, ['#fff', GOLD]); tagBadge(g, 'REWARDS', GOLD); mono(g, 'drawings, not game images', 0, 330, 22, { color: '#fff', alpha: 0.8, align: 'center' }); },
    (g, t) => { night(g, t); ground(g, 330); g.save(); g.translate(0, -130); portal(g, t, 210, 1); g.restore(); g.save(); g.translate(0, 290); person(g, 0.95, { ...PL, t, expr: 'smirk' }); g.restore(); band(g, -560, ['WOULD YOU', 'WALK IN?'], 110, ['#fff', GOLD]); }
  ];
  function stFollow(g, t) {
    showCard(g, K.follow, t, () => {
      const press = ramp(t, T.fClick, T.fClick + 0.07) - ramp(t, T.fClick + 0.09, T.fClick + 0.22), k = 1 - 0.1 * press, on = t >= T.fClick + 0.1;
      g.save(); g.translate(110, -95); const ru = ramp(t, T.fClick, T.fClick + 0.5); if (ru > 0 && ru < 1) { g.strokeStyle = `rgba(255,198,77,${1 - ru})`; g.lineWidth = 10; rr(g, -260 - ru * 50, -90 - ru * 50, 520 + ru * 100, 180 + ru * 100, 50); g.stroke(); }
      g.scale(k, k); g.save(); g.shadowColor = GOLD; g.shadowBlur = 30 + 20 * Math.sin(t * 6); g.fillStyle = on ? GREEN : GOLD; rr(g, -260, -90, 520, 180, 40); g.fill(); g.restore(); g.strokeStyle = P.ink; g.lineWidth = 6; rr(g, -260, -90, 520, 180, 40); g.stroke(); const s = on ? 'FOLLOWING' : 'FOLLOW', z = Math.min(130, 130 * (on ? 380 : 440) / wAt(s, 130)); txt(g, s, on ? -24 : 0, capH(z) / 2, { ...HEAD, size: z, color: P.ink, align: 'center' });
      if (on) { g.strokeStyle = P.ink; g.lineWidth = 12; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(186, 0); g.lineTo(204, 22); g.lineTo(238, -26); g.stroke(); } g.restore();
      const b = t < T.fClick ? Math.abs(Math.sin(t * 7)) * 34 : 0; g.save(); g.translate(-185 - b, -95); g.fillStyle = P.red; g.strokeStyle = '#ffffff'; g.lineWidth = 7; g.lineJoin = 'round'; g.beginPath(); g.moveTo(0, 0); g.lineTo(-90, -74); g.lineTo(-90, -30); g.lineTo(-240, -30); g.lineTo(-240, 30); g.lineTo(-90, 30); g.lineTo(-90, 74); g.closePath(); g.fill(); g.stroke(); g.restore();
      mono(g, 'INSTAGRAM  ·  YOUTUBE  ·  FACEBOOK', 0, 58, 30, { color: PALE, alpha: 0.98, align: 'center', track: 3 });
      const kk = 1 + 0.06 * Math.sin((t - T.fClick) * 5) * ramp(t, T.fClick + 0.3, T.fClick + 0.5); g.save(); g.translate(0, 158); g.scale(kk, kk); glowC(g, '@onceyouwonder', 0, 124, GOLD, 1, 840); g.restore();
    });
  }
  for (let i = 0; i < 8; i++) station({ id: 'S' + i, from: i ? ST[i] - 0.5 : 0, box: [XS(i) - 640, R - 760, XS(i) + 640, R + 800], draw: (g, t) => { showCard(g, K.sc[i], t, () => scene(g, () => SC[i](g, t))); if (i === 7) stFollow(g, t); } });
})();
