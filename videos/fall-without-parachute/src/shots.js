import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import * as Y from "./props4.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if you'],
  [0.40, 'fell out of a'],
  [0.96, 'plane'],
  [1.36, 'with no parachute?'],
  [2.56, 'In twelve seconds'],
  [3.76, 'you\'re falling at a'],
  [4.77, 'hundred and twenty'],
  [5.44, 'miles an hour'],
  [6.48, 'Then something strange'],
  [7.44, 'happens'],
  [8.16, 'You stop speeding'],
  [8.96, 'up'],
  [9.28, 'The air pushes'],
  [10.08, 'up as hard'],
  [10.64, 'as gravity pulls'],
  [11.68, 'down'],
  [12.08, 'So spread out'],
  [12.80, 'and pick your'],
  [13.36, 'landing'],
  [14.00, 'Water hits like a'],
  [14.96, 'wall'],
  [15.44, 'But in 1944'],
  [17.12, 'an airman fell'],
  [18.24, 'eighteen thousand feet'],
  [19.60, 'into pine trees'],
  [20.80, 'and deep snow'],
  [21.84, 'He survived'],
  [22.48, 'with a sprained'],
  [23.20, 'leg'],
  [23.68, 'So'],
  [24.00, 'trees'],
  [24.32, 'or snow?'],
  [25.12, 'Choose fast'],
  [25.84, 'and tell me'],
];
export const DURATION = 26.50;

