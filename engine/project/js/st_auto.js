'use strict';
/* Generic film renderer: draws any story written by the brain (data/story.js). Navy desk, dark cards with glowing numbers, drawn people with faces. */
/* One look per kind of video, so the feed does not look like one series:
   WHAT IF? = navy desk and gold, SUCCESS STORY = warm brown desk and green, THIS WEEK = charcoal desk and red with the date in the chip. */
const LOOKS = {
  'WHAT IF?':      { mat: '#18213a', grid: '200,220,255', main: '#ffc64d', second: '#63f5a2', third: '#ff8a3d', grade: null },
  'SUCCESS STORY': { mat: '#2b1d12', grid: '255,225,190', main: '#5cf2a0', second: '#ffd98a', third: '#ff9d5c', grade: ['rgba(255,170,80,0.16)', 'soft-light'] },
  'THIS WEEK':     { mat: '#15181d', grid: '225,235,255', main: '#ff5468', second: '#7fd4ff', third: '#ffd23f', grade: ['rgba(90,170,255,0.15)', 'soft-light'] }
};
const LOOK = LOOKS[SERIES] || LOOKS['WHAT IF?'];
P.mat = LOOK.mat; P.grid = `rgba(${LOOK.grid},0.06)`; P.gridBold = `rgba(${LOOK.grid},0.13)`; P.amber = LOOK.main;
const GREEN = LOOK.second, GOLD = LOOK.main, STEEL = LOOK.third, DARK = '#0c111b', PALE = '#cfd8ea';
{ const _chip = drawChip; drawChip = function (g, t) { if (LOOK.grade) { g.save(); g.globalCompositeOperation = LOOK.grade[1]; g.fillStyle = LOOK.grade[0]; g.fillRect(0, 0, W, H); g.restore(); } _chip(g, t); }; }
function glow(g, s, x, y, size, col, a = 1) { if (a <= 0) return; g.save(); g.font = `400 ${size}px ${F_HEAD}`; g.textBaseline = 'alphabetic'; g.globalAlpha *= a; g.fillStyle = col; g.shadowColor = col; g.shadowBlur = size * 0.4; g.fillText(s, x, y); g.shadowBlur = size * 0.1; g.fillText(s, x, y); g.restore(); }
function glowW(s, size) { const m = MX(); m.font = `400 ${size}px ${F_HEAD}`; return m.measureText(s).width; }
function glowC(g, s, y, size, col, a, maxW) { let z = size; if (maxW) z = size * Math.min(1, maxW / glowW(s, size)); glow(g, s, -glowW(s, z) / 2, y, z, col, a); }

