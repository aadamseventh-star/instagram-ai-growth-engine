import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import * as Y from "./props4.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if a blue'],
  [0.64, 'whale landed on your'],
  [1.68, 'street?'],
  [2.24, 'It\'s longer than'],
  [2.96, 'a basketball court'],
  [4.32, 'and weighs as much'],
  [5.20, 'as twenty five'],
  [6.00, 'elephants'],
  [6.80, 'In the sea'],
  [7.36, 'water holds it up'],
  [8.64, 'On land'],
  [9.20, 'its own weight'],
  [9.92, 'crushes its lungs'],
  [11.04, 'And its thick'],
  [11.52, 'blubber traps the heat'],
  [12.80, 'so it slowly'],
  [13.60, 'cooks'],
  [14.16, 'Then it gets'],
  [14.72, 'dangerous'],
  [15.68, 'Gas builds up'],
  [16.64, 'inside'],
  [17.12, 'like a giant'],
  [17.76, 'balloon'],
  [18.32, 'And yes'],
  [18.80, 'they can explode'],
  [20.00, 'In 2004'],
  [21.28, 'a dead whale'],
  [22.16, 'burst in the middle'],
  [22.96, 'of a city'],
  [23.52, 'in Taiwan'],
  [24.40, 'So'],
  [24.56, 'would you run'],
  [25.20, 'or start filming?'],
  [26.32, 'Be honest'],
];
export const DURATION = 27.12;

