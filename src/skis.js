// Skis et snowboards procéduraux pour three.js (r150+). Aucun asset externe.
// Repère : 1 unité = 1 m, spatule vers -Z, semelle vers -Y,
// origine sous le pied (milieu chaussure), semelle posée sur y = 0.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/** Cotes en millimètres. mount = position du chausseur (0 = talon, 1 = spatule). */
const RED = ['#b5382a', '#efe5d3', '#2b2a2d'];
export const SKI_SPECS = {
  slalom: { // court, très taillé, plaque de course
    name: 'Aspic SL', length: 1650, tip: 115, waist: 67, tail: 100, tipAt: 0.915, tailAt: 0.035,
    thickness: 16, tipRise: 42, tailRise: 5, tipRocker: 0.13, tailRocker: 0.04, camber: 6,
    mount: 0.45, plate: 12, graphic: 'lauze', colors: RED,
  },
  geant: { // long, peu taillé, plaque de course
    name: 'Névé GS', length: 1880, tip: 97, waist: 67, tail: 85, tipAt: 0.92, tailAt: 0.03,
    thickness: 17, tipRise: 40, tailRise: 4, tipRocker: 0.115, tailRocker: 0.03, camber: 7,
    mount: 0.45, plate: 12, graphic: 'glace', colors: RED,
  },
  freeride: { // large, gros rocker
    name: 'Isard 105', length: 1843, tip: 140, waist: 105, tail: 130,
    thickness: 13.5, tipRise: 62, tailRise: 26, tipRocker: 0.30, tailRocker: 0.18, camber: 3,
    mount: 0.46, graphic: 'cretes', colors: RED,
  },
};
/** stance = écart entre les pieds (mm) ; angles = [avant, arrière] en degrés, positifs vers la spatule. */
export const SNOWBOARD_SPECS = {
  slalom: { // alpin étroit, fixations à plaque
    kind: 'board', name: 'Aspic SL', length: 1580, tip: 238, waist: 190, tail: 232, tipAt: 0.92, tailAt: 0.04,
    thickness: 11, tipRise: 48, tailRise: 8, tipRocker: 0.13, tailRocker: 0.05, camber: 7,
    mount: 0.47, stance: 450, angles: [55, 50], binding: 'plaque', graphic: 'lauze', colors: RED,
  },
  geant: { // alpin long, grand rayon
    kind: 'board', name: 'Névé GS', length: 1850, tip: 240, waist: 205, tail: 234, tipAt: 0.93, tailAt: 0.035,
    thickness: 12, tipRise: 46, tailRise: 8, tipRocker: 0.115, tailRocker: 0.045, camber: 8,
    mount: 0.46, stance: 490, angles: [52, 48], binding: 'plaque', graphic: 'glace', colors: RED,
  },
  freeride: { // directionnel, nez large et relevé, pieds reculés
    kind: 'board', name: 'Isard 162', length: 1620, tip: 306, waist: 256, tail: 292, tipAt: 0.85, tailAt: 0.12,
    thickness: 10, tipRise: 74, tailRise: 46, tipRocker: 0.27, tailRocker: 0.17, camber: 4,
    mount: 0.475, stance: 550, angles: [21, 3], binding: 'straps', graphic: 'cretes', colors: RED,
  },
};

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };

// points les plus larges par défaut
const tipAt = (p) => p.tipAt ?? 0.90, tailAt = (p) => p.tailAt ?? 0.055;

function halfWidth(s, p) {
  const waistAt = p.mount - 0.02, TIP_AT = tipAt(p), TAIL_AT = tailAt(p);
  if (s >= TIP_AT) { const k = (s - TIP_AT) / (1 - TIP_AT); return p.tip / 2 * Math.pow(Math.max(0, 1 - Math.pow(k, 2.3)), 1 / 2.1); }
  if (s <= TAIL_AT) { const k = (TAIL_AT - s) / TAIL_AT; return p.tail / 2 * Math.pow(Math.max(0, 1 - Math.pow(k, 2.6)), 1 / 2.6); }
  // ligne de cotes : arc parabolique, arrondi près du point large
  const arc = (t, end) => lerp(p.waist, end, t * t * (1 + 0.9 * (1 - t) * t) - 0.12 * smooth((t - 0.75) / 0.25) * (1 - t)) / 2;
  return s > waistAt ? arc((s - waistAt) / (TIP_AT - waistAt), p.tip) : arc((waistAt - s) / (waistAt - TAIL_AT), p.tail);
}

function profileY(s, p) { // flèche longitudinale de la semelle, en mm
  const a = 1 - p.tipRocker, b = p.tailRocker;
  if (s > a) return p.tipRise * Math.pow((s - a) / (1 - a), 2.4);
  if (s < b) return p.tailRise * Math.pow((b - s) / b, 2.2);
  return p.camber * Math.sin(Math.PI * (s - b) / (a - b)) ** 2;
}

function thickness(s, p) {
  const d = s > p.mount ? (s - p.mount - 0.09) / (0.95 - p.mount - 0.09) : (p.mount - 0.09 - s) / (p.mount - 0.09);
  return lerp(p.thickness, s > p.mount ? 4.2 : 5, smooth(d));
}

function stations(n, p) { // plus dense vers les extrémités arrondies
  const TIP_AT = tipAt(p), TAIL_AT = tailAt(p), e = Math.max(6, Math.round(n * 0.22)), out = [];
  for (let i = 0; i <= e; i++) out.push(TAIL_AT * (1 - Math.cos(i / e * Math.PI / 2)));
  for (let i = 1; i < n; i++) out.push(lerp(TAIL_AT, TIP_AT, i / n));
  for (let i = 0; i <= e; i++) out.push(TIP_AT + (1 - TIP_AT) * Math.sin(i / e * Math.PI / 2));
  return out;
}

