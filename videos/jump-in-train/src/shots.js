import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
export const CAPTIONS = [
  [0.00, 'If you jump'],
  [0.56, 'inside a moving train'],
  [2.08, 'where do you'],
  [2.56, 'land?'],
  [3.20, 'The train is doing'],
  [4.19, 'a hundred miles'],
  [5.20, 'an hour'],
  [6.00, 'so the floor'],
  [6.72, 'should race away'],
  [7.52, 'beneath you'],
  [8.16, 'But you land'],
  [8.72, 'in exactly the same spot'],
  [10.48, 'Because before you jumped'],
  [12.00, 'you were already'],
  [12.72, 'doing a hundred'],
  [13.44, 'miles an hour'],
  [14.32, 'too'],
  [14.64, 'And in the air'],
  [15.36, 'you just keep going'],
  [16.56, 'right along with the train'],
  [18.00, 'Unless the driver'],
  [18.80, 'hits the brakes'],
  [20.00, 'Then the train'],
  [20.72, 'slows down'],
  [21.44, 'and you don\'t'],
  [22.24, 'And right now'],
  [23.12, 'you\'re riding a planet'],
  [24.32, 'at sixty-seven thousand'],
  [25.60, 'miles an hour'],
  [26.64, 'Go ahead'],
  [27.20, 'Jump', 28.10],
];
export const DURATION = 28.30;

