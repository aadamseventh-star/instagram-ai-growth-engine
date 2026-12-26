import * as THREE from 'three';
import { materials } from './materials.js';
import { pm, rbox, cyl, sph, std, shade, RAIL_Y, GAUGE } from './trainprops.js';
import { glowSprite } from './props.js';
import { torsoR } from './human.js';
import { rng } from './textures.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
export function rod(a, b, r, mat, seg = 12) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, seg), mat); m.set = (p, q) => { const d = q.clone().sub(p), l = d.length(); m.position.copy(p).add(q).multiplyScalar(0.5); m.scale.set(1, l, 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.divideScalar(l || 1)); }; m.set(a, b); m.castShadow = m.receiveShadow = true; return m; }
// ---- get-up ----
export function turtle() {
  const g = new THREE.Group(), sh = std(0x4f7a35, 0.5, 0, { clearcoat: 0.5 }), sk = std(0x9dbb5c, 0.6), bl = std(0xe0cf8c, 0.6), d = std(0x35551f, 0.5), k = std(0x111111, 0.2); const limbs = [];
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.26, 40, 20, 0, 6.2832, 0, 1.57), sh); dome.scale.set(0.95, 0.72, 1.15); g.add(dome);
  for (const [x, z] of [[0, 0], [0.12, 0.09], [-0.12, 0.09], [0.12, -0.1], [-0.12, -0.1], [0, 0.18], [0, -0.19]]) { const y = 0.72 * Math.sqrt(Math.max(0, 0.0676 - (x / 0.95) ** 2 - (z / 1.15) ** 2)); g.add(sph(0.062, d, [x, y - 0.012, z], [1, 0.35, 1], 6)); }
  const belly = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.05, 40), bl); belly.scale.z = 1.18; belly.position.y = -0.01; g.add(belly);
  const hd = new THREE.Group(); hd.position.set(0, 0.03, 0.28); g.add(hd); hd.add(cyl(0.045, 0.12, sk, [0, 0, 0.03], 'z'), sph(0.075, sk, [0, 0.02, 0.12], [0.9, 0.9, 1.1])); for (const s of [-1, 1]) hd.add(sph(0.018, k, [s * 0.04, 0.05, 0.175]));
  for (const [x, z] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { const l = new THREE.Group(); l.position.set(x * 0.2, 0.0, z * 0.18); l.add(sph(0.06, sk, [x * 0.07, 0, z * 0.05], [1.4, 0.6, 1])); g.add(l); limbs.push(l); }
  g.update = t => { limbs.forEach((l, i) => { l.rotation.z = Math.sin(t * 9 + i * 1.9) * 0.6; l.rotation.y = Math.cos(t * 7 + i) * 0.35; }); hd.rotation.x = Math.sin(t * 5) * 0.3; };
  return shade(g);
}
export function horse() {
  const g = new THREE.Group(), b = std(0x7a4a2a, 0.6, 0, { sheen: 0.5 }), dk = std(0x2c1a10, 0.8), wh = std(0xf0e6d8, 0.6), sad = std(0x8e1f1f, 0.6), k = std(0x0c0c0c, 0.15);
  g.add(sph(0.36, b, [0, 1.15, 0], [0.8, 0.88, 1.75])); g.add(sph(0.33, b, [0, 1.2, 0.45], [0.8, 1, 0.9]), sph(0.35, b, [0, 1.2, -0.42], [0.85, 0.95, 0.9]));
  g.add(rod(V(0, 1.3, 0.55), V(0, 1.85, 0.92), 0.14, b, 24)); g.add(sph(0.17, b, [0, 1.92, 0.98], [0.75, 0.9, 1]), sph(0.125, b, [0, 1.78, 1.2], [0.8, 0.8, 1.5]), sph(0.1, wh, [0, 1.74, 1.34], [0.85, 0.8, 0.8]));
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.15, 12), b); e.position.set(s * 0.075, 2.12, 0.93); g.add(e); g.add(sph(0.026, k, [s * 0.118, 1.95, 1.06])); for (const z of [0.5, -0.5]) { g.add(rod(V(s * 0.17, 1.05, z), V(s * 0.17, 0.52, z + 0.02), 0.085, b, 16), rod(V(s * 0.17, 0.52, z + 0.02), V(s * 0.17, 0.1, z), 0.052, b, 16), cyl(0.07, 0.11, dk, [s * 0.17, 0.055, z + 0.01], 'y')); } }
  for (let i = 0; i < 9; i++) { const u = i / 8; g.add(sph(0.075, dk, [0, 1.42 + u * 0.66, 0.5 + u * 0.4 - 0.1], [0.4, 1, 1], 12)); }
  for (let i = 0; i < 6; i++) g.add(sph(0.075 - i * 0.005, dk, [0, 1.32 - i * 0.13, -0.74 - Math.sin(i / 2) * 0.07], [0.7, 1.2, 0.7], 12));
  g.add(sph(0.3, sad, [0, 1.27, 0], [0.98, 0.76, 0.95]), sph(0.09, sad, [0, 1.53, 0.23], [1.3, 0.9, 0.5]), sph(0.1, sad, [0, 1.54, -0.24], [1.6, 0.9, 0.5]));
  return shade(g);
}
export function crane() { // mast at the origin, jib along +z
  const M = materials(), g = new THREE.Group();
  g.add(rbox(0.22, 4.6, 0.22, M.wood, [0, 2.3, 0], 0.02), rbox(1.6, 0.14, 0.3, M.wood, [0, 0.07, 0], 0.02), rbox(0.3, 0.14, 1.6, M.wood, [0, 0.07, 0], 0.02), rbox(0.18, 0.2, 2.9, M.wood, [0, 4.4, 1.15], 0.02));
  const br = rbox(0.12, 0.12, 1.7, M.woodDark, [0, 3.85, 0.62], 0.02); br.rotation.x = -0.78; g.add(br); g.add(cyl(0.16, 0.1, M.woodDark, [0, 4.25, 2.45]));
  return shade(g);
}
export function floorScale() { // dial scale with a 0-100 lb face
  const M = pm(), g = new THREE.Group(), c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#fbfaf5'; x.beginPath(); x.arc(256, 256, 256, 0, 7); x.fill(); x.fillStyle = '#15181d'; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (let i = 0; i <= 50; i++) { const a = -2.36 + i / 50 * 4.71, r = i % 5 ? 218 : 200; x.lineWidth = i % 5 ? 4 : 9; x.beginPath(); x.moveTo(256 + Math.sin(a) * 238, 256 - Math.cos(a) * 238); x.lineTo(256 + Math.sin(a) * r, 256 - Math.cos(a) * r); x.stroke(); if (i % 10 === 0) { x.font = '700 50px Cap, sans-serif'; x.fillText(String(i * 2), 256 + Math.sin(a) * 158, 256 - Math.cos(a) * 158); } }
  x.font = '700 46px Cap, sans-serif'; x.fillStyle = '#c3151b'; x.fillText('LB', 256, 370);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  g.add(rbox(1.3, 0.16, 1.1, M.blue, [0, 0.08, 0], 0.05), rbox(1.15, 0.06, 0.95, M.grey, [0, 0.19, 0], 0.02));
  g.add(cyl(0.42, 0.14, M.blue, [0, 0.36, 0.78], 'z', 48)); const f = new THREE.Mesh(new THREE.CircleGeometry(0.37, 48), new THREE.MeshStandardMaterial({ map: t, roughness: 0.4 })); f.position.set(0, 0.36, 0.852); g.add(f);
  const n = new THREE.Group(); n.position.set(0, 0.36, 0.865); const nb = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.27, 0.008), new THREE.MeshStandardMaterial({ color: 0xc3151b })); nb.position.y = 0.11; n.add(nb); g.add(n, cyl(0.03, 0.03, M.black, [0, 0.36, 0.865], 'z'));
  g.set = lb => { n.rotation.z = 2.36 - lb / 100 * 4.71; }; g.set(0); return shade(g);
}
export function balance() { // see-saw along x; tilt(a)
  const M = pm(), W = materials(), g = new THREE.Group(), b = new THREE.Group(); b.position.y = 0.55; g.add(b);
  const c = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.55, 4), M.blue); c.position.y = 0.275; c.rotation.y = 0.785; g.add(c); b.add(rbox(3.1, 0.09, 0.62, W.wood, [0, 0.04, 0], 0.02));
  g.beam = b; shade(g); return g;
}
export function fireKit(h) { // helmet, air tank, stripes on a dressed human
  const M = pm(), hel = std(0xc21d1d, 0.3, 0, { clearcoat: 0.8 }), hd = h.j.head, ch = h.j.chest;
  const d = new THREE.Mesh(new THREE.SphereGeometry(0.128, 40, 20, 0, 6.2832, 0, 1.5), hel); d.scale.set(0.95, 1.05, 1.1); d.position.set(0, 0.125, -0.005); hd.add(d); const br = cyl(0.165, 0.014, hel, [0, 0.13, -0.01], 'y', 40); br.scale.z = 1.25; hd.add(br); hd.add(sph(0.034, M.yellow, [0, 0.19, 0.125], [1, 1.2, 0.4]));
  ch.add(cyl(0.095, 0.44, M.yellow, [0, 0.12, -0.235], 'y'), sph(0.095, M.yellow, [0, 0.34, -0.235]), cyl(0.03, 0.08, M.grey, [0, 0.45, -0.235], 'y'));
  for (const s of [-1, 1]) ch.add(rbox(0.045, 0.36, 0.02, M.black, [s * 0.1, 0.13, 0.135], 0.008));
  for (const k of ['l', 'r']) { h.j[k + 'El'].add(cyl(0.055, 0.045, M.white, [0, -0.17, 0], 'y')); h.j[k + 'Kn'].add(cyl(0.069, 0.05, M.white, [0, -0.28, 0], 'y')); }
  shade(h.root);
}
export function backpack() { const g = new THREE.Group(), a = std(0x4d6b3a, 0.85), b = std(0x33482a, 0.85), r = std(0xb8532b, 0.8); g.add(rbox(0.52, 0.75, 0.36, a, [0, 0.1, -0.34], 0.08), rbox(0.4, 0.3, 0.14, b, [0, -0.05, -0.56], 0.05), cyl(0.13, 0.62, r, [0, 0.58, -0.34], 'x')); for (const s of [-1, 1]) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.024, 8, 24, 3.6), b); t.scale.set(0.72, 1.05, 1); t.rotation.y = Math.PI / 2; t.position.set(s * 0.13, 0.14, -0.05); t.rotation.x = 0; g.add(t); } return shade(g); }
export const LADDER = { len: 7.2, step: 0.36, c: Math.cos(0.42), s: Math.sin(0.42) };
export const rungAt = i => V(0, i * LADDER.step * LADDER.c, i * LADDER.step * LADDER.s); // leans towards +z
export function ladder() { const M = materials(), g = new THREE.Group(), top = V(0, LADDER.len * LADDER.c, LADDER.len * LADDER.s); for (const s of [-1, 1]) g.add(rod(V(s * 0.3, 0, 0), top.clone().setX(s * 0.3), 0.04, M.wood)); for (let i = 1; i * LADDER.step < LADDER.len - 0.1; i++) { const p = rungAt(i); g.add(rod(p.clone().setX(-0.3), p.clone().setX(0.3), 0.024, M.woodDark)); } return g; }
export function castleWall(w = 6, h = 7, d = 0.8) { const g = new THREE.Group(), a = std(0xa9a69e, 0.95), r = rng(8), im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.76, 0.37, d), a, 400), m = new THREE.Matrix4(), col = new THREE.Color(); let n = 0; for (let y = 0; y < h; y += 0.4) for (let x = -w / 2; x < w / 2; x += 0.8) { if (n >= 400) break; im.setMatrixAt(n, m.makeTranslation(x + (Math.round(y / 0.4) % 2) * 0.4, y + 0.2, (r() - 0.5) * 0.06)); im.setColorAt(n++, col.setScalar(0.78 + r() * 0.25)); } im.count = n; g.add(im, rbox(w, h - 0.1, d - 0.12, std(0x74716a, 1), [0.2, h / 2, 0], 0.01)); return shade(g); }
// ---- coin ----
export function coin(r = 0.0125, h = 0.002) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); const bump = document.createElement('canvas'); bump.width = bump.height = 512; const y = bump.getContext('2d');
  x.fillStyle = '#d9914f'; x.fillRect(0, 0, 512, 512);
  for (const q of [x, y]) { const s = q === x ? ['#b06a30', '#f3bd82'] : ['#777', '#fff']; if (q === y) { q.fillStyle = '#777'; q.fillRect(0, 0, 512, 512); } q.strokeStyle = s[1]; q.lineWidth = 30; q.beginPath(); q.arc(256, 256, 236, 0, 7); q.stroke(); q.fillStyle = s[1]; for (let i = 0; i < 40; i++) { const a = i / 40 * 6.2832; q.beginPath(); q.arc(256 + Math.cos(a) * 200, 256 + Math.sin(a) * 200, 7, 0, 7); q.fill(); } q.font = '900 270px Cap, sans-serif'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText('1', 250, 270); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const b = new THREE.CanvasTexture(bump);
  const face = std(0xffffff, 0.28, 0.9, { map: t, bumpMap: b, bumpScale: 3 }), edge = std(0xd98a4a, 0.3, 1);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 96, 1), [edge, face, face]); m.castShadow = m.receiveShadow = true; return m;
}
// detailed wheel on a rail for close-ups: axle along x, tread touches y = 0 at x = 0, flange on the -x side (towards the track centre)
export function bigWheel() {
  const g = new THREE.Group(), st = std(0x83878e, 0.35, 0.9), tr = std(0xc6cace, 0.18, 1), R = 0.46, fl = std(0x9aa0a8, 0.25, 0.9, { emissive: 0xff5a10, emissiveIntensity: 0 });
  const L = (pts, mat) => { const m = new THREE.Mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), 128), mat); m.rotation.z = -Math.PI / 2; g.add(m); return m; }; // lathe y -> +x
  L([[R - 0.06, 0.07], [R - 0.012, 0.07], [R - 0.003, 0.06], [R, -0.03]], tr); L([[R - 0.07, -0.032], [R, -0.03], [R + 0.008, -0.036], [R + 0.026, -0.042], [R + 0.03, -0.05], [R + 0.024, -0.06], [R - 0.07, -0.062]], fl);
  L([[0.1, 0.035], [0.16, 0.0], [0.3, -0.015], [R - 0.065, 0.03], [R - 0.06, 0.07]], st); L([[0.1, -0.03], [0.16, -0.035], [0.3, -0.045], [R - 0.07, -0.05], [R - 0.07, -0.062]], st);
  g.add(cyl(0.12, 0.2, st, [0, 0, 0], 'x', 48), cyl(0.075, 0.26, std(0x33363b, 0.4, 0.8), [0, 0, 0], 'x', 32)); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; g.add(cyl(0.02, 0.23, tr, [0, Math.cos(a) * 0.095, Math.sin(a) * 0.095], 'x', 12)); const h = cyl(0.045, 0.1, std(0x202226, 0.7), [-0.008, Math.cos(a) * 0.24, Math.sin(a) * 0.24], 'x', 24); g.add(h); }
  g.position.y = R; g.traverse(o => { if (o.isMesh) { o.material.side = THREE.DoubleSide; o.castShadow = o.receiveShadow = true; } }); g.flange = fl; g.R = R; return g;
}
export function bigRail(len = 6) { // top at y = 0
  const s = new THREE.Shape(); s.moveTo(-0.075, -0.17); s.lineTo(0.075, -0.17); s.lineTo(0.075, -0.158); s.lineTo(0.012, -0.14); s.lineTo(0.01, -0.045); s.lineTo(0.036, -0.034); s.lineTo(0.036, -0.008); s.quadraticCurveTo(0.034, 0, 0.026, 0); s.lineTo(-0.026, 0); s.quadraticCurveTo(-0.034, 0, -0.036, -0.008); s.lineTo(-0.036, -0.034); s.lineTo(-0.01, -0.045); s.lineTo(-0.012, -0.14); s.lineTo(-0.075, -0.158); s.closePath();
  const g = new THREE.Group(), e = new THREE.ExtrudeGeometry(s, { depth: len, bevelEnabled: false, curveSegments: 6 }); e.translate(0, 0, -len / 2); g.add(new THREE.Mesh(e, std(0xa9acb2, 0.3, 1)));
  const tie = std(0x6b4a33, 0.9), n = Math.floor(len / 0.6); for (let i = 0; i < n; i++) g.add(rbox(1.6, 0.14, 0.24, tie, [-0.45, -0.243, (i - n / 2 + 0.5) * 0.6], 0.015)); g.add(rbox(3.4, 0.1, len, std(0x8d8a86, 1), [-0.45, -0.3, 0], 0.01)); return shade(g);
}
export function warnSign() { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#c3151b'; x.beginPath(); x.moveTo(256, 20); x.lineTo(500, 470); x.lineTo(12, 470); x.closePath(); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.moveTo(256, 110); x.lineTo(425, 425); x.lineTo(87, 425); x.closePath(); x.fill(); x.fillStyle = '#111'; x.font = '900 250px Cap, sans-serif'; x.textAlign = 'center'; x.fillText('!', 256, 408);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const g = new THREE.Group(), p = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.95), new THREE.MeshStandardMaterial({ map: t, alphaTest: 0.5, roughness: 0.4, side: THREE.DoubleSide })); p.position.set(0, 1.75, 0.045); g.add(p, cyl(0.035, 2.0, pm().grey, [0, 1.0, 0], 'y')); return shade(g); }
// ---- jump ----
export const CAR = { len: 9, w: 2.7, h: 2.55, floor: 1.15 };
export function carriage() { // passenger carriage, open on the -x side, moves along +z; floor at y = 0 of the group
  const g = new THREE.Group(), { len: L, w: W, h: H } = CAR, X = W / 2, cr = std(0xe9e4d8, 0.6), red = std(0xc8201a, 0.4, 0.1, { clearcoat: 0.6 }), fl = std(0x54606e, 0.7), bl = std(0x2456a8, 0.75), dk = std(0x23262b, 0.6), wood = std(0x9a6a3e, 0.6), st = std(0xc9ccd1, 0.25, 1), lit = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.7, 1.6, 1.4) });
  g.add(rbox(W, 0.14, L, fl, [0, -0.07, 0], 0.02), rbox(W + 0.06, 0.24, L + 0.1, red, [0, -0.26, 0], 0.03)); for (let i = 0; i < 15; i++) g.add(rbox(0.9, 0.012, 0.05, dk, [0, 0.002, -L / 2 + 0.3 + i * 0.6], 0.004));
  g.add(rbox(0.1, 0.9, L, cr, [X, 0.45, 0], 0.02), rbox(0.1, 0.7, L, cr, [X, H - 0.35, 0], 0.02), rbox(0.13, 0.12, L, wood, [X - 0.02, 0.92, 0], 0.02)); for (let i = 0; i <= 5; i++) g.add(rbox(0.12, 1.0, 0.32, cr, [X, 1.4, -L / 2 + i * L / 5], 0.02));
  g.add(rbox(W, 0.12, L, cr, [0, H + 0.03, 0], 0.03), rbox(W + 0.1, 0.12, L + 0.1, red, [0, H + 0.14, 0], 0.05)); for (let i = 0; i < 5; i++) g.add(rbox(0.32, 0.04, 1.0, lit, [0.2, H - 0.04, -L / 2 + 0.9 + i * 1.8], 0.01));
  for (const s of [-1, 1]) { g.add(rbox(W, H, 0.12, cr, [0, H / 2, s * (L / 2)], 0.02), rbox(0.85, 2.0, 0.04, wood, [0, 1.0, s * (L / 2 - 0.08)], 0.02), rbox(0.45, 0.6, 0.05, dk, [0, 1.45, s * (L / 2 - 0.09)], 0.02), sph(0.035, st, [0.32, 1.0, s * (L / 2 - 0.13)])); }
  for (let i = 0; i < 6; i++) { const z = -L / 2 + 1.05 + i * 1.38; g.add(rbox(0.62, 0.16, 0.55, bl, [X - 0.42, 0.46, z], 0.05), rbox(0.62, 0.75, 0.14, bl, [X - 0.42, 0.85, z - 0.28], 0.05), rbox(0.56, 0.18, 0.12, std(0xf0ece0, 0.8), [X - 0.42, 1.2, z - 0.27], 0.04), rbox(0.5, 0.4, 0.4, dk, [X - 0.42, 0.2, z], 0.03)); }
  g.add(cyl(0.022, L, st, [0.62, 2.12, 0], 'z')); shade(g); g.traverse(o => { if (o.isMesh && o.position.y > H - 0.1) o.castShadow = false; }); return g;
}
export function scenery(seed = 4) { // things that rush past; update(distance)
  const g = new THREE.Group(), r = rng(seed), it = [], tk = std(0x6b4a33, 0.9), gr = [std(0x4f8f3d, 0.9), std(0x3d7a3c, 0.9), std(0x6ea34a, 0.9)], P = 72; g.add(new THREE.Mesh(new THREE.PlaneGeometry(80, 160).rotateX(-Math.PI / 2).translate(42.1, 0.01, 0), std(0x86b85c, 1)), new THREE.Mesh(new THREE.PlaneGeometry(80, 160).rotateX(-Math.PI / 2).translate(-42.1, 0.01, 0), std(0x86b85c, 1)));
  for (let i = 0; i < 44; i++) { const t = new THREE.Group(), x = 5 + r() * 16, s = 0.8 + r() * 0.9; t.add(cyl(0.12, 1.2, tk, [0, 0.6, 0], 'y', 10)); if (r() > 0.5) for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.95 - k * 0.22, 1.2, 14), gr[i % 3]); c.position.y = 1.5 + k * 0.7; t.add(c); } else t.add(sph(0.95, gr[i % 3], [0, 2.0, 0], [1, 1.1, 1], 16), sph(0.6, gr[(i + 1) % 3], [0.5, 1.6, 0.2], [1, 1, 1], 14)); t.scale.setScalar(s); t.position.x = x; g.add(t); it.push([t, r() * P]); }
  for (let i = 0; i < 9; i++) { const t = new THREE.Group(); t.add(cyl(0.08, 6, std(0x55585e, 0.6, 0.5), [0, 3, 0], 'y', 10), cyl(0.05, 1.6, std(0x55585e, 0.6, 0.5), [-0.7, 5.6, 0], 'x', 8)); t.position.x = 3.3; g.add(t); it.push([t, i * 8]); }
  for (let i = 0; i < 8; i++) { const h = sph(7, std(0x6b9f63, 1), [40 + r() * 12, -1.5, 0], [1.3, 0.8, 1.7], 24); g.add(h); it.push([h, r() * P * 2, 0.18]); }
  g.update = d => { for (const [o, z, k = 1] of it) { const Q = k < 1 ? P * 2 : P; o.position.z = (((z - d * k) % Q) + Q) % Q - Q / 2; } }; return g;
}
export function arrow3d(color, len = 1) { const g = new THREE.Group(), m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.35, clearcoat: 0.7, emissive: color, emissiveIntensity: 0.45 }); const s = cyl(0.055, len - 0.26, m, [0, 0, (len - 0.26) / 2], 'z'), h = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.28, 32), m); h.rotation.x = Math.PI / 2; h.position.z = len - 0.14; g.add(s, h); return shade(g); }
export function planet(R = 2.2) {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const x = c.getContext('2d'), r = rng(12); x.fillStyle = '#1f6fc4'; x.fillRect(0, 0, 2048, 1024);
  for (let k = 0; k < 15; k++) { const cx = r() * 2048, cy = 170 + r() * 680, s = 50 + r() * 110; for (let i = 0; i < 40; i++) { const a = r() * 6.28, d = r() * s, px = cx + Math.cos(a) * d * 1.7, py = cy + Math.sin(a) * d; x.fillStyle = ['#4c9a45', '#5fae4d', '#3f873e', '#b7a35a'][Math.floor(r() * 3.3)]; for (const o of [0, 2048, -2048]) { x.beginPath(); x.ellipse(px + o, py, 20 + r() * s * 0.45, 16 + r() * s * 0.36, r() * 3, 0, 7); x.fill(); } } }
  x.fillStyle = '#f2f6fa'; x.fillRect(0, 0, 2048, 60); x.fillRect(0, 964, 2048, 60); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const g = new THREE.Group(), e = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 64), std(0xffffff, 0.6, 0, { map: t, clearcoat: 0.3 })); e.receiveShadow = true; g.add(e); g.ball = e;
  const cl = std(0xffffff, 0.9); for (let i = 0; i < 16; i++) { const p = new THREE.Vector3(r() - 0.5, r() * 0.8 - 0.4, r() - 0.5).normalize(), q = new THREE.Group(); for (let k = 0; k < 4; k++) q.add(sph(0.09 + r() * 0.07, cl, [(k - 1.5) * 0.13, 0, r() * 0.08], [1.2, 0.6, 1], 14)); q.position.copy(p.multiplyScalar(R * 1.09)); q.lookAt(0, 0, 0); q.rotateX(Math.PI / 2); e.add(q); }
  const gl = glowSprite(0x5aaeff, R * 3.1); gl.material.opacity = 0.32; g.add(gl); return g;
}
export function stars(n = 700, seed = 3) { const r = rng(seed), p = [], g = new THREE.BufferGeometry(); for (let i = 0; i < n; i++) p.push(...V(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(60).toArray()); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.85 })); m.frustumCulled = false; return m; }
// ---- lightning ----
const boltMat = (c, k) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), toneMapped: false });
function jag(a, b, r, amp, n) { let p = [a, b]; for (let k = 0, w = amp; k < n; k++, w *= 0.55) { const q = [p[0]]; for (let i = 1; i < p.length; i++) { const m = p[i - 1].clone().lerp(p[i], 0.4 + r() * 0.2); m.add(V(r() - 0.5, (r() - 0.5) * 0.5, r() - 0.5).multiplyScalar(w * 2)); q.push(m, p[i]); } p = q; } return p; }
function poly(points, r, mat, taper = 0) { const path = new THREE.CurvePath(); for (let i = 1; i < points.length; i++) path.add(new THREE.LineCurve3(points[i - 1], points[i])); const m = new THREE.Mesh(new THREE.TubeGeometry(path, points.length * 2, r, 6, false), mat); return m; }
export function bolt(a, b, { r = 0.035, amp = 0.55, seed = 1, variants = 3, branches = 4, color = 0x9fc4ff } = {}) { // update(alpha, t) flickers between variants
  const g = new THREE.Group(), core = boltMat(0xffffff, 1.6), halo = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  for (let v = 0; v < variants; v++) { const k = rng(seed * 37 + v * 11 + 1), s = new THREE.Group(), L = a.distanceTo(b), p = jag(a, b, k, amp, 5); s.add(poly(p, r, core), poly(p, r * 2.6, halo)); for (let i = 0; i < branches; i++) { const q = p[Math.floor(k() * p.length * 0.75)], e = q.clone().add(b.clone().sub(a).multiplyScalar(0.12 + k() * 0.16)).add(V(k() - 0.5, 0, k() - 0.5).multiplyScalar(L * 0.4)); const bp = jag(q, e, k, amp * 0.4, 4); s.add(poly(bp, r * 0.45, core), poly(bp, r * 1.3, halo)); } g.add(s); }
  g.update = (al, t) => { const i = Math.floor(t * 14) % variants; g.children.forEach((s, j) => { s.visible = al > 0.02 && i === j; }); core.color.setScalar(0.3 + 1.5 * al); halo.opacity = 0.4 * al; }; g.update(0, 0); return g;
}
export function crackle(seed = 1, { n = 5, variants = 4, legs = true } = {}) { // arcs hugging the outside of a standing knight at the origin
  const g = new THREE.Group(), core = boltMat(0xbfe0ff, 1.7), halo = new THREE.MeshBasicMaterial({ color: 0x5aa8ff, transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  for (let v = 0; v < variants; v++) { const k = rng(seed * 53 + v * 17 + 2), s = new THREE.Group();
    for (let i = 0; i < n; i++) { const a0 = (i / n) * 6.283 + k() * 0.8, tw = (k() - 0.5) * 2.2, p = []; for (let q = 0; q <= 16; q++) { const y = 1.47 - q / 16 * 0.62, a = a0 + tw * q / 16 + (k() - 0.5) * 0.28, R = torsoR(Math.max(-0.17, y - 0.95)) + 0.085 + k() * 0.03; p.push(V(Math.sin(a) * R * 1.13, y, Math.cos(a) * R * 0.74)); } s.add(poly(p, 0.0045, core), poly(p, 0.014, halo)); }
    for (let i = 0; i < 3; i++) { const a = k() * 6.283, p = []; for (let q = 0; q <= 14; q++) { const u = q / 14, b = a + u * 1.6 + (k() - 0.5) * 0.25; p.push(V(Math.sin(b) * (0.15 + k() * 0.012), 1.86 - u * 0.26, Math.cos(b) * (0.165 + k() * 0.012))); } s.add(poly(p, 0.004, core), poly(p, 0.012, halo)); }
    if (legs) for (const d of [-1, 1]) for (let i = 0; i < 2; i++) { const p = [], a = k() * 6.283; for (let q = 0; q <= 14; q++) { const u = q / 14; p.push(V(d * (0.105 + u * 0.05) + Math.sin(a + u * 4) * (0.115 - 0.03 * u + k() * 0.02), 0.86 - u * 0.84, Math.cos(a + u * 4) * (0.115 - 0.03 * u + k() * 0.02))); } s.add(poly(p, 0.0045, core), poly(p, 0.013, halo)); }
    g.add(s); }
  g.update = (al, t) => { const i = Math.floor(t * 13) % variants; g.children.forEach((s, j) => { s.visible = al > 0.02 && i === j; }); core.color.set(0xbfe0ff).multiplyScalar(0.4 + 1.4 * al); halo.opacity = 0.45 * al; }; g.update(0, 0); return g;
}
export function rain(n = 500, box = [7, 6, 9], seed = 6) { const r = rng(seed), m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.006, 0.34, 0.006), new THREE.MeshBasicMaterial({ color: 0xaac4e0, transparent: true, opacity: 0.42, depthWrite: false }), n), P = Array.from({ length: n }, () => [(r() - 0.5) * box[0], r() * box[1], 1.4 - r() * box[2] * 0.75, 9 + r() * 3]), M = new THREE.Matrix4(); m.frustumCulled = false; m.update = t => { P.forEach(([x, y, z, v], i) => m.setMatrixAt(i, M.makeTranslation(x, (((y - t * v) % box[1]) + box[1]) % box[1], z))); m.instanceMatrix.needsUpdate = true; }; m.update(0); return m; }
export function clouds(y = 6.5, seed = 2, n = 46) { const g = new THREE.Group(), r = rng(seed), ms = [0x4a5262, 0x3a4150, 0x5b6476].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 1, emissive: 0x8fb4ff, emissiveIntensity: 0 })); for (let i = 0; i < n; i++) { const s = sph(1.1 + r() * 1.5, ms[i % 3], [(r() - 0.5) * 20, y + r() * 1.6, -3 - r() * 13 + 5], [1.5, 0.62, 1.1], 20); s.castShadow = false; g.add(s); } g.flash = v => ms.forEach(m => { m.emissiveIntensity = v * 0.7; }); return g; }
export function label(txt, col) { const c = document.createElement('canvas'); c.width = 512; c.height = 160; const x = c.getContext('2d'); x.font = '900 104px Cap, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 20; x.strokeStyle = '#10131a'; x.lineJoin = 'round'; x.strokeText(txt, 256, 84); x.fillStyle = col; x.fillText(txt, 256, 84); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, toneMapped: false, transparent: true })); s.scale.set(1.0, 0.3125, 1); s.renderOrder = 20; return s; }
