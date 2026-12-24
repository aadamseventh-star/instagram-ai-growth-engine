import * as THREE from 'three';
import { materials } from './materials.js';
import { glowSprite } from './props.js';
import { rng } from './textures.js';
export const std = (color, roughness = 0.6, metalness = 0, extra = {}) => new THREE.MeshPhysicalMaterial({ color, roughness, metalness, ...extra });
let P;
export function pm() {
  return P = P || {
    red: std(0xc8201a, 0.35, 0.1, { clearcoat: 0.7, clearcoatRoughness: 0.25 }), white: std(0xf1efe8, 0.4, 0, { clearcoat: 0.5 }),
    yellow: std(0xf5b81c, 0.4, 0, { clearcoat: 0.4 }), black: std(0x17181b, 0.6, 0.2), grey: std(0x50545b, 0.6, 0.4),
    glass: std(0x0d1a26, 0.08, 0.3, { clearcoat: 1 }), rail: std(0x9a9da3, 0.28, 1), rust: std(0x6e4a37, 0.8, 0.4),
    tie: std(0x6b4a33, 0.9), ballast: std(0x8d8a86, 0.95), tan: std(0xb9793f, 0.5), blue: std(0x2563c4, 0.35, 0.1, { clearcoat: 0.6 }),
    green: std(0x2f8f57, 0.45), orange: std(0xe07a1f, 0.45), lamp: new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 3.7, 3) }),
  };
}
export const shade = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; } }); return o; };
export function rbox(w, h, d, mat, p, bevel = 0.06) {
  const s = new THREE.Shape(), x = w / 2 - bevel, y = h / 2 - bevel;
  s.moveTo(-x, -y); s.lineTo(x, -y); s.lineTo(x, y); s.lineTo(-x, y); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * bevel, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3 });
  g.translate(0, 0, -(d - 2 * bevel) / 2);
  const m = new THREE.Mesh(g, mat); m.position.set(...p); return m;
}
export const cyl = (r, l, mat, p, axis = 'x', seg = 28) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, seg), mat); if (axis === 'x') m.rotation.z = Math.PI / 2; if (axis === 'z') m.rotation.x = Math.PI / 2; m.position.set(...p); return m; };
export const sph = (r, mat, p, s = [1, 1, 1], seg = 32) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, seg * 0.75 | 0), mat); m.position.set(...p); m.scale.set(...s); return m; };