drawCaptions = function (g, t) {
  const c = TM.captions.find(c => t >= c.start && t < c.end); if (!c) return;
  const size = 60, lh = 78, font = `800 ${size}px ${F_UI}`; g.save(); g.font = font; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
  const sp = g.measureText(' ').width, n = c.lines.length, top = 1295 - n * lh / 2, a = ramp(t, c.start, c.start + 0.06); g.globalAlpha = a;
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

  /* ---------- generic renderer: draws a whole film from window.STORY (written by the brain) ---------- */
  const STORY = window.STORY, SCN = STORY.scenes, NS = SCN.length;
  const EMO = "'Noto Color Emoji','Apple Color Emoji','Segoe UI Emoji',sans-serif";
  function emo(g, s, x, y, size, a = 1) { if (!s) return; g.save(); g.globalAlpha *= a; g.font = `${size}px ${EMO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#000'; g.fillText(s, x, y); g.restore(); }
  const DEFCAST = [{ skin: '#e2b48c', hair: '#2a2019', cloth: '#c9772e', style: 'long' }, { skin: '#8d5a3c', hair: '#17130f', cloth: '#3f7a66', style: 'short' }, { skin: '#f3d1b0', hair: '#b5532a', cloth: '#2f3b57', style: 'short' }];
  const CAST = {}; Object.keys(STORY.cast || {}).forEach((k, i) => CAST[k] = { ...DEFCAST[i % 3], ...STORY.cast[k], seed: i + 1, pants: ['#3a4050', '#22304f', '#3d5a80'][i % 3] });
  const who = k => CAST[k] || { ...DEFCAST[0], seed: 1, pants: '#3a4050' };
  const EXPR = { calm: 1, smirk: 1, stern: 1, worried: 1, wow: 1, happy: 1 }, ex = e => EXPR[e] ? e : 'calm';
  const ids = i => SCN[i].ids, t0s = SCN.map((s, i) => S(s.ids[0])), t1s = SCN.map((s, i) => i + 1 < NS ? S(SCN[i + 1].ids[0]) : DUR);
  function findCue(i, word, fb) { if (word) for (const id of ids(i)) { try { return cue(id, String(word)); } catch (e) { } } return fb; }
  SCN.forEach((s, i) => { T['sc' + i] = t0s[i]; });
  const LASTID = SCN[NS - 1].ids[SCN[NS - 1].ids.length - 1]; T.g1 = S(LASTID); T.follow = T.g1 - 0.25; T.fClick = T.g1 + 0.12; T.lastScene = t0s[NS - 1];
  shot(0, XS(0), R - 50, 1.0); if (NS > 1) moveTo(0.1, XS(0), R - 50, 1.05, Math.max(0.6, t1s[0] - 0.9));
  for (let i = 1; i < NS; i++) whipTo(t0s[i], XS(i), R - 50, 1.0);
  hold(DUR, 0.025); chapter(0, String(STORY.title || '').toUpperCase().slice(0, 26));
  /* per-scene cue times */
  const Q = SCN.map((s, i) => { const a = t0s[i], b = t1s[i], q = {}; q.tag = s.tag ? findCue(i, s.tag.cue, a + (b - a) * 0.6) : null;
    if (s.layout === 'number') q.num = Math.min(findCue(i, s.number.cue, a + 0.5), a + 1.1);
    if (s.layout === 'list') q.items = s.list.items.map((it, k) => findCue(i, it.cue, a + 0.4 + k * (b - a - 0.8) / s.list.items.length));
    if (s.layout === 'versus') { q.a = findCue(i, s.versus.a.cue, a + 0.4); q.b = findCue(i, s.versus.b.cue, a + (b - a) * 0.5); if (q.a > q.b) { const x = q.a; q.a = q.b; q.b = x; } if (q.b - q.a < 0.5) q.a = Math.max(a + 0.25, q.b - 0.9); q.a = Math.min(q.a, a + 1.2); q.b = Math.min(q.b, Math.max(q.a + 0.9, a + 2.6)); }
    if (s.layout === 'talk') { q.l = a + 0.35; q.r = s.ids.length > 1 ? S(s.ids[1]) + 0.2 : a + (b - a) * 0.5; }
    if (s.layout === 'hero') q.hero = findCue(i, s.hero.cue, a + (b - a) * 0.45);
    if (s.layout === 'act') q.act = Math.max(a + 0.9, findCue(i, s.act.cue, a + (b - a) * 0.6));
    return q; });
  Q.forEach((q, i) => { const s = SCN[i]; if (q.tag != null) { hit(q.tag, 0.03); ev(q.tag, 'stamp'); }
    if (q.num != null) { hit(q.num, 0.03); ev(q.num, 'roll', 1.0); ev(q.num + 1.0, 'ding'); }
    if (q.items) q.items.forEach(tt => { hit(tt, 0.016); ev(tt, 'pop'); });
    if (q.a != null) { ev(q.a, 'roll', 0.8); ev(q.b, 'roll', 0.8); hit(q.b + 0.8, 0.03); ev(q.b + 0.8, 'ding'); ev(q.b + 0.82, 'stamp'); }
    if (q.l != null) { ev(q.l, 'pop'); ev(q.r, 'pop'); hit(q.r, 0.02); }
    if (q.hero != null) { hit(q.hero, 0.03); ev(q.hero, 'ding'); }
    if (q.act != null) { hit(q.act, 0.03); ev(q.act, s.act.reveal ? 'ding' : 'pop'); if (s.act.thingDo === 'fall') { hit(t0s[i] + 0.6, 0.04); ev(t0s[i] + 0.6, 'thud'); } } });
  ev(T.follow, 'thud'); ev(T.fClick, 'click'); ev(T.fClick + 0.04, 'click'); ev(T.fClick + 0.45, 'ding'); hit(T.fClick, 0.04);

  function bgDraw(g, t, k, seed) {
    if (k === 'city' || k === 'sunset') { sky(g, t); skyline(g, t, 300, 3 + seed, '#1d0f3a', true); g.save(); g.translate(-420, 310); palm(g, t, 1.9, 0); g.restore(); g.save(); g.translate(430, 310); palm(g, t, 1.6, 2); g.restore(); road(g, t, 300); }
    else if (k === 'night') { sky(g, t, true); skyline(g, t, 330, 20 + seed, '#12082b', true); road(g, t, 330); }
    else if (k === 'space') { sky(g, t, true); const gr = g.createRadialGradient(-260, 520, 40, -260, 520, 520); gr.addColorStop(0, '#3a6fd8'); gr.addColorStop(1, '#0b1a4a'); g.fillStyle = gr; g.beginPath(); g.arc(-260, 620, 480, 0, 7); g.fill(); g.strokeStyle = 'rgba(159,212,255,0.5)'; g.lineWidth = 6; g.stroke(); }
    else if (k === 'sea') { sky(g, t); waves(g, t, 170, '#3aa0d8', 0); waves(g, t, 260, '#1f6fa3', 2); }
    else if (k === 'underwater') { const gr = g.createLinearGradient(0, -600, 0, 600); gr.addColorStop(0, '#2aa7d8'); gr.addColorStop(0.55, '#0f5f9c'); gr.addColorStop(1, '#06264f'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); for (let i = 0; i < 5; i++) { g.save(); g.translate(-380 + i * 190 + Math.sin(t * 0.5 + i) * 30, -600); g.rotate(0.22 + 0.05 * Math.sin(t * 0.7 + i)); g.fillStyle = 'rgba(255,255,255,0.07)'; g.beginPath(); g.moveTo(-30, 0); g.lineTo(30, 0); g.lineTo(130, 1100); g.lineTo(-130, 1100); g.closePath(); g.fill(); g.restore(); } g.fillStyle = '#c9a56a'; g.beginPath(); g.moveTo(-500, 700); for (let x = -500; x <= 500; x += 50) g.lineTo(x, 345 + Math.sin(x * 0.012 + seed) * 16); g.lineTo(500, 700); g.closePath(); g.fill(); for (let i = 0; i < 7; i++) { const x = -450 + i * 150 + (seed * 37 % 60); g.strokeStyle = i % 2 ? '#2f9d63' : '#1f7a4c'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, 360); g.bezierCurveTo(x + Math.sin(t * 1.4 + i) * 40, 290, x - Math.sin(t * 1.4 + i) * 40, 230, x + Math.sin(t * 1.4 + i) * 46, 170 - (i % 3) * 30); g.stroke(); } }
    else if (k === 'desert') { const gr = g.createLinearGradient(0, -600, 0, 400); gr.addColorStop(0, '#ff9a4d'); gr.addColorStop(1, '#ffd98a'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); g.fillStyle = '#fff3c4'; g.save(); g.shadowColor = '#fff3c4'; g.shadowBlur = 60; g.beginPath(); g.arc(250, -150, 90, 0, 7); g.fill(); g.restore(); g.fillStyle = '#e0a85a'; g.beginPath(); g.moveTo(-500, 700); g.lineTo(-500, 240); g.bezierCurveTo(-300, 130, -100, 300, 100, 230); g.bezierCurveTo(260, 170, 400, 250, 500, 210); g.lineTo(500, 700); g.closePath(); g.fill(); g.fillStyle = '#c98b40'; g.fillRect(-500, 330, 1000, 400); }
    else if (k === 'lab') { const gr = g.createRadialGradient(0, -200, 60, 0, -200, 900); gr.addColorStop(0, '#23395a'); gr.addColorStop(1, '#070b16'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); g.strokeStyle = 'rgba(95,224,255,0.14)'; g.lineWidth = 3; for (let i = -6; i <= 6; i++) { g.beginPath(); g.moveTo(i * 90, -600); g.lineTo(i * 90, 600); g.moveTo(-500, i * 100); g.lineTo(500, i * 100); g.stroke(); } g.fillStyle = '#101826'; g.fillRect(-500, 360, 1000, 300); }
    else if (k === 'body') { const gr = g.createRadialGradient(0, 0, 80, 0, 0, 900); gr.addColorStop(0, '#ff8fa8'); gr.addColorStop(1, '#7a1f45'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); const r = mulberry(11 + seed); for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * 1000, y = (r() - 0.5) * 1200, s = 20 + r() * 50; g.fillStyle = `rgba(255,220,230,${0.08 + r() * 0.12})`; g.beginPath(); g.arc(x + Math.sin(t * 0.8 + i) * 16, y + Math.cos(t * 0.6 + i) * 16, s, 0, 7); g.fill(); } }
    else if (k === 'map') { g.fillStyle = '#101826'; g.fillRect(-500, -600, 1000, 1200); g.strokeStyle = 'rgba(95,224,255,0.25)'; g.lineWidth = 10; for (let i = -4; i <= 4; i++) { g.beginPath(); g.moveTo(i * 130, -600); g.lineTo(i * 130 + 80, 600); g.stroke(); g.beginPath(); g.moveTo(-500, i * 120); g.lineTo(500, i * 120 - 60); g.stroke(); } }
    else if (k === 'room') { g.fillStyle = '#2a2140'; g.fillRect(-500, -600, 1000, 1200); g.fillStyle = '#4a3a6a'; g.fillRect(-500, 330, 1000, 400); g.fillStyle = 'rgba(255,214,120,0.10)'; g.beginPath(); g.moveTo(-60, -600); g.lineTo(60, -600); g.lineTo(420, 600); g.lineTo(-420, 600); g.closePath(); g.fill(); }
    else { const gr = g.createLinearGradient(0, -600, 0, 600); gr.addColorStop(0, '#3a2a8a'); gr.addColorStop(1, '#f06a9a'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); for (let i = 0; i < 12; i++) { g.save(); g.rotate(i * Math.PI / 6 + t * 0.2); g.fillStyle = 'rgba(255,255,255,0.06)'; g.beginPath(); g.moveTo(0, 0); g.lineTo(-90, -1000); g.lineTo(90, -1000); g.closePath(); g.fill(); g.restore(); } }
  }
  /* ---------- motion kit: entrances ease out fast, words rise from a mask, something changes every 2 to 4 seconds ---------- */
  const expo = u => { u = clamp(u); return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u); };
  const MID = SCN.map((s, i) => (t1s[i] - t0s[i] > 4.2 ? t0s[i] + (t1s[i] - t0s[i]) * 0.55 : null));
  MID.forEach(m => { if (m != null) { hit(m, 0.025); ev(m, 'tick'); } });
  function tagB(g, s) { if (!s) return; const real = /REAL|TRUE|FACT|CONFIRM/i.test(s), col = real ? GREEN : GOLD; g.save(); g.translate(-470, -560); const w = wAt(s, 30) + 44; g.fillStyle = col; rr(g, 0, 0, w, 54, 27); g.fill(); g.strokeStyle = P.ink; g.lineWidth = 4; g.stroke(); txt(g, s, 22, 38, { ...HEAD, size: 30, color: P.ink }); g.restore(); }
  function chip(g, s, e, size = 58, n = 0) { const w = wAt(s, size) + (e ? 150 : 60); g.save(); g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 24; g.shadowOffsetY = 10; g.fillStyle = GOLD; rr(g, -w / 2, -size * 0.85, w, size * 1.7, 18); g.fill(); g.restore(); g.strokeStyle = P.ink; g.lineWidth = 5; rr(g, -w / 2, -size * 0.85, w, size * 1.7, 18); g.stroke(); if (e) emo(g, e, -w / 2 + 62, 2, size * 1.05); txt(g, s, (e ? 44 : 0), capH(size) / 2, { ...HEAD, size, color: P.ink, align: 'center' }); if (n) { g.fillStyle = P.red; g.beginPath(); g.arc(-w / 2, -size * 0.85, 30, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 4; g.stroke(); txt(g, String(n), -w / 2, -size * 0.85 + 14, { ...HEAD, size: 38, color: '#fff', align: 'center' }); } }
  function fmt(v, d) { return Number(v).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
  function bust(g, t, k, expr, x, y, s, look) { g.save(); g.translate(x, y); person(g, s, { ...who(k), t, expr: ex(expr), look: look || 0 }); g.restore(); }
  function star(g, x, y, r, col, rot = 0) { g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = col; g.shadowColor = col; g.shadowBlur = 18; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, d = i % 2 ? r * 0.36 : r; g.lineTo(Math.cos(a) * d, Math.sin(a) * d); } g.closePath(); g.fill(); g.restore(); }
  function burst(g, t, t0, x, y, n, seed) { const u = ramp(t, t0, t0 + 0.9); if (u <= 0 || u >= 1) return; const r = mulberry(seed + 5), cols = [GOLD, GREEN, '#ff5fa8', '#5fe0ff', '#fff']; for (let i = 0; i < n; i++) { const a = r() * 6.283, d = (140 + r() * 330) * easeOut(u), sz = 10 + r() * 14; g.save(); g.globalAlpha *= 1 - u * u; g.translate(x + Math.cos(a) * d, y + Math.sin(a) * d + 220 * u * u); g.rotate(a + u * 9 * (r() - 0.5)); g.fillStyle = cols[i % 5]; g.fillRect(-sz / 2, -sz / 4, sz, sz / 2); g.restore(); } }
  function ring(g, t, t0, x, y, col, r0 = 60, r1 = 420) { const u = ramp(t, t0, t0 + 0.6); if (u <= 0 || u >= 1) return; g.save(); g.globalAlpha *= 1 - u; g.strokeStyle = col; g.lineWidth = 14 * (1 - u) + 3; g.beginPath(); g.arc(x, y, r0 + (r1 - r0) * easeOut(u), 0, 7); g.stroke(); g.restore(); }
  function dust(g, t, seed) { const r = mulberry(seed + 91); for (let i = 0; i < 22; i++) { const x = (r() - 0.5) * 1000, sp = 0.4 + r(), y = 600 - ((t * 46 * sp + r() * 1200) % 1200), s = 2 + r() * 4; g.fillStyle = `rgba(255,255,255,${0.10 + 0.22 * r()})`; g.beginPath(); g.arc(x + Math.sin(t * sp + i) * 14, y, s, 0, 7); g.fill(); } }
  function vignette(g) { const gr = g.createRadialGradient(0, -40, 380, 0, -40, 900); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,0.5)'); g.fillStyle = gr; g.fillRect(-500, -600, 1000, 1200); }
  function rays(g, t, x, y, col, a) { g.save(); g.translate(x, y); g.rotate(t * 0.35); for (let i = 0; i < 12; i++) { g.rotate(Math.PI / 6); g.fillStyle = col; g.globalAlpha = a * (i % 2 ? 1 : 0.5); g.beginPath(); g.moveTo(0, 0); g.lineTo(-70, -620); g.lineTo(70, -620); g.closePath(); g.fill(); } g.restore(); }
  function hop(t, tq, h = 60, d = 0.45) { const u = (t - tq) / d; return u > 0 && u < 1 ? -h * Math.sin(Math.PI * u) : 0; }
  function kband(g, t, t0, lines, first) {
    const size = 100, y = lines.length > 1 ? -590 : -560, h = lines.length * size * 1.08 + 40, drop = first ? 1 : expo(ramp(t, t0 - 0.05, t0 + 0.32));
    g.save(); g.translate(0, -(1 - drop) * (h + 80)); g.fillStyle = 'rgba(8,10,18,0.8)'; g.fillRect(-500, y, 1000, h); g.fillStyle = GOLD; g.fillRect(-500, y + h - 6, 1000 * (first ? 1 : expo(ramp(t, t0 + 0.2, t0 + 0.8))), 6);
    lines.forEach((s, li) => { const z = size * Math.min(1, 920 / glowW(s, size)), words = s.split(' '), sp = glowW('a a', z) - 2 * glowW('a', z), by = y + 26 + size * 0.86 + li * size * 1.08; let x = -glowW(s, z) / 2;
      words.forEach((wd, wi) => { const tw = t0 + 0.14 + li * 0.12 + wi * 0.06, u = first ? 1 : expo(ramp(t, tw, tw + 0.5)); if (u > 0) { g.save(); g.beginPath(); g.rect(-500, by - z * 0.98, 1000, z * 1.22); g.clip(); glow(g, wd, x, by + (1 - u) * z * 1.15, z, li ? GOLD : '#fff', 1); g.restore(); } x += glowW(wd, z) + sp; }); });
    g.restore();
  }
  function riseLine(g, t, t0, s, y, size, col, maxW) { const z = size * Math.min(1, maxW / glowW(s, size)), words = s.split(' '), sp = glowW('a a', z) - 2 * glowW('a', z); let x = -glowW(s, z) / 2; words.forEach((wd, wi) => { const u = expo(ramp(t, t0 + wi * 0.07, t0 + wi * 0.07 + 0.45)); if (u > 0) { g.save(); g.beginPath(); g.rect(-500, y - z * 0.98, 1000, z * 1.22); g.clip(); glow(g, wd, x, y + (1 - u) * z * 1.15, z, col, 1); g.restore(); } x += glowW(wd, z) + sp; }); }

  /* ---------- acting: a full body with joints (shoulders, elbows, hips, knees) that performs an action, and things that move with a purpose ---------- */
  const TAU = Math.PI * 2, GROUNDED = { stand: 1, walk: 1, run: 1, dig: 1, lift: 1, type: 1, point: 1, look: 1, cheer: 1, think: 1, eat: 1, push: 1, dance: 1, wave: 1, hide: 1, scared: 1, climb: 0 };
  const ACTS = ['stand', 'walk', 'run', 'swim', 'dig', 'lift', 'type', 'point', 'look', 'jump', 'cheer', 'fall', 'sleep', 'think', 'float', 'climb', 'eat', 'push', 'dance', 'wave', 'hide', 'scared'];
  const THINGS = ['float', 'swim', 'fly', 'fall', 'rise', 'bounce', 'spin', 'grow', 'shrink', 'shake', 'drive', 'chase', 'orbit', 'sink', 'zoom', 'walk'];
  function poseOf(act, t) { const s = Math.sin, c = Math.cos, p = { lean: 0, dx: 0, dy: 0, rot: 0, aN: [0.08 + 0.03 * s(t * 2), 0.12], aF: [-0.08 - 0.03 * s(t * 2), 0.12], lN: [0, 0], lF: [0, 0], head: 0 }; let ph;
    switch (act) {
      case 'walk': ph = t * 7; p.lN = [0.5 * s(ph), 0.6 * Math.max(0, c(ph))]; p.lF = [-0.5 * s(ph), 0.6 * Math.max(0, -c(ph))]; p.aN = [-0.5 * s(ph), 0.3]; p.aF = [0.5 * s(ph), 0.3]; p.lean = 0.05; break;
      case 'run': ph = t * 12; p.lean = 0.3; p.lN = [0.95 * s(ph), 0.9 + 0.7 * c(ph)]; p.lF = [-0.95 * s(ph), 0.9 - 0.7 * c(ph)]; p.aN = [-1.0 * s(ph), 1.5]; p.aF = [1.0 * s(ph), 1.5]; p.dy = -Math.abs(s(ph)) * 30; break;
      case 'swim': ph = t * 5; p.rot = Math.PI / 2 - 0.14 + 0.05 * s(t * 2.5); p.aN = [ph % TAU, 0.25]; p.aF = [(ph + Math.PI) % TAU, 0.25]; p.lN = [0.3 * s(ph * 2), 0.25]; p.lF = [-0.3 * s(ph * 2), 0.25]; p.dy = s(t * 2.5) * 16; break;
      case 'dig': ph = t * 5.5; { const k = s(ph); p.lean = 0.42 + 0.2 * k; p.aN = [0.85 + 0.55 * k, 0.5]; p.aF = [0.6 + 0.55 * k, 0.75]; p.lN = [0.25, 0.45 + 0.15 * k]; p.lF = [-0.3, 0.2]; } break;
      case 'lift': ph = t * 3.2; { const u = 0.5 + 0.5 * s(ph); p.aN = [2.05 + 0.95 * u, 1.3 * (1 - u)]; p.aF = [2.05 + 0.95 * u, 1.3 * (1 - u)]; p.lN = [0.75 * (1 - u), 1.4 * (1 - u)]; p.lF = [0.6 * (1 - u), 1.25 * (1 - u)]; } break;
      case 'type': p.lean = 0.14; p.aN = [0.75, 1.0 + 0.16 * s(t * 34)]; p.aF = [0.75, 1.0 + 0.16 * s(t * 34 + 2)]; p.head = 0.05 * s(t * 3); break;
      case 'point': p.aN = [1.55 + 0.07 * s(t * 7), 0.04]; p.lean = 0.08; p.lF = [-0.15, 0.1]; break;
      case 'look': p.aN = [2.35, 2.0]; p.lean = 0.1 + 0.1 * s(t * 1.6); p.head = 0.08 * s(t * 1.6); break;
      case 'jump': { const u = (t % 0.8) / 0.8, up = s(Math.PI * u); p.dy = -170 * up; p.aN = [0.4 + 2.4 * up, 0.2]; p.aF = [0.4 + 2.4 * up, 0.2]; p.lN = [0.5 * (1 - up), 1.0 * (1 - up)]; p.lF = [0.35 * (1 - up), 0.8 * (1 - up)]; p.sit = 1; } break;
      case 'cheer': p.aN = [2.75 + 0.3 * s(t * 11), 0.25]; p.aF = [-2.75 - 0.3 * s(t * 11 + 1), -0.25]; p.dy = -Math.abs(s(t * 6.5)) * 46; p.lN = [0.1, 0.25]; p.lF = [-0.1, 0.2]; break;
      case 'fall': p.rot = t * 3.2; p.aN = [2.3 + 0.6 * s(t * 10), 0.4]; p.aF = [-2.0 + 0.6 * s(t * 9), -0.4]; p.lN = [0.7 * s(t * 8), 0.6]; p.lF = [-0.7 * s(t * 8), 0.6]; p.dy = s(t * 3) * 30; break;
      case 'sleep': p.rot = -Math.PI / 2; p.dy = 372 + 5 * s(t * 1.6); p.dx = 60; p.aN = [0.25, 0.3]; p.aF = [-0.2, 0.2]; p.lN = [0.12, 0.2]; p.lF = [-0.05, 0.1]; break;
      case 'think': p.aN = [1.05, 2.25 + 0.05 * s(t * 3)]; p.aF = [0.5, 1.7]; p.head = -0.08 + 0.04 * s(t * 1.5); p.lean = 0.04; break;
      case 'float': p.rot = 0.5 * s(t * 0.7) + 0.2 * t; p.aN = [1.3 + 0.35 * s(t * 1.1), 0.4]; p.aF = [-1.3 - 0.35 * s(t * 1.3), -0.4]; p.lN = [0.45 + 0.2 * s(t), 0.4]; p.lF = [-0.45 - 0.2 * s(t * 1.2), 0.3]; p.dx = s(t * 0.6) * 40; p.dy = c(t * 0.8) * 30; break;
      case 'climb': ph = t * 5; p.aN = [2.7 + 0.35 * s(ph), 0.5 - 0.4 * s(ph)]; p.aF = [2.7 - 0.35 * s(ph), 0.5 + 0.4 * s(ph)]; p.lN = [0.7 - 0.5 * s(ph), 1.1 - 0.7 * s(ph)]; p.lF = [0.7 + 0.5 * s(ph), 1.1 + 0.7 * s(ph)]; p.dy = s(ph * 2) * 8 - 60; break;
      case 'eat': p.aN = [1.05, 2.0 + 0.45 * s(t * 6)]; p.head = 0.05 * s(t * 12); break;
      case 'push': ph = t * 6; p.lean = 0.5; p.aN = [1.2, 0.1]; p.aF = [1.05, 0.15]; p.lN = [0.5 * s(ph), 0.5 + 0.4 * c(ph)]; p.lF = [-0.5 * s(ph), 0.5 - 0.4 * c(ph)]; break;
      case 'dance': ph = t * 6.5; p.dx = s(ph) * 34; p.lean = 0.12 * s(ph); p.aN = [2.3 + 0.6 * s(ph), 0.9]; p.aF = [-1.0 + 0.6 * s(ph), -0.9]; p.lN = [0.22 * s(ph), 0.4 * Math.abs(s(ph))]; p.lF = [-0.22 * s(ph), 0.4 * Math.abs(c(ph))]; p.head = 0.08 * s(ph); break;
      case 'wave': p.aN = [2.65, 0.5 + 0.55 * s(t * 10)]; p.head = 0.05 * s(t * 5); break;
      case 'hide': p.lN = [1.15, 2.0]; p.lF = [1.0, 1.85]; p.aN = [2.6, 1.9]; p.aF = [-2.6, -1.9]; p.lean = 0.2; p.dx = s(t * 42) * 4; break;
      case 'scared': p.lean = -0.2; p.aN = [2.3, 0.7]; p.aF = [-2.3, -0.7]; p.lN = [0.15, 0.3]; p.lF = [-0.25, 0.1]; p.dx = s(t * 44) * 5; break;
    } return p; }
  function mixPose(a, b, u) { const m = (x, y) => x + (y - x) * u, o = {}; for (const k of ['lean', 'dx', 'dy', 'rot', 'head']) o[k] = m(a[k], b[k]); for (const k of ['aN', 'aF', 'lN', 'lF']) o[k] = [m(a[k][0], b[k][0]), m(a[k][1], b[k][1])]; return o; }
  /* origin at the centre of the head, feet on the ground at y = 830 when standing. o.face 1 looks right, -1 looks left. o.held: 'shovel' | 'bar' | an emoji */
  function rig(g, sc, t, o, p, grounded) { const ink = P.ink, U = 135, Lw = 130, HIP = 540;
    const seg = (len, w, col) => { g.lineCap = 'round'; g.strokeStyle = ink; g.lineWidth = w + 12; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, len); g.stroke(); g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, len); g.stroke(); };
    const leg = (x, a) => { g.save(); g.translate(x, HIP); g.rotate(-a[0]); seg(U + 10, 62, o.pants); g.translate(0, U + 10); g.rotate(a[1]); seg(Lw, 56, o.pants); g.translate(0, Lw); g.fillStyle = '#12151d'; g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.ellipse(22, 20, 54, 26, 0, 0, 7); g.fill(); g.restore(); };
    const arm = (x, a, near) => { g.save(); g.translate(x, 262); g.rotate(-a[0]); seg(U - 20, 50, o.cloth); g.translate(0, U - 20); g.rotate(-a[1]); seg(Lw - 25, 44, o.cloth); g.translate(0, Lw - 25); g.fillStyle = o.skin; g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.arc(0, 22, 30, 0, 7); g.fill(); g.stroke();
      if (near && o.held === 'shovel') { g.save(); g.rotate(0.5); g.strokeStyle = '#7a5230'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, -150); g.lineTo(0, 190); g.stroke(); g.fillStyle = '#b9c0cc'; g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.moveTo(-46, 180); g.lineTo(46, 180); g.lineTo(34, 270); g.quadraticCurveTo(0, 300, -34, 270); g.closePath(); g.fill(); g.stroke(); g.restore(); }
      else if (near && o.held && o.held !== 'bar') { g.save(); g.translate(0, 40); g.rotate(a[0] + a[1] - (p.lean || 0)); if (o.face < 0) g.scale(-1, 1); emo(g, o.held, 0, -20, 150); g.restore(); } g.restore(); };
    const ext = a => (U + 10) * Math.cos(a[0]) + Lw * Math.cos(a[0] - a[1]), drop = grounded ? (U + 10 + Lw) - Math.max(ext(p.lN), ext(p.lF)) : 0;
    g.save(); g.scale(sc * (o.face < 0 ? -1 : 1), sc); g.translate(p.dx, p.dy + drop); g.translate(0, 400); g.rotate(p.rot); g.translate(0, -400);
    leg(-46, p.lF); leg(46, p.lN);
    g.save(); g.translate(0, HIP); g.rotate(p.lean); g.translate(0, -HIP);
    arm(-128, p.aF, false);
    g.fillStyle = o.cloth; g.strokeStyle = ink; g.lineWidth = 6; rr(g, -150, 232, 300, 330, 46); g.fill(); g.stroke(); g.fillStyle = 'rgba(0,0,0,0.18)'; rr(g, -150, 500, 300, 62, 30); g.fill();
    g.save(); g.rotate(p.head); person(g, 1, { ...o, t, look: o.look == null ? 0.7 : o.look });
    if (o.glasses) { g.strokeStyle = ink; g.lineWidth = 7; g.fillStyle = 'rgba(190,225,255,0.35)'; for (const d of [-1, 1]) { g.beginPath(); g.arc(d * 37, -6, 27, 0, 7); g.fill(); g.stroke(); } g.beginPath(); g.moveTo(-10, -6); g.lineTo(10, -6); g.stroke(); }
    if (o.beard) { g.fillStyle = o.hair; g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.moveTo(-70, 30); g.quadraticCurveTo(-66, 112, 0, 118); g.quadraticCurveTo(66, 112, 70, 30); g.quadraticCurveTo(40, 66, 0, 62); g.quadraticCurveTo(-40, 66, -70, 30); g.closePath(); g.fill(); g.stroke(); }
    g.restore();
    arm(128, p.aN, true);
    if (o.held === 'bar') { const u = (p.aN[0] - 2.05) / 0.95, y = 262 - 150 - 150 * u; g.strokeStyle = '#c9ccd4'; g.lineWidth = 18; g.lineCap = 'round'; g.beginPath(); g.moveTo(-330, y); g.lineTo(330, y); g.stroke(); for (const d of [-1, 1]) { g.fillStyle = '#20242e'; g.strokeStyle = ink; g.lineWidth = 5; rr(g, d * 300 - 26, y - 92, 52, 184, 14); g.fill(); g.stroke(); rr(g, d * 245 - 18, y - 66, 36, 132, 10); g.fill(); g.stroke(); } }
    g.restore(); g.restore(); }
  function shadow(g, x, y, w, a = 0.35) { g.fillStyle = `rgba(0,0,0,${a})`; g.beginPath(); g.ellipse(x, y, w, w * 0.16, 0, 0, 7); g.fill(); }
  function speed(g, t, y0, y1, dir, seed) { const r = mulberry(seed + 300); g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineCap = 'round'; for (let i = 0; i < 9; i++) { const y = y0 + r() * (y1 - y0), sp = 900 + r() * 900, L = 60 + r() * 120, x = ((t * sp + r() * 1400) % 1400) - 700; g.lineWidth = 3 + r() * 4; g.beginPath(); g.moveTo(-dir * x, y); g.lineTo(-dir * (x + L), y); g.stroke(); } }
  function bubbles(g, t, x, y, seed, n = 6) { const r = mulberry(seed + 77); for (let i = 0; i < n; i++) { const u = ((t * (0.5 + r() * 0.5) + r()) % 1), bx = x + (r() - 0.5) * 90 + Math.sin(t * 3 + i) * 12, by = y - u * 260, s = 6 + r() * 12; g.strokeStyle = `rgba(255,255,255,${0.75 * (1 - u)})`; g.lineWidth = 3; g.beginPath(); g.arc(bx, by, s, 0, 7); g.stroke(); } }
  /* a thing (emoji) that moves with a purpose. Emojis of animals and vehicles look left, so it is flipped when it travels right. Returns its position. */
  function thing(g, t, a, e, how, size, seed, px) { const s = Math.sin, c = Math.cos, u = t - a; let x = 215, y = 30, rot = 0, sx = 1, sy = 1, flip = false, GY = 330 - size * 0.42;
    switch (how) {
      case 'swim': { const ph = u * 0.55 + 0.25; x = 330 * s(ph * TAU / 2.2); flip = c(ph * TAU / 2.2) > 0; y = 20 + 70 * s(u * 1.7); rot = 0.12 * s(u * 5) * (flip ? -1 : 1); sx = 1 + 0.05 * s(u * 10); sy = 1 - 0.05 * s(u * 10); bubbles(g, t, x + (flip ? -1 : 1) * size * 0.45, y - 30, seed, 5); } break;
      case 'fly': { const ph = u * 0.6 + 0.25; x = 340 * s(ph * TAU / 2); flip = c(ph * TAU / 2) > 0; y = -150 + 80 * s(u * 2.4); rot = 0.15 * c(u * 2.4) * (flip ? -1 : 1); sy = 1 + 0.12 * s(u * 16); } break;
      case 'fall': { const d = 0.6, k = clamp(u / d), yy = -760 + (GY + 760) * k * k, b = u > d ? Math.abs(s((u - d) * 9)) * 70 * Math.exp(-(u - d) * 3.2) : 0; y = yy - b; const q = u > d ? Math.exp(-(u - d) * 7) : 0; sx = 1 + 0.35 * q; sy = 1 - 0.35 * q; rot = u < d ? u * 5 : 0.06 * s(u * 3); ring(g, t, a + d, x, GY + size * 0.4, '#fff', 30, 330); } break;
      case 'rise': y = 420 - 430 * easeOut(clamp(u / 1.4)) + 16 * s(u * 2.2); rot = 0.08 * s(u * 1.8); x = 215 + 20 * s(u * 1.3); break;
      case 'bounce': { const k = Math.abs(s(u * 4.4)); x = 215 + 120 * s(u * 1.1); y = GY - 330 * k; const q = Math.pow(1 - k, 6); sx = 1 + 0.3 * q; sy = 1 - 0.3 * q; shadow(g, x, 335, size * 0.4 * (1 - 0.5 * k), 0.3); } break;
      case 'spin': rot = u * 3.2; sx = sy = 1 + 0.08 * s(u * 5); y = 10; break;
      case 'grow': sx = sy = 0.35 + 1.15 * easeOut(clamp(u / 2.4)) + 0.04 * s(u * 7); y = 20; rot = 0.05 * s(u * 3); break;
      case 'shrink': sx = sy = 1.5 - 1.15 * easeOut(clamp(u / 2.4)) + 0.03 * s(u * 7); y = 20; break;
      case 'shake': x = 215 + s(u * 47) * 9; y = 30 + c(u * 53) * 7; rot = 0.06 * s(u * 39); g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 6; g.lineCap = 'round'; for (let i = 0; i < 6; i++) { const an = i * 1.047 + 0.3, r0 = size * 0.62 + 10 * s(u * 20 + i), r1 = r0 + 34; g.beginPath(); g.moveTo(215 + c(an) * r0, 30 + s(an) * r0); g.lineTo(215 + c(an) * r1, 30 + s(an) * r1); g.stroke(); } break;
      case 'drive': x = -720 + ((u * 520 + 500) % 1440); flip = true; y = GY - Math.abs(s(u * 15)) * 7; rot = 0.02 * s(u * 15); shadow(g, x, 335, size * 0.45); for (let i = 0; i < 4; i++) { const k = ((u * 3 + i / 4) % 1); g.fillStyle = `rgba(230,230,240,${0.5 * (1 - k)})`; g.beginPath(); g.arc(x - size * 0.5 - k * 130, 318 - k * 44, 12 + k * 30, 0, 7); g.fill(); } break;
      case 'chase': x = (px == null ? 0 : px) - 300 + 40 * s(u * 3); flip = true; y = GY - Math.abs(s(u * 11)) * 46; rot = -0.12 + 0.08 * s(u * 11); shadow(g, x, 335, size * 0.4); break;
      case 'orbit': { const an = u * 1.9; x = 300 * c(an); y = -20 + 150 * s(an); sx = sy = 0.75 + 0.3 * s(an); rot = 0.2 * s(an); g.strokeStyle = 'rgba(255,255,255,0.22)'; g.lineWidth = 4; g.setLineDash([6, 14]); g.beginPath(); g.ellipse(0, -20, 300, 150, 0, 0, 7); g.stroke(); g.setLineDash([]); } break;
      case 'sink': y = -330 + 520 * easeInOut(clamp(u / 3.0)); x = 215 + 46 * s(u * 1.7); rot = 0.22 * s(u * 1.7); bubbles(g, t, x, y - 40, seed, 7); break;
      case 'zoom': { const k = (u * 0.55) % 1; sx = sy = 0.12 + 1.9 * k * k; y = -60 + 80 * k; x = 180 * (1 - k); g.globalAlpha *= k > 0.88 ? (1 - k) / 0.12 : 1; rot = 0.1 * s(u * 4); } break;
      case 'walk': { const ph = u * 0.5 + 0.25; x = 300 * s(ph * TAU / 2.4); flip = c(ph * TAU / 2.4) > 0; y = GY - Math.abs(s(u * 9)) * 22; rot = 0.07 * s(u * 9); shadow(g, x, 335, size * 0.38); } break;
      default: y = 20 + 22 * s(u * 2.2); rot = 0.07 * s(u * 1.7); sx = 1 + 0.03 * s(u * 4); sy = 1 - 0.03 * s(u * 4);
    }
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(sx * (flip ? -1 : 1), sy); emo(g, e, 0, 0, size); g.restore(); return [x, y]; }

  function drawScene(g, t, i) {
    const s = SCN[i], a = t0s[i], b = t1s[i], q = Q[i], L = s.layout, last = i === NS - 1, first = i === 0, mid = MID[i];
    const ent = (t0, d = 0.5) => first ? 1 : expo(ramp(t, t0, t0 + d));           /* 0 to 1, fast then soft; scene 0 is already in place at frame 0 */
    const zoom = 1 + 0.07 * ramp(t, a, b) + (mid != null ? 0.05 * (1 - easeOut(ramp(t, mid, mid + 0.4))) * (t >= mid ? 1 : 0) : 0);
    g.save(); g.scale(zoom, zoom); bgDraw(g, t, s.bg, i); g.restore(); dust(g, t, i);
    (s.emojis || []).slice(0, 3).forEach((e, k) => { const u = ent(a + 0.2 + k * 0.12, 0.5), ang = t * (0.5 + k * 0.2) + k * 2.1; g.save(); g.translate([-340, 340, 0][k] + Math.cos(ang) * 34, [-250, -200, 330][k] + Math.sin(ang * 1.3) * 26); g.rotate(Math.sin(ang) * 0.18); g.scale(u, u); emo(g, e, 0, 0, 110, 0.92); g.restore(); });
    if (L === 'hero') { const h = s.hero, on = t >= q.hero, k = 1 - easeOut(ramp(t, q.hero, q.hero + 0.5)), inn = first ? 1 : easeOutBack(ramp(t, a + 0.05, a + 0.5));
      rays(g, t, 170, -40, GOLD, 0.10 + (on ? 0.06 : 0)); ring(g, t, q.hero, 170, -40, GOLD, 120, 520);
      g.save(); g.translate(170, -40 + Math.sin(t * 2) * 12); for (let r = 0; r < 2; r++) { const ph = (t * 0.8 + r * 0.5) % 1; g.strokeStyle = `rgba(255,198,77,${0.6 * (1 - ph)})`; g.lineWidth = 7; g.beginPath(); g.arc(0, 0, 170 + ph * 110, 0, 7); g.stroke(); }
      for (let r = 0; r < 3; r++) { const an = t * 1.4 + r * 2.094; star(g, Math.cos(an) * 235, Math.sin(an) * 150, 16 + 6 * Math.sin(t * 5 + r), '#fff', t * 2); }
      g.rotate(Math.sin(t * 1.6) * 0.05); g.scale(inn * (1 + 0.22 * k * (on ? 1 : 0)) * (1 + 0.04 * Math.sin(t * 4)), inn * (1 - 0.14 * k * (on ? 1 : 0)) * (1 + 0.04 * Math.sin(t * 4))); emo(g, h.emoji, 0, 0, 330); g.restore();
      if (h.char) { g.save(); g.translate(-270 - 420 * (1 - ent(a + 0.05, 0.55)), 70 + hop(t, q.hero, 70)); walker(g, 0.46, t, { ...who(h.char), expr: ex(on ? (h.expr || 'wow') : 'calm'), look: 1, walk: !first && t < a + 0.55, armUp: on && t < q.hero + 1.2 }); g.restore(); }
      if (h.say && on) popAt(g, -230, -210, t, q.hero, () => { g.rotate(Math.sin(t * 9) * 0.03 * (1 - ramp(t, q.hero, q.hero + 0.8))); bubble(g, String(h.say).toUpperCase().slice(0, 16), GOLD, 62); }, { spin: 0.1, rot: -0.04 }); }
    else if (L === 'number') { const n = s.number, on = t >= q.num, v = countTo(t, q.num, q.num + 1.0, 0, n.value), str = (n.prefix || '') + fmt(on ? v : 0, n.decimals) + (n.suffix || ''), full = (n.prefix || '') + fmt(n.value, n.decimals) + (n.suffix || ''), end = q.num + 1.0;
      const lab = String(n.label || '').toUpperCase(), dup = lab && lab.split(' ').every(w => String(n.suffix || '').toUpperCase().includes(w));
      g.save(); g.translate(0, 760 * (1 - ent(a + 0.05, 0.55))); g.save(); g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 40; g.shadowOffsetY = 16; g.fillStyle = 'rgba(8,10,18,0.86)'; rr(g, -460, -330, 920, 470, 30); g.fill(); g.restore(); g.strokeStyle = on ? GREEN : 'rgba(99,245,162,0.3)'; g.lineWidth = 5; rr(g, -460, -330, 920, 470, 30); g.stroke();
      const z = 300 * Math.min(1, 840 / glowW(full, 300)), kk = 1 + 0.14 * (1 - easeOut(ramp(t, end, end + 0.35))) * (t >= end ? 1 : 0), sh = on && t < end ? Math.sin(t * 60) * 3 : 0;
      g.save(); g.translate(sh, dup ? -90 : -150); g.scale(kk, kk); glow(g, str, -glowW(full, z) / 2, z * 0.36, z, GREEN, on ? 1 : 0.15); g.restore(); if (lab && !dup) riseLine(g, t, first ? -9 : a + 0.5, lab, 90, 84, GOLD, 840); g.restore();
      ring(g, t, end, 0, -100, GREEN, 150, 620); burst(g, t, end, 0, -100, 34, i);
      if (n.char) { g.save(); g.translate(250 + 520 * (1 - ent(a + 0.25, 0.55)), 330 + hop(t, end, 60)); person(g, 0.8, { ...who(n.char), t, expr: ex(t >= end - 0.1 ? 'wow' : 'calm'), look: -0.6 }); g.restore(); }
      if (n.emoji) { const u = first ? 1 : easeOutBack(ramp(t, a + 0.35, a + 0.8)); g.save(); g.translate(-280, 330 + Math.sin(t * 3) * 10 + hop(t, end, 40)); g.rotate(Math.sin(t * 2) * 0.1); g.scale(u, u); emo(g, n.emoji, 0, 0, 210); g.restore(); } }
    else if (L === 'list') { const its = s.list.items.slice(0, 4), n = its.length, y0 = -230 - (n - 3) * 20, st = n > 3 ? 165 : 190;
      g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 6; g.setLineDash([6, 16]); g.lineCap = 'round'; g.beginPath(); g.moveTo(-400, y0 - 40); g.lineTo(-400, y0 + (n - 1) * st + 40); g.stroke(); g.setLineDash([]);
      its.forEach((it, k) => { const tq = q.items[k], on = t >= tq, y = y0 + k * st, u = expo(ramp(t, tq, tq + 0.5)), dir = k % 2 ? 1 : -1;
        g.fillStyle = on ? GOLD : 'rgba(255,255,255,0.3)'; g.beginPath(); g.arc(-400, y, on ? 16 + 8 * (1 - easeOut(ramp(t, tq, tq + 0.4))) : 12, 0, 7); g.fill();
        if (on) { ring(g, t, tq, -400, y, GOLD, 16, 110); g.save(); g.translate(30 + dir * 950 * (1 - u), y); g.rotate(dir * 0.16 * (1 - u) + (k % 2 ? 0.015 : -0.015)); const p = 1 + 0.1 * (1 - easeOut(ramp(t, tq + 0.3, tq + 0.6))) * (t > tq + 0.3 ? 1 : 0); g.scale(p, p); chip(g, String(it.text).toUpperCase().slice(0, 20), it.emoji, 60, k + 1); g.restore(); } });
      if (s.list.char) { const lt = q.items[n - 1]; g.save(); g.translate(330 + 500 * (1 - ent(a + 0.2, 0.55)), 300 + hop(t, lt + 0.3, 50)); person(g, 0.62, { ...who(s.list.char), t, expr: ex(t >= lt ? 'wow' : 'calm'), look: -0.6 }); g.restore(); } }
    else if (L === 'versus') { const v = s.versus, mx = Math.max(v.a.value, v.b.value) || 1, mn = Math.min(v.a.value, v.b.value), end = q.b + 0.8;
      g.save(); g.translate(0, 760 * (1 - ent(a + 0.05, 0.55))); g.save(); g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 40; g.shadowOffsetY = 16; g.fillStyle = 'rgba(8,10,18,0.86)'; rr(g, -460, -330, 920, 640, 30); g.fill(); g.restore();
      [[v.a, q.a, GREEN, -200], [v.b, q.b, STEEL, 110]].forEach(([o, tq, col, y]) => { const on = t >= tq, pr = ramp(t, tq, tq + 0.8), val = o.value * easeOut(pr), w = Math.max(14, 620 * (o.value / mx) * (on ? easeOutBack(pr) : 0)), win = o.value === mx && t >= end;
        g.save(); g.translate(-380, y + 10 + hop(t, tq + 0.8, 26, 0.35)); g.rotate(on ? Math.sin(t * 3) * 0.08 : 0); emo(g, o.emoji, 0, 0, 120); g.restore(); txt(g, String(o.label).toUpperCase().slice(0, 18), -290, y - 44, { ...HEAD, size: 44, color: '#fff' });
        g.fillStyle = 'rgba(207,216,234,0.12)'; rr(g, -290, y - 24, 620, 70, 12); g.fill(); if (on) { g.save(); g.fillStyle = col; g.shadowColor = col; g.shadowBlur = win ? 34 + 14 * Math.sin(t * 8) : 22; rr(g, -290, y - 24, Math.min(w, 640), 70, Math.min(12, w / 2)); g.fill(); g.restore(); glow(g, fmt(val, o.decimals) + (v.unit ? ' ' + String(v.unit).toUpperCase() : ''), -290, y + 118, 64, col, 1); } });
      g.restore();
      if (mn > 0 && mx / mn >= 1.5 && t >= end) { const rt = mx / mn, s2 = '×' + (rt >= 10 ? Math.round(rt) : rt.toFixed(1).replace('.0', '')); popAt(g, 300, -300, t, end, () => { g.rotate(0.1); redTag(g, s2, 84); }, { spin: 0.25 }); ring(g, t, end, 300, -300, P.red, 60, 300); }
      burst(g, t, end, 0, -60, 26, i + 40);
      if (v.char) { g.save(); g.translate(290 + 500 * (1 - ent(a + 0.25, 0.55)), 400 + hop(t, end, 50)); person(g, 0.6, { ...who(v.char), t, expr: ex(t >= end ? 'wow' : 'calm'), look: -0.6 }); g.restore(); } }
    else if (L === 'talk') { const tk = s.talk, side = (o, x, tq, flip) => { if (!o) return; const sx = x + (flip ? 1 : -1) * 620 * (1 - ent(a + (flip ? 0.18 : 0.05), 0.55)), talk = t >= tq && t < tq + 1.1 ? Math.sin((t - tq) * 22) * 0.03 : 0;
          g.save(); g.translate(sx, hop(t, tq, 34, 0.35)); g.scale(1 + talk, 1 - talk); if (o.emoji) { g.rotate(Math.sin(t * 2 + x) * 0.07); emo(g, o.emoji, 0, 80 + Math.sin(t * 3 + x) * 10, 300); } else person(g, 1.05, { ...who(o.char), t, expr: ex(t >= tq ? (o.expr || 'happy') : 'calm'), look: flip ? -0.8 : 0.8 }); g.restore();
          if (o.say && t >= tq) popAt(g, x + (flip ? -10 : 10), -290, t, tq, () => { g.rotate(Math.sin(t * 10) * 0.04 * (1 - ramp(t, tq, tq + 0.7))); bubble(g, String(o.say).toUpperCase().slice(0, 14), flip ? GOLD : P.white, 58, flip); }, { spin: 0.1, rot: flip ? 0.04 : -0.04 }); };
      if (tk.left && tk.right) { g.save(); g.globalAlpha *= 0.5 * ent(a + 0.3, 0.5); g.strokeStyle = '#fff'; g.lineWidth = 6; g.setLineDash([4, 18]); g.lineDashOffset = -t * 60; g.lineCap = 'round'; g.beginPath(); g.moveTo(-110, 60); g.lineTo(110, 60); g.stroke(); g.restore(); }
      side(tk.left, -235, q.l, false); side(tk.right, 235, q.r, true); }
    else if (L === 'act') { const c = s.act, on = t >= q.act, me = c.char ? who(c.char) : null, PX = c.thing || c.reveal ? -215 : 0, RX = c.thing ? 120 : 215, SC = 0.5, GY = 330;
      const d0 = ACTS.includes(c.do) ? c.do : 'stand', d1 = ACTS.includes(c.then) ? c.then : (c.then === undefined && (c.reveal || c.say) ? 'cheer' : d0), air = k => !GROUNDED[k];
      const tin = first ? -9 : a + 0.05, arrive = first ? 1 : expo(ramp(t, tin, tin + 0.6)), walking = !first && t < tin + 0.5 && !air(d0);
      const u = ramp(t, q.act, q.act + 0.28), base = walking ? poseOf('walk', t) : poseOf(d0, t - a), pose = on ? mixPose(base, poseOf(d1, t - q.act), easeOut(u)) : base, cur = on && u > 0.5 ? d1 : d0;
      const lift = cur === 'swim' ? -210 : cur === 'float' || cur === 'fall' ? -230 : cur === 'climb' ? -150 : 0, px = PX - 700 * (1 - arrive) + (cur === 'swim' ? 90 * Math.sin((t - a) * 0.9) : 0);
      const th = c.thing ? (on && THINGS.includes(c.thingThen) ? c.thingThen : (THINGS.includes(c.thingDo) ? c.thingDo : 'float')) : null, tA = on && THINGS.includes(c.thingThen) ? q.act : a - (first ? 1.2 : 0);
      if (cur === 'run' || th === 'chase' || th === 'drive') speed(g, t, -250, 320, 1, i);
      if (cur === 'fall') { g.save(); g.rotate(Math.PI / 2); speed(g, t, -420, 420, 1, i + 9); g.restore(); }
      if (cur === 'climb') { g.strokeStyle = '#d9c9a0'; g.lineWidth = 16; g.setLineDash([40, 14]); g.lineDashOffset = -t * 260; g.beginPath(); g.moveTo(px + 40, -700); g.lineTo(px + 40, 700); g.stroke(); g.setLineDash([]); }
      if (th && th !== 'chase') { g.save(); thing(g, t, tA, c.thing, th, c.char ? 250 : 330, i, px); g.restore(); }
      if (me) { if (!air(cur) && cur !== 'jump') shadow(g, px, GY + 4, 150); else if (cur === 'jump') shadow(g, px, GY + 4, 110, 0.25);
        if (cur === 'type') { g.fillStyle = '#3b2a1e'; g.strokeStyle = P.ink; g.lineWidth = 5; rr(g, px + 40, GY - 190, 250, 22, 8); g.fill(); g.stroke(); g.fillRect(px + 70, GY - 170, 18, 170); g.fillRect(px + 240, GY - 170, 18, 170); emo(g, c.hold || '💻', px + 165, GY - 250, 130); }
        if (cur === 'dig') { const r = mulberry(i + 400); g.fillStyle = '#6b4a2b'; g.beginPath(); g.ellipse(px + 250, GY + 6, 110 + 30 * ramp(t, a, b), 40 + 26 * ramp(t, a, b), 0, Math.PI, 0); g.fill(); for (let k = 0; k < 9; k++) { const cyc = ((t - a) * 5.5 / TAU + 0.62) % 1, vx = 120 + r() * 220, vy = 380 + r() * 260; if (cyc < 0.5) { g.fillStyle = '#7d5a36'; g.beginPath(); g.arc(px + 150 + vx * cyc, GY - 60 - vy * cyc + 1500 * cyc * cyc, 9 + r() * 10, 0, 7); g.fill(); } } }
        if (cur === 'swim') bubbles(g, t, px + 170, lift + 330, i + 3, 6);
        g.save(); g.translate(px, GY - 830 * SC + lift); rig(g, SC, t, { ...me, face: c.face === 'left' ? -1 : 1, expr: ex(on ? (c.expr || 'wow') : (c.exprBefore || 'calm')), held: cur === 'dig' ? 'shovel' : cur === 'lift' ? (c.hold || 'bar') : (cur === 'eat' || c.hold) && cur !== 'type' ? c.hold : null }, pose, !air(cur) && cur !== 'jump'); g.restore();
        if (cur === 'sleep') for (let k = 0; k < 3; k++) { const z = ((t * 0.5 + k / 3) % 1); glow(g, 'Z', px - 150 + z * 90 + Math.sin(t * 3 + k) * 10, GY - 150 - z * 230, 50 + z * 60, '#fff', 1 - z); }
        if (cur === 'think') for (let k = 0; k < 3; k++) { const z = ((t * 0.6 + k / 3) % 1); glow(g, '?', px + 90 + k * 46, GY - 470 - z * 90, 70 + z * 40, GOLD, 1 - z); }
        if (me.name) { const nm = String(me.name).toUpperCase().slice(0, 18), w = wAt(nm, 34) + 36; g.save(); g.translate(px, GY + 46); g.fillStyle = '#fff'; g.strokeStyle = P.ink; g.lineWidth = 4; rr(g, -w / 2, -26, w, 52, 10); g.fill(); g.stroke(); txt(g, nm, 0, 12, { ...HEAD, size: 34, color: P.ink, align: 'center' }); g.restore(); } }
      if (th === 'chase') { g.save(); thing(g, t, tA, c.thing, th, 250, i, px); g.restore(); }
      if (on) { ring(g, t, q.act, c.reveal ? RX : px, c.reveal ? 60 : 60, GOLD, 80, 520); if (c.reveal) { burst(g, t, q.act, RX, 60, 30, i + 70); popAt(g, RX, 60 + Math.sin(t * 3) * 12, t, q.act, () => { g.rotate(Math.sin(t * 2.4) * 0.1); emo(g, c.reveal, 0, 0, 240); }, { spin: 0.3 }); }
        if (c.say && !(me && me.name)) popAt(g, px + (c.thing ? 60 : 0), -265, t, q.act, () => { g.rotate(Math.sin(t * 9) * 0.03 * (1 - ramp(t, q.act, q.act + 0.8))); bubble(g, String(c.say).toUpperCase().slice(0, 16), GOLD, 62); }, { spin: 0.1, rot: -0.04 }); } }
    if (i % 2 === 0) glitch(g, t); vignette(g);
    { const u = ramp(t, a - 0.05, a + 0.45); if (!first && u > 0 && u < 1) { g.save(); g.rotate(-0.42); g.fillStyle = `rgba(255,255,255,${0.26 * (1 - u)})`; g.fillRect(-1100 + u * 2200, -1300, 190, 2600); g.restore(); } }
    if (mid != null) { const u = ramp(t, mid, mid + 0.25); if (u > 0 && u < 1) { g.fillStyle = `rgba(255,255,255,${0.16 * (1 - u)})`; g.fillRect(-500, -600, 1000, 1200); } }
    if (s.title && s.title.length) { const lines = s.title.slice(0, 2).map(x => String(x).toUpperCase()), k = first ? 1 + 0.05 * (1 - easeOut(ramp(t, a + 0.5, a + 0.8))) : 1; g.save(); g.translate(0, -440); g.scale(k, k); g.translate(0, 440); kband(g, t, a, lines, first); g.restore(); }
    if (first || t >= a + 0.3) tagB(g, s.badge);
    if (s.tag && t >= q.tag && !(last && t >= T.follow)) { ring(g, t, q.tag, 0, 410, P.red, 80, 480); popAt(g, Math.sin(t * 50) * 6 * (1 - ramp(t, q.tag, q.tag + 0.35)), 410, t, q.tag, () => { g.rotate(-0.03); const z = Math.min(62, 62 * 880 / (wAt(String(s.tag.text).toUpperCase(), 62) + 50)); redTag(g, String(s.tag.text).toUpperCase().slice(0, 30), z); }, { spin: 0.14 }); }
    if (last) burst(g, t, T.fClick + 0.05, 110, 150, 40, 7);
  }
  BUILDERS.push(() => {
    K.sc = []; for (let i = 0; i < NS; i++) K.sc.push(mkCard({ key: 'sc' + i, w: 1000, h: 1200, x: XS(i), y: CY, rot: 0, kind: 'still', fill: DARK, r: 26 }));
    K.follow = mkCard({ key: 'follow', w: 960, h: 480, x: XS(NS - 1), y: CY + 250, rot: 0.004, kind: 'slam', big: true, t0: T.follow, fill: DARK, tapes: [[-422, -242, 140, 42, -0.3], [428, -240, 140, 42, 0.3, 1]] });
  });
  function stFollow(g, t) {
    showCard(g, K.follow, t, () => {
      const press = ramp(t, T.fClick, T.fClick + 0.07) - ramp(t, T.fClick + 0.09, T.fClick + 0.22), k = 1 - 0.1 * press, on = t >= T.fClick + 0.1;
      g.save(); g.translate(70, -215); const ru = ramp(t, T.fClick, T.fClick + 0.5); if (ru > 0 && ru < 1) { g.strokeStyle = `rgba(255,198,77,${1 - ru})`; g.lineWidth = 10; rr(g, -260 - ru * 50, -90 - ru * 50, 520 + ru * 100, 180 + ru * 100, 50); g.stroke(); }
      g.scale(k, k); g.save(); g.shadowColor = GOLD; g.shadowBlur = 30 + 20 * Math.sin(t * 6); g.fillStyle = on ? GREEN : GOLD; rr(g, -260, -90, 520, 180, 40); g.fill(); g.restore(); g.strokeStyle = P.ink; g.lineWidth = 6; rr(g, -260, -90, 520, 180, 40); g.stroke(); const s = on ? 'FOLLOWING' : 'FOLLOW', z = Math.min(130, 130 * (on ? 380 : 440) / wAt(s, 130)); txt(g, s, on ? -24 : 0, capH(z) / 2, { ...HEAD, size: z, color: P.ink, align: 'center' });
      if (on) { g.strokeStyle = P.ink; g.lineWidth = 12; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(186, 0); g.lineTo(204, 22); g.lineTo(238, -26); g.stroke(); } g.restore();
      const b = t < T.fClick ? Math.abs(Math.sin(t * 7)) * 34 : 0; g.save(); g.translate(-225 - b, -215); g.fillStyle = P.red; g.strokeStyle = '#ffffff'; g.lineWidth = 7; g.lineJoin = 'round'; g.beginPath(); g.moveTo(0, 0); g.lineTo(-90, -74); g.lineTo(-90, -30); g.lineTo(-240, -30); g.lineTo(-240, 30); g.lineTo(-90, 30); g.lineTo(-90, 74); g.closePath(); g.fill(); g.stroke(); g.restore();
      mono(g, 'INSTAGRAM  ·  YOUTUBE  ·  FACEBOOK', 0, -62, 30, { color: PALE, alpha: 0.98, align: 'center', track: 3 });
      const kk = 1 + 0.06 * Math.sin((t - T.fClick) * 5) * ramp(t, T.fClick + 0.3, T.fClick + 0.5); g.save(); g.translate(0, 38); g.scale(kk, kk); glowC(g, '@onceyouwonder', 0, 124, GOLD, 1, 780); g.restore();
    });
  }
  for (let i = 0; i < NS; i++) station({ id: 'S' + i, from: i ? t0s[i] - 0.5 : 0, box: [XS(i) - 640, R - 760, XS(i) + 640, R + 800], draw: (g, t) => { showCard(g, K.sc[i], t, () => scene(g, () => drawScene(g, t, i))); if (i === NS - 1) stFollow(g, t); } });
})();