/** Géométrie à 4 groupes : 0 dessus, 1 chants, 2 carres, 3 semelle. */
export function createSkiGeometry(p, segments = 72) {
  const S = stations(segments, p), maxW = Math.max(p.tip, p.tail);
  const y0 = 0;
  const frame = (s) => {
    const h = 1e-3, a = Math.max(0, s - h), b = Math.min(1, s + h);
    const dy = profileY(b, p) - profileY(a, p), dz = -(b - a) * p.length, l = Math.hypot(dy, dz);
    return { y: profileY(s, p) + y0, z: (p.mount - s) * p.length, ny: -dz / l, nz: dy / l };
  };
  // section parcourue semelle gauche->droite puis dessus droite->gauche
  const section = (s) => {
    const w = halfWidth(s, p), t = thickness(s, p), e = Math.min(1.8, w), b = Math.min(2.6, w * 0.5), c = Math.min(1.1, w * 0.25);
    return {
      base: [[-w + e, 0], [0, 0], [w - e, 0]],
      edgeR: [[w - e, 0], [w, 0], [w, 2]], sideR: [[w, 2], [w - c * 0.4, t - 2]],
      top: [[w - c * 0.4, t - 2], [w - c, t - 0.7], [w - b, t], [0, t + 0.5 * Math.min(1, w / 20)], [-w + b, t], [-w + c, t - 0.7], [-w + c * 0.4, t - 2]],
      sideL: [[-w + c * 0.4, t - 2], [-w, 2]], edgeL: [[-w, 2], [-w, 0], [-w + e, 0]],
    };
  };
  const secs = S.map(section), frames = S.map(frame);
  const pos = [], uv = [], idx = [], groups = [];
  const strip = (key, flat) => {
    const m = secs[0][key].length;
    const emit = (cols) => {
      const start = pos.length / 3, k = cols.length;
      S.forEach((s, i) => cols.forEach((c) => {
        const [x, h] = secs[i][key][c], f = frames[i];
        pos.push(x / 1000, (f.y + h * f.ny) / 1000, (f.z + h * f.nz) / 1000);
        uv.push(0.5 + x / maxW, s);
      }));
      for (let i = 0; i < S.length - 1; i++) for (let j = 0; j < k - 1; j++) {
        const a = start + i * k + j, b = a + 1, c = a + k, d = c + 1;
        idx.push(a, c, b, b, c, d);
      }
    };
    if (flat) for (let j = 0; j < m - 1; j++) emit([j, j + 1]); // arêtes vives
    else emit([...Array(m).keys()]);
  };
  [[['top', false]], [['sideR', true], ['sideL', true]], [['edgeR', true], ['edgeL', true]], [['base', false]]].forEach((parts, g) => {
    const from = idx.length; parts.forEach(([k, f]) => strip(k, f)); groups.push([from, idx.length - from, g]);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); groups.forEach((g) => geo.addGroup(...g));
  geo.computeVertexNormals();
  return geo;
}

/* ---------- Décors originaux, dessinés en mm ---------- */
function noise2(seed) {
  const h = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + seed; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
  return (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = smooth(x - i), v = smooth(y - j); return lerp(lerp(h(i, j), h(i + 1, j), u), lerp(h(i, j + 1), h(i + 1, j + 1), u), v); };
}

// Marque fictive LAUZE. Lettres et symbole tracés à la main : aucune police requise.
const GLYPHS = { // polygones, hauteur 10, y vers le bas
  L: [7, [[0, 0, 2.6, 0, 2.6, 7.4, 7, 7.4, 6.4, 10, 0, 10]]],
  A: [9, [[2, 0, 7, 0, 9, 10, 6.3, 10, 6, 8.2, 3, 8.2, 2.7, 10, 0, 10], [3.9, 2.4, 3.35, 5.8, 5.65, 5.8, 5.1, 2.4]]],
  U: [8.4, [[0, 0, 2.6, 0, 2.6, 7.4, 5.8, 7.4, 5.8, 0, 8.4, 0, 8.4, 8.4, 6.8, 10, 1.6, 10, 0, 8.4]]],
  Z: [7.8, [[0.6, 0, 7.8, 0, 7.8, 2.4, 3.5, 7.4, 7.8, 7.4, 7.2, 10, 0, 10, 0, 7.6, 4.3, 2.6, 0, 2.6]]],
  E: [6.8, [[0, 0, 6.8, 0, 6.2, 2.4, 2.6, 2.4, 2.6, 3.9, 5.9, 3.9, 5.9, 6.1, 2.6, 6.1, 2.6, 7.6, 6.8, 7.6, 6.2, 10, 0, 10]]],
};
// Trois lauzes empilées, décalées
const MARK = [[4, 0, 13, 0.8, 12.2, 3.9, 3, 3.4], [1, 4.6, 14.6, 5.2, 15.4, 8.4, 0, 8], [2.4, 9.2, 17, 9.5, 16.2, 12.8, 1.6, 12.6]];
const poly = (ctx, a, ox = 0) => { for (let i = 0; i < a.length; i += 2) i ? ctx.lineTo(a[i] + ox, a[i + 1]) : ctx.moveTo(a[0] + ox, a[1]); ctx.closePath(); };

/** Symbole (17 x 12,8 unités) centré en x, y ; size = largeur. */
export function drawMark(ctx, x, y, size, color, accent = color) {
  ctx.save(); ctx.translate(x, y); ctx.scale(size / 17, size / 17); ctx.translate(-8.5, -6.4);
  MARK.forEach((m, i) => { ctx.fillStyle = i === 1 ? accent : color; ctx.beginPath(); poly(ctx, m); ctx.fill(); }); ctx.restore();
}
/** Mot LAUZE centré en x, y ; h = hauteur des lettres. */
export function drawWordmark(ctx, x, y, h, color, angle = 0) {
  const w = [...'LAUZE'].reduce((t, c) => t + GLYPHS[c][0] + 1.3, -1.3);
  ctx.save(); ctx.translate(x, y); ctx.rotate(angle); ctx.scale(h / 10, h / 10); ctx.translate(-w / 2, -5); ctx.fillStyle = color;
  let o = 0; for (const c of 'LAUZE') { ctx.beginPath(); GLYPHS[c][1].forEach((a) => poly(ctx, a, o)); ctx.fill('evenodd'); o += GLYPHS[c][0] + 1.3; }
  ctx.restore();
}

/** Décos de la gamme Lauze : chants et semelle assortis. */
export const DESIGNS = {
  lauze: { label: 'Lauze', sidewall: '#2b2a2d', base: '#b5382a' },
  cretes: { label: 'Crêtes', sidewall: '#f0a27c', base: '#2a1833' },
  soleil: { label: 'Soleil', sidewall: '#7d1f2d', base: '#7d1f2d' },
  nuit: { label: 'Nuit', sidewall: '#121015', base: '#e58aa0' },
  terrazzo: { label: 'Terrazzo', sidewall: '#c8553d', base: '#2d2f33' },
  corde: { label: 'Corde', sidewall: '#24513f', base: '#c02f6b' },
  glace: { label: 'Glace', sidewall: '#c9d3ee', base: '#33203f' },
};

function random(seed) { return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

function branding(ctx, W, L, p, color, accent, foot = color) {
  const board = p.kind === 'board', f = board ? 1.35 : clamp(W / 130, 0.7, 1);
  if (board) { drawMark(ctx, W / 2, L * 0.085, W * 0.3, color, accent); drawWordmark(ctx, W / 2, L * 0.185, W * 0.15, color); }
  else { drawMark(ctx, W / 2, L * 0.085, W * 0.5, color, accent); drawWordmark(ctx, W / 2, L * 0.235, W * 0.46, color, -Math.PI / 2); }
  ctx.fillStyle = foot; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = `700 ${15 * f}px Helvetica, Arial, sans-serif`;
  ctx.fillText(p.name.toUpperCase(), W / 2, L * 0.935);
  ctx.font = `500 ${8.5 * f}px Helvetica, Arial, sans-serif`; ctx.fillText(`${(p.length / 10).toFixed(1).replace('.0', '')} cm`, W / 2, L * 0.935 + 26 * f * (board ? 0.75 : 1));
}

const GRAPHICS = {
  // Lignes de crêtes à l'aube, de la plus lointaine à la plus proche
  cretes(ctx, W, L, cw, ch, p) {
    const g = ctx.createLinearGradient(0, 0, 0, L * 0.6);
    g.addColorStop(0, '#3a1f4d'); g.addColorStop(0.5, '#a8456a'); g.addColorStop(1, '#f7c59b');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, L);
    ctx.fillStyle = '#fff0d6'; ctx.beginPath(); ctx.arc(W * 0.6, L * 0.405, W * 0.17, 0, 7); ctx.fill();
    const n = noise2(31), far = new THREE.Color('#e9977f'), near = new THREE.Color('#24142e'), N = 11;
    for (let k = 0; k < N; k++) {
      const y = L * lerp(0.44, 0.89, k / (N - 1)), amp = 62 + 5 * k;
      ctx.fillStyle = '#' + far.clone().lerp(near, Math.pow(k / (N - 1), 0.8)).getHexString();
      ctx.beginPath(); ctx.moveTo(0, L);
      for (let x = 0; x <= W; x += 1) {
        const r = 1 - Math.abs(2 * n(x / 52 + k * 7.3, k * 3.1) - 1), d = 1 - Math.abs(2 * n(x / 15 + k * 5, k * 9.7) - 1);
        ctx.lineTo(x, y - amp * (r * 0.75 + d * 0.2 + n(x / 4, k) * 0.05) + amp * 0.5);
      }
      ctx.lineTo(W, L); ctx.fill();
    }
    branding(ctx, W, L, p, '#fff0d6', '#f0a27c');
  },
  // Anneaux chauds façon affiche de station des années 70
  soleil(ctx, W, L, cw, ch, p) {
    ctx.fillStyle = '#f3e1bf'; ctx.fillRect(0, 0, W, L);
    const cols = ['#7d1f2d', '#c8452c', '#e9803a', '#f2b36b', '#f3e1bf'], cy = L * 0.735;
    ctx.save(); ctx.beginPath(); ctx.rect(0, L * 0.35, W, L); ctx.clip();
    const radii = []; for (let r = 30, i = 0; r < L * 0.4; r += 13 + 15 * Math.abs(Math.sin(i * 0.8)), i++) radii.push(r);
    for (let i = radii.length - 1; i >= 0; i--) { ctx.fillStyle = cols[(i * 1) % 5]; ctx.beginPath(); ctx.arc(W * 0.5, cy, radii[i], 0, 7); ctx.fill(); }
    ctx.restore(); ctx.fillStyle = '#7d1f2d'; ctx.fillRect(0, L * 0.905, W, L);
    branding(ctx, W, L, p, '#7d1f2d', '#e9803a', '#f3e1bf');
  },
  // Pose longue : filés d'étoiles autour du pôle
  nuit(ctx, W, L, cw, ch, p) {
    const rnd = random(12), cx = W * 0.3, cy = L * 0.6, cols = ['#e8e4ea', '#b9b3c4', '#e58aa0', '#8d86a0'];
    ctx.fillStyle = '#121015'; ctx.fillRect(0, 0, W, L); ctx.lineCap = 'round';
    for (let i = 0; i < 620; i++) {
      const r = 5 + Math.pow(rnd(), 0.85) * L * 0.31, a = (rnd() < 0.5 ? -1 : 1) * Math.PI / 2 + (rnd() - 0.5) * Math.min(6, 330 / r), y = cy + Math.sin(a) * r;
      const fade = smooth((y - L * 0.34) / (L * 0.07)) * smooth((L * 0.91 - y) / (L * 0.05)); if (fade < 0.03) continue;
      ctx.globalAlpha = fade * (0.35 + 0.65 * rnd()); ctx.strokeStyle = cols[Math.floor(rnd() * 4)]; ctx.lineWidth = 0.6 + rnd() * rnd() * 2.4;
      const sweep = Math.min(2.4, (18 + rnd() * 60) / r); ctx.beginPath(); ctx.arc(cx, cy, r, a - sweep / 2, a + sweep / 2); ctx.stroke();
    }
    ctx.globalAlpha = 1; branding(ctx, W, L, p, '#e8e4ea', '#e58aa0');
  },
  // Éclats de pierre polie sur fond os
  terrazzo(ctx, W, L, cw, ch, p) {
    const rnd = random(5), cols = ['#c8553d', '#2d2f33', '#8a9a5b', '#e3a78e', '#6d5a7c'], done = [];
    ctx.fillStyle = '#efe8dc'; ctx.fillRect(0, 0, W, L);
    const free = (x, y, r) => !(y - r < L * 0.355 && y + r > L * 0.045) && !(y + r > L * 0.918 && y - r < L * 0.962) && done.every(([a, b, c]) => Math.hypot(x - a, y - b) > (r + c) * 0.9 + 1.5);
    for (let t = 0; t < 9000; t++) {
      const r = t < 500 ? 15 + rnd() * 11 : t < 2500 ? 6 + rnd() * 7 : 1.8 + rnd() * 3, x = rnd() * W, y = rnd() * L; if (!free(x, y, r)) continue;
      done.push([x, y, r]); ctx.fillStyle = cols[Math.floor(rnd() * 5)]; ctx.beginPath();
      const n = 5 + Math.floor(rnd() * 3), a0 = rnd() * 7;
      for (let k = 0; k < n; k++) { const a = a0 + (k + rnd() * 0.5) / n * 2 * Math.PI, q = r * (0.72 + rnd() * 0.28); ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
      ctx.fill();
    }
    branding(ctx, W, L, p, '#2d2f33', '#c8553d');
  },
  // Deux cordes d'encordement tressées
  corde(ctx, W, L, cw, ch, p) {
    ctx.fillStyle = '#e9dcc6'; ctx.fillRect(0, 0, W, L);
    const y0 = L * 0.37, per = L * 0.075, x = (y, s) => W / 2 + s * Math.sin((y - y0) / per * Math.PI) * W * 0.27, T = 27;
    const rope = (s, a, b, col, fleck) => {
      const path = (o = 0) => { ctx.beginPath(); for (let y = a; y <= b; y += 2) ctx.lineTo(x(y, s) + o, y); };
      ctx.lineCap = 'butt'; path(); ctx.strokeStyle = '#e9dcc6'; ctx.lineWidth = T + 7; ctx.stroke(); path(); ctx.strokeStyle = col; ctx.lineWidth = T; ctx.stroke();
      ctx.strokeStyle = fleck; ctx.lineWidth = 3.4; ctx.lineCap = 'round';
      // torons : hachures obliques, toutes dans le même sens
      for (let y = Math.ceil(a / 11) * 11; y < b - 4; y += 11) {
        const dx = (x(y + 1, s) - x(y - 1, s)) / 2, l = Math.hypot(dx, 1), tx = dx / l, ty = 1 / l, c = x(y, s);
        ctx.beginPath(); ctx.moveTo(c + ty * 9 - tx * 6, y - tx * 9 - ty * 6); ctx.lineTo(c - ty * 9 + tx * 6, y + tx * 9 + ty * 6); ctx.stroke();
      }
    };
    const end = y0 + per * 7, G = ['#24513f', '#8fc0a0'], M = ['#c02f6b', '#f6c7d3'];
    rope(1, y0, end, ...G); rope(-1, y0, end, ...M);
    for (let k = 1; k < 7; k += 2) rope(1, y0 + per * (k - 0.42), y0 + per * (k + 0.42), ...G);
    for (const y of [y0, end]) { ctx.fillStyle = '#24513f'; ctx.beginPath(); ctx.roundRect(W / 2 - 21, y - 13, 42, 26, 6); ctx.fill(); }
    branding(ctx, W, L, p, '#24513f', '#c02f6b');
  },
  // Glacier fracturé en séracs
  glace(ctx, W, L, cw, ch, p) {
    const n = noise2(8), h = (i, j, k) => { const r = random(i * 7919 + j * 104729 + k); r(); return r(); };
    const pts = new Map(), pt = (i, j) => { const k = i + ',' + j; if (!pts.has(k)) pts.set(k, [i + 0.1 + 0.8 * h(i, j, 1), j + 0.1 + 0.8 * h(i, j, 2), h(i, j, 3)]); return pts.get(k); };
    const c = (x) => new THREE.Color(x).getRGB({}, THREE.SRGBColorSpace), deep = c('#33203f'), ice = [c('#eef2fb'), c('#c9d3ee'), c('#a9b2de'), c('#8f86c4')];
    const img = ctx.createImageData(cw, ch), d = img.data;
    for (let j = 0, o = 0; j < ch; j++) for (let i = 0; i < cw; i++, o += 4) {
      const X = i / cw * W, Y = j / ch * L, x = X / 44 + n(X / 30, Y / 30) * 0.35, y = Y / 62 + n(X / 30 + 9, Y / 30) * 0.3, a = Math.floor(x), b = Math.floor(y);
      let f1 = 9, f2 = 9, id = 0, px = 0;
      for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { const q = pt(a + u, b + v), t = Math.hypot(q[0] - x, q[1] - y); if (t < f1) { f2 = f1; f1 = t; id = q[2]; px = x - q[0]; } else if (t < f2) f2 = t; }
      const k = Y / L, open = smooth((k - 0.33) / 0.12) * smooth((0.925 - k) / 0.1), crack = 0.03 + (1 - open) * 1.1;
      const m = smooth((f2 - f1 - crack) / 0.035 + 0.5), col = ice[Math.floor(id * 4)], sh = 1 - 0.1 * smooth(px + 0.5);
      d[o] = lerp(deep.r, col.r * sh, m) * 255; d[o + 1] = lerp(deep.g, col.g * sh, m) * 255; d[o + 2] = lerp(deep.b, col.b * sh, m) * 255; d[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0); branding(ctx, W, L, p, '#eef2fb', '#8f86c4');
  },
  // Déco de marque : un toit de lauzes qui se délite vers la spatule et le talon
  lauze(ctx, W, L, cw, ch, p) {
    const [A, B, C] = p.colors; let seed = p.length;
    const rnd = () => { seed = Math.imul(seed ^ (seed >>> 15), 2246822519) + 1013904223 | 0; return ((seed ^ (seed >>> 13)) >>> 0) / 4294967296; };
    ctx.fillStyle = A; ctx.fillRect(0, 0, W, L);
    const tone = (hex, d) => '#' + new THREE.Color(hex).offsetHSL(0, 0, d).getHexString();
    const y0 = L * 0.36, y1 = L * 0.9;
    let y = y0, tilt = 0;
    for (let row = 0; y < y1; row++) {
      const h = 15 + rnd() * 34, next = (rnd() - 0.5) * 16, cut = W * (0.24 + rnd() * 0.52), k = (y - y0) / (y1 - y0);
      const keep = 0.55 + 0.9 * Math.sin(Math.PI * clamp(k)); // densité
      [[-6, cut - 1.6], [cut + 1.6, W + 6]].forEach(([a, b]) => {
        const r = rnd(), q = rnd(); if (q > keep) return;
        ctx.fillStyle = r < 0.13 ? C : r < 0.34 ? tone(A, -0.09) : tone(B, -rnd() * 0.07);
        const t = (x) => y + tilt * (x / W - 0.5), u = (x) => y + h + next * (x / W - 0.5) - 3.2, s = (rnd() - 0.5) * 9;
        ctx.beginPath(); ctx.moveTo(a + s, t(a)); ctx.lineTo((a + b) / 2, t((a + b) / 2) - rnd() * 1.6); ctx.lineTo(b + s, t(b)); ctx.lineTo(b - s, u(b)); ctx.lineTo(a - s, u(a)); ctx.fill();
      });
      y += h; tilt = next;
    }
    branding(ctx, W, L, p, B, C);
  },
  // Disques coupés en deux, rouge et crème, tailles variables
  disques(ctx, W, L) {
    const A = '#a3232a', B = '#f5ead6';
    ctx.fillStyle = A; ctx.fillRect(0, 0, W, L);
    ctx.fillStyle = B; ctx.fillRect(0, L * 0.62, W, L);
    const R = [58, 34, 46, 22, 58, 40, 26, 52, 34, 58, 22, 46, 58, 30, 50, 38];
    let y = 215;
    R.forEach((r, i) => {
      y += r; if (y + r > L - 70) return;
      const low = y > L * 0.62, fg = low ? A : B, bg = low ? B : A, x = W / 2, a = (i * 0.62) % Math.PI;
      ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
      ctx.fillStyle = bg; ctx.beginPath(); ctx.arc(x, y, r * 0.62, a, a + Math.PI); ctx.fill();
      if (r > 44) { ctx.beginPath(); ctx.arc(x, y, r * 0.3, a + Math.PI, a + 2 * Math.PI); ctx.fill(); }
      y += r + 9;
    });
  },
  // Longs rubans ondulants dans le sens du ski, bleu nuit et rose pâle
  vagues(ctx, W, L) {
    const A = '#1f2550', B = '#f4c9cf';
    ctx.fillStyle = A; ctx.fillRect(0, 0, W, L); ctx.fillStyle = B;
    for (let k = -3; k < 7; k++) {
      const mid = (y) => k * 27 + 14 + Math.sin(y / 150) * 25 + Math.sin(y / 67 + 1) * 7;
      const half = (y) => lerp(1.2, 12.5, smooth((y - 120) / (L - 320)));
      ctx.beginPath();
      for (let y = 0; y <= L; y += 6) ctx.lineTo(mid(y) - half(y), y);
      for (let y = L; y >= 0; y -= 6) ctx.lineTo(mid(y) + half(y), y);
      ctx.fill();
    }
  },
  // Courbes de niveau d'un relief imaginaire
  contours(ctx, W, L, cw, ch) {
    const n = noise2(77), pal = ['#17332f', '#24504a', '#b4472a', '#dc7434', '#f0b56a', '#f6e6c8'].map((c) => new THREE.Color(c).getRGB({}, THREE.SRGBColorSpace));
    const img = ctx.createImageData(cw, ch), d = img.data, bands = 15, line = pal[5];
    for (let j = 0, o = 0; j < ch; j++) for (let i = 0; i < cw; i++, o += 4) {
      const x = i / cw * W, y = j / ch * L;
      const v = (n(x / 95, y / 190) * 0.68 + n(x / 42 + 9, y / 80) * 0.24 + n(x / 20, y / 34 + 5) * 0.08) * bands;
      const k = Math.floor(v), f = v - k, major = k % 5 === 0;
      const c = pal[Math.min(4, Math.max(0, Math.floor((v / bands - 0.2) * 8.2)))];
      const a = smooth(1 - Math.abs(f - 0.5) / (major ? 0.13 : 0.06)) * (major ? 0.95 : 0.55);
      d[o] = lerp(c.r, line.r, a) * 255; d[o + 1] = lerp(c.g, line.g, a) * 255; d[o + 2] = lerp(c.b, line.b, a) * 255; d[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  },
  // Tige ondulante, feuilles et corolles
  botanique(ctx, W, L) {
    const g = ctx.createLinearGradient(0, 0, 0, L);
    g.addColorStop(0, '#3b1f4f'); g.addColorStop(0.55, '#6a2f63'); g.addColorStop(1, '#b8505c');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, L);
    const stem = (y) => W / 2 + Math.sin(y / 118) * W * 0.17;
    const leaf = (x, y, a, l, w, col) => {
      ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = col;
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(l * 0.3, -w, l * 0.8, -w * 0.7, l, 0); ctx.bezierCurveTo(l * 0.8, w * 0.7, l * 0.3, w, 0, 0); ctx.fill();
      ctx.strokeStyle = 'rgba(59,31,79,.45)'; ctx.lineWidth = 0.9; ctx.beginPath(); ctx.moveTo(l * 0.08, 0); ctx.lineTo(l * 0.88, 0); ctx.stroke(); ctx.restore();
    };
    ctx.strokeStyle = '#f3dfc1'; ctx.lineWidth = 2.6; ctx.lineCap = 'round'; ctx.beginPath();
    for (let y = 105; y <= L; y += 6) y === 105 ? ctx.moveTo(stem(y), y) : ctx.lineTo(stem(y), y);
    ctx.stroke();
    const cols = ['#f3dfc1', '#ef9a7a', '#d9a7c7', '#f1c26b'];
    for (let y = 190, i = 0; y < L - 20; y += 39, i++) {
      const side = i % 2 ? 1 : -1;
      if (i % 7 !== 3) leaf(stem(y), y, side > 0 ? -0.75 : Math.PI + 0.75, 50, 14, cols[(i * 3 + (i >> 2)) % 4]);
    }
    const flower = (x, y, r, col) => {
      for (let k = 0; k < 5; k++) leaf(x, y, k * Math.PI * 0.4 - Math.PI / 2, r, r * 0.42, col);
      ctx.fillStyle = '#f1c26b'; ctx.beginPath(); ctx.arc(x, y, r * 0.17, 0, 7); ctx.fill();
    };
    flower(stem(112), 112, 47, '#f3dfc1');
    for (let i = 3; ; i += 7) { const y = 190 + i * 39; if (y > L - 40) break; flower(stem(y), y, 33, i % 2 ? '#ef9a7a' : '#f3dfc1'); }
  },
};

function canvasFor(p, height) {
  const W = Math.max(p.tip, p.tail), cv = document.createElement('canvas');
  cv.height = height; cv.width = p.kind === 'board' ? height >> 2 : height >> 3;
  const ctx = cv.getContext('2d'); ctx.scale(cv.width / W, height / p.length);
  return { cv, ctx, W };
}
function toTexture(cv, name) { const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.name = name; return t; }

/** Texture du dessus : spatule en haut du canvas. */
export function createTopsheetTexture(p, height = 2048) {
  const { cv, ctx, W } = canvasFor(p, height), k = p.kind === 'board' ? 1.5 : 1; // motifs agrandis sur les boards
  ctx.scale(k, k); GRAPHICS[p.graphic](ctx, W / k, p.length / k, cv.width, height, p);
  return toTexture(cv, p.name + ' dessus');
}
/** Semelle : grand LAUZE dans la longueur (dessiné en miroir, car vu de dessous). */
export function createBaseTexture(p, height = 1024) {
  const { cv, ctx, W } = canvasFor(p, height), L = p.length;
  ctx.fillStyle = p.base; ctx.fillRect(0, 0, W, L); ctx.translate(W, 0); ctx.scale(-1, 1);
  const hsl = new THREE.Color(p.base).getHSL({}), ink = '#' + new THREE.Color(p.base).offsetHSL(0, 0, hsl.l > 0.5 ? -0.3 : 0.45).getHexString();
  const h = Math.min(p.waist * 0.62, L * 0.55 / 4.4); drawWordmark(ctx, W / 2, L * 0.52, h, ink, -Math.PI / 2); drawMark(ctx, W / 2, L * 0.13, W * 0.42, ink);
  return toTexture(cv, p.name + ' semelle');
}

/* ---------- Fixation alpine générique (2 meshes) ---------- */
function box(w, h, l, x, y, z, m, taper = 1) {
  const g = new THREE.BoxGeometry(w, h, l), a = g.attributes.position;
  for (let i = 0; i < a.count; i++) if (a.getY(i) > 0) { a.setX(i, a.getX(i) * taper); a.setZ(i, a.getZ(i) * taper); }
  g.computeVertexNormals(); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); return o;
}
export function createBinding({ sole = 0.305, color = '#1b1d20', accent = '#d9dcdf' } = {}) {
  const g = new THREE.Group(); g.name = 'fixation';
  const A = new THREE.MeshStandardMaterial({ color, roughness: 0.5, name: 'fix-corps' });
  const B = new THREE.MeshStandardMaterial({ color: accent, roughness: 0.32, metalness: 0.75, name: 'fix-metal' });
  const f = -sole / 2, r = sole / 2;
  g.add(box(0.066, 0.012, 0.125, 0, 0.006, f + 0.005, A, 0.94), box(0.05, 0.005, 0.045, 0, 0.0145, f + 0.045, B));
  g.add(box(0.058, 0.036, 0.062, 0, 0.029, f - 0.034, A, 0.72));
  for (const s of [-1, 1]) { const w = box(0.014, 0.012, 0.042, s * 0.027, 0.036, f + 0.002, A, 0.85); w.rotation.y = s * 0.45; g.add(w); }
  const spring = (z, l) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.0125, 0.0125, l, 16), B); m.rotation.x = Math.PI / 2; m.position.set(0, 0.032, z); return m; };
  g.add(spring(f - 0.072, 0.03));
  g.add(box(0.07, 0.012, 0.165, 0, 0.006, r + 0.01, A, 0.95), box(0.074, 0.007, 0.05, 0, 0.0155, r - 0.04, B));
  g.add(box(0.056, 0.05, 0.058, 0, 0.037, r + 0.033, A, 0.78), spring(r + 0.066, 0.026));
  const lever = box(0.034, 0.009, 0.075, 0, 0.074, r + 0.062, A, 0.85); lever.rotation.x = -0.42; g.add(lever);
  for (const s of [-1, 1]) { const b = box(0.006, 0.05, 0.012, s * 0.047, 0.01, r - 0.03, B); b.rotation.x = 0.7; g.add(b); } // stop-ski
  const bar = box(0.1, 0.005, 0.008, 0, 0.026, r - 0.046, B); g.add(bar);
  return fuse(g, [A, B]);
}
function fuse(g, mats) { // un seul mesh par matériau
  const out = new THREE.Group(); out.name = 'fixation';
  for (const m of mats) {
    const geos = g.children.filter((o) => o.material === m).map((o) => { o.updateMatrix(); return o.geometry.applyMatrix4(o.matrix); });
    const mesh = new THREE.Mesh(mergeGeometries(geos), m); mesh.name = m.name; out.add(mesh);
  }
  return out;
}