const { hud, noGround, guy, pivot, arrow3d: _a } = Y;
const cars = (n = 3, seed = 2) => { const cs = [], r = rng(seed); for (let i = 0; i < n; i++) { const c = car(); c.crumple(0); cs.push(c); } return cs; };
const phone = m => { const g = new THREE.Group(); g.add(rbox(0.085, 0.17, 0.014, std(0x14161a, 0.3), [0, 0, 0], 0.006), rbox(0.075, 0.15, 0.004, std(0x7fd0ff, 0.2, 0, { emissive: 0x4fa8ff, emissiveIntensity: 0.8 }), [0, 0, -0.008], 0.002), sph(0.012, std(0xffffff, 0.1, 0, { emissive: 0xffffff, emissiveIntensity: 1 }), [0.025, 0.06, 0.009], [1, 1, 0.4], 10)); g.position.set(0, -0.12, 0.05); m.j.rWr.add(g); return g; };
const film = (m, t, x = {}) => m.setPose({ ...STAND, rSh: [-1.45, 0, 0.1], rEl: [-0.35, 0, 0], neck: [0, 0.05 * Math.sin(t * 3), 0], ...x });
const scare = (m, t, k) => m.setPose({ ...STAND, spine: [-0.2 * k, 0, 0], neck: [-0.35 * k, 0.1 * Math.sin(t * 9) * k, 0], lSh: [-0.7 * k, 0, 0.16 + 1.9 * k], rSh: [-0.7 * k, 0, -0.16 - 1.9 * k], lEl: [-0.25 - 0.9 * k, 0, 0], rEl: [-0.25 - 0.9 * k, 0, 0], lKn: [0.3 * k, 0, 0], rKn: [0.3 * k, 0, 0], lHip: [-0.2 * k, 0, 0.1], rHip: [-0.2 * k, 0, -0.1] });
// t < 0: a quiet street, a shadow grows (last shot); t = 0: the whale is right above the houses (hook)
function land(makeStage, off) {
  const scene = makeStage({ shadowSize: 15, sunDir: [-4, 16, 5] }), st = Y.street(), w = Y.whale(), m = guy(), C = cars(2), D = Array.from({ length: 4 }, (_, i) => dust(26, i + 3, 1.7, 5)), c = cam(56); noGround(scene); scene.add(st, w, m.root, ...C, ...D); w.scale.setScalar(1.75); phone(m); scene.userData.key.shadow.camera.far = 60; const sh = new THREE.Mesh(new THREE.CircleGeometry(1, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x0b0f1a, transparent: true, opacity: 0.4, depthWrite: false })); sh.position.set(0, 0.05, -9.5); scene.add(sh);
  return { scene, camera: c, update(t0) { const t = t0 + off, T = 0.95, u = t - T, y = u < 0 ? 1.95 + 3.0 * -u + 2.6 * u * u : 1.95; w.position.set(-0.35, y + (u > 0 ? 0.35 * Math.exp(-u * 5) * Math.abs(Math.sin(u * 13)) : 0), -9.5); w.rotation.set(u < 0 ? 0.28 * range(-u, 0, 0.5) : 0, 0.16, 0.1 * Math.sin(t * 3) * (u < 0 ? 1 : 0)); const sq = u > 0 ? 0.32 * Math.exp(-u * 5) * Math.cos(u * 15) : 0; w.scale.set(1.75 * (1 + sq * 0.55), 1.75 * (1 - sq), 1.75); w.swim(t * 9, u < 0 ? 1.4 : 0.8 * Math.exp(-u * 2)); w.visible = t > -1.1; const sk = smooth(range(t, -1.15, 0.6)); sh.scale.set(0.2 + 2.6 * sk, 1, 0.2 + 8.2 * sk); sh.material.opacity = 0.5 * sk; C.forEach((q, i) => { const s = i ? 1 : -1, j = u > 0 ? Math.max(0, 1.5 * Math.sin(Math.min(1, u / 0.62) * Math.PI)) : 0; q.position.set(s * 3.35, j, i ? -2.8 : -4.6); q.rotation.set(0, i ? 0 : Math.PI, s * 0.3 * j); }); D.forEach((d, i) => { d.position.set((i % 2 ? 1 : -1) * 2.0, 0.2, -3.5 - i * 3); d.update(u); }); const k = smooth(range(t, -0.45, 0.0)); if (k < 0.5) film(m, t, { neck: [-0.5 * smooth(range(t, -0.9, -0.5)), 0, 0] }); else scare(m, t, 1); m.root.position.set(-0.55, u > 0 ? 0.45 * Math.max(0, Math.sin(Math.min(1, u / 0.5) * Math.PI)) : 0, 1.2); m.root.rotation.y = 0.25; m.setMouth(0.1 + 0.85 * k); const s = shake(t, 1.2 + (u > 0 ? 34 * Math.exp(-u * 4.5) : 0)), q = smooth(range(t, 0.4, 1.2)); place(c, [0.75 + s[0], 0.95 + s[1], 5.6 + 0.4 * q], [0, lerp(2.75, 1.95, q), -2]); return { bloom: 0.35 }; } };
}
const hook = ({ makeStage }) => land(makeStage, 0), loop = ({ makeStage }) => land(makeStage, -1.25);
function courtShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 7, sunDir: [-5, 10, 3] }), ct = Y.court(), w = Y.whale(), m = guy(), c = cam(44), g = new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2), std(0x3f7fc4, 1)); g.position.y = -0.03; g.receiveShadow = true; scene.add(g, ct, w, m.root); m.root.scale.setScalar(0.33); m.root.position.set(1.75, 0, 0.8); m.root.rotation.y = 0.4; const h = hud(scene, 1024, 260); for (const s of [-1, 1]) scene.add(rod(V(0, 0, s * 4.75), V(0, 1.1, s * 4.75), 0.04, std(0x2b3646, 0.4), 10), rbox(0.7, 0.45, 0.05, std(0xffffff, 0.3), [0, 1.2, s * 4.6], 0.02)); w.scale.setScalar(1.1);
  return { scene, camera: c, update(t) { const y = 0.05, d = easeOut(range(t, 0, 0.35)); w.position.set(-0.15, lerp(4, 1.15, d) + 0.02 * Math.sin(t * 3), 0); w.swim(t * 3, 0.5); standPose(m, t, { neck: [-0.4, -0.9, 0], lSh: [0, 0, 2.6] }); m.setMouth(0.7); h.write('110 FEET', '#ffe14a'); h.at(c, 0, 0.72, 0.1, easeOut(range(t, 0.75, 0.95))); const s = shake(t, 1.5), k = easeInOut(range(t, 0, 2)); place(c, [lerp(5.2, 4.4, k) + s[0], lerp(9.5, 11.5, k) + s[1], lerp(9.0, 9.6, k)], [0, 0.1, 0.4]); return { bloom: 0.35 }; } };
}
function weigh({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-4, 8, 6] }), b = Y.scales(), w = Y.whale(), c = cam(44), E = [], h = hud(scene, 700, 260), e0 = Y.elephant(); scene.add(b); b.pans[0].add(w); w.scale.setScalar(0.19); w.position.set(0, 0.28, 0); w.rotation.y = 0.9; for (let i = 0; i < 25; i++) { const e = e0.clone(), l = Math.floor(i / 9), q = i % 9; e.scale.setScalar(0.24); e.tx = [(q % 3 - 1) * 0.31, 0.04 + l * 0.32, (Math.floor(q / 3) - 1) * 0.34]; e.rotation.y = 0.5 + (i % 4) * 0.25; b.pans[1].add(e); E.push(e); }
  return { scene, camera: c, update(t) { let n = 0; E.forEach((e, i) => { const T = 0.12 + i * 0.062, k = range(t, T, T + 0.22); if (k > 0.5) n++; e.visible = k > 0; e.position.set(e.tx[0], e.tx[1] + 2.2 * (1 - easeIn(k)), e.tx[2]); }); b.tilt(lerp(-0.42, 0, easeInOut(range(t, 0.3, 1.95))) + 0.015 * Math.sin(t * 22) * (t < 1.9 ? 1 : 0)); w.swim(t * 8, 0.6); h.write('× ' + n, '#ffe14a', '#10131a', 0.72); h.at(c, 0.42, 0.66, 0.1, easeOut(range(t, 0.1, 0.3))); const s = shake(t, 1.5); place(c, [0.3 + s[0], 2.5 + s[1], 10.8 - 0.25 * t], [0, 1.5, 0]); return { bloom: 0.35 }; } };
}
function sea({ makeStage }) {
  const scene = makeStage({ shadowSize: 7, sunDir: [-2, 10, 4] }), w = Y.whale(), c = cam(48), B = [], r = rng(4), F = Array.from({ length: 12 }, (_, i) => Y.fish([0xff8a1f, 0xf5d020, 0xe8577a][i % 3])); mood(scene, { top: 0x5fc8f0, mid: 0x1f86c8, horizon: 0x0f5f9e, floor: 0x062f5c, hemi: 1, env: 0.9 }); noGround(scene); scene.fog = new THREE.Fog(0x1670b0, 9, 34); scene.add(w, ...F); for (let i = 0; i < 6; i++) { const s = streak(0xbfeaff); s.set(V(-5 + i * 2.1, 9, -5), V(-7 + i * 2.1, -7, -5), 0.35, 0.07); scene.add(s); } for (let i = 0; i < 40; i++) { const b = sph(0.04 + r() * 0.08, new THREE.MeshPhysicalMaterial({ color: 0xd8f4ff, transparent: true, opacity: 0.5, roughness: 0.05, clearcoat: 1 }), [0, 0, 0], [1, 1, 1], 14); b.q = [(r() - 0.5) * 6, r() * 9, (r() - 0.5) * 5]; scene.add(b); B.push(b); } const A = [-1.4, 0, 1.4].map(x => { const a = Y.arrow3d(0x5ad1ff, 1.1); a.rotation.x = -Math.PI / 2; a.x = x; scene.add(a); return a; });
  return { scene, camera: c, update(t) { w.position.set(lerp(-0.5, 0.35, t / 1.9), 0.55 + 0.15 * Math.sin(t * 2.2), 0); w.rotation.set(-0.08 + 0.05 * Math.sin(t * 2.2 + 1), 0.8, 0.05); w.scale.setScalar(0.72); w.swim(t * 4, 1.2); B.forEach(b => b.position.set(b.q[0], (b.q[1] + t * 1.6) % 9 - 4.5, b.q[2])); F.forEach((f, i) => { f.position.set(lerp(-3, 3, ((i * 0.23 + t * 0.35) % 1)), 2.6 - (i % 4) * 0.35 - (i > 5 ? 4.6 : 0), 1 + (i % 3) * 0.4); f.rotation.y = 1.57 + 0.3 * Math.sin(t * 14 + i); }); A.forEach((a, i) => { const e = easeOut(range(t, 0.45 + i * 0.1, 0.75 + i * 0.1)); a.visible = e > 0.01; a.scale.setScalar(1.25 * Math.max(0.01, e)); a.position.set(a.x, -1.95 + 0.1 * Math.sin(t * 7 + i), 0.6); }); const s = shake(t, 1); place(c, [0.3 + s[0], 0.2 + s[1], 11.6], [0, 0.35, 0]); return { bloom: 0.5 }; } };
}
function streetWhale(makeStage, o = {}) { const scene = makeStage({ shadowSize: 9, sunDir: [-5, 11, 7] }), st = Y.street(), w = Y.whale(o); noGround(scene); scene.add(st, w); scene.userData.key.shadow.camera.far = 50; w.position.set(0, 1.12, -1.5); return { scene, st, w }; }
function crushed({ makeStage }) {
  const { scene, w } = streetWhale(makeStage, { op: 0.42 }), c = cam(46), lm = std(0xf28a98, 0.45, 0, { clearcoat: 0.6, emissive: 0xc02030, emissiveIntensity: 0.25 }), L = [], A = [], ht = sph(0.26, std(0xd8202a, 0.3, 0, { clearcoat: 1, emissive: 0x90060a, emissiveIntensity: 0.6 }), [0, -0.35, 2.2], [1, 1.1, 1]); w.rotation.y = 0.55; w.position.set(0.0, 1.12, 0); w.g.add(ht); for (const s of [-1, 1]) { const l = new THREE.Group(); l.add(sph(0.5, lm, [0, 0, 0], [0.8, 0.95, 2.1]), sph(0.36, lm, [0, 0.1, 0.9], [0.8, 0.9, 1.3])); l.position.set(s * 0.5, 0.25, 0.4); w.g.add(l); L.push(l); } for (const [x, z] of [[-1.2, -0.9], [0.1, 0], [1.3, 0.9]]) { const a = Y.arrow3d(0xe8281e, 1.4); a.rotation.x = Math.PI / 2; a.x = x; a.z = z; scene.add(a); A.push(a); }
  return { scene, camera: c, update(t) { const k = smooth(range(t, 0.55, 1.9)); w.g.scale.set(1 + 0.22 * k, 1 - 0.3 * k, 1); w.position.y = 1.12 - 0.32 * k; L.forEach(l => { l.scale.set(1 + 0.25 * k, 1 - 0.68 * k + 0.05 * Math.sin(t * 9) * (1 - k), 1 - 0.1 * k); l.position.y = 0.25 - 0.2 * k; }); lm.emissiveIntensity = 0.25 + 0.7 * k; ht.scale.setScalar(1 + 0.12 * Math.sin(t * 14)); w.swim(t * 4, 0.4); A.forEach((a, i) => { const e = easeOut(range(t, 0.3 + i * 0.1, 0.55 + i * 0.1)); a.visible = e > 0.01; a.scale.setScalar(1.35 * Math.max(0.01, e)); a.position.set(a.x, 4.3 - 0.55 * k + 0.1 * Math.sin(t * 9), a.z); }); const s = shake(t, 1.5 + 2 * k); place(c, [0.4 + s[0], 3.7 + s[1], 12.8 - 0.4 * t], [0, 1.6, 0]); return { bloom: 0.5 }; } };
}
function thermo(scene) { const g = new THREE.Group(), w = std(0xffffff, 0.3, 0, { clearcoat: 1 }), r = std(0xff2a1a, 0.3, 0, { emissive: 0xff2010, emissiveIntensity: 0.9 }), gl = new THREE.MeshPhysicalMaterial({ color: 0xdff2ff, transparent: true, opacity: 0.35, roughness: 0.05, depthWrite: false }); g.add(cyl(0.2, 2.3, w, [0, 1.35, -0.1], 'y'), sph(0.36, r, [0, 0, 0]), sph(0.42, gl, [0, 0, 0]), sph(0.2, w, [0, 2.5, -0.1])); const b = cyl(0.12, 1, r, [0, 0.5, 0.1], 'y'); g.add(b); for (let i = 0; i < 8; i++) g.add(rbox(0.14, 0.03, 0.02, std(0x222831, 0.6), [0.12, 0.55 + i * 0.25, 0.12], 0.004)); g.set = v => { b.scale.y = 0.2 + 2.1 * v; b.position.y = (0.2 + 2.1 * v) / 2; }; scene.add(g); return g; }
function heat({ makeStage }) {
  const { scene, w } = streetWhale(makeStage), c = cam(46), th = thermo(scene), P = [], r = rng(3), sun = glowSprite(0xffd060, 9); mood(scene, { top: 0xe8862a, mid: 0xf5a84a, horizon: 0xffd79a, floor: 0xf5c07a, hemi: 1, env: 0.95 }); w.rotation.y = 0.5; w.position.set(-0.3, 1.05, 0); sun.position.set(-3.2, 9.2, -9); scene.add(sun, sph(1.1, new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.3, 1) }), [-3.2, 9.2, -9.5])); th.position.set(1.55, 0.55, 3.6); th.scale.setScalar(0.95); for (let i = 0; i < 26; i++) { const s = glowSprite(0xffffff, 1); s.material.blending = THREE.NormalBlending; s.q = [(r() - 0.5) * 4.4, r(), (r() - 0.5) * 3]; scene.add(s); P.push(s); }
  return { scene, camera: c, update(t) { const k = smooth(range(t, 0.1, 2.6)); w.heat(0.42 * k + 0.05 * k * Math.sin(t * 9)); w.swim(t * 2, 0.3); w.swell(0.03 * Math.sin(t * 3)); th.set(k); P.forEach(s => { const u = (s.q[1] + t * 0.55) % 1; s.position.set(s.q[0] * 0.8 + 0.2 * Math.sin(t * 3 + s.q[0]), 1.7 + u * 2.6, s.q[2] * 0.5); s.scale.setScalar(0.4 + 1.1 * u); s.material.opacity = 0.55 * k * Math.sin(u * Math.PI); }); const s = shake(t, 1.2); place(c, [0.3 + s[0], 3.2 + s[1], 12.6 - 0.35 * t], [0, 2.0, 0]); return { bloom: 0.7 }; } };
}
function sniff({ makeStage }) {
  const { scene, w } = streetWhale(makeStage), m = guy(), c = cam(44), P = X.puff(26, 6, 0x9be04a), h = hud(scene, 1024, 260); scene.add(m.root, P); w.rotation.y = 0.45; w.position.set(0.7, 1.3, -3.6); w.scale.setScalar(1.15); m.root.position.set(-0.55, 0, 1.6); m.root.rotation.y = 2.4;
  return { scene, camera: c, update(t) { w.swell(0.05 + 0.16 * range(t, 0, 1.5) + 0.02 * Math.sin(t * 8)); const k = smooth(range(t, 0.35, 0.65)); m.root.rotation.y = lerp(2.5, 0.35, k); m.setPose({ ...STAND, spine: [0.12 * k, 0, 0], neck: [0.1 * k, 0.25 * Math.sin(t * 8) * k, 0], rSh: [-1.35 * k, 0, 0.25 * k - 0.16 * (1 - k)], rEl: [-0.25 - 1.75 * k, 0, 0], lSh: [0, 0, 0.16 + 0.8 * k], lEl: [-0.25, 0, 0] }); m.setMouth(0.1); P.position.set(1.0, 2.6, -1.2); P.update(t - 0.15, 1.9, 1.7); h.write('DANGER', '#ff5a40'); h.at(c, 0, 0.68, 0.1 * (1 + 0.05 * Math.sin(t * 16)), easeOut(range(t, 0.55, 0.75))); const s = shake(t, 1.2); place(c, [0.15 + s[0], 1.8 + s[1], 6.4 - 0.4 * t], [0, 1.65, 0]); return { bloom: 0.4 }; } };
}
function balloon({ makeStage }) {
  const { scene, w } = streetWhale(makeStage, { op: 0.5 }), c = cam(48), G = [], r = rng(5), m = guy(); scene.add(m.root); w.rotation.y = 0.5; for (let i = 0; i < 46; i++) { const b = sph(0.16 + r() * 0.14, new THREE.MeshPhysicalMaterial({ color: 0x8fe03a, emissive: 0x5fb010, emissiveIntensity: 0.7, roughness: 0.2, clearcoat: 1, transparent: true, opacity: 0.9 }), [0, 0, 0], [1, 1, 1], 16); const a = r() * 6.283, d = Math.sqrt(r()) * 0.72; b.q = [Math.cos(a) * d, Math.sin(a) * d, -1.2 + r() * 3.8, r()]; w.g.add(b); G.push(b); } m.root.scale.setScalar(0.95);
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0.1, 2.5)), q = 0.12 + 0.72 * k + 0.025 * Math.sin(t * 17) * (0.3 + k); w.swell(q); w.position.set(0.25, 1.1 * (1 + q * 0.9), -1); G.forEach((b, i) => { const e = easeOut(range(t, b.q[3] * 1.9, b.q[3] * 1.9 + 0.35)); b.visible = e > 0.01; b.position.set(b.q[0], b.q[1] + 0.05 * Math.sin(t * 6 + i), b.q[2]); b.scale.setScalar(Math.max(0.01, e) / (1 + q * 0.6)); }); run(m, t * 0.6, 2.4); m.root.position.set(-1.45, 0, 4.0 + 0.55 * t); m.root.rotation.y = 0.35; m.j.neck.rotation.y = 0.8; m.setMouth(0.7); const s = shake(t, 1.5 + 3 * k); place(c, [0.2 + s[0], 2.8 + s[1], 13.6], [0, 2.4, 0]); return { bloom: 0.5 }; } };
}
function burstSet(scene, sc = 1) { const b = Y.blobs(80, 6), g = X.puff(34, 9, 0x9be04a), d = Array.from({ length: 3 }, (_, i) => dust(24, i + 5, 1.6, 4.5)), fl = glowSprite(0xffffff, 1), rg = Y.ringWave(0xffffff, 3); rg.rotation.x = -Math.PI / 2; scene.add(b, g, ...d, fl, rg); return (u, x, y, z) => { b.position.set(x, 0, z); b.update(u, sc); g.position.set(x, y, z); g.update(u, 5.5, 1.6); d.forEach((q, i) => { q.position.set(x + (i - 1) * 1.5, y * 0.6, z); q.update(u); }); const f = u > 0 ? Math.exp(-u * 9) : 0; fl.position.set(x, y, z + 1.5); fl.scale.setScalar(0.01 + 13 * f); fl.material.opacity = 0.85 * f; rg.position.set(x, 0.15, z); rg.update(u, 9, 1.8); return f; }; }
function boomShot({ makeStage }) {
  const { scene, w } = streetWhale(makeStage), c = cam(50), m = guy(), B = burstSet(scene); scene.add(m.root); w.rotation.y = 0.5;
  return { scene, camera: c, update(t) { const T = 0.62, u = t - T, q = 0.84 + 0.12 * range(t, 0, T) + 0.05 * Math.sin(t * 60) * range(t, 0.1, T); w.swell(q); w.position.set(0.2, 1.1 * (1 + q * 0.9), -1); w.visible = u < 0.03; const f = B(u, 0.2, 2.2, -0.6); const k = u > 0 ? easeOut(range(u, 0, 0.9)) : 0; if (u > 0) { m.setPose({ spine: [0.3, 0, 0], neck: [0.3, 0, 0], lSh: [-1.4, 0, 0.8], rSh: [-1.4, 0, -0.8], lHip: [-1.0, 0, 0.3], rHip: [-0.7, 0, -0.3], lKn: [0.5, 0, 0], rKn: [0.3, 0, 0] }); } else run(m, t, 3); m.root.position.set(-1.2 - 0.4 * k, u > 0 ? 1.0 * Math.sin(Math.PI * range(u, 0, 0.95)) : 0, 4.6 + 2.0 * k); m.root.rotation.set(0.4 * k, 0.3 + 2.2 * k, 0); m.setMouth(0.95); const s = shake(t, 2 + 34 * f + 3 * range(t, 0, T) * (u < 0 ? 1 : 0)); place(c, [0.2 + s[0], 2.7 + s[1], 13.8], [0, 2.4, 0]); return { bloom: 0.7 }; } };
}
function taiwan(makeStage) { const scene = makeStage({ shadowSize: 11, sunDir: [-5, 13, 8] }), st = Y.street({ city: true }), tr = Y.truck(), w = Y.whale(), C = cars(2), c = cam(50), h = hud(scene, 700, 300); noGround(scene); scene.add(st, tr, w, ...C); w.scale.setScalar(1.0); w.body.material.color.set(0x9aa3ad); w.sk.color.set(0x48505a); scene.userData.key.shadow.camera.far = 50; C[0].position.set(-3.1, 0, 1.0); C[1].position.set(3.2, 0, -3.5); C[1].rotation.y = Math.PI; return { scene, tr, w, C, c, h }; }
function city1({ makeStage }) {
  const { scene, tr, w, c, h } = taiwan(makeStage), m = guy({ top: 0x2f9f6a }); scene.add(m.root); m.root.position.set(3.4, 0.12, 5.6); m.root.rotation.y = -0.9;
  return { scene, camera: c, update(t) { const z = -11 + 3.6 * t; tr.position.set(0, 0.02 * Math.sin(t * 25), z); w.position.set(0, 2.25 + 0.02 * Math.sin(t * 25), z - 1.6); w.swell(0.12 + 0.12 * range(t, 0, 1.9)); w.swim(t, 0.2); standPose(m, t, { neck: [-0.2, -0.3, 0], rSh: [-1.3, 0, -0.3], rEl: [-0.2, 0, 0] }); m.setMouth(0.6); h.write('2004', '#ffe14a', '#10131a', 0.75); h.at(c, 0, 0.7, 0.14 * (1 + 0.4 * Math.exp(-t * 8)), easeOut(range(t, 0, 0.15))); const s = shake(t, 1.5); place(c, [2.6 + s[0], 3.0 + s[1], 9.6], [0.1, 2.3, -1]); return { bloom: 0.35 }; } };
}
function city2({ makeStage }) {
  const { scene, tr, w, C, c } = taiwan(makeStage), B = burstSet(scene, 1.25), m = guy({ top: 0x2f9f6a }), S = [], r = rng(8), h = hud(scene, 1100, 260); scene.add(m.root); m.root.position.set(1.15, 0, 4.2); m.root.rotation.y = -0.25; const gm = std(0xe0667a, 0.2, 0, { clearcoat: 1 }); for (const q of C) for (let i = 0; i < 9; i++) { const b = sph(0.2 + r() * 0.2, gm, [(r() - 0.5) * 1.3, i < 5 ? 1.45 : 0.95, i < 5 ? -1.8 - r() * 1.3 : -0.2 - r() * 0.8], [1.3, 0.35, 1.3], 14); q.add(b); S.push(b); } for (let i = 0; i < 4; i++) { const b = sph(0.09, gm, [[0, 0.21, 0.02], [0.07, 0.16, 0.05], [-0.08, 0.17, 0.0], [0.02, 0.2, 0.08]][i], [1.2, 0.5, 1.2], 14); m.j.head.add(b); S.push(b); } 
  return { scene, camera: c, update(t) { const T = 0.42, u = t - T, q = 0.3 + 0.35 * range(t, 0, T) + 0.05 * Math.sin(t * 60); tr.position.set(-0.6, 0, -8.5); w.position.set(-0.6, 2.1 + q, -10.1); w.swell(q); w.visible = u < 0.03; const f = B(u, -0.6, 3.2, -7.5); S.forEach((b, i) => { b.visible = u > 0.45 + (i % 5) * 0.09; }); const k = u > 0 ? smooth(range(u, 0, 0.18)) : 0, z = smooth(range(u, 0.7, 1.1)); scare(m, t, k * (1 - 0.75 * z)); if (z > 0) { m.j.lSh.rotation.set(0, 0, 0.35); m.j.rSh.rotation.set(0, 0, -0.35); } m.setMouth(k * (1 - z) * 0.9 + 0.1); h.write('TRUE STORY', '#8dff9a'); h.at(c, 0, 0.7, 0.09, easeOut(range(t, 1.35, 1.55))); const s = shake(t, 1.5 + 30 * f); place(c, [0.6 + s[0], 2.0 + s[1], lerp(9.4, 8.4, z)], [0.3, 1.9, 0]); return { bloom: 0.6 }; } };
}
function choice({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-4, 9, 7] }), st = Y.street(), a = guy(), b = guy({ top: 0x2f9f6a }), c = cam(48), A = hud(scene, 760, 260), B = hud(scene, 760, 260); noGround(scene); scene.add(st, a.root, b.root); phone(b);
  return { scene, camera: c, update(t) { run(a, t, 2.9); a.setMouth(0.85); a.root.position.set(-0.72, 0, 0); a.root.rotation.y = 0.05; st.position.z = 0; film(b, t, { neck: [-0.25, 0, 0], rSh: [-1.75, 0, 0.12], lSh: [-0.2, 0, 0.7], lEl: [-1.6, 0, 0] }); b.setMouth(0.45); b.root.position.set(0.72, 0, 0); b.root.rotation.y = -0.15; A.write('RUN?', '#ff8a6a'); A.at(c, -0.47, 0.62, 0.085, easeOut(range(t, 0.35, 0.55))); B.write('FILM?', '#7fd0ff'); B.at(c, 0.47, 0.62, 0.085, easeOut(range(t, 0.95, 1.15))); const s = shake(t, 1.5); place(c, [s[0], 1.5 + s[1], 5.0], [0, 1.35, 0]); return { bloom: 0.35 }; } };
}
export const FADES = [];
export const SHOTS = [
  { start: 0, end: 2.2, build: hook },
  { start: 2.2, end: 4.28, build: courtShot },
  { start: 4.28, end: 6.76, build: weigh },
  { start: 6.76, end: 8.62, build: sea },
  { start: 8.62, end: 11.03, build: crushed },
  { start: 11.03, end: 14.14, build: heat },
  { start: 14.14, end: 15.66, build: sniff },
  { start: 15.66, end: 18.3, build: balloon },
  { start: 18.3, end: 19.98, build: boomShot },
  { start: 19.98, end: 21.95, build: city1 },
  { start: 21.95, end: 24.36, build: city2 },
  { start: 24.36, end: 25.87, build: choice },
  { start: 25.87, end: DURATION + 1, build: loop },
];