const guy = () => { const m = dress(makeHuman('plain'), { top: 0xe0462e, fore: 'skin', legs: 0x2f4f86 }); if (m.armor?.vest) m.armor.vest.visible = false; return m; };
function interior(makeStage) { // group g holds the carriage; the world rushes past
  const scene = makeStage({ shadowSize: 6, sunDir: [-6, 7, 3] }), g = new THREE.Group(), ca = carriage(), sn = scenery(); g.position.y = CAR.floor; g.add(ca); sn.position.y = -0.1; scene.add(g, sn); const m = guy(); m.root.rotation.y = -0.75; g.add(m.root); m.root.position.x = -0.15; return { scene, g, ca, sn, m };
}
function mark() { const g = new THREE.Group(), M = new THREE.MeshStandardMaterial({ color: 0xffd21e, roughness: 0.5, emissive: 0xffc400, emissiveIntensity: 0.35 }); for (const a of [0.785, -0.785]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.012, 0.11), M); b.rotation.y = a; b.position.y = 0.012; g.add(b); } return g; }
const Y = CAR.floor;
function hook({ makeStage }) {
  const { scene, sn, m } = interior(makeStage), c = cam(46);
  return { scene, camera: c, update(t) { sn.update(t * 30); m.root.position.y = jump(m, t, 0.55, 1.6, 0.5, { neck: [0, 0.1, 0] }); m.setMouth(t > 0.5 ? 0.6 : 0.15); const k = t / 3.1, s = shake(t, 1.4); place(c, [lerp(-5.0, -4.2, k) + s[0], Y + 1.25 + s[1], lerp(1.3, 0.5, k)], [0, Y + 1.12, 0]); return { bloom: 0.4 }; } };
}
function outside({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 3, shadowSize: 9 }), sn = scenery(7), sl = speedLines(scene, 26, 3); sn.position.y = -0.02; sn.children.slice(0, 2).forEach(o => o.position.y = -0.03); scene.add(sn); const c = cam(46);
  return { scene, camera: c, update(t) { const d = t * 44; tr.update(d); tn.roll(d); tn.lamps(0.6); sn.update(d); sl(t, 40, 0.35); const k = t / 2.8, s = shake(t, 3); place(c, [lerp(-4.2, -3.0, k) + s[0], lerp(1.0, 1.5, k) + s[1], lerp(6.0, 5.2, k)], [0, 1.6, lerp(-1, 0.2, k)]); return { bloom: 0.45 }; } };
}
function wrong({ makeStage }) { // the misconception: the carriage slides away under him and the back wall arrives
  const { scene, g, sn, m } = interior(makeStage), c = cam(50); g.remove(m.root); scene.add(m.root); m.root.position.set(-0.15, Y, 0);
  return { scene, camera: c, update(t) { const TH = 1.5, a = t < 0.3 ? 0 : (t - 0.3), d = Math.min(4.12, 2.86 * a * a), hit = t > TH; g.position.z = d; sn.update(t * 8 + d); const w = Math.sin(t * 14);
    if (t < 0.3) m.setPose(CROUCH); else if (!hit) m.setPose({ ...AIR, neck: [0, 0.5, 0], lSh: [-0.6 + w * 0.3, 0, 1.6], rSh: [-0.6 - w * 0.3, 0, -1.6] }); else m.setPose({ spine: [-0.15, 0, 0], neck: [0.2, 0.3, 0.15 * w], lSh: [-0.2, 0, 1.75], rSh: [-0.2, 0, -1.75], lHip: [-0.3, 0, 0.4], rHip: [-0.3, 0, -0.4], lKn: [0.4, 0, 0], rKn: [0.4, 0, 0] });
    m.root.rotation.y = lerp(-0.75, -0.25, smooth(range(t, 0.3, 1.4))); m.root.position.y = Y + (t < 0.3 ? 0 : 0.45 * Math.sin(range(t, 0.3, 1.3) * Math.PI / 2)); m.setMouth(t < 0.3 ? 0.1 : 0.95); const s = shake(t, hit ? 2 + 9 * Math.exp(-(t - TH) * 6) : 1.2); place(c, [-4.9 + s[0], Y + 1.35 + s[1], 1.0], [0, Y + 1.2, 0.0]); return { bloom: 0.4 }; } };
}
function same({ makeStage }) {
  const { scene, g, sn, m } = interior(makeStage), mk = mark(), c = cam(42); g.add(mk); mk.position.x = -0.15; const du = dust(14, 5, 0.12, 0.6); g.add(du); du.position.set(-0.15, 0.03, 0); du.scale.setScalar(0.5);
  return { scene, camera: c, update(t) { sn.update(t * 30); m.root.position.y = jump(m, t, 0.12, 0.85, 0.5); const it = t - 0.97; du.visible = it > 0; du.update(it); m.setMouth(it > 0 ? 0.35 : 0.6); const k = smooth(range(t, 0.5, 2.2)), s = shake(t, it > 0 ? 1 + 4 * Math.exp(-it * 6) : 1); place(c, [lerp(-4.4, -3.4, k) + s[0], Y + lerp(1.5, 1.75, k) + s[1], lerp(0.9, 1.4, k)], [-0.1, Y + lerp(0.95, 0.72, k), 0]); return { bloom: 0.45 }; } };
}
function speeds(g, m) { const a = arrow3d(0x18b04a, 1.35), b = arrow3d(0xe8281e, 1.35), la = label('100 MPH', '#4bea7c'), lb = label('100 MPH', '#ff6a5c'); g.add(a, b, la, lb); return (u, v, y = 0, z = 0) => { a.visible = la.visible = u > 0.01; b.visible = lb.visible = v > 0.01; a.scale.setScalar(Math.max(0.001, u)); b.scale.setScalar(Math.max(0.001, v)); a.position.set(-1.45, 2.72, -0.65); la.position.set(-1.5, 3.03, 0.0); b.position.set(-0.62, y + 1.12, z - 0.35); lb.position.set(-0.75, y + 0.8, z + 0.02); }; }
function already({ makeStage }) {
  const { scene, g, sn, m } = interior(makeStage), sp = speeds(g, m), c = cam(46);
  return { scene, camera: c, update(t) { sn.update(t * 30); standPose(m, t, { neck: [0, 0.1, 0] }); m.setMouth(0.15 + 0.25 * range(t, 1.5, 2)); sp(easeOut(range(t, 0.25, 0.7)), easeOut(range(t, 2.0, 2.5))); const k = smooth(t / 4.2), s = shake(t, 1); place(c, [lerp(-6.3, -5.9, k) + s[0], Y + 1.3 + s[1], lerp(1.2, 0.5, k)], [0, Y + 1.25, 0.05]); return { bloom: 0.4 }; } };
}
function along({ makeStage }) { // slow-motion jump with a trail of ghosts along the arc, seen from outside
  const { scene, g, sn, m } = interior(makeStage), sp = speeds(g, m), c = cam(50); m.root.rotation.y = -0.6;
  return { scene, camera: c, update(t) { sn.update(t * 16); const y = jump(m, t, 0.35, 2.5, 0.5); m.root.position.y = y; m.setMouth(0.6); sp(1, 1, y); const k = t / 3.4, s = shake(t, 0.9); place(c, [-5.9 + s[0], Y + lerp(1.0, 1.4, k) + s[1], lerp(-1.6, 1.8, k)], [0, Y + 1.3, 0]); return { bloom: 0.4 }; } };
}
function brake({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [3, 5, 4] }), rail = bigRail(8), w = bigWheel(), M = materials(), sh = new THREE.Group(); scene.add(rail, w, sh); scene.children.forEach(o => { if (o.isMesh && o.geometry.type === 'PlaneGeometry') o.position.y = -0.24; });
  const sg = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.045, 12, 30, 0.8), new THREE.MeshStandardMaterial({ color: 0x3a3d42, metalness: 0.7, roughness: 0.5 })); sg.rotation.set(0, Math.PI / 2, 0); sh.add(sg); sg.rotation.z = Math.PI - 0.4 + Math.PI; const S = [1, 2, 3, 4, 5, 6].map(i => { const q = sparks(110, { speed: 2.4, spread: 0.7, gravity: -3, life: 0.45, size: 0.022, seed: i * 7, dir: V(0.35, 0.55, 1.3) }); q.position.set(0.02, 0.01, 0.03); scene.add(q); return q; }), gl = glowSprite(0xffa040, 0.6); gl.position.set(0.03, 0.02, 0.02); scene.add(gl); const c = cam(38);
  return { scene, camera: c, update(t) { const v = t < 0.5 ? 12 * t : 6 + 1.6 * (1 - Math.exp(-(t - 0.5) * 3)); w.rotation.x = v; rail.position.z = -((t * 6) % 0.6); const on = smooth(range(t, 0.45, 0.6)); sh.position.set(0, w.R, lerp(0.14, 0, on)); S.forEach((q, i) => { const l = ((t - 0.5 + 0.45 - i * 0.075) % 0.45 + 0.45) % 0.45; q.visible = t > 0.5 + i * 0.075; q.update(l); }); gl.material.opacity = on * (0.6 + 0.3 * Math.sin(t * 40)); const s = shake(t, 0.8 + 2.5 * on), k = t / 2.0; place(c, [lerp(1.1, 0.95, k) + s[0], 0.34 + s[1], lerp(1.5, 1.35, k)], [0, 0.34, 0.08]); return { bloom: 0.7 }; } };
}
function flung({ makeStage }) { // the carriage brakes while he is in the air: he keeps going to the front wall
  const { scene, g, sn, m } = interior(makeStage), c = cam(52); m.root.rotation.order = 'YXZ';
  return { scene, camera: c, update(t) { const TH = 1.2, u = range(t, 0.1, TH), hit = t - TH, z = lerp(-1.6, 3.93, u * u * 0.55 + u * 0.45), w = Math.sin(t * 15); sn.update(24 * t - 5 * t * t); g.rotation.x = 0.035 * smooth(range(t, 0, 0.3)); 
    if (hit < 0) { m.setPose({ spine: [0.1, 0, 0], neck: [-0.4, -0.3, 0], lSh: [-1.7 + w * 0.3, 0, 0.6], rSh: [-1.7 - w * 0.3, 0, -0.6], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], lHip: [0.3 + w * 0.25, 0, 0.15], rHip: [0.1 - w * 0.25, 0, -0.15], lKn: [0.7, 0, 0], rKn: [0.9, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0] }); m.root.position.set(-0.2, 0.1 + 0.55 * Math.sin(u * Math.PI * 0.8), z); m.root.rotation.set(0.75 * smooth(u * 1.5), -0.25, 0); }
    else { const b = 1 - Math.exp(-hit * 4); m.setPose({ spine: [-0.1, 0, 0], neck: [0.1, -0.7, 0.1 * w * Math.exp(-hit * 3)], lSh: [-1.4, 0, 1.0], rSh: [-1.4, 0, -1.0], lEl: [-1.1, 0, 0], rEl: [-1.1, 0, 0], lHip: [-0.3, 0, 0.3], rHip: [-0.3, 0, -0.3], lKn: [0.5, 0, 0], rKn: [0.5, 0, 0] }); m.root.position.set(-0.2, lerp(0.32, 0.0, b), 3.93 - 0.1 * b); m.root.rotation.set(0.1 * (1 - b), -0.35, 0); }
    m.setMouth(0.9); const cz = kf(t, [[0, -0.9], [TH, 3.0], [2.2, 3.35]]), s = shake(t, hit > 0 ? 2 + 10 * Math.exp(-hit * 6) : 2); place(c, [-4.7 + s[0], Y + 1.25 + s[1], cz + 0.3], [0, Y + 1.15, cz]); return { bloom: 0.4 }; } };
}
function planetSet(makeStage) { const scene = makeStage({ shadowSize: 4, sunDir: [-5, 6, 4], sun: 2.8 }); mood(scene, { top: 0x04060f, mid: 0x070b1a, horizon: 0x0b1330, floor: 0x04060f, hemi: 0.7, env: 0.55 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const pl = planet(2.2), st = stars(), m = guy(), sl = speedLines(scene, 24, 8); scene.add(pl, st, m.root); pl.position.y = -2.2; pl.rotation.x = -1.1; return { scene, pl, st, m, sl }; }
function riding({ makeStage }) {
  const { scene, pl, st, m, sl } = planetSet(makeStage), c = cam(48);
  return { scene, camera: c, update(t) { pl.ball.rotation.set(t * 0.06, 0.4, 0); st.rotation.x = t * 0.12; sl(t, 26, 0.28); const w = Math.sin(t * 2.2) * 0.07; m.setPose({ drop: -0.03, spine: [0.08, 0, w], neck: [-0.1, 0.15, -w], lSh: [0, 0, 1.35 + w], rSh: [0, 0, -1.35 + w], lEl: [-0.15, 0, 0], rEl: [-0.15, 0, 0], lHip: [-0.2, 0, 0.2], rHip: [-0.05, 0, -0.2], lKn: [0.3, 0, 0], rKn: [0.2, 0, 0], lAn: [-0.1, 0, -0.1], rAn: [-0.1, 0, 0.1] }); m.setMouth(0.55); const k = easeInOut(range(t, 0.2, 3.6)), s = shake(t, 1); place(c, [lerp(-0.7, 0.9, k) + s[0], lerp(1.1, 0.5, k) + s[1], lerp(3.6, 9.2, k)], [0, lerp(0.9, -0.95, k), 0]); return { bloom: 0.5 }; } };
}
function goAhead({ makeStage }) {
  const { scene, pl, st, m, sl } = planetSet(makeStage), c = cam(46);
  return { scene, camera: c, update(t) { pl.ball.rotation.set(0.27 + t * 0.06, 0.4, 0); st.rotation.x = 0.5 + t * 0.12; sl(t + 5, 26, 0.28); m.root.position.y = jump(m, t, 0.6, 1.5, 0.75, {}); m.setMouth(t > 0.5 ? 0.8 : 0.2); const s = shake(t, 1); place(c, [0.3 + s[0], 0.9 + s[1], 4.9], [0, 0.75, 0]); return { bloom: 0.5 }; } };
}
export const FADES = [[7.98, 8.1, 8.16, 8.3]];
export const SHOTS = [
  { start: 0, end: 3.12, build: hook },
  { start: 3.12, end: 5.94, build: outside },
  { start: 5.94, end: 8.12, build: wrong },
  { start: 8.12, end: 10.42, build: same },
  { start: 10.42, end: 14.6, build: already },
  { start: 14.6, end: 17.96, build: along },
  { start: 17.96, end: 19.96, build: brake },
  { start: 19.96, end: 22.18, build: flung },
  { start: 22.18, end: 26.58, build: riding },
  { start: 26.58, end: DURATION + 1, build: goAhead },
];
