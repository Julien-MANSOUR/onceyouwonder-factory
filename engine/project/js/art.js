'use strict';
/* Drawings of this film, in a flat cut-paper look: ink outlines, a few colours. Each one draws in its own local frame. */
const A = { night: '#14222d', night2: '#0b1419', steel: '#7f8c8a', steelD: '#44504f', blue: '#2b5d7a', sky: '#bcd9e6', redD: '#8f2314', glow: '#ff5a3c', green: '#1c6a48', scope: '#0f2a22', scopeL: '#54d68f' };
function ol(g, w = 4, col = P.ink) { g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); }

/* missile: nose up, origin at the centre, about 60 x 120 at s = 1. o.flame 0..1 draws an exhaust flame of that length. */
function missileArt(g, s = 1, o = {}) {
  g.save(); g.scale(s, s);
  if (o.flame) { const f = o.flame; g.fillStyle = P.amber; g.beginPath(); g.moveTo(-11, 42); g.quadraticCurveTo(0, 42 + 70 * f, 11, 42); g.closePath(); g.fill(); g.fillStyle = P.red; g.beginPath(); g.moveTo(-6, 42); g.quadraticCurveTo(0, 42 + 38 * f, 6, 42); g.closePath(); g.fill(); }
  g.fillStyle = P.ink; for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(sd * 13, 12); g.lineTo(sd * 30, 46); g.lineTo(sd * 13, 40); g.closePath(); g.fill(); }
  g.fillStyle = o.fill || P.white; g.beginPath(); g.moveTo(0, -60); g.bezierCurveTo(13, -42, 14, -32, 14, -24); g.lineTo(14, 42); g.lineTo(-14, 42); g.lineTo(-14, -24); g.bezierCurveTo(-14, -32, -13, -42, 0, -60); g.closePath(); g.fill(); ol(g, 4);
  g.fillStyle = o.tip || P.red; g.beginPath(); g.moveTo(0, -60); g.bezierCurveTo(13, -42, 14, -32, 14, -24); g.lineTo(-14, -24); g.bezierCurveTo(-14, -32, -13, -42, 0, -60); g.closePath(); g.fill(); ol(g, 4);
  g.fillStyle = P.ink; g.fillRect(-14, 6, 28, 7);
  g.restore();
}
function missileGhost(g, s = 1) {                        // dashed outline of a missile, for "what a real attack would look like"
  g.save(); g.scale(s, s); g.strokeStyle = P.ink; g.lineWidth = 3 / s; g.setLineDash([7 / s, 6 / s]); g.lineJoin = 'round';
  g.beginPath(); g.moveTo(0, -60); g.bezierCurveTo(13, -42, 14, -32, 14, -24); g.lineTo(14, 42); g.lineTo(-14, 42); g.lineTo(-14, -24); g.bezierCurveTo(-14, -32, -13, -42, 0, -60); g.closePath(); g.stroke();
  g.restore();
}

/* satellite: two panels, a body and a lens that reads as an eye. Fits w x h (about 300 x 170). */
function satArt(g, w, h) {
  const cx = w / 2, cy = h / 2 + 8;
  for (const sd of [-1, 1]) {
    g.strokeStyle = P.ink; g.lineWidth = 6; g.beginPath(); g.moveTo(cx + sd * 34, cy); g.lineTo(cx + sd * 50, cy); g.stroke();
    g.save(); g.translate(cx + sd * 98, cy); g.fillStyle = A.blue; rr(g, -50, -32, 100, 64, 4); g.fill(); ol(g, 4);
    g.strokeStyle = 'rgba(255,250,240,0.6)'; g.lineWidth = 2; g.beginPath(); for (let i = 1; i < 4; i++) { g.moveTo(-50 + i * 25, -30); g.lineTo(-50 + i * 25, 30); } g.moveTo(-48, 0); g.lineTo(48, 0); g.stroke(); g.restore();
  }
  g.strokeStyle = P.ink; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, cy - 44); g.lineTo(cx, cy - 64); g.stroke(); g.fillStyle = P.red; g.beginPath(); g.arc(cx, cy - 68, 7, 0, 7); g.fill(); ol(g, 3);
  g.fillStyle = P.amber; rr(g, cx - 38, cy - 46, 76, 92, 12); g.fill(); ol(g, 4);
  g.fillStyle = P.white; g.beginPath(); g.arc(cx, cy, 27, 0, 7); g.fill(); ol(g, 4);
  g.fillStyle = A.blue; g.beginPath(); g.arc(cx, cy, 16, 0, 7); g.fill(); g.fillStyle = P.ink; g.beginPath(); g.arc(cx, cy, 9, 0, 7); g.fill(); g.fillStyle = P.white; g.beginPath(); g.arc(cx + 5, cy - 5, 4, 0, 7); g.fill();
}
/* the lid that closes over the satellite's lens: draw at the lens centre, k = 0 open, 1 closed */
function eyeLid(g, k, r = 27) { if (k <= 0) return; g.save(); g.beginPath(); g.arc(0, 0, r - 1, 0, 7); g.clip(); g.fillStyle = P.amber; g.fillRect(-r, -r, 2 * r, 2 * r * k); g.strokeStyle = P.ink; g.lineWidth = 4; g.beginPath(); g.moveTo(-r, -r + 2 * r * k); g.lineTo(r, -r + 2 * r * k); g.stroke(); g.restore(); }