export const RAIL_Y = 0.2, GAUGE = 0.75, TIE_Y = 0.1;
// endless-looking track along z; update(offset) scrolls the ties
export function track(len = 160) {
  const M = pm(), g = new THREE.Group(), mv = new THREE.Group(); g.add(mv);
  const s = new THREE.Shape(); s.moveTo(-2, 0); s.lineTo(-1.55, 0.05); s.lineTo(1.55, 0.05); s.lineTo(2, 0); s.closePath();
  const bg = new THREE.ExtrudeGeometry(s, { depth: len, bevelEnabled: false }); bg.translate(0, 0, -len / 2);
  g.add(new THREE.Mesh(bg, M.ballast));
  const n = Math.floor(len / 0.6), im = new THREE.InstancedMesh(new THREE.BoxGeometry(2.5, 0.1, 0.26), M.tie, n), m4 = new THREE.Matrix4();
  for (let i = 0; i < n; i++) im.setMatrixAt(i, m4.makeTranslation(0, 0.05, (i - n / 2) * 0.6));
  mv.add(im);
  const r = rng(5), st = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.05, 0), M.ballast, 2600), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < 2600; i++) { // stones repeat every 0.6 m so the scroll loops cleanly
    const k = i % 65, rr = rng(100 + k), x = (rr() - 0.5) * 3.5, z = rr() * 0.6, sc = 0.5 + rr();
    q.setFromEuler(e.set(rr() * 6, rr() * 6, 0));
    st.setMatrixAt(i, m4.compose(new THREE.Vector3(x, 0.05, z + (Math.floor(i / 65) - 20) * 0.6), q, new THREE.Vector3(sc, sc * 0.7, sc)));
  }
  mv.add(st);
  for (const sx of [-1, 1]) {
    for (const [w, h, y] of [[0.07, 0.03, 0.185], [0.02, 0.06, 0.14], [0.13, 0.015, 0.108]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, len), y > 0.18 ? M.rail : M.rust); b.position.set(sx * GAUGE, y, 0); g.add(b); }
  }
  g.traverse(o => { if (o.isMesh) o.receiveShadow = true; });
  g.update = off => { mv.position.z = ((off % 0.6) + 0.6) % 0.6; };
  return g;
}
export function wheels(g, zs) {
  const M = pm(), out = [];
  for (const z of zs) {
    const ax = new THREE.Group(); ax.position.set(0, RAIL_Y + 0.46, z); g.add(ax); out.push(ax);
    ax.add(cyl(0.07, 1.6, M.black, [0, 0, 0]));
    for (const s of [-1, 1]) {
      ax.add(cyl(0.46, 0.12, M.grey, [s * GAUGE, 0, 0], 'x', 40), cyl(0.36, 0.13, M.black, [s * GAUGE, 0, 0], 'x', 40), cyl(0.14, 0.18, M.rail, [s * GAUGE, 0, 0]));
      for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5; ax.add(cyl(0.045, 0.155, M.grey, [s * GAUGE, Math.cos(a) * 0.24, Math.sin(a) * 0.24], 'x', 12)); }
    }
  }
  return out;
}
// Diesel freight locomotive; the front of the plow is z = 0, it faces +z. The flat nose is at z = NOSE_Z.
export const NOSE_Z = -0.25;
export function train(wagons = 0) {
  const M = pm(), g = new THREE.Group(), L = 17; let ax = [];
  // frame + body
  g.add(rbox(2.9, 0.35, L, M.black, [0, 1.15, -L / 2 - 0.3], 0.04));
  g.add(rbox(2.3, 1.75, 1.7, M.red, [0, 2.0, NOSE_Z - 0.85], 0.12));      // short hood (nose)
  g.add(rbox(2.86, 3.0, 2.5, M.red, [0, 2.75, -3.1], 0.12));             // cab
  g.add(rbox(2.95, 0.16, 2.7, M.black, [0, 4.28, -3.1], 0.05));
  g.add(rbox(2.0, 2.4, L - 5.6, M.red, [0, 2.5, -11.0], 0.1));           // long hood
  g.add(rbox(2.04, 0.4, L - 5.7, M.white, [0, 2.3, -11.0], 0.05));
  g.add(rbox(2.9, 0.35, 2.54, M.white, [0, 2.3, -3.1], 0.04));
  // nose livery: white band under the lamps with hazard stripes on the plow
  g.add(rbox(2.33, 0.3, 1.66, M.white, [0, 1.42, NOSE_Z - 0.85], 0.05));
  // windscreens
  for (const s of [-1, 1]) {
    g.add(rbox(1.08, 0.78, 0.08, M.glass, [s * 0.64, 3.5, -1.83], 0.03));
    g.add(rbox(1.2, 0.06, 0.12, M.black, [s * 0.64, 3.93, -1.8], 0.02));
    const sw = rbox(0.06, 0.8, 1.1, M.glass, [s * 1.43, 3.45, -3.0], 0.02); g.add(sw);
    const wp = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.6, 0.02), M.black); wp.position.set(s * 0.6, 3.45, -1.77); wp.rotation.z = s * 0.35; g.add(wp);
  }
  // plow
  const ps = new THREE.Shape(); ps.moveTo(-1.4, 0); ps.lineTo(1.4, 0); ps.lineTo(1.4, 0.75); ps.lineTo(-1.4, 0.75); ps.closePath();
  const plow = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.72, 0.14), M.black); plow.position.set(0, 0.63, -0.1); plow.rotation.x = -0.12; g.add(plow);
  for (let i = 0; i < 7; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.74, 0.02), M.yellow); st.position.set(-1.14 + i * 0.38, 0.63, -0.025); st.rotation.set(-0.12, 0, -0.45); st.scale.y = 0.96; g.add(st); }
  g.add(rbox(0.36, 0.3, 0.4, M.grey, [0, 1.15, -0.05], 0.05)); // coupler
  // handrails
  for (const s of [-1, 1]) { g.add(cyl(0.025, 1.2, M.yellow, [s * 1.3, 1.95, -0.35], 'y', 10)); g.add(cyl(0.025, L - 5.6, M.yellow, [s * 1.38, 2.35, -11], 'z', 10)); }
  // lamps
  const lamps = [[-0.75, 2.45], [0.75, 2.45], [-0.17, 4.1], [0.17, 4.1]].map(([x, y]) => {
    const z = y > 3 ? -1.72 : NOSE_Z + 0.02; const k = y > 3 ? 0.1 : 0.13;
    g.add(cyl(k + 0.04, 0.06, M.black, [x, y, z - 0.02], 'z')); g.add(cyl(k, 0.07, M.lamp, [x, y, z], 'z'));
    const s = glowSprite(0xffe9b8, 0.95); s.position.set(x, y, z + 0.12); s.material.opacity = 0.55; g.add(s); return s;
  });
  // roof fans, grilles, tank
  for (let i = 0; i < 3; i++) g.add(cyl(0.6, 0.12, M.black, [0, 3.74, -7.5 - i * 2.4], 'y'));
  for (const s of [-1, 1]) for (let i = 0; i < 9; i++) g.add(rbox(0.06, 1.0, 0.75, M.black, [s * 1.0, 2.95 - 0.02, -6.4 - i * 1.15], 0.02));
  g.add(cyl(0.55, 4, M.black, [0, 0.95, -9], 'z'));
  for (const z of [-3.2, -14.2]) { g.add(rbox(1.95, 0.3, 3.8, M.grey, [0, 0.85, z], 0.05)); ax.push(...wheels(g, [z + 1.35, z, z - 1.35])); }
  // container wagons
  const cols = [M.tan, M.blue, M.green, M.orange, M.white, M.tan, M.green, M.blue];
  for (let i = 0; i < wagons; i++) {
    const w = new THREE.Group(); w.position.z = -L - 1.2 - i * 13.4; g.add(w);
    w.add(rbox(2.7, 0.3, 12.8, M.black, [0, 1.15, -6.4], 0.04)); w.add(rbox(2.6, 2.75, 12.3, cols[i % 8], [0, 2.7, -6.4], 0.05));
    const rib = new THREE.InstancedMesh(new THREE.BoxGeometry(2.68, 2.5, 0.1), cols[i % 8], 38), m4 = new THREE.Matrix4();
    for (let k = 0; k < 38; k++) rib.setMatrixAt(k, m4.makeTranslation(0, 2.7, -0.55 - k * 0.316)); w.add(rib);
    ax.push(...wheels(w, [-1.5, -2.9, -9.9, -11.3]));
  }
  g.roll = dist => { for (const a of ax) a.rotation.x = dist / 0.46; };
  g.lamps = v => lamps.forEach(s => { s.material.opacity = v; });
  return shade(g);
}
// Toy car facing +z, bumper at z = 0 when k = 0. crumple(k) folds the bonnet, the cabin keeps its shape.
export function car(clear = false) {
  const M = { ...pm() }; if (clear) M.glass = new THREE.MeshPhysicalMaterial({ color: 0x9fc4dd, roughness: 0.05, transparent: true, opacity: 0.22, depthWrite: false });
  const g = new THREE.Group(), cabin = new THREE.Group(), nose = new THREE.Group(); g.add(cabin, nose);
  cabin.add(rbox(1.75, 0.6, 2.6, M.blue, [0, 0.62, -2.55], 0.12));
  cabin.add(rbox(1.5, 0.55, 1.7, M.glass, [0, 1.12, -2.35], 0.16)); cabin.add(rbox(1.42, 0.07, 1.4, M.blue, [0, 1.42, -2.4], 0.03));
  for (const s of [-1, 1]) for (const z of [-1.62, -3.1]) { cabin.add(rbox(0.06, 0.5, 0.07, M.blue, [s * 0.74, 1.13, z], 0.02)); }
  for (const s of [-1, 1]) { cabin.add(cyl(0.33, 0.22, M.black, [s * 0.8, 0.33, -3.1])); cabin.add(cyl(0.19, 0.24, M.rail, [s * 0.8, 0.33, -3.1])); cabin.add(cyl(0.33, 0.22, M.black, [s * 0.8, 0.33, -1.0])); cabin.add(cyl(0.19, 0.24, M.rail, [s * 0.8, 0.33, -1.0])); }
  // bonnet: a grid that buckles
  const geo = new THREE.BoxGeometry(1.7, 0.42, 1.3, 14, 5, 28); const base = geo.attributes.position.array.slice();
  const hood = new THREE.Mesh(geo, M.blue); nose.add(hood);
  const bump = rbox(1.72, 0.2, 0.14, M.grey, [0, 0.45, 0], 0.05); nose.add(bump);
  const L1 = sph(0.11, M.lamp, [-0.6, 0.68, 0], [1, 1, 0.5]), L2 = sph(0.11, M.lamp, [0.6, 0.68, 0], [1, 1, 0.5]); nose.add(L1, L2);
  g.crumple = k => {
    const a = geo.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) {
      const x = base[i], y = base[i + 1], u = (base[i + 2] + 0.65) / 1.3; // 0 at the cabin, 1 at the bumper
      const f = Math.sin(u * Math.PI * 4 + x * 1.5) * Math.sin(u * Math.PI) * k;
      a[i] = x * (1 + 0.1 * k * Math.sin(u * 9 + y * 4)); a[i + 1] = 0.66 + y + (y > 0 ? 0.2 * f + 0.16 * k * Math.sin(u * Math.PI) : 0.04 * f);
      a[i + 2] = -1.3 + u * 1.3 * (1 - 0.58 * k);
    }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
    const z = -1.3 + 1.3 * (1 - 0.58 * k); bump.position.z = z + 0.02; bump.rotation.z = 0.06 * k; L1.position.z = L2.position.z = z + 0.02;
    g.front = z + 0.09;
  };
  g.crumple(0); return shade(g);
}
// garden snail crawling towards +z, ~6 cm long
export function snail() {
  const g = new THREE.Group(), skin = std(0xc79a6b, 0.35, 0, { clearcoat: 0.8 }), c1 = std(0xa65a24, 0.4, 0, { clearcoat: 0.9 }), c2 = std(0xe8b36a, 0.4, 0, { clearcoat: 0.9 }), blk = std(0x111111, 0.15);
  const foot = new THREE.Mesh(new THREE.CapsuleGeometry(0.0075, 0.05, 8, 20), skin); foot.rotation.x = Math.PI / 2; foot.scale.set(1.1, 1, 0.65); foot.position.set(0, 0.005, 0); g.add(foot);
  const head = new THREE.Group(); head.position.set(0, 0.008, 0.026); g.add(head);
  const nk = new THREE.Mesh(new THREE.CapsuleGeometry(0.0072, 0.013, 8, 20), skin); nk.rotation.x = 0.7; nk.position.set(0, 0.006, 0.004); head.add(nk); head.add(sph(0.0085, skin, [0, 0.013, 0.01]));
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * 0.0042, 0.018, 0.011); e.rotation.set(0.3, 0, -s * 0.3); head.add(e); eyes.push(e);
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.0011, 0.0017, 0.015, 10), skin); st.position.y = 0.0075; e.add(st);
    e.add(sph(0.0034, std(0xffffff, 0.15, 0, { clearcoat: 1 }), [0, 0.0165, 0])); e.add(sph(0.0018, blk, [s * 0.0006, 0.017, 0.0024]));
  }
  // smile
  const sm = new THREE.Mesh(new THREE.TorusGeometry(0.0035, 0.0005, 8, 16, Math.PI), blk); sm.rotation.z = Math.PI; sm.position.set(0, 0.012, 0.0183); head.add(sm);
  // spiral shell
  const sh = new THREE.Group(); sh.position.set(0, 0.022, -0.006); g.add(sh);
  sh.add(sph(0.017, c1, [0, 0, 0], [0.72, 1, 1]));
  for (const s of [-1, 1]) {
    const pts = []; for (let i = 0; i <= 90; i++) { const a = i / 90 * Math.PI * 5, r = 0.0165 * (1 - i / 98); pts.push(new THREE.Vector3(s * (0.004 + 0.0105 * i / 90), Math.sin(a) * r, Math.cos(a) * r)); }
    sh.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.0031, 10), c2));
  }
  g.update = t => { const w = Math.sin(t * 5); foot.scale.y = 1 + 0.06 * w; head.position.z = 0.026 + 0.002 * w; eyes.forEach((e, i) => { e.rotation.x = 0.3 + 0.18 * Math.sin(t * 2.3 + i); }); };
  return shade(g);
}
export function questionBox() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#5b2fc2'; x.fillRect(0, 0, 512, 512); x.fillStyle = '#6d3fdb'; for (let i = 0; i < 8; i += 2) x.fillRect(i * 64, 0, 64, 512); x.fillStyle = '#3a1a86'; x.fillRect(0, 0, 512, 34); x.fillRect(0, 478, 512, 34);
  x.fillStyle = '#fff'; x.font = '900 380px Cap, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.shadowColor = '#1e0a52'; x.shadowBlur = 18; x.fillText('?', 256, 280);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.85, 0.85), new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.35, clearcoat: 0.8, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: 0.25 }));
  m.castShadow = true; return m;
}
// deterministic dust cloud: update(seconds since burst)
export function dust(n = 26, seed = 4, size = 0.5, speed = 1.6) {
  const g = new THREE.Group(), r = rng(seed), L = [];
  for (let i = 0; i < n; i++) {
    const s = glowSprite(0xffffff, 1); s.material.blending = THREE.NormalBlending; s.material.color.set(0xe9e2d6); s.material.toneMapped = true; g.add(s);
    const a = r() * 6.283, u = 0.3 + r() * 0.9; L.push([Math.cos(a) * u, Math.sin(a) * u * 0.7 + 0.2, (r() - 0.3) * 0.8, 0.5 + r()]);
  }
  g.update = t => g.children.forEach((s, i) => { const [x, y, z, k] = L[i], e = 1 - Math.exp(-Math.max(0, t) * 2.2); s.visible = t > 0; s.position.set(x * e * speed, y * e * speed, z * e * speed); s.scale.setScalar(size * k * (0.4 + e * 1.8)); s.material.opacity = Math.max(0, 0.6 * (1 - t / 1.5)); });
  return g;
}