/* ---------- Fixations de snowboard : orteils vers -Z avant orientation ---------- */
const boardMats = () => [
  new THREE.MeshStandardMaterial({ color: '#1b1d20', roughness: 0.55, side: THREE.DoubleSide, name: 'fix-corps' }),
  new THREE.MeshStandardMaterial({ color: '#d9dcdf', roughness: 0.32, metalness: 0.75, side: THREE.DoubleSide, name: 'fix-metal' }),
];
function arch(w, h, depth, y, z, tilt, m, thick = 0.005) { // sangle en arceau
  const g = new THREE.Group(), sh = new THREE.Shape();
  sh.absellipse(0, 0, w, h, 0, Math.PI, false); sh.absellipse(0, 0, w - thick, h - thick, Math.PI, 0, true);
  const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: false, curveSegments: 14 }).translate(0, 0, -depth / 2);
  const o = new THREE.Mesh(indexed(geo), m); o.position.set(0, y, z); o.rotation.x = tilt; return o;
}
const indexed = (g) => { g.clearGroups(); g.setIndex([...Array(g.attributes.position.count).keys()]); return g; };
export function createStrapBinding() {
  const g = new THREE.Group(), [A, B] = boardMats();
  g.add(box(0.108, 0.014, 0.235, 0, 0.007, 0, A, 0.96));
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.046, 0.046, 0.004, 28), B); disc.position.y = 0.016; g.add(disc);
  for (const s of [-1, 1]) g.add(box(0.007, 0.05, 0.15, s * 0.055, 0.03, 0.035, A));
  const shell = (r0, r1, h, y, z, tilt, m, arc) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, 18, 1, true, -arc / 2, arc), m); o.position.set(0, y, z); o.rotation.x = tilt; return o; };
  g.add(shell(0.06, 0.06, 0.03, 0.05, 0.072, 0, B, Math.PI));                      // arceau talon
  g.add(shell(0.056, 0.05, 0.185, 0.15, 0.062, -0.16, A, 2.3), shell(0.053, 0.047, 0.185, 0.15, 0.06, -0.16, A, 2.3)); // spoiler
  g.add(arch(0.058, 0.085, 0.05, 0.05, 0.005, -0.5, A), arch(0.054, 0.052, 0.034, 0.018, -0.098, 0.25, A));
  g.add(box(0.012, 0.018, 0.036, 0.061, 0.075, -0.005, B), box(0.011, 0.014, 0.026, 0.057, 0.032, -0.098, B));
  return fuse(g, [A, B]);
}
export function createPlateBinding() {
  const g = new THREE.Group(), [A, B] = boardMats();
  g.add(box(0.075, 0.012, 0.29, 0, 0.012, 0, A, 0.95));
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.055, 0.009, 28), B); disc.position.y = 0.0045; g.add(disc);
  for (const s of [-1, 1]) g.add(box(0.07, 0.014, 0.045, 0, 0.025, s * 0.112, B, 0.94));
  const bail = (z, tilt, h) => { const o = new THREE.Mesh(new THREE.TorusGeometry(0.038, 0.0032, 8, 20, Math.PI), B); o.scale.y = h; o.position.set(0, 0.025, z); o.rotation.x = tilt; return o; };
  g.add(bail(-0.125, -0.55, 1.5), bail(0.125, 0.55, 1.25));
  const lever = box(0.03, 0.008, 0.06, 0, 0.078, -0.158, A, 0.85); lever.rotation.x = 0.9; g.add(lever);
  return fuse(g, [A, B]);
}