/* desk telephone: the base and the handset are separate so the handset can be lifted */
function phoneBaseArt(g, w, h) {                         // about 260 x 170
  g.fillStyle = P.red; for (const x of [56, w - 56]) { rr(g, x - 17, 30, 34, 36, 7); g.fill(); ol(g, 5); }
  g.fillStyle = P.red; g.beginPath(); g.moveTo(40, 58); g.lineTo(w - 40, 58); g.quadraticCurveTo(w - 14, 62, w - 8, h - 22); g.quadraticCurveTo(w - 6, h - 6, w - 24, h - 6); g.lineTo(24, h - 6); g.quadraticCurveTo(6, h - 6, 8, h - 22); g.quadraticCurveTo(14, 62, 40, 58); g.closePath(); g.fill(); ol(g, 5);
  g.fillStyle = P.white; g.beginPath(); g.arc(w / 2, 112, 36, 0, 7); g.fill(); ol(g, 4);
  g.fillStyle = P.ink; for (let i = 0; i < 9; i++) { const a = -0.6 + i / 10 * 6.283; g.beginPath(); g.arc(w / 2 + Math.cos(a) * 24, 112 + Math.sin(a) * 24, 4.2, 0, 7); g.fill(); }
  g.fillStyle = P.red; g.beginPath(); g.arc(w / 2, 112, 9, 0, 7); g.fill(); ol(g, 3);
}
function handsetArt(g, w, h) {                           // about 290 x 90
  const cx = w / 2; g.lineCap = 'round';
  g.strokeStyle = P.ink; g.lineWidth = 36; g.beginPath(); g.moveTo(48, 50); g.quadraticCurveTo(cx, 2, w - 48, 50); g.stroke();
  g.strokeStyle = P.red; g.lineWidth = 26; g.beginPath(); g.moveTo(48, 50); g.quadraticCurveTo(cx, 2, w - 48, 50); g.stroke();
  for (const x of [48, w - 48]) { g.fillStyle = P.red; rr(g, x - 34, 38, 68, 44, 16); g.fill(); ol(g, 5); }
  g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 5; g.beginPath(); g.moveTo(70, 30); g.quadraticCurveTo(cx, 2, w - 70, 30); g.stroke();
}