const { hud, pivot, flail, arch, cloudField, wind, noGround, guy } = Y;
const top3 = V(0, 1, 0);
// one continuous take: t < 0 is the jump (last shot), t >= 0 the hook, so the video loops without a cut
function leap(makeStage, off) {
  const scene = makeStage({ shadowSize: 9, sunDir: [6, 9, 8] }), pl = Y.airliner(), p = pivot(guy()), cl = cloudField(20, 5, { r0: 12, r1: 34, H: 60 }), c = cam(50), w = wind(scene, 18, 3, 1.4); noGround(scene); pl.scale.setScalar(1.5); scene.add(pl, p, cl);
  return { scene, camera: c, update(t0) { const t = t0 + off, u = Math.max(0, t + 1.0), a = smooth(range(u, 0, 0.9)), x = 1.95 + 1.25 * easeOut(range(u, 0, 1.1)), y = -(0.4 * u + 1.6 * u * u), z = 5.85; p.position.set(x, y, z); p.rotation.set(1.18 * a, lerp(1.4, 0.2, a) + 0.12 * Math.sin(t * 2), 0.14 * Math.sin(t * 2.6) * a); const k = smooth(range(u, 0.0, 0.5)); flail(p.m, t + 5, k); if (k < 1) { const f = {}; } p.m.setMouth(0.35 + 0.55 * k); pl.position.z = 0.8 * Math.max(0, t); pl.rotation.z = 0.05; cl.update(t * 9 + 30); w(t * 14 + 40, 0.35 * range(t, 0, 0.5), 1.2); const s = shake(t, 1.5 + 2 * k), q = smooth(range(t, -1.0, 0)), r = range(t, 0, 2.5); place(c, [x + lerp(1.7, 0.75, q) + s[0], y + lerp(-0.1, -1.45, q) - 0.2 * r + s[1], z + lerp(3.9, 2.35, q) + 0.5 * r], [x - 0.1, y + lerp(0.05, 0.12, q), z]); return { bloom: 0.35 }; } };
}
const hook = ({ makeStage }) => leap(makeStage, 0), loop = ({ makeStage }) => leap(makeStage, -1.4);
// falling, seen from in front and below
function air(makeStage, o = {}) { const scene = makeStage({ shadowSize: 3, sunDir: [4, 8, 6] }), p = pivot(guy(o.dress)), cl = cloudField(24, o.seed || 3, { r0: 5, r1: 18, H: 44 }), c = cam(o.fov || 50), w = wind(scene, 26, 4, 1.0); noGround(scene); scene.add(p, cl); p.rotation.set(1.2, 0.2, 0); return { scene, p, cl, c, w }; }
const mph = v => `${Math.round(v)} MPH`;
function speed({ makeStage }) {
  const { scene, p, cl, c, w } = air(makeStage), h = hud(scene);
  return { scene, camera: c, update(t) { const v = 118 * easeOut(range(t, -0.2, 3.2)); cl.update(7 * t + 6 * t * t); w(9 * t + 6 * t * t, 0.25 + 0.1 * t, 0.8 + t * 0.6); flail(p.m, t + 7, 1); p.m.setMouth(0.85); p.rotation.set(1.2 + 0.1 * Math.sin(t * 3), 0.35 * Math.sin(t * 1.7), 0.2 * Math.sin(t * 2.3)); const s = shake(t, 2 + t * 2); place(c, [0.6 * Math.cos(t) + s[0], -1.55 + s[1], 2.5 - 0.2 * t], [0, 0.32, 0]); h.write(mph(v), '#ffe14a'); h.at(c, 0, 0.66, 0.12, easeOut(range(t, 0, 0.2))); return { bloom: 0.4 }; } };
}
function over(makeStage, o = {}) { const scene = makeStage({ shadowSize: 3, sunDir: [3, 9, 3] }), p = pivot(guy(o.dress)), g = Y.groundMap(60), c = cam(50), cl = cloudField(16, 9, { r0: 3.2, r1: 16, H: 44, front: true }); noGround(scene); scene.add(p, g, cl); p.rotation.set(1.45, 0, 0); return { scene, p, g, c, cl }; }
function down({ makeStage }) { // straight down at the fields
  const { scene, p, g, c, cl } = over(makeStage), h = hud(scene);
  return { scene, camera: c, update(t) { g.position.y = -46 + t * 3; g.rotation.y = 0.4 + t * 0.05; cl.update(t * 16); flail(p.m, t + 3, 0.9); p.rotation.set(1.45, 0.25 * Math.sin(t * 2), 0.15 * Math.sin(t * 3)); const s = shake(t, 5); place(c, [0.35 + s[0], 3.4 + s[1], -1.0], [0, 0, -0.12], 0); h.write(mph(Math.min(120, 104 + 13 * t)), t > 1.25 ? '#ff6b4a' : '#ffe14a'); h.at(c, 0, 0.66, 0.12 + 0.02 * Math.exp(-Math.max(0, t - 1.25) * 6) * (t > 1.25 ? 1 : 0)); return { bloom: 0.35 }; } };
}
function odd({ makeStage }) { // the wind settles, he looks around
  const { scene, p, cl, c, w } = air(makeStage, { fov: 40, seed: 11 }), q = Y.textPlane(320, 320); scene.add(q); q.write('?', '#ffe14a', null, 0.95);
  return { scene, camera: c, update(t) { cl.update(24 * t); w(20 * t, 0.35 - 0.2 * range(t, 0, 0.6), 1.8); const k = 1 - smooth(range(t, 0.15, 0.7)); flail(p.m, t + 7, 0.18 + 0.8 * k, { neck: [-0.6, 0.75 * Math.sin(t * 3.4), 0.1], lSh: [-0.35, 0, 1.7], rSh: [-0.35, 0, -1.7] }); p.m.setMouth(0.15 + 0.6 * k); p.rotation.set(1.15, 0.1, 0.05 * Math.sin(t * 2)); const e = easeOut(range(t, 0.55, 0.85)), s = shake(t, 1.6); place(c, [0.25 + s[0], -1.15 + s[1], 2.85 - 0.15 * t], [0, 0.36, 0.3]); q.position.set(0.4, 1.02 + 0.04 * Math.sin(t * 5), 0.5); q.quaternion.copy(c.quaternion); q.scale.setScalar(0.45 * Math.max(0.01, e)); q.visible = e > 0.01; return { bloom: 0.35 }; } };
}
function locked({ makeStage }) {
  const { scene, p, cl, c, w } = air(makeStage, { fov: 46, seed: 17 }), h = hud(scene), h2 = hud(scene, 1024, 260);
  return { scene, camera: c, update(t) { cl.update(26 * t); w(22 * t, 0.4, 1.8); arch(p.m, t); p.m.setMouth(0.1); p.rotation.set(1.3, 1.25, 0.03 * Math.sin(t * 3)); const s = shake(t, 1.5); place(c, [s[0], -0.5 + s[1], 3.7], [0, 0.28, 0]); const k = 1 + 0.35 * Math.exp(-t * 9); h.write('120 MPH', '#ff6b4a'); h.at(c, 0, 0.68, 0.13 * k); h2.write('MAX SPEED', '#ffffff', '#d8361f', 0.56); h2.at(c, 0, 0.47, 0.085, easeOut(range(t, 0.3, 0.45))); return { bloom: 0.35 }; } };
}
function forces({ makeStage }) {
  const { scene, p, cl, c, w } = air(makeStage, { fov: 46, seed: 23 }), U = [], D = [], h = hud(scene, 1024, 260), h2 = hud(scene, 1024, 260); p.rotation.set(1.45, 1.35, 0);
  for (let i = 0; i < 5; i++) { const a = Y.arrow3d(0x2f9bff, 0.95); a.rotation.x = -Math.PI / 2; a.x = -0.8 + i * 0.4; scene.add(a); U.push(a); } const d = Y.arrow3d(0xe8281e, 1.3); d.rotation.x = Math.PI / 2; d.scale.set(1.6, 1.6, 1); scene.add(d);
  return { scene, camera: c, update(t) { cl.update(26 * t); w(22 * t, 0.3, 1.8); arch(p.m, t); p.m.setMouth(0.1); p.position.y = 0.05 + 0.03 * Math.sin(t * 5); U.forEach((a, i) => { const k = easeOut(range(t, 0.05 + i * 0.08, 0.35 + i * 0.08)); a.visible = k > 0.01; a.scale.setScalar(Math.max(0.01, k)); a.position.set(a.x, -1.42 + 0.08 * Math.sin(t * 9 + i), 0); }); const e = easeOut(range(t, 1.35, 1.65)); d.visible = e > 0.01; d.scale.set(1.6 * Math.max(e, 0.01), 1.6 * Math.max(e, 0.01), Math.max(e, 0.01)); d.position.set(0, 1.72 + 0.05 * Math.sin(t * 9), 0); h.write('AIR  ↑', '#7fd0ff'); h.at(c, 0.42, -0.27, 0.07, easeOut(range(t, 0.2, 0.4)) * 0); h2.write('GRAVITY', '#ff7a66'); h2.at(c, 0, 0.74, 0.085, e); const s = shake(t, 1.2); place(c, [0.5 * Math.sin(t * 0.5) + s[0], 0.1 + s[1], 4.9], [0, 0.12, 0]); return { bloom: 0.4 }; } };
}
function pick({ makeStage }) {
  const { scene, p, g, c, cl } = over(makeStage), L = [['TREES', '#8dff9a', 0, 0.66], ['SNOW', '#ffffff', 0.52, -0.28], ['WATER', '#8fe0ff', -0.52, -0.28]].map(([a, b, x, y]) => { const q = hud(scene, 760, 260); q.write(a, b); q.a = [x, y]; return q; });
  return { scene, camera: c, update(t) { g.position.y = -42 + t * 5; cl.update(t * 14 + 7); const k = smooth(range(t, 0, 0.45)); flail(p.m, t + 3, 0.8 * (1 - k) + 0.12, { lSh: [-0.35, 0, 1.75], rSh: [-0.35, 0, -1.75], neck: [-0.3, 0.5 * Math.sin(t * 4), 0] }); const s = shake(t, 3); place(c, [s[0], 4.4 + s[1], -0.9], [0, 0, -0.1]); L.forEach((q, i) => q.at(c, ...q.a, 0.08, easeOut(range(t, 0.6 + i * 0.26, 0.8 + i * 0.26)))); return { bloom: 0.35 }; } };
}
function slap({ makeStage }) { // flat onto the water
  const scene = makeStage({ shadowSize: 5, sunDir: [-4, 8, 5] }), sea = Y.seaTop(40, 0.95, 80), p = pivot(guy()), dr = Y.drops(90, 4), c = cam(46), rg = Y.ringWave(0xffffff, 4), cl = cloudField(10, 31, { r0: 20, r1: 34, H: 60 }); noGround(scene); rg.rotation.x = -Math.PI / 2; rg.position.y = 0.12; scene.add(sea, p, dr, rg, cl); cl.position.y = 14;
  return { scene, camera: c, update(t) { const T = 0.5, u = t - T; sea.update(t, 1 + 2 * Math.exp(-Math.max(0, u) * 3) * (u > 0 ? 1 : 0)); p.position.y = u < 0 ? 0.35 - u * 11 : 0.2 + 0.22 * Math.sin(Math.min(1, u * 3) * Math.PI) ; p.rotation.set(1.57, 1.45, 0); arch(p.m, t); const q = u > 0 ? 1 - 0.45 * Math.exp(-u * 7) : 1; p.scale.set(1, q, 1); p.m.setMouth(u > 0 ? 0.95 : 0.4); dr.burst(u, 3.2); rg.update(u, 4.5, 1.6); const s = shake(t, u > 0 ? 2 + 22 * Math.exp(-u * 5) : 2); place(c, [0.4 + s[0], 0.95 + s[1], 4.3], [0, 0.55, 0]); return { bloom: 0.35 }; } };
}
// ---- 1944 ----
const AIRMAN = { top: 0x6b4526, fore: 0x6b4526, legs: 0x4a4636 };
function airman() { const m = guy(AIRMAN), l = std(0x4a2f1a, 0.7), gl = std(0x9fd0e8, 0.1, 0.2, { clearcoat: 1 }); const cap = new THREE.Mesh(new THREE.SphereGeometry(0.118, 32, 20, 0, 6.2832, 0, 1.75), l); cap.position.set(0, 0.105, -0.012); cap.rotation.x = -0.35; m.j.head.add(cap); for (const s of [-1, 1]) m.j.head.add(sph(0.045, l, [s * 0.095, 0.07, 0], [0.5, 1.2, 1], 16), sph(0.036, gl, [s * 0.04, 0.185, 0.085], [1, 0.8, 0.45], 16)); m.j.chest.add(cyl(0.1, 0.06, std(0xe9dcc4, 1), [0, 0.26, 0.0], 'y')); return m; }
const night = s => { mood(s, { top: 0x0a1330, mid: 0x1b2c5c, horizon: 0x3f5a96, floor: 0x1a2648, hemi: 0.75, env: 0.55, key: 0.75 }); };
function flame(n = 26, seed = 3) { const g = new THREE.Group(), r = rng(seed), L = []; for (let i = 0; i < n; i++) { const s = glowSprite([0xff5a10, 0xffa020, 0xffd860][i % 3], 1); g.add(s); L.push([r(), r(), r() * 6.28]); } g.update = t => g.children.forEach((s, i) => { const [a, b, q] = L[i], u = (t * 1.6 + a) % 1; s.position.set(Math.sin(q + t * 5) * 0.35 * u, 0.5 * u + (b - 0.5) * 0.4, -u * 5); s.scale.setScalar((0.6 + b) * (1.6 - u)); s.material.opacity = 0.85 * (1 - u); }); return g; }
function bomber({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [6, 9, 8] }), pl = Y.airliner({ body: 0x4c5a45, tail: 0x3a4636, prop: true }), p = pivot(airman()), c = cam(50), f1 = flame(30, 3), f2 = flame(24, 8), cl = cloudField(18, 41, { r0: 14, r1: 34, H: 60, color: 0x51679c }), h = hud(scene, 1024, 330), st = Y.stars(), w = wind(scene, 18, 3, 1.4); night(scene); noGround(scene); scene.add(pl, p, f1, f2, cl, st); const L = new THREE.PointLight(0xff7a20, 60, 30); scene.add(L);
  return { scene, camera: c, update(t) { const y = -0.4 * t - 1.5 * t * t; pl.position.set(-1.2, 3.4, -5.5 + t); pl.rotation.set(0.1, 0.2, 0.16); f1.position.set(-3.8, 2.3, -4.6 + t); f2.position.set(1.4, 2.9, -4.4 + t); f1.update(t); f2.update(t + 3); f1.scale.setScalar(1.3); f2.scale.setScalar(1.2); L.position.set(0, 2.4, -3); L.intensity = 60 + 25 * Math.sin(t * 31); p.position.set(0.1, y, 0); p.rotation.set(1.15, 0.2 + 0.2 * Math.sin(t * 2), 0.15 * Math.sin(t * 3)); flail(p.m, t + 2, 1); p.m.setMouth(0.85); cl.update(t * 6); w(t * 14, 0.25, 1.2); const s = shake(t, 3); place(c, [0.75 + s[0], y - 1.5 + s[1], 2.7], [0, y + 0.2, 0]); h.write('1944', '#ffe14a'); h.at(c, 0, 0.7, 0.15 * (1 + 0.4 * Math.exp(-t * 8)), easeOut(range(t, 0.0, 0.15))); return { bloom: 0.8, exposure: 1.15 }; } };
}
function forest(makeStage, n = 60) { const scene = makeStage({ shadowSize: 9, sunDir: [5, 10, 6] }), g = new THREE.Mesh(new THREE.PlaneGeometry(140, 140).rotateX(-Math.PI / 2), std(0xeaf2ff, 0.95)), r = rng(5); night(scene); g.receiveShadow = true; scene.add(g); return { scene, r }; }
function drop18({ makeStage }) {
  const { scene, r } = forest(makeStage), c = cam(52), p = pivot(airman()), h = hud(scene), P = [Y.pine(4, 1), Y.pine(4.6, 2), Y.pine(3.4, 3)], W = new THREE.Group(); scene.add(W, p); for (let i = 0; i < 130; i++) { const a = r() * 6.283, d = 1.5 + Math.sqrt(r()) * 30, t = P[i % 3].clone(); t.position.set(Math.cos(a) * d, 0, Math.sin(a) * d); W.add(t); } W.add(scene.children.find(o => o.geometry?.type === 'PlaneGeometry' && !o.material.isShadowMaterial)); noGround(scene); p.rotation.set(1.45, Math.PI, 0);
  return { scene, camera: c, update(t) { W.position.y = -58 + 19 * t; W.rotation.y = t * 0.12; flail(p.m, t + 3, 1); p.rotation.set(1.45, 0.3 * Math.sin(t * 2), 0.2 * Math.sin(t * 3)); h.write(Math.max(0, Math.round(18000 * (1 - easeIn(range(t, 0.55, 1.9)) * 0.85) / 100) * 100).toLocaleString('en-US') + ' FT', '#8fe0ff'); h.at(c, 0, 0.66, 0.12); const s = shake(t, 6); place(c, [0.3 + s[0], 3.5 + s[1], -1.1], [0, 0, -0.1]); return { bloom: 0.4, exposure: 1.2 }; } };
}
function crashPines({ makeStage }) {
  const { scene, r } = forest(makeStage), c = cam(48), p = pivot(airman()), A = Y.pine(8, 7), B = Y.pine(7.4, 9), T = []; A.position.set(-2.0, 0, -1.0); B.position.set(2.1, 0, -1.2); scene.add(A, B, p); for (let i = 0; i < 26; i++) { const t = Y.pine(5 + r() * 3, i + 20), s = i % 2 ? 1 : -1; t.position.set(s * (2.6 + r() * 9), 0, -3 - r() * 16); scene.add(t); } const pf = X.puff(40, 5, 0xffffff), br = Y.blobs(46, 12, [0x2f6b45, 0xffffff, 0x3d7d52], -9); scene.add(pf, br); const mound = sph(1, std(0xf4f8ff, 0.95), [0, 0, 0.1], [1.9, 0.45, 1.5]); mound.receiveShadow = true; scene.add(mound);
  return { scene, camera: c, update(t) { const T2 = 1.25, u = t - T2, y = u < 0 ? 0.45 - u * (6.2 - u * 0.9) : 0.35 - 0.5 * range(u, 0, 0.12); p.position.set(0.08 + 0.15 * Math.sin(t * 9), y, 0.15); p.rotation.set(1.2 + t * 0.9, 0.9 + t, 0.3 * Math.sin(t * 6)); p.visible = u < 0.14; flail(p.m, t + 2, 1); p.m.setMouth(0.9); for (const [q, o] of [[A, 0], [B, 0.12]]) q.tiers.forEach((e, i) => { const yy = e.position.y, hit = (0.45 + 6.2 * T2 - yy) / 6.2 + o, a = Math.max(0, t - hit + 0.12); e.rotation.x = 0.28 * Math.exp(-a * 3) * Math.sin(a * 16) * (a > 0 ? 1 : 0); }); pf.position.set(0, 0.6, 0.4); pf.update(u, 3.6, 1.5); br.position.set(0, 3.6, 0.1); br.scale.setScalar(0.38); br.update(t - 0.4, 1.3); const s = shake(t, u > 0 ? 3 + 20 * Math.exp(-u * 4) : 4); const ly = lerp(5.4, 1.5, smooth(range(t, 0.1, 1.25))); place(c, [0.6 + s[0], ly + 0.5 + s[1], 7.6], [0, ly, 0]); return { bloom: 0.4, exposure: 1.2 }; } };
}
function alive({ makeStage }) {
  const { scene, r } = forest(makeStage), c = cam(42), m = airman(), pf = X.puff(24, 8, 0xffffff), ST = [], h = hud(scene, 1024, 260); mood(scene, { top: 0x3f6fc0, mid: 0x7fa6e0, horizon: 0xf3c9a0, floor: 0xc8d6ee, hemi: 1.3, env: 1 }); scene.add(m.root, pf); for (let i = 0; i < 24; i++) { const t = Y.pine(5 + r() * 3, i + 20), s = i % 2 ? 1 : -1; t.position.set(s * (1.9 + r() * 8), 0, -3 - r() * 13); scene.add(t); } for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283; scene.add(sph(0.35, std(0xf4f8ff, 0.95), [Math.cos(a) * 0.95, 0.03, Math.sin(a) * 0.8 + 0.25], [1.2, 0.7, 1], 18)); } const ban = cyl(0.074, 0.2, std(0xffffff, 0.8), [0, -0.2, 0], 'y'); m.j.lKn.add(ban); for (let i = 0; i < 4; i++) { const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.055), std(0xffd23a, 0.3, 0, { emissive: 0xffb010, emissiveIntensity: 0.7 })); scene.add(s); ST.push(s); }
  return { scene, camera: c, update(t) { const k = easeOut(range(t, 0, 0.35)), y = lerp(-1.6, -0.62, k) + 0.12 * Math.sin(Math.PI * range(t, 0.2, 0.5)); m.root.position.set(0, y, 0); m.setPose({ spine: [0.05, 0, 0.03 * Math.sin(t * 4)], neck: [0, 0.35 * Math.sin(t * 3.5), 0], lHip: [-1.5, 0, 0.12], rHip: [-1.55, 0, -0.16], lKn: [0.12, 0, 0], rKn: [0.5, 0, 0], lSh: [-0.3, 0, 0.5], lEl: [-0.8, 0, 0], rSh: [-1.0 - 0.9 * smooth(range(t, 0.6, 0.9)), 0, -0.45], rEl: [-1.4, 0, 0] }); m.setMouth(0.45); pf.position.set(0, 0.3, 0.2); pf.update(t + 0.35, 2.6, 0.8); ST.forEach((s, i) => { const a = t * 4 + i * 1.571; s.position.set(Math.cos(a) * 0.3, y + 1.95, Math.sin(a) * 0.3); s.rotation.y = t * 5; }); h.write('ALIVE', '#8dff9a'); h.at(c, 0, 0.7, 0.13, easeOut(range(t, 0.25, 0.45))); const s = shake(t, 1); place(c, [0.9 + s[0], 1.35 + s[1], 3.5 - 0.25 * t], [0, 0.62, 0.15]); return { bloom: 0.4 }; } };
}
function choose({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 9, 3] }), c = cam(50), p = pivot(guy()), W = new THREE.Group(), r = rng(4), A = hud(scene, 760, 260), B = hud(scene, 760, 260); noGround(scene); scene.add(p, W); const gA = new THREE.Mesh(new THREE.PlaneGeometry(70, 140).rotateX(-Math.PI / 2), std(0x3f7f4c, 1)), gB = gA.clone(); gB.material = std(0xf6faff, 0.95); gA.position.x = 35; gB.position.x = -35; W.add(gA, gB); const P = [Y.pine(4, 1, false), Y.pine(4.8, 2, false)]; for (let i = 0; i < 120; i++) { const t = P[i % 2].clone(); t.position.set(0.9 + r() * 24, 0, (r() - 0.5) * 56); W.add(t); } for (let i = 0; i < 26; i++) W.add(sph(1.5 + r() * 2, gB.material, [-2.6 - r() * 24, -0.7, (r() - 0.5) * 54], [1.3, 0.55, 1], 18)); W.traverse(o => { o.castShadow = false; });
  return { scene, camera: c, update(t) { W.position.y = -44 + 12 * t; arch(p.m, t, { neck: [-0.3, 0.8 * Math.sin(t * 6), 0] }); p.rotation.set(1.45, 0, 0.3 * Math.sin(t * 6)); const s = shake(t, 4); place(c, [s[0], 4.2 + s[1], -0.9], [0, 0, -0.1]); A.write('TREES?', '#8dff9a'); A.at(c, -0.48, 0.62, 0.085, easeOut(range(t, 0.28, 0.45))); B.write('SNOW?', '#ffffff'); B.at(c, 0.48, 0.62, 0.085, easeOut(range(t, 0.62, 0.8))); return { bloom: 0.35 }; } };
}
export const FADES = [];
export const SHOTS = [
  { start: 0, end: 2.5, build: hook },
  { start: 2.5, end: 4.72, build: speed },
  { start: 4.72, end: 6.45, build: down },
  { start: 6.45, end: 8.1, build: odd },
  { start: 8.1, end: 9.28, build: locked },
  { start: 9.28, end: 12.05, build: forces },
  { start: 12.05, end: 13.95, build: pick },
  { start: 13.95, end: 15.44, build: slap },
  { start: 15.44, end: 17.7, build: bomber },
  { start: 17.7, end: 19.58, build: drop18 },
  { start: 19.58, end: 21.8, build: crashPines },
  { start: 21.8, end: 23.66, build: alive },
  { start: 23.66, end: 25.1, build: choose },
  { start: 25.1, end: DURATION + 1, build: loop },
];
