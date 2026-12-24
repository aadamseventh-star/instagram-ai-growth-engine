import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
export const CAPTIONS = [
  [0.00, 'Could one tiny'],
  [0.80, 'coin derail a train?'],
  [2.16, 'The coin is about'],
  [3.08, 'two millimeters thick'],
  [4.32, 'The locomotive rolling'],
  [5.60, 'toward it can'],
  [6.32, 'weigh two hundred tons'],
  [7.76, 'But weight isn\'t'],
  [8.64, 'what keeps a train'],
  [9.44, 'on track'],
  [10.16, 'Every wheel has'],
  [10.88, 'a steel lip'],
  [11.76, 'that hangs down'],
  [12.56, 'inside the rail'],
  [13.60, 'And that lip'],
  [14.32, 'is more than'],
  [14.88, 'ten times taller'],
  [15.84, 'than the coin'],
  [16.56, 'So the wheel'],
  [17.20, 'barely notices'],
  [18.24, 'and squashes it flat'],
  [19.52, 'like a pancake'],
  [20.40, 'The real danger'],
  [21.28, 'is standing there'],
  [22.48, 'People have been'],
  [23.12, 'killed trying this'],
  [24.32, 'So the train'],
  [24.96, 'is fine'],
  [25.76, 'You might not be', 27.17],
];
export const DURATION = 27.37;

