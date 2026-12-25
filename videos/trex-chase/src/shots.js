import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'If a T. rex'],
  [1.20, 'chased you'],
  [1.76, 'could you outrun it?'],
  [2.80, 'In the movies'],
  [3.68, 'it can chase'],
  [4.32, 'down a car'],
  [5.12, 'But a real T. rex'],
  [6.72, 'weighed about'],
  [7.28, 'eight tons'],
  [8.08, 'When scientists simulated'],
  [9.44, 'it running'],
  [10.24, 'its leg bones'],
  [11.20, 'took too much stress'],
  [12.40, 'So it probably'],
  [13.20, 'never ran at all'],
  [14.32, 'It power walked'],
  [15.44, 'at around twelve'],
  [16.24, 'miles an hour'],
  [17.28, 'A fast sprinter'],
  [18.16, 'could beat that'],
  [18.88, 'But whatever you do'],
  [19.92, 'don\'t stand still'],
  [21.04, 'It could still see you'],
  [22.32, 'and it could definitely'],
  [22.80, 'smell you'],
  [24.08, 'So run'],
  [24.64, 'And please'],
  [25.20, 'don\'t trip', 26.37],
];
export const DURATION = 26.57;

const guy = () => { const m = dress(makeHuman('plain'), { top: 0xe0462e, fore: 'skin', legs: 0x2f4f86 }); return m; };
const panic = (m, t, r = 3.1) => { run(m, t, r); m.setMouth(0.75 + 0.2 * Math.sin(t * 20)); };
const roar = (x, t, a) => { x.j.jaw.rotation.x = 0.08 + a * (0.62 + 0.04 * Math.sin(t * 40)); x.j.head.rotation.x -= a * 0.22; };
function hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [-6, 10, 7] }), jg = X.jungle(3), x = X.trex(), m = guy(), c = cam(56); scene.add(jg, x, m.root); m.root.position.set(0.15, 0, 3.6); m.root.scale.setScalar(1.15);
  return { scene, camera: c, update(t) { jg.update(t * 8.5); panic(m, t); m.j.neck.rotation.y = 0.35 * Math.sin(t * 2); x.position.z = lerp(-6.0, -3.9, t / 2.8); x.walk(t, { rate: 1.55, stride: 2.1, lift: 0.8, bob: 0.14, lean: 0.06, airy: 0.25 }); roar(x, t, smooth(range(t, 0.15, 0.5))); const s = shake(t, 5 + 7 * Math.abs(Math.sin(t * 9.7)) ** 6); place(c, [1.15 + s[0], 0.95 + s[1], 7.1], [0.0, 2.05, 0]); return { bloom: 0.35 }; } };
}
function movie({ makeStage }) {
  const scene = makeStage({ shadowSize: 11, sunDir: [6, 10, 5] }), jg = X.jungle(8, { road: true }), x = X.trex(), ca = car(), c = cam(54); scene.add(jg, x, ca); const d = dust(18, 3, 0.8, 1.4); scene.add(d);
  return { scene, camera: c, update(t) { jg.update(t * 19); ca.position.set(0.1 + Math.sin(t * 3) * 0.25, 0.02 * Math.abs(Math.sin(t * 30)), 5.2); ca.rotation.y = Math.cos(t * 3) * 0.05; x.position.z = lerp(-4.6, -2.7, t / 2.3); x.walk(t, { rate: 1.9, stride: 2.4, lift: 0.9, bob: 0.15, lean: 0.12, airy: 0.4 }); roar(x, t, 0.55 + 0.45 * Math.sin(t * 5) ** 2); x.j.head.rotation.x += 0.35; const s = shake(t, 5); place(c, [lerp(-3.0, -2.2, t / 2.3) + s[0], 1.5 + s[1], 9.6], [0.1, 2.1, 1.2]); return { bloom: 0.45 }; } };
}
function weigh({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [-6, 10, 7] }), x = X.trex(), c = cam(48), M = { b: std(0x2563c4, 0.4, 0.1, { clearcoat: 0.6 }), g: std(0x9aa3ad, 0.3, 0.8) }, pl = new THREE.Group(); scene.add(pl, x); pl.add(rbox(5, 0.5, 5.2, M.b, [0, 0.27, 0.6], 0.12), rbox(4.6, 0.12, 4.8, M.g, [0, 0.55, 0.6], 0.04), rbox(3.3, 1.35, 0.35, M.b, [0, 0.72, 3.45], 0.1)); pl.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); const tx = X.textPlane(1024, 340); tx.scale.set(1.0, 1.0, 1); tx.position.set(0, 0.76, 3.66); scene.add(tx);
  return { scene, camera: c, update(t) { const dr = t < 0.35 ? 3 * (1 - (t / 0.35) ** 2) : 0, sq = t > 0.35 ? 0.16 * Math.exp(-(t - 0.35) * 4) * Math.cos((t - 0.35) * 16) : 0; pl.position.y = -Math.max(0, sq); tx.position.y = 0.76 - Math.max(0, sq); x.stand(t); x.position.set(0, 0.62 + dr - Math.max(0, sq), 0.1); x.rotation.y = 0; x.j.head.rotation.set(0.35 + 0.35 * smooth(range(t, 1.0, 1.6)), 0.25 * Math.sin(t * 2.2), 0); x.j.jaw.rotation.x = 0.12; tx.write((8 * easeOut(range(t, 0.4, 2.0))).toFixed(1) + ' TONS'); const k = t / 2.9, s = shake(t, t > 0.35 ? 1 + 16 * Math.exp(-(t - 0.35) * 5) : 1); place(c, [lerp(2.6, 1.6, k) + s[0], lerp(2.4, 2.6, k) + s[1], lerp(14.0, 13.2, k)], [0, 2.05, 1]); return { bloom: 0.4 }; } };
}
function dark(scene) { mood(scene, { top: 0x050b1c, mid: 0x08132e, horizon: 0x0d2350, floor: 0x050a18, hemi: 0.6, env: 0.5 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const g = new THREE.GridHelper(80, 80, 0x3aa0ff, 0x1b4c8c); scene.add(g); return g; }
function sim({ makeStage }) {
  const scene = makeStage({ shadowSize: 8 }), gr = dark(scene), x = X.trex(), c = cam(50); scene.add(x); const wm = new THREE.MeshBasicMaterial({ color: 0x46c8ff, wireframe: true, transparent: true, opacity: 0.32 }), sm = new THREE.MeshBasicMaterial({ color: 0x0a2a55 }); const L = []; x.eachMesh(o => L.push(o)); L.forEach(o => { o.material = sm; const w = new THREE.Mesh(o.geometry, wm); w.scale.setScalar(1.004); o.add(w); });
  const tx = X.textPlane(1024, 220); scene.add(tx); tx.scale.setScalar(1.6); tx.position.set(0, 7.2, 0);
  return { scene, camera: c, update(t) { gr.position.z = -((t * 9) % 1); x.walk(t, { rate: 1.6, stride: 2.4, lift: 0.9, bob: 0.13, lean: 0.06, airy: 0.35 }); tx.write('RUN TEST: ' + (12 + 10 * range(t, 0.2, 2.1)).toFixed(0) + ' MPH', '#7fe3ff', null, 0.4); const a = lerp(0.55, 1.0, t / 2.2), s = shake(t, 1.5); place(c, [Math.sin(a) * 20 + s[0], 3.4 + s[1], Math.cos(a) * 20 + 0.8], [-0.2, 2.6, 0.9]); tx.quaternion.copy(c.quaternion); return { bloom: 0.8 }; } };
}
function stress({ makeStage }) {
  const scene = makeStage({ shadowSize: 6 }), gr = dark(scene), x = X.trex({ bones: true }), c = cam(42); scene.add(x); const gm = new THREE.MeshPhysicalMaterial({ color: 0x3d8fe0, transparent: true, opacity: 0.17, depthWrite: false, roughness: 0.4, emissive: 0x1d5fae, emissiveIntensity: 0.4 }); x.traverse(o => { if (o.isMesh && o.material !== x.j.hot && o.material.color?.getHex() !== 0xf4eeda) { o.material = gm; o.castShadow = false; } });
  const gl = [0, 1].map(() => { const g = glowSprite(0xff3018, 2.6); scene.add(g); return g; }), cr = []; for (const L of x.j.legs) for (const [p, l, r] of [[L.h, 1.25, 0.093], [L.k, 1.3, 0.078]]) { const k = rng(cr.length + 3), P = []; for (let i = 0; i < 7; i++) P.push(V(Math.sin(i * 1.1 - 1) * r, -l * 0.45 - i * 0.05 + (k() - 0.5) * 0.06, Math.cos(i * 1.1 - 1) * r)); const q = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 24, 0.012, 6), new THREE.MeshBasicMaterial({ color: 0x140000 })); p.add(q); cr.push(q); }
  return { scene, camera: c, update(t) { gr.position.z = -((t * 6) % 1); x.walk(t * 0.62 + 0.1, { rate: 1.6, stride: 2.2, lift: 0.8, bob: 0.15, lean: 0.05, airy: 0.3 }); const h = smooth(range(t, 0.2, 1.3)), pu = 0.7 + 0.3 * Math.sin(t * 16); x.j.hot.emissiveIntensity = h * 1.7 * pu; x.j.hot.color.set(0xf4eeda).lerp(new THREE.Color(0xff5038), h); cr.forEach(q => { q.visible = t > 1.0; }); scene.updateMatrixWorld(true); x.j.legs.forEach((L, i) => { L.k.getWorldPosition(gl[i].position); gl[i].material.opacity = h * 0.55 * pu; }); const s = shake(t, 1.5 + 4 * h), k = t / 2.2; place(c, [lerp(6.4, 5.2, k) + s[0], 2.0 + s[1], lerp(3.0, 2.2, k)], [0, 1.75, 0.15]); return { bloom: 0.8 }; } };
}
function sweat(x) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.085, 14, 48), std(0xe2262e, 0.85)); b.scale.set(1.04, 1.0, 1); b.position.set(0, 0.15, 0.06); b.rotation.x = 0.18; const w = new THREE.Mesh(new THREE.TorusGeometry(0.455, 0.03, 10, 48), std(0xffffff, 0.85)); w.scale.set(1.09, 1.05, 1.0); w.position.copy(b.position); w.rotation.copy(b.rotation); x.j.head.add(b, w); }
function never({ makeStage }) { // running, then slams down to a walk
  const scene = makeStage({ shadowSize: 9, sunDir: [-6, 10, 7] }), jg = X.jungle(12), x = X.trex(), c = cam(50); scene.add(jg, x); const du = dust(22, 6, 1.2, 2.2); scene.add(du);
  return { scene, camera: c, update(t) { const v = u => u < 0.7 ? 8 * u : 5.6 + 5.6 / 2.6 * (1 - Math.exp(-(u - 0.7) * 3)) * 0.9; jg.update(v(t)); const w = smooth(range(t, 0.7, 1.0)); x.stand(t); if (w < 1) x.walk(t, { rate: 1.5, stride: 2.1 * (1 - w * 0.8), lift: 0.8 * (1 - w), bob: 0.12 * (1 - w), lean: 0.06, airy: 0.25 * (1 - w) }); x.j.body.rotation.x += -0.1 * Math.sin(range(t, 0.7, 1.3) * Math.PI); du.position.set(0, 0.1, 1.2); du.update(t - 0.75); const pant = t > 1.1 ? 0.5 + 0.5 * Math.sin(t * 14) : 0.2; x.j.jaw.rotation.x = 0.15 + 0.22 * pant; x.j.head.rotation.x += 0.3 * smooth(range(t, 1.0, 1.4)); const s = shake(t, 1.5), k = t / 1.9; place(c, [lerp(4.2, 3.4, k) + s[0], 2.4 + s[1], lerp(11.4, 10.4, k)], [0, 2.7, 1]); return { bloom: 0.35 }; } };
}
function power({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [-7, 10, 6] }), jg = X.jungle(21), x = X.trex(), c = cam(48); scene.add(jg, x); sweat(x); const tx = X.textPlane(1024, 330); scene.add(tx); tx.scale.setScalar(1.35); tx.position.set(0, 6.55, 1.5);
  return { scene, camera: c, update(t) { jg.update(t * 5.4); x.walk(t, { rate: 1.75, stride: 1.75, lift: 0.4, bob: 0.07, sway: 0.13 }); x.j.arms.forEach((A, i) => { const p = t * 1.75 * 6.283 + i * Math.PI; A.u.rotation.x = -0.5 + Math.sin(p) * 1.0; A.e.rotation.x = -1.5; }); x.j.head.rotation.x += 0.02; x.j.jaw.rotation.x = 0.07 + 0.06 * Math.sin(t * 11); const q = easeOut(range(t, 1.05, 1.4)); tx.visible = q > 0.01; tx.scale.setScalar(1.35 * Math.max(0.01, q)); tx.write('12 MPH'); const k = t / 2.9, s = shake(t, 1.4); place(c, [lerp(5.6, 3.6, smooth(k)) + s[0], lerp(1.8, 2.6, k) + s[1], lerp(9.6, 11.8, k)], [0, lerp(2.7, 3.2, k), 0.8]); tx.quaternion.copy(c.quaternion); return { bloom: 0.35 }; } };
}
function sprint({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [-6, 10, 7] }), jg = X.jungle(5), x = X.trex(), m = dress(makeHuman('plain'), { top: 0xffc21a, fore: 'skin', legs: 0x1d6b43 }), sl = speedLines(scene, 22, 5), c = cam(50); scene.add(jg, x, m.root); sweat(x); m.root.scale.setScalar(1.1);
  return { scene, camera: c, update(t) { jg.update(t * 6.5); x.position.set(-0.7, 0, -4.2 - t * 1.4); x.walk(t, { rate: 1.75, stride: 1.75, lift: 0.4, bob: 0.07, sway: 0.13 }); x.j.jaw.rotation.x = 0.35; x.j.head.rotation.y = 0.12; m.root.position.set(0.95, 0, lerp(0.2, 4.6, easeInOut(range(t, 0, 1.6)))); run(m, t, 3.7); m.setMouth(0.35); sl(t, 26, 0.25); const s = shake(t, 3); place(c, [0.1 + s[0], 1.15 + s[1], 7.4], [0.25, 1.85, 0]); return { bloom: 0.35 }; } };
}
function still({ makeStage }) { // he freezes, the head comes in beside him
  const scene = makeStage({ shadowSize: 6, sunDir: [-4, 8, 7] }), jg = X.jungle(15), x = X.trex(), m = guy(), c = cam(44); scene.add(jg, x, m.root); m.root.position.set(-0.62, 0, 1.5);
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0.1, 1.45)); x.bow(lerp(0.1, 0.74, k), t); x.position.set(0.62, 0, lerp(-6.4, -2.75, k)); x.j.head.rotation.y = -0.5 * k; x.j.jaw.rotation.x = 0.1 + 0.05 * Math.sin(t * 6); const tr = Math.sin(t * 46) * 0.012; m.setPose({ ...STAND, lSh: [0.0, 0, 0.1 + tr], rSh: [0.0, 0, -0.1 + tr], lEl: [0, 0, 0], rEl: [0, 0, 0], neck: [tr, 0.3 * smooth(range(t, 1.3, 1.8)), tr], chest: [0, tr, 0] }); m.setMouth(0.12 + 0.35 * range(t, 1.3, 1.7)); const s = shake(t, 0.8), q = t / 2.1; place(c, [-0.1 + s[0], 1.8 + s[1], lerp(6.3, 5.5, q)], [0.05, 1.72, 0]); return { bloom: 0.35 }; } };
}
function eye({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [4, 8, 7] }), jg = X.jungle(15), x = X.trex(), c = cam(34); scene.add(jg, x);
  return { scene, camera: c, update(t) { x.bow(0.7, t); x.position.set(0, 0, -2.75); const p = x.j.head; p.rotation.y = lerp(0.1, -0.12, t / 1.3); x.j.jaw.rotation.x = 0.05; scene.updateMatrixWorld(true); const e = p.localToWorld(V(0.2, 0.3, 0.6)), s = shake(t, 0.6), k = easeOut(t / 1.3); place(c, [e.x + lerp(1.5, 1.15, k) + s[0], e.y + 0.15 + s[1], e.z + lerp(2.6, 2.0, k)], [e.x, e.y - 0.08, e.z]); return { dof: { focus: 2.4, aperture: 0.001, maxblur: 0.005 }, bloom: 0.4 }; } };
}
function sniff({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-4, 8, 7] }), jg = X.jungle(15), x = X.trex(), m = guy(), c = cam(44); scene.add(jg, x, m.root); const st = []; for (let i = 0; i < 14; i++) { const g = glowSprite(0xa9e35c, 0.24); g.material.blending = THREE.NormalBlending; scene.add(g); st.push(g); }
  return { scene, camera: c, update(t) { x.bow(0.76, t); x.position.set(0, 0, -4.4); const sn = Math.max(0, Math.sin(t * 9)) ** 2, p = x.j.head; p.rotation.x -= 0.05 * sn; p.scale.setScalar(1 + 0.025 * sn); x.j.jaw.rotation.x = 0.05; scene.updateMatrixWorld(true); const n = p.localToWorld(V(0, 0.15, 1.72)); m.root.position.set(0.1, 0, n.z + 0.62); m.root.rotation.y = -0.75; const tr = Math.sin(t * 44) * 0.014; m.setPose({ ...STAND, spine: [0.02 + tr, 0, -0.1], neck: [0.0, 0.15, tr * 2], lSh: [-0.6, 0, 0.15], rSh: [-0.6, 0, -0.15], lEl: [-1.7, 0, -0.35], rEl: [-1.7, 0, 0.35], lHip: [0, 0, 0.0], rHip: [0, 0, 0.0] }); m.setMouth(0.7 + tr * 8); st.forEach((g, i) => { const u = (t * 1.1 + i / 14) % 1; g.position.set(lerp(m.root.position.x - 0.3 + Math.sin(i * 2.4) * 0.35, n.x - 0.1, u * u), lerp(1.0 + (i % 5) * 0.2, n.y, u), lerp(m.root.position.z, n.z, u)); g.material.opacity = 0.75 * Math.sin(u * Math.PI); }); const s = shake(t, 1.2), k = t / 1.8; place(c, [lerp(-4.6, -4.2, k) + s[0], 1.9 + s[1], n.z + lerp(1.9, 1.5, k)], [0.1, 1.6, n.z + 0.0]); return { bloom: 0.35 }; } };
}
function trip({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [-6, 10, 7] }), jg = X.jungle(3), x = X.trex(), m = guy(), c = cam(54), TF = 1.15; scene.add(jg, x, m.root); m.root.rotation.order = 'YXZ'; const rk = sph(0.16, std(0x7d7a74, 0.9), [0, 0.08, 0], [1.3, 0.8, 1], 10); scene.add(rk); rk.castShadow = true; const du = dust(16, 8, 0.35, 1.1); scene.add(du);
  return { scene, camera: c, update(t) { const v = 8, d = Math.min(t, TF) * v + (t > TF ? (1 - Math.exp(-(t - TF) * 5)) * 0.5 : 0); jg.update(d); rk.position.set(0.25, 0.08, 3.65 + (TF * v - d)); const f = range(t, TF, TF + 0.42), z = 3.6;
    if (f <= 0) { panic(m, t); m.root.rotation.x = 0; m.root.position.set(0.15, 0, z); } else { const e = easeIn(f) * 0.6 + f * 0.4; m.setPose({ neck: [-0.5, 0, 0], lSh: [-2.7, 0, 0.35], rSh: [-2.7, 0, -0.35], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], lKn: [0.8 * (1 - f) + 0.25, 0, 0], rKn: [0.3 + 0.5 * f, 0, 0], lAn: [0.7, 0, 0], rAn: [0.7, 0, 0] }); m.root.rotation.x = e * 1.52; m.root.position.set(0.15, 0.13 * e + 0.25 * Math.sin(f * Math.PI), z + 0.1); m.setMouth(1); } du.position.set(0.15, 0.05, z + 1.0); du.update(t - TF - 0.36); du.children.forEach(o => { o.material.opacity *= 0.45; });
    x.position.z = kf(t, [[0, -6.4], [TF, -5.0], [2.5, -2.4]]); x.walk(t, { rate: 1.55, stride: 2.1, lift: 0.8, bob: 0.14, lean: 0.06, airy: 0.25 }); roar(x, t, smooth(range(t, TF - 0.2, TF + 0.4))); x.j.head.rotation.x += 0.4 * smooth(range(t, TF, 2.2)); const s = shake(t, 5 + 12 * Math.exp(-Math.abs(t - TF - 0.4) * 9)); place(c, [1.1 + s[0], lerp(0.95, 2.4, smooth(range(t, TF - 0.2, 1.7))) + s[1], lerp(7.1, 9.4, smooth(range(t, TF - 0.2, 1.7)))], [0.0, lerp(2.05, 1.5, smooth(range(t, TF - 0.2, 1.7))), 0]); return { bloom: 0.35 }; } };
}
export const FADES = [[4.98, 5.08, 5.14, 5.28]];
export const SHOTS = [
  { start: 0, end: 2.8, build: hook },
  { start: 2.8, end: 5.1, build: movie },
  { start: 5.1, end: 8.08, build: weigh },
  { start: 8.08, end: 10.24, build: sim },
  { start: 10.24, end: 12.4, build: stress },
  { start: 12.4, end: 14.32, build: never },
  { start: 14.32, end: 17.28, build: power },
  { start: 17.28, end: 18.88, build: sprint },
  { start: 18.88, end: 21.04, build: still },
  { start: 21.04, end: 22.32, build: eye },
  { start: 22.32, end: 24.08, build: sniff },
  { start: 24.08, end: DURATION + 1, build: trip },
];