const cache = new Map(), bindingCache = {};
const binding = (k, make) => (bindingCache[k] ??= make()).clone();
function parts(p, segments, textureSize) {
  const key = JSON.stringify([p, segments, textureSize]);
  if (!cache.has(key)) cache.set(key, {
    geo: createSkiGeometry(p, segments),
    mats: [
      new THREE.MeshPhysicalMaterial({ name: 'dessus', map: createTopsheetTexture(p, textureSize), roughness: 0.42, clearcoat: 0.6, clearcoatRoughness: 0.22 }),
      new THREE.MeshStandardMaterial({ name: 'chants', color: p.sidewall, roughness: 0.6 }),
      new THREE.MeshStandardMaterial({ name: 'carres', color: '#c9ced3', roughness: 0.28, metalness: 0.95 }),
      new THREE.MeshStandardMaterial({ name: 'semelle', map: createBaseTexture(p, textureSize / 2), roughness: 0.35 }),
    ],
  });
  return cache.get(key);
}
function resolve(model, specs, graphic) {
  const p = typeof model === 'string' ? specs[model] : model;
  if (!p) throw new Error(`Modèle inconnu : ${model}`);
  const g = graphic ?? p.graphic;
  if (!GRAPHICS[g]) throw new Error(`Déco inconnue : ${g}`);
  const { label, ...theme } = DESIGNS[g] ?? {};
  return { base: '#23262b', sidewall: '#2b2a2d', ...p, ...theme, graphic: g };
}
function assemble(p, segments, textureSize, name) {
  const { geo, mats } = parts(p, segments, textureSize), g = new THREE.Group();
  g.name = p.name; g.userData = { spec: p };
  const m = new THREE.Mesh(geo, mats); m.name = name; g.add(m); return g;
}
const shadows = (g) => { g.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g; };