const guy = () => { const m = dress(makeHuman('plain'), { top: 0xe0462e, fore: 'skin', legs: 0x2f4f86 }); if (m.armor?.vest) m.armor.vest.visible = false; return m; };
const RT = RAIL_Y;
function hook({ makeStage }) {
  const { scene, tn } = railScene(makeStage, { wagons: 2 }), co = coin(0.055, 0.008); co.position.set(-GAUGE, RT + 0.008, 1.2); scene.add(co); const gl = glowSprite(0xffc27a, 0.25); gl.position.set(-GAUGE + 0.02, RT + 0.03, 1.22); scene.add(gl); const c = cam(40);
  return { scene, camera: c, update(t) { tn.position.z = -22 + t * 9.2; tn.roll(t * 9.2); tn.lamps(0.75); co.rotation.y = 0.5; gl.material.opacity = 0.35 + 0.25 * Math.sin(t * 6); const k = t / 2.1, s = shake(t, 0.6 + 1.6 * k); place(c, [-GAUGE + lerp(-0.12, -0.05, k) + s[0], RT + lerp(0.24, 0.2, k) + s[1], lerp(1.98, 1.78, k)], [lerp(-0.62, -0.55, k), RT + 0.17, 0]); return { dof: { focus: 0.7, aperture: 0.0009, maxblur: 0.006 }, bloom: 0.5 }; } };
}
function ruler() { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 256; const x = cv.getContext('2d'); x.fillStyle = '#ffd23c'; x.fillRect(0, 0, 1024, 256); x.fillStyle = '#15181d'; x.font = '700 64px Cap, sans-serif'; x.textAlign = 'center'; for (let i = 0; i <= 20; i++) { const X = 32 + i * 48; x.fillRect(X - 3, 0, 6, i % 5 ? 70 : 120); if (i % 5 === 0) x.fillText(String(i), X, 190); } x.fillText('mm', 900, 245); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.BoxGeometry(1024 / 48 * 0.001, 256 / 48 * 0.001, 0.0008), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial(i === 4 ? { map: t, roughness: 0.5 } : { color: 0xffd23c }))); m.castShadow = true; return m; }
function thick({ makeStage }) { // scene scaled x40 so shadows behave
  const scene = makeStage({ shadowSize: 2 }), g = new THREE.Group(), co = coin(), r = ruler(); g.scale.setScalar(40); scene.add(g); g.add(co, r); r.rotation.z = Math.PI / 2; r.position.set(0.0125, 0.0107 - 0.00067, 0.0065); co.position.y = 0.001; const c = cam(34);
  return { scene, camera: c, update(t) { co.rotation.y = t * 0.5; const k = easeInOut(range(t, 0.1, 1.9)), s = shake(t, 0.9); place(c, [lerp(-0.7, 0.2, k) + s[0], lerp(1.9, 0.42, k) + s[1], lerp(3.6, 2.6, k)], [lerp(0.1, 0.16, k), lerp(0.2, 0.26, k), 0]); return { dof: { focus: 2.8, aperture: 0.0012, maxblur: 0.006 }, bloom: 0.45 }; } };
}
function heavy({ makeStage }) {
  const { scene, tn } = railScene(makeStage, { wagons: 2 }), c = cam(48);
  return { scene, camera: c, update(t) { const z = -9 + t * 3.0; tn.position.z = z; tn.roll(t * 3); tn.lamps(0.7); const k = t / 3.4, th = Math.exp(-((t % 0.55) * 8)), s = shake(t, 1 + 3 * th); place(c, [lerp(-2.1, -2.6, k) + s[0], 0.55 + s[1], lerp(3.9, 5.2, k)], [lerp(0, 0.1, k), 1.75, z]); return { bloom: 0.5 }; } };
}
function wheelSet(makeStage, opt = {}) { const scene = makeStage({ shadowSize: 1.4, sunDir: [3, 5, 4], ...opt }), rail = bigRail(8), w = bigWheel(), piv = new THREE.Group(); piv.add(w); scene.add(rail, piv); scene.children.forEach(o => { if (o.isMesh && o.geometry.type === 'PlaneGeometry') o.position.y = -0.24; }); return { scene, w, piv }; }
function onTrack({ makeStage }) {
  const { scene, w, piv } = wheelSet(makeStage), c = cam(38);
  return { scene, camera: c, update(t) { const z = -1.6 + t * 0.75; piv.position.z = z; w.rotation.x = z / w.R; const s = shake(t, 1.3), k = t / 2.5; place(c, [lerp(1.5, 1.25, k) + s[0], 0.42 + s[1], z + lerp(1.7, 1.2, k)], [-0.02, 0.36, z]); return { bloom: 0.5 }; } };
}
function lip({ makeStage }) { // swing round to the front and show the flange hanging inside the rail
  const { scene, w, piv } = wheelSet(makeStage), c = cam(30);
  return { scene, camera: c, update(t) { w.rotation.x = 0.2 + t * 0.25; piv.position.x = kf(t, [[0, 0], [1.9, 0], [2.3, 0.012], [2.55, 0], [2.8, 0.012], [3.05, 0]]); w.flange.emissiveIntensity = 0.65 * smooth(range(t, 0.55, 0.9)) * (0.75 + 0.25 * Math.sin(t * 7)); const k = easeInOut(range(t, 0, 1.7)), s = shake(t, 0.25); place(c, [lerp(-1.0, -0.13, k) + s[0], lerp(0.4, 0.02, k) + s[1], lerp(1.5, 0.98, k)], [lerp(-0.02, -0.02, k), lerp(0.28, 0.035, k), 0]); return { dof: { focus: 1.0, aperture: 0.0005, maxblur: 0.004 }, bloom: 0.5 }; } };
}
function compare({ makeStage }) { // the coin beside the lip, true scale
  const { scene, w, piv } = wheelSet(makeStage), co = coin(), c = cam(26); co.position.set(0.004, 0.001, 0.2); scene.add(co); piv.position.z = 0; const br = (h, col) => { const g = new THREE.Group(), m = new THREE.MeshBasicMaterial({ color: col, toneMapped: false, depthTest: false }); for (const [sx, sy, x, y] of [[h > 0.01 ? 0.0016 : 0.0007, h, 0, -h / 2], [h > 0.01 ? 0.009 : 0.004, h > 0.01 ? 0.0014 : 0.0004, 0, 0], [h > 0.01 ? 0.009 : 0.004, h > 0.01 ? 0.0014 : 0.0004, 0, -h]]) { const b = new THREE.Mesh(new THREE.PlaneGeometry(sx, sy), m); b.position.set(x, y, 0); b.renderOrder = 9; g.add(b); } return g; };
  const A = br(0.03, 0xff3020), B = br(0.002, 0xffd21e); A.position.set(-0.075, 0, 0.02); B.position.set(0.0215, 0.002, 0.2); scene.add(A, B); const LA = label('30 mm', '#ff5a48'), LB = label('2 mm', '#ffd21e'); LA.scale.set(0.05, 0.0156, 1); LB.scale.set(0.034, 0.0106, 1); LA.position.set(-0.085, 0.012, 0.02); LB.position.set(0.012, 0.012, 0.2); scene.add(LA, LB);
  return { scene, camera: c, update(t) { w.rotation.x = 0.3; w.flange.emissiveIntensity = 0.55; A.scale.y = Math.max(0.001, easeOut(range(t, 0.25, 0.9))); A.visible = LA.visible = t > 0.25; B.visible = LB.visible = t > 1.5; const k = easeInOut(range(t, 0, 2.6)), s = shake(t, 0.12); place(c, [lerp(-0.07, -0.03, k) + s[0], lerp(0.05, 0.016, k) + s[1], lerp(0.72, 0.6, k)], [-0.028, -0.004, 0.1]); return { bloom: 0.4 }; } };
}
function squash({ makeStage }) {
  const { scene, w, piv } = wheelSet(makeStage), co = coin(0.0125, 0.002), c = cam(32), TH = 1.55; scene.add(co); const sp = sparks(90, { speed: 0.9, spread: 1.2, gravity: -2, life: 0.4, size: 0.008, seed: 4, dir: V(0.6, 0.6, 1) }); sp.position.set(0.01, 0.002, 0); scene.add(sp);
  return { scene, camera: c, update(t) { const z = kf(t, [[0, -0.75], [TH, 0], [TH + 0.65, 0.95], [3.9, 2.6]], x => x); piv.position.z = z; w.rotation.x = z / w.R; piv.position.y = 0.0006 * Math.exp(-(((t - TH) * 9) ** 2)); const f = smooth(range(t, TH - 0.06, TH + 0.06)); co.scale.set(1 + 0.42 * f, 1 - 0.72 * f, 1 + 1.0 * f); co.position.set(0.004, 0.001 * (1 - 0.72 * f) + 0.0002, 0); sp.update(t - TH);
    const k = easeInOut(range(t, TH + 0.2, 3.2)), it = t - TH, s = shake(t, 0.12 + (it > 0 ? 0.5 * Math.exp(-it * 5) : 0)); place(c, [lerp(0.27, 0.035, k) + s[0], lerp(0.1, 0.15, k) + s[1], lerp(0.36, 0.1, k)], [0.0, lerp(0.03, 0.0, k), lerp(-0.03, 0.006, k)]); return { bloom: 0.55 }; } };
}
function danger({ makeStage }) {
  const { scene, tn } = railScene(makeStage, { wagons: 2 }), m = guy(), sg = warnSign(), co = coin(0.045, 0.007); scene.add(m.root, sg); m.root.position.set(0.15, TIE_Y, 0.3); m.root.rotation.y = -0.5; sg.position.set(1.02, 0, -1.2); sg.rotation.y = -0.3; m.j.rWr.add(co); co.position.set(0, -0.1, 0.03); co.rotation.x = Math.PI / 2; const c = cam(44);
  return { scene, camera: c, update(t) { const z = -26 + t * 5.6; tn.position.z = z; tn.roll(t * 5.6); tn.lamps(0.85); const n = smooth(range(t, 1.7, 2.2)); m.setPose({ ...REST_POSE, neck: [lerp(0.35, 0, n), lerp(-0.2, -1.0, n), 0], head: [0.1 * (1 - n), -0.5 * n, 0], spine: [0.05, -0.3 * n, 0], rSh: [-0.7, 0, -0.15], rEl: [-1.3, 0, 0], lSh: [-0.7 * n, 0, 0.3 + 0.4 * n], lEl: [-0.4 - n, 0, 0] }); m.setMouth(0.1 + 0.85 * n);
    const k = t / 3.9, s = shake(t, 0.9 + 2.2 * k); place(c, [lerp(-0.3, 0.0, k) + s[0], 1.35 + s[1], lerp(4.9, 4.3, k)], [0.3, 1.3, 0]); return { dof: { focus: 4, aperture: 0.0004, maxblur: 0.004 }, bloom: 0.55 }; } };
}
function fine({ makeStage }) { // he dives clear just in time and the train sails past
  const { scene, tn } = railScene(makeStage, { wagons: 3 }), m = guy(); scene.add(m.root); m.root.rotation.order = 'YXZ'; const du = dust(26, 3, 0.4, 1.6); scene.add(du); du.position.set(2.25, 0.05, 1.6); const c = cam(46);
  const DIVE = { spine: [-0.2, 0, 0], neck: [-0.5, 0, 0], lSh: [-2.7, 0, 0.3], rSh: [-2.7, 0, -0.3], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0], lHip: [0.25, 0, 0.15], rHip: [-0.1, 0, -0.15], lKn: [0.4, 0, 0], rKn: [0.7, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0] };
  const SIT = { spine: [0.05, 0, 0], neck: [0, -0.2, 0], lSh: [0.5, 0, 0.45], rSh: [0.5, 0, -0.45], lEl: [-0.15, 0, 0], rEl: [-0.15, 0, 0], lHip: [-1.45, 0, 0.3], rHip: [-1.45, 0, -0.3], lKn: [0.28, 0, 0], rKn: [0.16, 0, 0] };
  return { scene, camera: c, update(t) { const z = -7.5 + t * 9.5; tn.position.z = z; tn.roll(z); tn.lamps(0.6); const u = range(t, 0, 0.6), v = smooth(range(t, 0.62, 1.05)); if (t < 0.62) { m.setPose(DIVE); m.root.position.set(lerp(0.2, 1.95, u), lerp(0.55, 0.3, u) + 0.35 * Math.sin(u * Math.PI), 1.9); m.root.rotation.set(1.2 * smooth(u * 1.5) + 0.15, 1.3, 0); } else { m.setPose(lerpPose(DIVE, SIT, v)); m.root.position.set(lerp(1.95, 1.95, v), lerp(0.3, -0.78, v), 1.9); m.root.rotation.set(lerp(1.35, 0, v), lerp(1.3, 0.1, v), 0); }
    m.setMouth(t < 0.62 ? 0.9 : 0.35 + 0.2 * Math.sin(t * 9)); du.visible = t > 0.6; du.update(t - 0.6); const k = smooth(range(t, 0.9, 3.1)), s = shake(t, 3 - 1.4 * k); const fx = kf(t, [[0, 0.7], [0.3, 1.6], [0.65, 2.5], [1.15, 2.05], [2.2, 1.75]]); place(c, [fx * 0.8 + 0.35 + s[0], lerp(1.3, 0.95, k) + s[1], lerp(6.6, 5.0, k)], [fx, lerp(1.0, 0.45, k), 1.0]); return { bloom: 0.5 }; } };
}
export const FADES = [[7.58, 7.7, 7.76, 7.92]];
export const SHOTS = [
  { start: 0, end: 2.12, build: hook },
  { start: 2.12, end: 4.28, build: thick },
  { start: 4.28, end: 7.72, build: heavy },
  { start: 7.72, end: 10.12, build: onTrack },
  { start: 10.12, end: 13.56, build: lip },
  { start: 13.56, end: 16.52, build: compare },
  { start: 16.52, end: 20.36, build: squash },
  { start: 20.36, end: 24.28, build: danger },
  { start: 24.28, end: DURATION + 1, build: fine },
];