/* warning beacon, about 150 x 170 */
function beaconArt(g, w, h) {
  const cx = w / 2;
  g.fillStyle = A.steelD; rr(g, cx - 56, h - 44, 112, 38, 8); g.fill(); ol(g, 5);
  g.fillStyle = P.red; g.beginPath(); g.moveTo(cx - 44, h - 44); g.lineTo(cx - 44, 62); g.bezierCurveTo(cx - 44, 4, cx + 44, 4, cx + 44, 62); g.lineTo(cx + 44, h - 44); g.closePath(); g.fill(); ol(g, 5);
  g.fillStyle = 'rgba(255,255,255,0.45)'; g.beginPath(); g.ellipse(cx - 18, 54, 8, 22, 0.25, 0, 7); g.fill();
  g.fillStyle = P.amber; g.beginPath(); g.arc(cx, 78, 13, 0, 7); g.fill(); ol(g, 3);
}
/* wall clock showing a few minutes past twelve, radius r, origin at its centre */
function clockArt(g, r, minutes = 7) {
  g.fillStyle = P.white; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); ol(g, 7);
  g.strokeStyle = P.ink; g.lineCap = 'butt'; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.2832, big = i % 3 === 0; g.lineWidth = big ? 6 : 3; g.beginPath(); g.moveTo(Math.sin(a) * r * 0.86, -Math.cos(a) * r * 0.86); g.lineTo(Math.sin(a) * r * (big ? 0.68 : 0.76), -Math.cos(a) * r * (big ? 0.68 : 0.76)); g.stroke(); }
  const am = minutes / 60 * 6.2832, ah = (minutes / 60) / 12 * 6.2832; g.lineCap = 'round';
  g.lineWidth = 9; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(ah) * r * 0.45, -Math.cos(ah) * r * 0.45); g.stroke();
  g.lineWidth = 6; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(am) * r * 0.66, -Math.cos(am) * r * 0.66); g.stroke();
  g.fillStyle = P.red; g.beginPath(); g.arc(0, 0, 8, 0, 7); g.fill();
}
function moonArt(g, w, h) { g.fillStyle = P.note; g.beginPath(); g.arc(w / 2, h / 2, w * 0.42, 0, 7); g.fill(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.arc(w / 2 + w * 0.2, h / 2 - w * 0.1, w * 0.36, 0, 7); g.fill(); g.globalCompositeOperation = 'source-over'; }

/* a person with no face: head, peaked cap, shoulders. Fills w x h from the top left. */
function bustArt(g, w, h, col = P.ink) {
  const cx = w / 2; g.fillStyle = col;
  g.beginPath(); g.moveTo(cx - w * 0.47, h); g.bezierCurveTo(cx - w * 0.47, h * 0.72, cx - w * 0.22, h * 0.68, cx - w * 0.12, h * 0.62); g.lineTo(cx + w * 0.12, h * 0.62); g.bezierCurveTo(cx + w * 0.22, h * 0.68, cx + w * 0.47, h * 0.72, cx + w * 0.47, h); g.closePath(); g.fill();
  rr(g, cx - w * 0.085, h * 0.5, w * 0.17, h * 0.17, 6); g.fill();
  g.beginPath(); g.ellipse(cx, h * 0.40, w * 0.165, h * 0.17, 0, 0, 7); g.fill();
  g.beginPath(); g.moveTo(cx - w * 0.26, h * 0.255); g.bezierCurveTo(cx - w * 0.30, h * 0.07, cx + w * 0.30, h * 0.07, cx + w * 0.26, h * 0.255); g.closePath(); g.fill();
  g.beginPath(); g.ellipse(cx, h * 0.285, w * 0.205, h * 0.04, 0, 0, 7); g.fill();
  g.fillStyle = P.red; g.fillRect(cx - w * 0.21, h * 0.222, w * 0.42, h * 0.03);
  g.fillStyle = P.amber; g.beginPath(); g.arc(cx, h * 0.165, w * 0.032, 0, 7); g.fill();
}
/* airliner seen from above, nose up, about 200 x 210 at s = 1, origin at the centre */
function planeTop(g, s, col = P.ink) {
  g.save(); g.scale(s, s); g.fillStyle = col;
  g.beginPath(); g.ellipse(0, 0, 13, 102, 0, 0, 7); g.fill();
  for (const sd of [-1, 1]) {
    g.beginPath(); g.moveTo(sd * 10, -22); g.lineTo(sd * 102, 36); g.lineTo(sd * 102, 50); g.lineTo(sd * 10, 22); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(sd * 6, 70); g.lineTo(sd * 40, 94); g.lineTo(sd * 40, 103); g.lineTo(sd * 6, 92); g.closePath(); g.fill();
    for (const x of [36, 64]) { rr(g, sd * x - 5, x * 0.42 - 12, 10, 24, 4); g.fill(); }
  }
  g.restore();
}
/* medal with a ribbon, about 160 x 230 */
function medalArt(g, w, h) {
  const cx = w / 2;
  g.fillStyle = P.red; g.beginPath(); g.moveTo(cx - 44, 6); g.lineTo(cx + 44, 6); g.lineTo(cx + 26, 104); g.lineTo(cx - 26, 104); g.closePath(); g.fill(); ol(g, 5);
  g.fillStyle = P.amber; g.beginPath(); g.moveTo(cx - 12, 6); g.lineTo(cx + 12, 6); g.lineTo(cx + 7, 104); g.lineTo(cx - 7, 104); g.closePath(); g.fill();
  g.fillStyle = P.amber; g.beginPath(); g.arc(cx, 158, 62, 0, 7); g.fill(); ol(g, 5);
  g.strokeStyle = 'rgba(23,19,15,0.35)'; g.lineWidth = 3; g.beginPath(); g.arc(cx, 158, 49, 0, 7); g.stroke();
  g.fillStyle = P.white; g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 17 : 40; g.lineTo(cx + Math.cos(a) * r, 158 + Math.sin(a) * r); } g.closePath(); g.fill(); ol(g, 4);
}
/* sun: disc and rays, origin at the centre. rot turns the rays. */
function sunArt(g, r, rot = 0) {
  g.save(); g.rotate(rot); g.fillStyle = P.amber; g.strokeStyle = P.ink; g.lineJoin = 'round';
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.2832; g.save(); g.rotate(a); g.beginPath(); g.moveTo(r * 1.16, -r * 0.13); g.lineTo(r * 1.58, 0); g.lineTo(r * 1.16, r * 0.13); g.closePath(); g.fill(); g.lineWidth = 4; g.stroke(); g.restore(); }
  g.restore(); g.fillStyle = '#f7c64f'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); ol(g, 5);
  g.fillStyle = 'rgba(255,255,255,0.4)'; g.beginPath(); g.arc(-r * 0.3, -r * 0.3, r * 0.3, 0, 7); g.fill();
}
/* paper cloud: origin at the centre of its flat base, about 220 x 90 at s = 1 */
function cloudArt(g, s = 1, fill = P.white) {
  g.save(); g.scale(s, s); const lobes = [[-70, -22, 36], [-28, -48, 46], [28, -40, 40], [72, -20, 32]];
  g.fillStyle = P.ink; rr(g, -112, -34, 224, 38, 19); g.fill(); for (const l of lobes) { g.beginPath(); g.arc(l[0], l[1], l[2] + 4, 0, 7); g.fill(); }
  g.fillStyle = fill; rr(g, -108, -30, 216, 30, 15); g.fill(); for (const l of lobes) { g.beginPath(); g.arc(l[0], l[1], l[2], 0, 7); g.fill(); }
  g.restore();
}
/* curved horizon of the Earth across a card: ocean, a few land shapes, a thin band of air. The limb passes through (x0, y), top at (cx, y - bulge). */
function earthLimb(g, x0, x1, y, yBot, bulge = 70) {
  const cx = (x0 + x1) / 2, half = (x1 - x0) / 2, R = (half * half + bulge * bulge) / (2 * bulge), cy = y - bulge + R;
  g.save(); g.beginPath(); g.rect(x0, y - bulge - 30, x1 - x0, yBot - (y - bulge - 30)); g.clip();
  g.fillStyle = 'rgba(188,217,230,0.55)'; g.beginPath(); g.arc(cx, cy, R + 13, 0, 7); g.fill();
  g.fillStyle = A.blue; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.fill();
  g.save(); g.beginPath(); g.arc(cx, cy, R, 0, 7); g.clip(); g.fillStyle = P.land; const r = mulberry(41);
  for (let i = 0; i < 9; i++) { const bx = x0 + (0.06 + 0.11 * i + r() * 0.04) * (x1 - x0), by = y - bulge + 34 + r() * (yBot - y + bulge - 30); g.beginPath(); g.ellipse(bx, by, 60 + r() * 90, 22 + r() * 34, r() * 0.8 - 0.4, 0, 7); g.fill(); }
  g.restore(); g.strokeStyle = P.ink; g.lineWidth = 4; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke(); g.restore();
  return { cx, cy, R, top: y - bulge };
}
/* radar scope with a turning sweep and nothing on it. Origin at the centre. */
function radarArt(g, r, t, on = 1) {
  g.fillStyle = A.scope; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
  g.save(); g.beginPath(); g.arc(0, 0, r, 0, 7); g.clip();
  if (on > 0) { const a = t * 2.6; for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(84,214,143,${0.34 * on * (1 - i / 26)})`; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, r, a - (i + 1) * 0.05, a - i * 0.05); g.closePath(); g.fill(); }
    g.strokeStyle = `rgba(84,214,143,${0.95 * on})`; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); g.stroke(); }
  g.strokeStyle = 'rgba(84,214,143,0.5)'; g.lineWidth = 2; for (const k of [0.33, 0.66]) { g.beginPath(); g.arc(0, 0, r * k, 0, 7); g.stroke(); } g.beginPath(); g.moveTo(-r, 0); g.lineTo(r, 0); g.moveTo(0, -r); g.lineTo(0, r); g.stroke();
  g.restore(); g.beginPath(); g.arc(0, 0, r, 0, 7); ol(g, 6);
}
/* the alarm screen: a dark panel that lights red and shows one line of text. Origin at its centre.
   lit 0..1, text shown when given, tIn = moment the text appeared (it lands with a punch), t = now (for the flicker). */
function alarmPanel(g, w, h, lit, text, t, tIn, o = {}) {
  g.save();
  g.fillStyle = '#0c0f10'; rr(g, -w / 2 - 14, -h / 2 - 14, w + 28, h + 28, 12); g.fill();
  const fl = lit > 0 ? 0.9 + 0.1 * Math.sin(t * 31) * Math.sin(t * 7.3) : 0, k = lit * fl;
  g.fillStyle = mixHex('#2a1512', '#d92b14', k); rr(g, -w / 2, -h / 2, w, h, 6); g.fill();
  if (k > 0) { const gr = g.createRadialGradient(0, 0, 10, 0, 0, w * 0.6); gr.addColorStop(0, `rgba(255,150,110,${0.5 * k})`); gr.addColorStop(1, 'rgba(255,90,60,0)'); g.fillStyle = gr; rr(g, -w / 2, -h / 2, w, h, 6); g.fill(); }
  g.save(); rr(g, -w / 2, -h / 2, w, h, 6); g.clip(); g.fillStyle = 'rgba(0,0,0,0.16)'; for (let y = -h / 2; y < h / 2; y += 6) g.fillRect(-w / 2, y, w, 2); g.restore();
  if (text && t >= tIn) {
    const p = 1 - easeOut(ramp(t, tIn, tIn + 0.2)), size = o.size || fit(text, w * 0.84, h * 0.62), tw = wAt(text, size);
    g.save(); g.scale(1 + p * 0.35, 1 + p * 0.35); g.globalAlpha *= clamp((t - tIn) / 0.04);
    txt(g, text, -tw / 2, capH(size) / 2, { ...HEAD, size, color: P.white, shadow: 'rgba(255,220,200,0.9)', blur: 22, dy: 0 }); g.restore();
  }
  g.strokeStyle = 'rgba(255,255,255,0.10)'; g.lineWidth = 2; rr(g, -w / 2, -h / 2, w, h, 6); g.stroke();
  g.restore();
}
/* the control room as a picture: wall, dark screen frame, rows of desks with small green screens, one seated person seen from behind.
   Drawn into w x h from the top left. The screen area is returned so the lit panel can be drawn over it. */
function bunkerArt(g, w, h) {
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#172a33'); gr.addColorStop(0.62, '#101c22'); gr.addColorStop(1, '#0a1114'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(255,255,255,0.03)'; for (let x = 0; x < w; x += 46) g.fillRect(x, 0, 2, h * 0.62);                                   // wall panels
  const sc = { x: w * 0.13, y: h * 0.10, w: w * 0.74, h: h * 0.27 };
  g.fillStyle = '#05080a'; rr(g, sc.x - 12, sc.y - 12, sc.w + 24, sc.h + 24, 8); g.fill();
  for (const sd of [0, 1]) { const x = sd ? w * 0.90 : w * 0.035; g.fillStyle = '#0b1215'; rr(g, x, h * 0.13, w * 0.065, h * 0.2, 4); g.fill(); const r = mulberry(8 + sd); for (let i = 0; i < 10; i++) { g.fillStyle = r() < 0.3 ? '#f2b45a' : '#54d68f'; g.globalAlpha = 0.25 + r() * 0.5; g.fillRect(x + 6 + (i % 2) * 16, h * 0.145 + Math.floor(i / 2) * 20, 9, 7); } g.globalAlpha = 1; }
  g.fillStyle = '#0d1518'; g.beginPath(); g.moveTo(0, h * 0.55); g.lineTo(w, h * 0.55); g.lineTo(w, h); g.lineTo(0, h); g.closePath(); g.fill();   // floor
  const row = (y, k, n) => {                                                                                                               // a row of desks, k = scale
    const dw = w * 0.2 * k, dh = h * 0.115 * k, gap = dw * 0.14, tot = n * dw + (n - 1) * gap, x0 = w / 2 - tot / 2;
    for (let i = 0; i < n; i++) {
      const x = x0 + i * (dw + gap);
      g.fillStyle = '#1c2a2f'; rr(g, x, y, dw, dh, 5 * k); g.fill(); g.fillStyle = '#0f191d'; g.fillRect(x + 4 * k, y + dh, dw - 8 * k, dh * 0.5);
      g.fillStyle = 'rgba(84,214,143,0.75)'; rr(g, x + dw * 0.12, y + dh * 0.18, dw * 0.36, dh * 0.5, 3); g.fill(); g.fillStyle = 'rgba(84,214,143,0.25)'; rr(g, x + dw * 0.56, y + dh * 0.18, dw * 0.3, dh * 0.5, 3); g.fill();
      g.fillStyle = '#f2b45a'; for (let j = 0; j < 3; j++) g.fillRect(x + dw * 0.6 + j * dw * 0.09, y + dh * 0.78, dw * 0.05, dh * 0.1);
    }
  };
  row(h * 0.47, 0.72, 4); row(h * 0.60, 0.95, 3);
  const dy = h * 0.78; g.fillStyle = '#223238'; rr(g, w * 0.14, dy, w * 0.72, h * 0.13, 8); g.fill(); g.fillStyle = '#111c20'; g.fillRect(w * 0.16, dy + h * 0.13, w * 0.68, h * 0.1);   // the front desk
  g.fillStyle = 'rgba(84,214,143,0.8)'; rr(g, w * 0.19, dy + h * 0.025, w * 0.17, h * 0.07, 4); g.fill(); g.fillStyle = 'rgba(84,214,143,0.3)'; rr(g, w * 0.64, dy + h * 0.025, w * 0.17, h * 0.07, 4); g.fill();
  const v = g.createRadialGradient(w / 2, h * 0.42, h * 0.25, w / 2, h * 0.5, h * 0.85); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.5)'); g.fillStyle = v; g.fillRect(0, 0, w, h);
  return sc;
}
/* the person at the front desk, seen from behind: chair back, shoulders, head with a cap. Origin at the middle of the seat top. */
function seatedBack(g, s = 1, col = '#05090b') {
  g.save(); g.scale(s, s); g.fillStyle = col;
  g.beginPath(); g.moveTo(-74, 150); g.bezierCurveTo(-78, 40, -58, 6, -26, -6); g.lineTo(26, -6); g.bezierCurveTo(58, 6, 78, 40, 74, 150); g.closePath(); g.fill();   // shoulders and back
  rr(g, -14, -30, 28, 30, 6); g.fill(); g.beginPath(); g.ellipse(0, -52, 30, 34, 0, 0, 7); g.fill();
  g.beginPath(); g.moveTo(-40, -70); g.bezierCurveTo(-44, -104, 44, -104, 40, -70); g.closePath(); g.fill();                                                          // cap
  g.fillStyle = '#16242a'; rr(g, -92, 60, 184, 120, 14); g.fill();                                                                                                     // chair back
  g.restore();
}
/* north-polar map (azimuthal equidistant). Returns the projector. lon0 is the meridian that points up. */
function polarMap(g, cx, cy, R, latEdge = 22, lon0 = -15) {
  const XY = (lon, lat) => { const rr_ = (90 - lat) / (90 - latEdge) * R, a = (lon - lon0) * Math.PI / 180; return [cx + rr_ * Math.sin(a), cy + rr_ * Math.cos(a) * -1]; };
  g.save(); g.beginPath(); g.arc(cx, cy, R, 0, 7); g.clip(); g.fillStyle = P.sea; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
  g.fillStyle = P.land; g.strokeStyle = 'rgba(23,19,15,0.45)'; g.lineWidth = 1.2; g.lineJoin = 'round';
  for (const poly of window.LAND) {
    let any = false; for (const p of poly) if (p[1] > latEdge - 12) { any = true; break; } if (!any) continue;
    g.beginPath(); poly.forEach((p, i) => { const q = XY(p[0], Math.max(p[1], -60)); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.closePath(); g.fill(); g.stroke();
  }
  g.strokeStyle = 'rgba(23,19,15,0.16)'; g.lineWidth = 1.5; for (const la of [40, 60, 80]) { g.beginPath(); g.arc(cx, cy, (90 - la) / (90 - latEdge) * R, 0, 7); g.stroke(); }
  g.restore(); g.beginPath(); g.arc(cx, cy, R, 0, 7); ol(g, 4);
  return XY;
}
/* points of the great circle between two places, projected with XY */
function greatCircle(XY, lon1, lat1, lon2, lat2, n = 48) {
  const v = (lo, la) => { const a = lo * Math.PI / 180, b = la * Math.PI / 180; return [Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)]; };
  const p = v(lon1, lat1), q = v(lon2, lat2), om = Math.acos(clamp(p[0] * q[0] + p[1] * q[1] + p[2] * q[2], -1, 1)), out = [];
  for (let i = 0; i <= n; i++) { const u = i / n, a = Math.sin((1 - u) * om) / Math.sin(om), b = Math.sin(u * om) / Math.sin(om), x = a * p[0] + b * q[0], y = a * p[1] + b * q[1], z = a * p[2] + b * q[2]; out.push(XY(Math.atan2(y, x) * 180 / Math.PI, Math.asin(z) * 180 / Math.PI)); }
  return out;
}
/* a number in a red disc, for the three reasons */
function numBadge(g, n, r = 54) { g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.arc(3, 5, r, 0, 7); g.fill(); g.fillStyle = P.red; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); ol(g, 5); const s = r * 1.25, w = wAt(String(n), s); txt(g, String(n), -w / 2, capH(s) / 2, { ...HEAD, size: s, color: P.white }); }
/* red light that washes the edges of the frame: screen layer, k = strength 0..1 */
function redWash(g, k) {
  if (k <= 0.003) return; g.save(); g.globalAlpha = Math.min(1, k);
  g.drawImage(cached('redwash', W / 4, H / 4, (v, w, h) => { const gr = v.createRadialGradient(w / 2, h * 0.42, h * 0.22, w / 2, h * 0.45, h * 0.72); gr.addColorStop(0, 'rgba(226,69,44,0)'); gr.addColorStop(0.6, 'rgba(226,69,44,0.22)'); gr.addColorStop(1, 'rgba(226,40,20,0.62)'); v.fillStyle = gr; v.fillRect(0, 0, w, h); }), 0, 0, W, H);
  g.restore();
}
/* a tick mark and a cross drawn as two short marker strokes, for checklists */
function tickMark(g, x, y, s, col = A.green, w = 5) { g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(x - s * 0.5, y); g.lineTo(x - s * 0.12, y + s * 0.4); g.lineTo(x + s * 0.55, y - s * 0.5); g.stroke(); g.restore(); }
/* red light on the edges of the frame while an alarm runs: stations add time windows, the screen layer asks for the strength */
const WASH = [];
function washAt(t) {
  let m = 0;
  for (const w of WASH) { if (t < w.a - 0.3 || t > w.b + 0.7) continue; const env = ramp(t, w.a - 0.05, w.a + 0.12) * (1 - ramp(t, w.b, w.b + 0.6)), pulse = w.hz ? 0.5 + 0.5 * Math.sin((t - w.a) * w.hz * 6.2832 - 1.57) : 1; m = Math.max(m, w.k * env * (0.4 + 0.6 * pulse)); }
  return m;
}
/* chalk route across the whole desk for the last wide shot: drawn under the cards, so it shows in the gaps between them.
   The last station file sets the two times. */
const ROUTE = { t0: 1e9, t1: 1e9, pts: null };
station({ id: 'route', from: 0, box: [-99999, -99999, 99999, 99999], draw: (g, t) => {
  if (t < ROUTE.t0) return;
  if (!ROUTE.pts) { const P0 = []; ROW.forEach((ry, r) => { const cols = [3, 3, 4, 3, 2][r]; for (let c = 0; c < cols; c++) P0.push([COL[c], ry - 20]); }); const out = [];
    for (let i = 0; i < P0.length - 1; i++) { const a = P0[i], b = P0[i + 1], same = a[1] === b[1]; for (let k = 0; k < 20; k++) { const u = k / 20; out.push(same ? [lerp(a[0], b[0], u), a[1] + Math.sin(u * Math.PI) * 60] : [lerp(a[0], b[0], smooth(u)), lerp(a[1], b[1], u) + Math.sin(u * Math.PI) * -120]); } } out.push(P0[P0.length - 1]); ROUTE.pts = out; }
  marker(g, ROUTE.pts, ramp(t, ROUTE.t0, ROUTE.t1), { color: P.chalk, w: 42, jit: 9, seed: boil(t), alpha: 0.82 });
} });