/**
 * Un ski. model : 'slalom' | 'geant' | 'freeride' | objet de cotes personnalisé.
 * options : graphic (une clé de DESIGNS), bindings, segments (24 = mobile/lointain, 72 = défaut), textureSize.
 * Géométries, textures et matériaux sont partagés entre instances.
 */
export function createSki(model, { bindings = true, segments = 72, textureSize = 2048, graphic } = {}) {
  const p = resolve(model, SKI_SPECS, graphic), g = assemble(p, segments, textureSize, 'ski');
  if (bindings) {
    const plate = p.plate ?? 0, y = (profileY(p.mount, p) + p.thickness) / 1000;
    const b = binding('ski' + plate, () => {
      const f = createBinding();
      if (plate) { f.children.forEach((m) => m.geometry.translate(0, plate / 1000, 0)); const m = f.children[0]; m.geometry = mergeGeometries([m.geometry, new THREE.BoxGeometry(0.062, plate / 1000 + 0.003, 0.56).translate(0, plate / 2000 - 0.0015, 0.01)]); }
      return f;
    });
    b.position.y = y; g.add(b);
  }
  return shadows(g);
}

/**
 * Un snowboard. Mêmes modèles et options que createSki, plus
 * stance : 'regular' (pied gauche devant) | 'goofy' (pied droit devant).
 * Origine entre les deux pieds ; fixations nommées 'avant' et 'arriere'.
 */
export function createSnowboard(model, { bindings = true, segments = 72, textureSize = 2048, graphic, stance = 'regular' } = {}) {
  const p = resolve(model, SNOWBOARD_SPECS, graphic), g = assemble(p, segments, textureSize, 'snowboard');
  if (bindings) ['avant', 'arriere'].forEach((name, i) => {
    const b = binding(p.binding, p.binding === 'plaque' ? createPlateBinding : createStrapBinding), z = (i ? 1 : -1) * p.stance / 2, s = p.mount - z / p.length;
    b.name = name; b.position.set(0, (profileY(s, p) + thickness(s, p) - 0.3) / 1000, z / 1000);
    b.rotation.y = (stance === 'goofy' ? 1 : -1) * (90 - p.angles[i]) * Math.PI / 180; g.add(b);
  });
  return shadows(g);
}

/** Une paire : groupe avec enfants nommés 'gauche' et 'droit' (animables séparément). */
export function createSkiPair(model, { stance = 0.22, ...opts } = {}) {
  const pair = new THREE.Group();
  [['gauche', -1], ['droit', 1]].forEach(([n, s]) => { const k = createSki(model, opts); k.name = n; k.position.x = s * stance / 2; pair.add(k); });
  pair.name = 'paire'; return pair;
}
