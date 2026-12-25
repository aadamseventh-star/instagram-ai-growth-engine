import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if you'],
  [0.48, 'held in a fart forever?'],
  [2.00, 'Some people think'],
  [2.88, 'you\'d blow up'],
  [3.60, 'like a balloon'],
  [4.40, 'But your body'],
  [5.12, 'has a secret exit'],
  [6.48, 'First'],
  [6.80, 'the gas gets trapped'],
  [7.92, 'and your belly swells'],
  [9.28, 'Then some of it'],
  [9.84, 'leaks through the wall'],
  [10.80, 'of your gut'],
  [11.60, 'and into your blood'],
  [12.72, 'Your blood carries'],
  [13.60, 'it up to your lungs'],
  [14.80, 'And then'],
  [15.20, 'you breathe it out'],
  [16.32, 'Yes'],
  [16.64, 'Out of your mouth'],
  [17.52, 'Luckily'],
  [18.08, 'the smelly part'],
  [19.04, 'mostly stays behind'],
  [20.48, 'And the rest'],
  [21.04, 'just waits'],
  [21.92, 'until you fall asleep', 23.60],
];
export const DURATION = 23.80;

const RED = 0xe0462e;
const guy = (top = RED, legs = 0x2f4f86) => { const m = dress(makeHuman('plain'), { top, fore: 'skin', legs }), M = materials(); m.belly = sph(0.2, std(top, 0.85), [0, 0.02, 0.03]); m.j.spine.add(m.belly); m.fat = (k, kx = 1) => { m.belly.visible = k > 0.01; m.belly.scale.set(0.9 * kx + k * 0.25, 0.75 + k * 0.3, 0.72 + k * 0.75); m.belly.position.z = 0.0 + k * 0.05; }; m.fat(0); m.cheek = [-1, 1].map(s => { const c = sph(0.034, M.skin, [s * 0.055, 0.045, 0.072]); m.j.head.add(c); return c; }); m.puffy = k => m.cheek.forEach(c => { c.visible = k > 0.05; c.scale.setScalar(Math.max(0.1, k)); }); m.puffy(0); m.belly.castShadow = true; return m; };
const squeeze = (m, t, k = 1) => { const q = Math.sin(t * 38) * 0.02 * k, w = Math.sin(t * 5) * 0.05; m.setPose({ drop: -0.05, spine: [0.2 + 0.04 * Math.sin(t * 7), q, w * 0.6], chest: [0.05, 0, q], neck: [-0.12, w, q], lSh: [0.12, 0, 0.42], rSh: [0.12, 0, -0.42], lEl: [-1.35, -0.75, -0.3], rEl: [-1.35, 0.75, 0.3], lHip: [-0.35, 0.2, -0.16], rHip: [-0.35, -0.2, 0.16], lKn: [0.6, 0, 0.1], rKn: [0.6, 0, -0.1], lAn: [-0.2, 0, 0], rAn: [-0.2, 0, 0] }); };
function lift(scene) { const st = std(0xb4bcc6, 0.35, 0.75), dk = std(0x6e7783, 0.4, 0.6), g = new THREE.Group(); for (let i = -2; i <= 2; i++) g.add(rbox(0.74, 2.9, 0.08, i % 2 ? st : std(0xa3adb9, 0.35, 0.75), [i * 0.76, 1.45, -0.75], 0.02)); for (const s of [-1, 1]) g.add(rbox(0.08, 2.9, 3, st, [s * 1.55, 1.45, 0.7], 0.02)); g.add(cyl(0.025, 3, dk, [0, 1.02, -0.62], 'x'), rbox(3.2, 0.06, 3, std(0x7a4b34, 0.7), [0, -0.03, 0.7], 0.02), rbox(3.2, 0.06, 3, std(0xf1f3f6, 0.6, 0, { emissive: 0xffffff, emissiveIntensity: 0.5 }), [0, 2.9, 0.7], 0.02)); g.traverse(o => { if (o.isMesh) o.receiveShadow = true; }); const b = rbox(0.5, 0.22, 0.05, std(0x15181d, 0.4), [0, 2.55, -0.69], 0.02); g.add(b); const tx = X.textPlane(512, 220); tx.scale.setScalar(0.19); tx.position.set(0, 2.55, -0.66); g.add(tx); g.tx = tx; scene.add(g); return g; }
function hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-1.5, 6, 6] }), g = lift(scene), m = guy(), a = guy(0x3b7f5a, 0x3a3d45), b = guy(0x5a4fa8, 0x55483a), c = cam(44), dr = [0, 1, 2].map(i => { const d = sph(0.012, std(0x9fdcff, 0.05, 0, { clearcoat: 1, transparent: true, opacity: 0.85 }), [0, 0, 0], [1, 1.5, 1], 12); m.j.head.add(d); return d; }); a.root.position.set(-0.74, 0, -0.25); b.root.position.set(0.74, 0, -0.25); scene.add(m.root, a.root, b.root); m.root.position.z = 0.35;
  return { scene, camera: c, update(t) { g.tx.write(String(12 - Math.floor(t * 1.2)), '#ff5a3c', null, 0.8); squeeze(m, t, 1.4); m.puffy(0.8 + 0.25 * Math.sin(t * 9)); m.setMouth(0); dr.forEach((d, i) => { const u = (t * 0.7 + i * 0.37) % 1; d.position.set([-0.06, 0.07, 0.02][i], 0.17 - u * 0.15, 0.085 + Math.sin(u * 2.4) * 0.02); }); for (const [q, s] of [[a, 1], [b, -1]]) { standPose(q, t + s, { neck: [0, s * 0.75 * smooth(range(t, 0.75, 1.15)), 0] }); q.setMouth(0.05); } const k = t / 2, s = shake(t, 1.2); place(c, [s[0], lerp(1.55, 1.6, k) + s[1], lerp(3.7, 2.9, k)], [0, lerp(1.28, 1.42, k), 0]); return { bloom: 0.3 }; } };
}
function balloon({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-5, 9, 6] }), jg = X.jungle(9), m = guy(), c = cam(48), big = sph(1, std(RED, 0.3, 0, { clearcoat: 0.8 }), [0, 0.2, 0]); scene.add(jg, m.root); m.j.spine.add(big); jg.children[1].visible = false; big.castShadow = true;
  return { scene, camera: c, update(t) { const k = easeOut(range(t, 0.55, 1.15)), j = k * (1 + 0.05 * Math.sin(t * 13)), y = 2.6 * easeIn(range(t, 0.95, 2.8)) * 1.6; big.visible = k > 0.01; big.scale.set(0.17 + 0.43 * j, 0.25 + 0.2 * j, 0.12 + 0.43 * j); big.position.y = 0.2 - 0.13 * k; m.setPose({ neck: [-0.25 * k, 0, 0], lSh: [0, 0, lerp(0.2, 1.7, k) + 0.25 * Math.sin(t * 15) * k], rSh: [0, 0, -lerp(0.2, 1.7, k) + 0.25 * Math.sin(t * 15) * k], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0], lHip: [0.3 * Math.sin(t * 12) * k, 0, lerp(0.05, 0.6, k)], rHip: [-0.3 * Math.sin(t * 12) * k, 0, -lerp(0.05, 0.6, k)], lKn: [0.3 * k, 0, 0], rKn: [0.3 * k, 0, 0] }); m.root.position.y = y + 0.25 * k * range(t, 0.55, 1); m.root.rotation.y = 0.5 * Math.sin(t * 1.4); m.root.rotation.z = 0.1 * Math.sin(t * 3) * k; m.puffy(1); m.setMouth(k > 0.5 ? 0.6 : 0); const s = shake(t, 1); place(c, [0.6 + s[0], 1.0 + s[1], 5.4], [0, 1.25 + y * 0.75, 0]); return { bloom: 0.35 }; } };
}
function lab(makeStage) { const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 6], sun: 1.9 }); mood(scene, { top: 0x06122a, mid: 0x0a2147, horizon: 0x10346c, floor: 0x061430, hemi: 0.9, env: 0.7 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const m = dress(makeHuman('plain'), { top: RED, fore: 'skin', legs: 0x2f4f86 }); X.ghost(m, 0.17); const o = X.organs(m), bl = sph(0.2, m.ghost, [0, -0.02, 0.05]); m.j.spine.add(bl); scene.add(m.root); return { scene, m, o, bl }; }
function gas(m, o, n, seed) { const r = rng(seed), L = []; for (let i = 0; i < n; i++) { const b = X.gasBall(0.012 + r() * 0.011); m.j.spine.add(b); L.push([b, r(), r()]); } const p = V(0, 0, 0); return (t, vis = 1, spd = 0.05) => L.forEach(([b, u0, q], i) => { const u = ((u0 + t * spd * (0.4 + q)) % 1) * 0.94 + 0.02; b.visible = i / n < vis; o.gutC.getPointAt(u, p); b.position.set(p.x + Math.sin(t * 9 + i) * 0.004, p.y + Math.cos(t * 11 + i * 2) * 0.004, p.z); }); }
const ARMS = { lSh: [0.1, 0, 0.5], rSh: [0.1, 0, -0.5], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], lHip: [0, 0, 0.08], rHip: [0, 0, -0.08] };
function secret({ makeStage }) {
  const { scene, m, o, bl } = lab(makeStage), G = gas(m, o, 26, 3), c = cam(36), tx = X.textPlane(512, 512); scene.add(tx); tx.position.set(0, 2.35, 0);
  return { scene, camera: c, update(t) { m.setPose({ ...ARMS, neck: [0.25 * smooth(range(t, 0.3, 0.8)), 0, 0] }); m.setMouth(0.1); G(t); bl.visible = false; o.heart.scale.setScalar(1 + 0.12 * Math.max(0, Math.sin(t * 8))); m.root.rotation.y = lerp(-0.5, 0.35, smooth(t / 2.05)); const q = easeOut(range(t, 0.75, 1.05)); tx.visible = q > 0.01; tx.scale.setScalar(0.62 * Math.max(0.01, q)); tx.rotation.z = 0.12 * Math.sin(t * 7); tx.write('?', '#ffe14a', null, 0.85); const k = smooth(t / 2.05), s = shake(t, 0.8); place(c, [s[0], 1.35 + s[1], lerp(3.9, 5.0, k)], [0, lerp(1.2, 1.45, k), 0]); return { bloom: 0.6 }; } };
}
function trapped({ makeStage }) {
  const { scene, m, o, bl } = lab(makeStage), G = gas(m, o, 60, 7), c = cam(34), SM = [1.0, 1.0, 1.0];
  return { scene, camera: c, update(t) { const f = smooth(range(t, 0.2, 2.3)), pu = 1 + 0.03 * Math.sin(t * 12) * f; m.setPose({ ...ARMS, spine: [-0.08 * f, 0, 0], lSh: [0.15, 0, 0.5 + 0.35 * f], rSh: [0.15, 0, -0.5 - 0.35 * f] }); G(t, 0.35 + 0.65 * f, 0.03); bl.visible = true; bl.scale.set((0.9 + 0.35 * f) * pu, (0.8 + 0.4 * f) * pu, (0.65 + 0.75 * f) * pu); o.gut.scale.set(1 + 0.2 * f, 1 + 0.08 * f, 1 + 0.5 * f); m.j.spine.children.forEach(b => { if (b.isMesh && b.geometry.type !== 'TubeGeometry' && b.geometry.parameters?.radius < 0.03 && b.userData.organ && b !== o.wind) { if (!b.base) b.base = 1; b.position.multiply(o.gut.scale); b.scale.setScalar(1 + 0.5 * f); } }); m.root.rotation.y = lerp(0.65, 0.35, t / 2.8); const s = shake(t, 1 + f), k = t / 2.8; place(c, [s[0], 1.05 + s[1], lerp(2.7, 2.35, k)], [0.02, 0.93, 0.05]); return { bloom: 0.6 }; } };
}
function gutWall(makeStage) { // gut on top, wall in the middle, vessel below
  const scene = makeStage({ shadowSize: 3.5, sunDir: [-2, 6, 6] }); mood(scene, { top: 0xb8505e, mid: 0xc96570, horizon: 0xd9808a, floor: 0x7a1a24, hemi: 1, env: 0.8 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; });
  const pk = std(0xf39aa4, 0.45, 0, { clearcoat: 0.5 }), dk = std(0xd86f7c, 0.5, 0, { clearcoat: 0.4 }), im = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.15, 0.32, 6, 16), pk, 160), M = new THREE.Matrix4(), r = rng(5), col = new THREE.Color(); im.castShadow = im.receiveShadow = true; for (let i = 0; i < 160; i++) { im.setMatrixAt(i, M.makeTranslation((i % 20 - 9.5) * 0.31 + (Math.floor(i / 20) % 2) * 0.15, 0.3 + r() * 0.1, -Math.floor(i / 20) * 0.28)); im.setColorAt(i, col.setScalar(0.85 + r() * 0.2)); } scene.add(im);
  const slab = rbox(8, 0.3, 2.6, dk, [0, 0.05, -1.05], 0.1); slab.receiveShadow = true; scene.add(slab); const back = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), std(0xc65f6c, 0.8)); back.position.set(0, 1, -3.2); scene.add(back);
  const ves = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 9, 48, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xff3040, transparent: true, opacity: 0.28, roughness: 0.15, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false })); ves.rotation.z = Math.PI / 2; ves.position.set(0, -0.78, -0.35); scene.add(ves); const inner = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 9, 48, 1, true, 1.57, 3.14), std(0x9a0f1c, 0.6, 0, { side: THREE.DoubleSide })); inner.rotation.z = Math.PI / 2; inner.rotation.y = 0; inner.position.set(0, -0.78, -0.37); inner.visible = false; scene.add(inner);
  const bg = X.bloodCell(0.17), bm = std(0xd01824, 0.35, 0, { clearcoat: 0.6, side: THREE.DoubleSide }), C = []; for (let i = 0; i < 26; i++) { const b = new THREE.Mesh(bg, bm); scene.add(b); C.push([b, r() * 8, (r() - 0.5) * 0.75, (r() - 0.5) * 0.6, r() * 6]); }
  const flow = t => C.forEach(([b, x, y, z, a]) => { b.position.set(((x + t * 1.5) % 8) - 4, -0.78 + y, -0.4 + z); b.rotation.set(a + t * 1.3, a * 2 + t, a); }); return { scene, flow, r };
}
function leak({ makeStage }) {
  const { scene, flow, r } = gutWall(makeStage), c = cam(40), B = []; for (let i = 0; i < 26; i++) { const b = X.gasBall(0.1 + r() * 0.06); scene.add(b); B.push([b, (r() - 0.5) * 2.6, r(), r()]); }
  return { scene, camera: c, update(t) { flow(t); B.forEach(([b, x, q, z], i) => { const go = i % 2 === 0, T0 = 0.1 + q * 2.0, u = go ? t - T0 : -1; if (u < 0) b.position.set(x + Math.sin(t * 2 + i) * 0.08, 1.05 + q * 0.95 + Math.sin(t * 3 + i * 2) * 0.08, -0.3 - z * 0.8 + 0.35); else { const y = lerp(1.05 + q * 0.95, -0.75 + 0.3 * (z - 0.5), smooth(u / 0.9)), k = Math.max(0, u - 0.8); b.position.set(x + k * 1.5, y, lerp(-0.3 - z * 0.8 + 0.35, 0.12, smooth(u / 0.45))); } b.scale.setScalar(u > 0 ? lerp(1, 0.6, smooth(u / 0.5)) : 1); }); const s = shake(t, 0.8), k = t / 3.4; place(c, [lerp(-0.4, 0.35, k) + s[0], 0.75 + s[1], lerp(5.2, 4.4, k)], [lerp(-0.1, 0.2, k), 0.02, -0.2]); return { bloom: 0.45 }; } };
}
function toLungs({ makeStage }) {
  const { scene, m, o, bl } = lab(makeStage), G = gas(m, o, 26, 3), c = cam(32), T = []; for (let i = 0; i < 16; i++) { const b = X.gasBall(0.011); m.j.spine.add(b); T.push(b); } const p = V(0, 0, 0), lm = o.lungs.children[0].material, base = lm.color.clone(), gr = new THREE.Color(0x9fe36a); bl.visible = false;
  return { scene, camera: c, update(t) { m.setPose({ ...ARMS }); G(t); T.forEach((b, i) => { const u = t * 0.75 - i * 0.055; b.visible = u > 0 && u < 1; o.vesC.getPointAt(clamp(u), p); b.position.set(p.x, p.y, p.z + 0.012); }); const f = smooth(range(t, 1.2, 2.0)); lm.color.copy(base).lerp(gr, f * 0.8); lm.emissive = lm.color; lm.emissiveIntensity = 0.35 * f; const br = 1 + 0.07 * Math.sin(t * 4); o.lungs.scale.set(br, br, br); o.heart.scale.setScalar(1 + 0.16 * Math.max(0, Math.sin(t * 9))); m.root.rotation.y = lerp(0.35, 0.1, t / 2); const k = smooth(t / 1.8), s = shake(t, 0.8); place(c, [s[0], lerp(1.05, 1.35, k) + s[1], 2.3], [0.03, lerp(0.95, 1.24, k), 0]); return { bloom: 0.6 }; } };
}
function face({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 6] }), g = lift(scene), m = guy(), c = cam(30), pf = X.puff(26, 4); scene.add(m.root, pf); g.tx.visible = false;
  return { scene, camera: c, update(t) { const o = smooth(range(t, 0.4, 0.7)), e = 1 - smooth(range(t, 1.3, 1.5)) * 0.4; standPose(m, t, { neck: [-0.16 + 0.22 * o, 0.45, 0], chest: [-0.06 * (1 - o), 0, 0] }); m.puffy((1 - o) * 1.1); m.setMouth(o * 0.9 * e); scene.updateMatrixWorld(true); const p = m.j.head.localToWorld(V(0, 0.02, 0.13)); pf.position.copy(p); pf.rotation.y = 0.45; pf.update(t - 0.5, 0.55, 1.9); const s = shake(t, 0.8), k = t / 1.5; place(c, [lerp(-0.35, -0.2, k) + s[0], 1.68 + s[1], lerp(1.75, 1.95, k)], [0.06, 1.63, 0.05]); return { bloom: 0.35 }; } };
}
function friend({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-1.5, 6, 6] }), g = lift(scene), m = guy(), a = guy(0x3b7f5a, 0x3a3d45), c = cam(40), pf = X.puff(28, 9); scene.add(m.root, a.root, pf); g.tx.write('9', '#ff5a3c', null, 0.8); m.root.position.set(-0.45, 0, 0.3); m.root.rotation.y = 0.95; a.root.position.set(0.42, 0, 0.3); a.root.rotation.y = -0.95;
  return { scene, camera: c, update(t) { const h = smooth(range(t, 0.45, 0.75)), w = Math.sin(t * 24) * 0.06 * h; standPose(m, t, { lSh: [-0.35, 0, 0.3], rSh: [-0.35, 0, -0.3], lEl: [-0.9, 0, 0], rEl: [-0.9, 0, 0] }); m.setMouth(0.7 + 0.25 * Math.sin(t * 16)); a.setPose({ spine: [-0.16 * h, 0, w], neck: [-0.22 * h, -0.45 * h + w, 0], lSh: [-1.3 * h, 0, 0.3], rSh: [-1.5 * h, 0, -0.35], lEl: [-1.1 * h, 0, 0], rEl: [-1.9 * h, 0, 0.5 * h], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07] }); a.setMouth(0.95 * h); pf.position.set(-0.32, 1.6, 0.45); pf.rotation.y = 1.3; pf.update(t + 0.1, 0.6, 1.5); const s = shake(t, 1.2); place(c, [s[0], 1.5 + s[1], lerp(3.15, 2.9, t / 1.2)], [0, 1.38, 0.2]); return { bloom: 0.35 }; } };
}
function stinky({ makeStage }) { // odourless gas slips through, the smelly blobs bounce off
  const { scene, flow, r } = gutWall(makeStage), c = cam(40), B = [], S = []; for (let i = 0; i < 10; i++) { const b = X.gasBall(0.09, 0xd6f2ff); b.material.opacity = 0.6; b.material.emissiveIntensity = 0.25; scene.add(b); B.push([b, (r() - 0.5) * 2.4, r()]); }
  for (let i = 0; i < 4; i++) { const g = new THREE.Group(), gm = std([0x7b8f1f, 0x8a7a1c, 0x6b7d22, 0x94881f][i], 0.4, 0, { clearcoat: 0.6 }); g.add(sph(0.3, gm, [0, 0, 0], [1, 0.92, 1])); for (let k = 0; k < 7; k++) g.add(sph(0.1 + r() * 0.05, gm, [Math.sin(k * 0.9) * 0.24, Math.cos(k * 0.9) * 0.22, -0.04])); for (const s of [-1, 1]) { g.add(sph(0.08, materials().eyeWhite, [s * 0.1, 0.08, 0.24]), sph(0.036, materials().mouth, [s * 0.09, 0.07, 0.305])); const b = rbox(0.15, 0.035, 0.03, materials().mouth, [s * 0.1, 0.17, 0.29], 0.01); b.rotation.z = s * 0.35; g.add(b); } const mo = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.014, 8, 20, 3.1), materials().mouth); mo.position.set(0, -0.12, 0.275); g.add(mo); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); const f = X.puff(8, i + 2, 0x9aa832); scene.add(f); S.push([g, [-0.95, 0.0, 0.92, -0.45][i], [0.35, 0, 0.55, 0.8][i], f]); }
  return { scene, camera: c, update(t) { flow(t + 2); B.forEach(([b, x, q], i) => { const u = (t * 0.55 + q) % 1, y = lerp(2.1, -0.75, u); b.position.set(x + Math.max(0, u - 0.8) * 5, y, 0.32); }); S.forEach(([g, x, q, f], i) => { const T = 1.0, u = ((t / T + q) % 1), y = 0.9 + 0.5 * 4 * u * (1 - u), sq = Math.exp(-Math.min(u, 1 - u) * 14) * 0.25; g.position.set(x, y + (i === 3 ? 0.55 : 0), i === 3 ? -0.8 : 0.25); g.scale.set(1 + sq, 1 - sq, 1 + sq); g.rotation.z = 0.15 * Math.sin(t * 5 + i); f.visible = false; }); const s = shake(t, 0.8), k = t / 2.9; place(c, [lerp(0.35, -0.2, k) + s[0], 0.95 + s[1], lerp(4.9, 4.4, k)], [0, 0.25, -0.2]); return { bloom: 0.4 }; } };
}
function bed({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5, sunDir: [-3, 6, 3], sun: 1.3 }); mood(scene, { top: 0x0a1230, mid: 0x111c46, horizon: 0x18265a, floor: 0x141d40, hemi: 0.75, env: 0.45 }); const m = guy(0xf0e6d0), c = cam(44), wd = std(0x7c4a2a, 0.6), wh = std(0xf5f2ea, 0.8), bm = std(0x2f66c9, 0.8), g = new THREE.Group(); scene.add(g, m.root); g.add(rbox(1.6, 0.35, 2.5, wd, [0, 0.25, 0], 0.05), rbox(1.5, 0.25, 2.35, wh, [0, 0.52, 0], 0.09), rbox(1.7, 1.25, 0.12, wd, [0, 0.7, -1.28], 0.05), rbox(0.85, 0.2, 0.45, wh, [0, 0.72, -0.92], 0.09)); for (const s of [-1, 1]) g.add(rbox(0.12, 0.3, 0.12, wd, [s * 0.7, 0.1, 1.1], 0.02));
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14).rotateX(-Math.PI / 2), std(0x4a3a4f, 0.9)); scene.add(fl); const wall = rbox(9, 6, 0.1, std(0x31406e, 0.95), [0, 3, -1.6], 0.02); scene.add(wall); const win = rbox(1.0, 1.2, 0.06, std(0x9fc4ff, 0.4, 0, { emissive: 0x7fb0ff, emissiveIntensity: 0.7 }), [0.95, 2.45, -1.52], 0.02), mo = sph(0.17, new THREE.MeshBasicMaterial({ color: 0xfff6d0 }), [1.12, 2.65, -1.47], [1, 1, 0.1]); scene.add(win, mo, rbox(1.04, 0.05, 0.1, wh, [0.95, 2.45, -1.5], 0.01), rbox(0.05, 1.24, 0.1, wh, [0.95, 2.45, -1.5], 0.01));
  const geo = new THREE.PlaneGeometry(1.75, 1.75, 40, 40).rotateX(-Math.PI / 2), base = geo.attributes.position.array.slice(), bk = new THREE.Mesh(geo, bm); bm.side = THREE.DoubleSide; bk.position.set(0, 0.68, 0.38); bk.castShadow = bk.receiveShadow = true; scene.add(bk); m.root.rotation.x = -Math.PI / 2; m.root.position.set(0, 0.74, 0.98); const pf = X.puff(28, 3); scene.add(pf); const Z = [0, 1, 2].map(() => { const z = X.textPlane(256, 256); z.write('Z', '#ffffff', null, 0.7); scene.add(z); return z; }), TT = 1.95;
  return { scene, camera: c, update(t) { const br = Math.sin(t * 3.2) * 0.012, u = t - TT, bl = u > 0 ? Math.exp(-u * 2.6) * Math.min(1, u * 16) * (1 + 0.25 * Math.sin(u * 70)) : 0, a = geo.attributes.position; for (let i = 0; i < a.count; i++) { const x = base[i * 3], z = base[i * 3 + 2]; let y = 0.36 * Math.exp(-((x / 0.46) ** 4)) + br * Math.exp(-(x * x) * 4) + 0.012 * Math.sin(x * 9 + z * 5); y += 0.55 * bl * Math.exp(-(x * x + (z + 0.12) ** 2) / 0.16); const ed = Math.max(0, Math.abs(x) - 0.74); y -= ed * 2.6; a.setY(i, y); } a.needsUpdate = true; geo.computeVertexNormals(); m.setPose({ neck: [0.1, 0.12 * smooth(range(t, 0.2, 1)), 0], lSh: [0, 0, 0.1], rSh: [0, 0, -0.1], lAn: [1.3, 0, 0], rAn: [1.3, 0, 0] }); m.setMouth(u > 0.05 ? 0.12 : 0.18 + 0.14 * Math.sin(t * 3.2)); m.puffy(0); pf.position.set(0, 0.95, 1.1); pf.update(u - 0.04, 1.25, 2.4); Z.forEach((z, i) => { const q = ((t * 0.55 + i / 3) % 1); z.position.set(0.28 + q * 0.5 + 0.06 * Math.sin(q * 9), 1.15 + q * 0.9, -0.8); z.scale.setScalar(0.14 + q * 0.18); z.material.opacity = Math.sin(q * Math.PI) * (u > 0.1 ? 0 : 1); z.quaternion.copy(c.quaternion); }); const s = shake(t, u > 0 ? 1 + 6 * Math.exp(-u * 4) : 0.7), k = smooth(t / 3); place(c, [lerp(-1.6, -1.25, k) + s[0], lerp(3.1, 2.9, k) + s[1], lerp(4.1, 3.7, k)], [0.12, 0.95, 0.3]); return { bloom: 0.5 }; } };
}
export const FADES = [[4.26, 4.36, 4.42, 4.56]];
export const SHOTS = [
  { start: 0, end: 1.98, build: hook },
  { start: 1.98, end: 4.38, build: balloon },
  { start: 4.38, end: 6.46, build: secret },
  { start: 6.46, end: 9.26, build: trapped },
  { start: 9.26, end: 12.7, build: leak },
  { start: 12.7, end: 14.78, build: toLungs },
  { start: 14.78, end: 16.3, build: face },
  { start: 16.3, end: 17.5, build: friend },
  { start: 17.5, end: 20.46, build: stinky },
  { start: 20.46, end: DURATION + 1, build: bed },
];
