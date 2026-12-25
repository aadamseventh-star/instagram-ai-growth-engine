import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if you'],
  [0.40, 'jumped into a hole'],
  [1.36, 'that went straight'],
  [2.16, 'through the Earth?'],
  [3.12, 'You\'d think you\'d'],
  [3.76, 'just fall out'],
  [4.48, 'the other side'],
  [5.28, 'But it\'s not'],
  [5.84, 'that simple'],
  [6.64, 'Say the hole'],
  [7.28, 'has no air'],
  [8.00, 'and no heat'],
  [8.96, 'You\'d fall faster'],
  [9.92, 'and faster'],
  [10.88, 'past seventeen thousand'],
  [12.16, 'miles an hour'],
  [13.20, 'At the center'],
  [13.92, 'gravity pulls you'],
  [14.96, 'every way at once'],
  [16.16, 'so you weigh nothing'],
  [17.20, 'But you\'re going'],
  [17.76, 'too fast to stop'],
  [19.04, 'After about'],
  [19.55, '38 minutes'],
  [20.88, 'you pop out'],
  [21.60, 'the other side'],
  [22.32, 'For one moment'],
  [23.20, 'you hang there'],
  [24.00, 'Miss the edge'],
  [24.72, 'and you fall'],
  [25.36, 'all the way back'],
  [26.48, 'Forever', 27.40],
];
export const DURATION = 27.60;

const guy = () => dress(makeHuman('plain'), { top: 0xe0462e, fore: 'skin', legs: 0x2f4f86 });
const flail = (m, t, k = 1, x = {}) => { const w = (f, p) => Math.sin(t * f + p) * k; m.setPose({ spine: [0.1 + 0.06 * w(9, 0), 0.1 * w(7, 1), 0], neck: [0.2 + 0.1 * w(8, 0), 0.15 * w(6, 1), 0], lSh: [-0.6 + 0.5 * w(11, 0), 0, 1.55 + 0.4 * w(10, 1)], rSh: [-0.6 + 0.5 * w(11, 2), 0, -1.55 - 0.4 * w(10, 3)], lEl: [-0.6 + 0.3 * w(12, 1), 0, 0], rEl: [-0.6 + 0.3 * w(12, 2), 0, 0], lHip: [-0.6 + 0.5 * w(10, 0), 0, 0.2], rHip: [-0.4 - 0.5 * w(10, 0), 0, -0.2], lKn: [0.9 + 0.4 * w(9, 1), 0, 0], rKn: [0.8 + 0.4 * w(9, 3), 0, 0], lAn: [0.4, 0, 0], rAn: [0.4, 0, 0], ...x }); };
function hook({ makeStage }) { // a jump into the hole, seen from above
  const scene = makeStage({ shadowSize: 5, sunDir: [-4, 9, 3] }), g = X.holeGround(0.95, { depth: 26 }), m = guy(), c = cam(52); scene.add(g, m.root); m.root.rotation.order = 'YXZ';
  return { scene, camera: c, update(t) { const T0 = 0.45, u = t - T0; if (u < 0) { m.root.position.set(0, jump(m, t, T0, 1, 0), -1.6); m.root.rotation.y = 0; } else { const y = 2.6 * u - 4.2 * u * u, z = lerp(-1.6, 0, Math.min(1, u / 0.62)); m.root.position.set(0, y, z); if (u < 0.25) m.setPose(lerpPose(CROUCH, AIR, u * 4)); else flail(m, t, smooth(range(u, 0.25, 0.6))); } m.setMouth(t > 0.4 ? 0.85 : 0.2); const k = easeInOut(range(t, 0.4, 1.36)), s = shake(t, 1.5); place(c, [lerp(1.5, 0.35, k) + s[0], lerp(3.6, 5.0, k) + s[1], lerp(3.9, 1.6, k)], [0, lerp(0.7, -1.2, k), lerp(-0.7, -0.1, k)]); return { bloom: 0.35 }; } };
}
function space(makeStage) { const scene = makeStage({ shadowSize: 4, sunDir: [-3, 4, 7], sun: 2.4 }); mood(scene, { top: 0x04060f, mid: 0x070b1a, horizon: 0x0b1330, floor: 0x04060f, hemi: 0.8, env: 0.6 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const e = X.cutEarthFull(planet, 2), st = stars(); scene.add(e, st); return { scene, e, st }; }
function mini(e, s = 0.24) { const m = guy(), g = new THREE.Group(); m.root.scale.setScalar(s); m.root.position.y = -0.95 * s; const pv = new THREE.Group(); pv.add(m.root); g.add(pv); g.pv = pv; g.position.z = 0.16; e.add(g); const gl = glowSprite(0xffffff, 0.75); gl.material.opacity = 0.35; g.add(gl); g.m = m; return g; }
function cut({ makeStage }) {
  const { scene, e, st } = space(makeStage), p = mini(e), c = cam(38); e.rotation.y = -0.25;
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0, 1.6)); p.position.y = lerp(2.3, -0.2, easeIn(range(t, 0, 1.75)) * 0.6 + 0.4 * range(t, 0, 1.75)); flail(p.m, t); p.m.setMouth(0.8); e.rotation.set(0.22, lerp(-0.85, -0.5, k), 0); st.rotation.y = t * 0.03; const s = shake(t, 0.7); place(c, [s[0], s[1] + 0.2, lerp(8.2, 10.6, k)], [0, lerp(0.7, -0.15, k), 0]); return { bloom: 0.6 }; } };
}
function shootOut({ makeStage }) { // the simple picture: he drops out and keeps going
  const scene = makeStage({ shadowSize: 6, sunDir: [-4, 9, 5] }), g = X.holeGround(0.95, { depth: 26 }), m = guy(), c = cam(56), pg = X.penguin(); scene.add(g, m.root); scene.remove(g); const sn = X.holeGround(0.95, { snow: true, depth: 26 }); scene.add(sn, pg); pg.position.set(-1.35, 0, 0.4); pg.rotation.y = 0.9; const d = dust(20, 4, 0.6, 1.8); scene.add(d);
  return { scene, camera: c, update(t) { const T0 = 0.35, u = t - T0, y = u < 0 ? -4 + t * 4 : -2.6 + u * 6.5; m.root.position.set(0, y, 0); m.root.rotation.y = 0.2 + t * 1.2; flail(m, t, 0.6, { lSh: [0, 0, 2.7], rSh: [0, 0, -2.7], lEl: [0, 0, 0], rEl: [0, 0, 0] }); m.setMouth(0.95); d.update(u - 0.25); pg.head.rotation.x = -0.9 * smooth(range(u, 0.2, 0.7)); pg.flap(0.7 * Math.abs(Math.sin(t * 16)) * range(u, 0.25, 0.35)); const ly = kf(t, [[0.4, 1.0], [2.1, 6.2]]), s = shake(t, u > 0.2 ? 1 + 9 * Math.exp(-(u - 0.2) * 4) : 1); place(c, [0.9 + s[0], 1.5 + s[1], 8.2], [0, ly, 0]); return { bloom: 0.35 }; } };
}
function peek({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-4, 9, 3] }), g = X.holeGround(0.95, { depth: 26 }), m = guy(), c = cam(44); scene.add(g, m.root); m.root.position.set(0, 0, -1.35);
  return { scene, camera: c, update(t) { const w = Math.sin(t * 11) * range(t, 0.2, 0.5); m.setPose({ drop: -0.06, spine: [0.42 + 0.05 * w, 0, 0.04 * w], neck: [0.35, 0.25 * Math.sin(t * 4), 0], lHip: [-0.45, 0, 0.1], rHip: [-0.45, 0, -0.1], lKn: [0.35, 0, 0], rKn: [0.35, 0, 0], lAn: [0.1, 0, 0], rAn: [0.1, 0, 0], lSh: [0.35 + 0.25 * w, 0, 0.8], rSh: [0.35 - 0.25 * w, 0, -0.8], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0] }); m.setMouth(0.35); const s = shake(t, 0.9), k = t / 1.4; place(c, [lerp(1.2, 0.9, k) + s[0], lerp(1.05, 0.8, k) + s[1], lerp(3.6, 3.1, k)], [0, 0.75, -0.9]); return { bloom: 0.35 }; } };
}
function noHeat({ makeStage }) { // the core glows, then we switch it off
  const { scene, e, st } = space(makeStage), c = cam(38), A = X.textPlane(1024, 260), B = X.textPlane(1024, 260); for (const [q, y] of [[A, 2.85], [B, 2.35]]) { q.scale.setScalar(0.46); q.position.set(0, y, 0.6); scene.add(q); } A.write('NO AIR', '#8fe0ff'); B.write('NO HEAT', '#ffb14a');
  return { scene, camera: c, update(t) { const off = smooth(range(t, 1.36, 1.85)), a = easeOut(range(t, 0.62, 0.9)), b = easeOut(range(t, 1.36, 1.65)); A.visible = a > 0.01; B.visible = b > 0.01; A.scale.setScalar(0.46 * Math.max(a, 0.01)); B.scale.setScalar(0.46 * Math.max(b, 0.01)); const f = 0.75 + 0.25 * Math.sin(t * 13); e.face.emissiveIntensity = lerp(0.9 * f, 0.12, off); e.face.color.setHex(0xffffff).lerp(new THREE.Color(0x6f86a8), off); e.glow.material.opacity = (1 - off) * f; e.rotation.set(0.2, lerp(0.6, 0.4, t / 2.3), 0); st.rotation.y = 1; const s = shake(t, 0.7); place(c, [s[0], 0.3 + s[1], lerp(10.6, 9.6, t / 2.3)], [0, 0.15, 0]); return { bloom: 0.7 }; } };
}
function tunnel(makeStage, hot = 0.5) { const scene = makeStage({ shadowSize: 3, sunDir: [1, 8, 2], sun: 1.8 }); mood(scene, { top: 0x120806, mid: 0x120806, horizon: 0x120806, floor: 0x120806, hemi: 1.1, env: 0.8 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const w = X.shaft(1.5, 60, false, hot); w.position.y = 0; scene.add(w); const L = []; for (let i = 0; i < 40; i++) { const s = streak(0xffd9a0); scene.add(s); L.push([s, i * 2.4, (i * 0.618 % 1) * 30, 0.9 + (i * 0.37 % 1) * 0.45]); } w.fly = (d, op = 0.5, len = 2.5) => { w.tex.offset.y = -d / 7; L.forEach(([s, a, y0, r]) => { const y = ((y0 + d * 1.0) % 30 + 30) % 30 - 15; const near = Math.sin(a) * r > 0.35 && Math.abs(Math.cos(a) * r) < 1.0; s.set(V(Math.cos(a) * r, y, Math.sin(a) * r), V(Math.cos(a) * r, y + len, Math.sin(a) * r), 0.008, near ? 0 : op); s.visible = !near; }); }; return { scene, w }; }
function falling({ makeStage }) {
  const { scene, w } = tunnel(makeStage, 0.45), m = guy(), c = cam(56), tx = X.textPlane(1024, 300); scene.add(m.root, tx); m.root.rotation.order = 'YXZ'; const gl = glowSprite(0xff9a30, 6); gl.position.set(0, -14, 0); scene.add(gl);
  return { scene, camera: c, update(t) { const d = 8 * t + 4.5 * t * t; w.fly(d, 0.25 + 0.1 * t, 1 + t); m.root.rotation.set(1.35, 0.3 * Math.sin(t * 1.5), 0.15 * Math.sin(t * 2.1)); m.root.position.set(0, -0.2, -0.95); flail(m, t, 0.5, { neck: [-0.6, 0.1 * Math.sin(t * 5), 0], lSh: [-1.2, 0, 1.5 + 0.12 * Math.sin(t * 23)], rSh: [-1.2, 0, -1.5 - 0.12 * Math.sin(t * 21)] }); m.setMouth(0.85 + 0.1 * Math.sin(t * 30)); const v = Math.round(17000 * easeInOut(range(t, 0.1, 2.9)) / 100) * 100; tx.write(v.toLocaleString('en-US') + ' MPH', '#ffe14a', '#10131a', 0.5); const s = shake(t, 1 + t * 1.6), k = t / 4.2; place(c, [0.55 * Math.sin(t * 0.7) + s[0], -2.7 + s[1], lerp(0.95, 0.7, k)], [0, 0, 0.05]); tx.position.copy(c.position).add(V(0, 0, 0)); const f = V(0, 0, -1).applyQuaternion(c.quaternion), u = V(0, 1, 0).applyQuaternion(c.quaternion); tx.position.addScaledVector(f, 1.2).addScaledVector(u, 0.43); tx.quaternion.copy(c.quaternion); tx.scale.setScalar(0.155); return { bloom: 0.6, exposure: 1.1 }; } };
}
function center({ makeStage }) { // weightless in the middle, arrows pull outwards
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 5], sun: 2.2 }); mood(scene, { top: 0x8a3a08, mid: 0xc8640f, horizon: 0xf39a22, floor: 0x9a4408, hemi: 1, env: 0.9 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const m = guy(), c = cam(46), A = []; const pv = new THREE.Group(); pv.add(m.root); m.root.position.y = -1.0; scene.add(pv); const gl = glowSprite(0xffd060, 7); gl.position.z = -3; gl.material.opacity = 0.6; scene.add(gl);
  for (let i = 0; i < 8; i++) { const a = arrow3d(0xe8281e, 0.62), h = i * Math.PI / 4; a.d = V(Math.sin(h), Math.cos(h), 0); a.quaternion.setFromUnitVectors(V(0, 0, 1), a.d); scene.add(a); A.push(a); }
  const tx = X.textPlane(1024, 260); scene.add(tx); tx.position.set(0, 2.05, 0.4);
  return { scene, camera: c, update(t) { pv.rotation.set(0.35 * Math.sin(t * 0.8), t * 0.5 - 0.6, 0.5 * Math.sin(t * 0.6)); const w = Math.sin(t * 2); m.setPose({ neck: [-0.1, 0.1 * w, 0], lSh: [-0.5 + 0.1 * w, 0, 1.0], rSh: [-0.5 - 0.1 * w, 0, -1.0], lEl: [-0.8, 0, 0], rEl: [-0.8, 0, 0], lHip: [-0.6 + 0.1 * w, 0, 0.2], rHip: [-0.4 - 0.1 * w, 0, -0.2], lKn: [0.9, 0, 0], rKn: [0.7, 0, 0], lAn: [0.4, 0, 0], rAn: [0.4, 0, 0] }); m.setMouth(0.3); A.forEach((a, i) => { const q = easeOut(range(t, 0.85 + i * 0.07, 1.25 + i * 0.07)), sx = Math.abs(a.d.x); a.visible = q > 0.01; a.scale.setScalar(Math.max(0.01, q) * (1 + 0.07 * Math.sin(t * 9))); a.position.copy(a.d).multiply(V(0.68, 1.25, 0)).addScaledVector(a.d, 0.05 * Math.sin(t * 9) - 0.05 * sx); }); const b = easeOut(range(t, 3.0, 3.3)); tx.visible = b > 0.01; tx.scale.setScalar(0.5 * Math.max(0.01, b)); tx.write('0 LB', '#7dff9a'); const s = shake(t, 0.7), k = t / 4; place(c, [s[0], s[1], lerp(5.6, 6.1, k)], [0, 0.05, 0]); return { bloom: 0.5 }; } };
}
function tooFast({ makeStage }) {
  const { scene, w } = tunnel(makeStage, 0.4), m = guy(), c = cam(62); scene.add(m.root);
  return { scene, camera: c, update(t) { w.fly(-(60 + 34 * t), 0.6, 4); m.root.position.set(0, -0.9 + 0.06 * Math.sin(t * 7), 0); m.root.rotation.y = 0.3 + 0.15 * Math.sin(t * 3); const q = Math.sin(t * 30) * 0.04; m.setPose({ neck: [-0.35, 0, q], spine: [-0.05, 0, 0], lSh: [0.15, 0, 2.95 + q], rSh: [0.15, 0, -2.95 + q], lEl: [0, 0, 0], rEl: [0, 0, 0], lHip: [0.12 + q, 0, 0.03], rHip: [0.05 - q, 0, -0.03], lKn: [0.2, 0, 0], rKn: [0.12, 0, 0], lAn: [0.9, 0, 0], rAn: [0.9, 0, 0] }); m.setMouth(0.9); const s = shake(t, 6); place(c, [0.35 + s[0], 2.5 + s[1], 1.15], [0, 0.15, 0]); return { bloom: 0.6, exposure: 1.1 }; } };
}
function clock({ makeStage }) {
  const { scene, e, st } = space(makeStage), p = mini(e), c = cam(38), tx = X.textPlane(1024, 300); scene.add(tx); tx.position.set(0, 2.75, 0.5); tx.scale.setScalar(0.62);
  return { scene, camera: c, update(t) { const k = range(t, 0, 1.75), y = 2 * Math.cos(Math.PI * k); p.position.y = y; p.pv.rotation.z = Math.PI * smooth(range(k, 0.3, 0.7)); flail(p.m, t, 0.6); tx.write(Math.round(38 * k) + ' MIN', '#ffe14a', '#10131a', 0.62); e.rotation.set(0.12, lerp(-0.45, -0.6, k), 0); st.rotation.y = 2 + t * 0.03; const s = shake(t, 0.7); place(c, [s[0], 0.3 + s[1], 10.2], [0, 0.15, 0]); return { bloom: 0.6 }; } };
}
function other(makeStage) { const scene = makeStage({ shadowSize: 5, sunDir: [-5, 8, 5] }), g = X.holeGround(0.95, { snow: true, depth: 26 }), m = guy(), P = [[-1.5, 0.35, 1.1], [1.55, -0.2, -1.2], [-1.75, -0.9, 0.9], [1.9, 0.75, -1.4]].map(([x, z, r]) => { const p = X.penguin(); p.position.set(x, 0, z); p.rotation.y = r; scene.add(p); return p; }); scene.add(g, m.root); return { scene, m, P }; }
function pop({ makeStage }) {
  const { scene, m, P } = other(makeStage), c = cam(50), d = dust(20, 4, 0.5, 1.6); scene.add(d);
  return { scene, camera: c, update(t) { const TA = 1.95, u = t - TA, y = 0.95 - (u < 0 ? 1.35 : 0.1) * u * u; m.root.position.set(0, y - 0.35, 0); m.root.rotation.y = 0.15 * Math.sin(t * 1.3); const sl = smooth(range(t, 1.2, 1.7)); flail(m, t * lerp(1, 0.35, sl), 1 - 0.6 * sl, { lSh: [-0.3, 0, 1.5 + 0.35 * Math.sin(t * 5)], rSh: [-0.3, 0, -1.5 - 0.35 * Math.sin(t * 5)], neck: [0.05, -0.55 * smooth(range(t, 1.9, 2.4)), 0] }); m.setMouth(lerp(0.9, 0.2, sl)); d.update(t - 0.55); P.forEach((p, i) => { const h = Math.max(0, Math.sin(range(t, 0.6 + i * 0.05, 1.0 + i * 0.05) * Math.PI)); p.position.y = 0.3 * h; p.flap(h * 1.2 + 0.05 * Math.sin(t * 3 + i)); p.head.rotation.x = -0.75 * smooth(range(t, 0.7, 1.3)); p.head.rotation.y = 0.12 * Math.sin(t * 2 + i); }); const s = shake(t, 1), k = t / 3.1; place(c, [lerp(0.8, 0.3, k) + s[0], lerp(1.2, 1.5, k) + s[1], lerp(6.9, 6.2, k)], [0, 1.05, 0]); return { bloom: 0.35 }; } };
}
function miss({ makeStage }) { // fingers reach for the edge and slip
  const { scene, m, P } = other(makeStage), c = cam(50);
  return { scene, camera: c, update(t) { const g = 0.35 + 0.0; const u = Math.max(0, t - 0.55), y = lerp(0.2, -0.95, easeIn(range(t, 0, 0.55))) - 5.2 * u * u - 0.6 * u; m.root.position.set(0, y, -0.05); m.root.rotation.y = 0.1; const r = smooth(range(t, 0.1, 0.45)), w = Math.sin(t * 22) * 0.08; m.setPose(lerpPose({ lSh: [-0.3, 0, 1.4], rSh: [-0.3, 0, -1.4] }, { neck: [-0.6, 0, 0], lSh: [-0.2, 0, 2.45 + w], rSh: [-0.2, 0, -2.45 + w], lEl: [-0.15, 0, 0], rEl: [-0.15, 0, 0], lHip: [-0.5, 0, 0.2], rHip: [-0.2, 0, -0.2], lKn: [0.8, 0, 0], rKn: [0.6, 0, 0] }, r)); m.setMouth(1); P.forEach((p, i) => { p.head.rotation.x = 0.75 * smooth(range(t, 0.45, 0.9)); p.flap(0.1); const o = [0.9, -0.9, 0.7, -0.7][i] * 0.0; p.rotation.z = o; }); const k = easeInOut(range(t, 0.1, 1.3)), s = shake(t, 1); place(c, [0.3 + s[0], lerp(2.6, 3.9, k) + s[1], lerp(3.6, 2.5, k)], [0, lerp(0.4, -0.3, k), -0.05]); return { bloom: 0.35 }; } };
}
function forever({ makeStage }) {
  const { scene, e, st } = space(makeStage), p = mini(e), c = cam(38), TR = []; for (let i = 0; i < 14; i++) { const g = glowSprite(0xffe28a, 0.3); g.position.z = 0.1; e.add(g); TR.push(g); }
  return { scene, camera: c, update(t) { const f = u => { const v = Math.max(0, u); return 2.12 * Math.cos(Math.PI * (0.55 * v + 0.55 * v * v) + Math.PI); }; p.position.y = f(t); p.pv.rotation.z = Math.PI; flail(p.m, t, 1); p.m.setMouth(1); TR.forEach((g, i) => { g.position.y = f(t - (i + 1) * 0.018); g.material.opacity = 0.5 * (1 - i / 14) * range(t, 0.2, 0.6); }); e.rotation.set(0.16, lerp(0.35, 0.6, t / 2.2), 0); st.rotation.y = 3 + t * 0.03; const s = shake(t, 0.7); place(c, [s[0], 0.1 + s[1], lerp(9.0, 11.0, smooth(t / 2.2))], [0, -0.1, 0]); return { bloom: 0.7 }; } };
}
export const FADES = [[5.14, 5.24, 5.3, 5.44]];
export const SHOTS = [
  { start: 0, end: 1.36, build: hook },
  { start: 1.36, end: 3.12, build: cut },
  { start: 3.12, end: 5.26, build: shootOut },
  { start: 5.26, end: 6.64, build: peek },
  { start: 6.64, end: 8.96, build: noHeat },
  { start: 8.96, end: 13.16, build: falling },
  { start: 13.16, end: 17.2, build: center },
  { start: 17.2, end: 19.02, build: tooFast },
  { start: 19.02, end: 20.86, build: clock },
  { start: 20.86, end: 23.96, build: pop },
  { start: 23.96, end: 25.34, build: miss },
  { start: 25.34, end: DURATION + 1, build: forever },
];
