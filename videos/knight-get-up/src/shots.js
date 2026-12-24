import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
export const CAPTIONS = [
  [0.00, 'Could a knight'],
  [0.56, 'in full armor'],
  [1.36, 'get back up?'],
  [2.20, 'Movies show them'],
  [3.12, 'stuck like turtles'],
  [4.32, 'and hoisted onto'],
  [5.36, 'horses with cranes'],
  [6.72, 'But a real'],
  [7.20, 'battle suit weighed'],
  [8.40, 'about fifty pounds'],
  [9.52, 'That\'s less than'],
  [10.16, 'a firefighter\'s full gear'],
  [11.60, 'And the weight'],
  [12.16, 'was spread over'],
  [12.80, 'his whole body'],
  [14.00, 'not hanging off'],
  [14.88, 'his shoulders'],
  [15.76, 'So he could'],
  [16.32, 'run'],
  [16.72, 'roll'],
  [17.20, 'and jump straight'],
  [18.00, 'back up'],
  [18.64, 'One French knight'],
  [19.60, 'even climbed the underside'],
  [20.96, 'of a ladder'],
  [21.84, 'in full armor'],
  [23.20, 'using only his'],
  [24.08, 'hands'],
  [24.64, 'Could you do'],
  [25.12, 'that in a t-shirt?', 26.68],
];
export const DURATION = 26.88;

const BACK = { lSh: [-0.5, 0, 1.0], rSh: [-0.5, 0, -1.0] };
function onBack(kn, t, y = 0.2) { // lying on his back, head towards -z, limbs flailing
  kn.root.rotation.x = -Math.PI / 2; kn.root.position.y = y; const w = (f, p) => Math.sin(t * f + p);
  kn.setPose({ neck: [0.25 + 0.12 * w(6, 0), 0.25 * w(4, 1), 0], spine: [0.1 * w(7, 0), 0, 0.08 * w(6, 1)], lSh: [-1.3 + 0.45 * w(9, 0), 0, 0.5 + 0.3 * w(7, 1)], rSh: [-1.3 + 0.45 * w(9, 2.4), 0, -0.5 - 0.3 * w(8, 0)], lEl: [-0.7 + 0.4 * w(8, 1), 0, 0], rEl: [-0.7 + 0.4 * w(8, 3), 0, 0],
    lHip: [-1.1 + 0.4 * w(9, 1), 0, 0.2], rHip: [-1.1 + 0.4 * w(9, 4), 0, -0.2], lKn: [1.0 + 0.4 * w(9, 2), 0, 0], rKn: [1.0 + 0.4 * w(9, 5), 0, 0] });
}
function hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }), kn = makeHuman('knight'); scene.add(kn.root); kn.root.position.z = 0.9; const c = cam(38);
  return { scene, camera: c, update(t) { onBack(kn, t); const k = t / 2.16, s = shake(t, 1.2);
    place(c, [lerp(2.9, 2.5, k) + s[0], lerp(2.1, 1.8, k) + s[1], lerp(-2.7, -2.3, k)], [0, 0.22, -0.28]); return { dof: { focus: 3.2, aperture: 0.0008, maxblur: 0.005 }, bloom: 0.5 }; } };
}
function turtles({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 }), kn = makeHuman('knight'), tu = turtle(); kn.root.position.set(-0.72, 0, -0.55); kn.root.rotation.order = 'YXZ'; kn.root.rotation.y = -1.15; scene.add(kn.root, tu);
  tu.rotation.order = 'YXZ'; tu.position.set(0, 0.24, 0.95); tu.scale.setScalar(1.05); const c = cam(42);
  return { scene, camera: c, update(t) { onBack(kn, t + 1); tu.update(t); tu.rotation.set(0, 0.5, Math.PI + Math.sin(t * 6) * 0.16); const k = t / 2.1, s = shake(t, 0.8);
    place(c, [-0.3 + s[0], lerp(1.7, 1.9, k) + s[1], lerp(3.7, 4.0, k)], [0.03, 0.12, 0.3]); return { dof: { focus: 2.7, aperture: 0.001, maxblur: 0.006 }, bloom: 0.4 }; } };
}
function craneShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 5 }), kn = makeHuman('knight'), cr = crane(), h = horse(), M = materials(); cr.position.set(0, 0, -2.45); cr.rotation.y = 0; const w = new THREE.Group(); w.add(cr); h.rotation.y = Math.PI / 2; h.position.set(0.05, 0, 0); scene.add(w, h, kn.root);
  const r1 = rod(V(0, 4, 0), V(0, 3, 0), 0.018, M.woodDark), r2 = rod(V(0, 4, 0), V(0, 3, 0), 0.018, M.woodDark); scene.add(r1, r2); const c = cam(44); kn.root.rotation.order = 'YXZ';
  return { scene, camera: c, update(t) { const y = lerp(1.5, 0.98, smooth(range(t, 0.2, 2.2))), sw = Math.sin(t * 3) * 0.12; kn.root.position.set(sw * 0.8, y, 0); kn.root.rotation.set(0.1, 0.35 + sw, sw);
    const f = Math.sin(t * 10) * 0.25; kn.setPose({ neck: [0.35, 0.2, 0], lSh: [0.1 + f, 0, 0.85], rSh: [0.1 - f, 0, -0.85], lEl: [-0.4, 0, 0], rEl: [-0.4, 0, 0], lHip: [-0.35 + f, 0, 0.5], rHip: [-0.35 - f, 0, -0.5], lKn: [0.5 + f, 0, 0], rKn: [0.5 - f, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0] });
    kn.root.updateMatrixWorld(true); const T = V(0, 4.25, 0); r1.set(T, kn.j.chest.localToWorld(V(0.17, 0.12, -0.1))); r2.set(T, kn.j.chest.localToWorld(V(-0.17, 0.12, -0.1)));
    const k = t / 2.4, s = shake(t, 0.8); place(c, [lerp(1.9, 1.4, k) + s[0], 1.5 + s[1], lerp(5.9, 5.4, k)], [0.22, 2.0, 0]); return { bloom: 0.4 }; } };
}
function scaleShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }), sc = floorScale(), kn = makeHuman('knight'), so = standArmor('plate'); scene.add(sc); const st = new THREE.Group(); scene.add(st); const SO = so.group || so.root || so.g || so; st.add(SO); SO.position.y = 0.33; SO.scale.setScalar(1.25); const hd = kn.j.head; kn.setPose({}); st.add(hd); hd.position.set(0, 1.02, 0); hd.rotation.set(0, 0, 0); hd.scale.setScalar(1.25);
  const c = cam(38);
  return { scene, camera: c, update(t) { const d = range(t, 0, 0.42), y = 0.22 + 1.1 * (1 - easeIn(d)); st.position.y = y + (t > 0.42 ? Math.abs(Math.sin((t - 0.42) * 14)) * 0.04 * Math.exp(-(t - 0.42) * 7) : 0);
    const it = t - 0.42; sc.set(it > 0 ? 50 * (1 - Math.exp(-it * 6) * Math.cos(it * 13)) : 0); const k = smooth(range(t, 0.9, 2.7)), s = shake(t, it > 0 ? 1 + 5 * Math.exp(-it * 6) : 0.7);
    place(c, [lerp(-0.5, -0.12, k) + s[0], lerp(1.35, 0.95, k) + s[1], lerp(4.6, 3.6, k)], [0, lerp(0.75, 0.5, k), 0.2]); return { bloom: 0.5 }; } };
}
function fireShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }), b = balance(), kn = makeHuman('knight'), fm = dress(makeHuman('plain'), { top: 0xc9a227, fore: 0xc9a227, legs: 0x8a6f1c }); fireKit(fm); if (fm.armor?.vest) fm.armor.vest.visible = false; scene.add(b); b.beam.add(kn.root, fm.root); kn.root.position.set(-0.82, 0.085, 0); fm.root.position.set(0.82, 0.085, 0); const c = cam(44);
  return { scene, camera: c, update(t) { const a = kf(t, [[0, 0.0], [0.35, 0.0], [0.95, -0.27], [1.2, -0.21], [1.45, -0.24]]); b.beam.rotation.z = a; proud(kn, t, { neck: [0, 0.35, 0] }); standPose(fm, t, { neck: [0.1, -0.4, 0], spine: [0.12, 0, 0], lSh: [0.1, 0, 0.4], rSh: [0.1, 0, -0.4] }); fm.setMouth(t > 0.5 ? 0.6 : 0.1); kn.root.rotation.z = fm.root.rotation.z = -a;
    const s = shake(t, 0.9), k = t / 2.1; place(c, [s[0], 1.6 + s[1], lerp(6.9, 6.4, k)], [0, 1.2, 0]); return { bloom: 0.45 }; } };
}
function spread({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 }), kn = makeHuman('knight'); scene.add(kn.root); const c = cam(38), P = [['chest', 0, 0.15, 0.14], ['pelvis', 0, 0, 0.13], ['lSh', 0, -0.15, 0.06], ['rSh', 0, -0.15, 0.06], ['lEl', 0, -0.15, 0.05], ['rEl', 0, -0.15, 0.05], ['lHip', 0, -0.2, 0.09], ['rHip', 0, -0.2, 0.09], ['lKn', 0, -0.2, 0.08], ['rKn', 0, -0.2, 0.08], ['head', 0, 0.08, 0.14]];
  const A = P.map(([j, x, y, z]) => { const a = arrow3d(0xe02020, 0.5); a.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(a); scene.add(g); return { g, j, p: V(x, y, z + 0.1) }; });
  return { scene, camera: c, update(t) { standPose(kn, t, { lSh: [0, 0, 0.5], rSh: [0, 0, -0.5], lHip: [0, 0, 0.16], rHip: [0, 0, -0.16], neck: [0, 0.1, 0] }); kn.root.rotation.y = 0.15 + 0.1 * Math.sin(t); kn.root.updateMatrixWorld(true);
    A.forEach(({ g, j, p }, i) => { const u = easeOut(range(t, 0.35 + i * 0.1, 0.65 + i * 0.1)); g.visible = u > 0.01; g.scale.setScalar(0.62 * u + 0.001); g.position.copy(kn.j[j].localToWorld(p.clone())).add(V(0, 0.1 + 0.025 * Math.sin(t * 7), 0.03)); });
    const s = shake(t, 0.7), k = t / 2.4; place(c, [lerp(-0.7, 0.3, k) + s[0], 1.1 + s[1], 3.7], [0, 0.86, 0]); return { bloom: 0.45 }; } };
}
function pack({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 }), m = dress(makeHuman('plain'), { top: 0xd9772b, fore: 'skin', legs: 0x39506b }), b = backpack(); if (m.armor?.vest) m.armor.vest.visible = false; b.scale.setScalar(1.15); m.j.chest.add(b); scene.add(m.root); m.root.rotation.y = 0.95; const c = cam(36);
  return { scene, camera: c, update(t) { const w = Math.sin(t * 5) * 0.03; m.setPose({ drop: -0.1 + w * 0.4, spine: [0.42 + w, 0, 0], chest: [0.15, 0, 0], neck: [-0.35, 0.1, 0], head: [-0.1, -0.3, 0], lHip: [-0.62, 0, 0.1], rHip: [-0.5, 0, -0.1], lKn: [0.75, 0, 0], rKn: [0.65, 0, 0], lAn: [-0.14, 0, 0], rAn: [-0.14, 0, 0], lSh: [-0.35, 0, 0.1], rSh: [-0.35, 0, -0.1], lEl: [-1.9, 0, 0], rEl: [-1.9, 0, 0] }); m.setMouth(0.45 + w * 5);
    const s = shake(t, 0.7), k = t / 1.8; place(c, [0.2 + s[0], 1.3 + s[1], lerp(3.7, 3.3, k)], [0, 0.82, 0]); return { bloom: 0.4 }; } };
}
function runShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 5 }), kn = makeHuman('knight'); scene.add(kn.root); kn.root.rotation.y = Math.PI / 2; const du = dust(22, 5, 0.3, 1.2); scene.add(du); const c = cam(44);
  return { scene, camera: c, update(t) { run(kn, t, 2.7); const x = -2.6 + t * 4.4; kn.root.position.set(x, 0, 0); du.position.set(x - 0.7, 0.05, 0); du.scale.setScalar(0.5); du.update(0.25 + (t % 0.37)); const s = shake(t, 2.5); place(c, [x * 0.92 + 0.8 + s[0], 0.75 + s[1], 3.9], [x * 0.92 + 0.12, 1.0, 0]); return { bloom: 0.45 }; } };
}
function rollShot({ makeStage }) { // roll, then spring up and land
  const scene = makeStage({ shadowSize: 5 }), kn = makeHuman('knight'), piv = new THREE.Group(); scene.add(piv); piv.add(kn.root); kn.root.position.set(0, -0.72, 0); piv.rotation.y = 0; const c = cam(44), du = dust(26, 7, 0.4, 1.8); scene.add(du); du.position.set(0.5, 0.05, 0);
  const TUCK = { drop: 0, spine: [0.75, 0, 0], chest: [0.45, 0, 0], neck: [0.6, 0, 0], lHip: [-2.0, 0, 0.12], rHip: [-2.0, 0, -0.12], lKn: [2.2, 0, 0], rKn: [2.2, 0, 0], lSh: [-0.9, 0, 0.2], rSh: [-0.9, 0, -0.2], lEl: [-1.3, 0, 0], rEl: [-1.3, 0, 0] };
  const fin = { ...REST_POSE, lSh: [-0.3, 0, 2.5], rSh: [-0.3, 0, -2.5], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0], lHip: [0, 0, 0.2], rHip: [0, 0, -0.2] };
  return { scene, camera: c, update(t) { const T0 = 0.52, u = range(t, T0, T0 + 0.6), r = range(t, 0, T0), x = lerp(-1.5, 0.35, r); let p, y, a;
    if (t < T0) { p = TUCK; a = r * Math.PI * 2; y = 0.5; } else { a = 0; const op = smooth(u * 2.5); p = lerpPose(TUCK, lerpPose(AIR, fin, smooth(range(u, 0.3, 0.8))), op); y = lerp(0.5, 0.95, op) + 0.75 * 4 * u * (1 - u); const l = t - T0 - 0.6; if (l > 0) p = lerpPose(fin, { ...CROUCH, lSh: fin.lSh, rSh: fin.rSh }, 0.5 * Math.sin(range(l, 0, 0.35) * Math.PI)); }
    kn.setPose(p); piv.position.set(x, y, 0); kn.root.position.y = -lerp(0.8, 0.95, smooth(u * 2.5)); piv.rotation.set(0, lerp(Math.PI / 2, 0.15, smooth(u * 1.6)), 0); piv.rotation.order = 'YXZ'; piv.rotation.x = a; du.update(t - 1.12); du.visible = t > 1.12; const s = shake(t, 1 + 6 * Math.exp(-Math.max(0, t - 1.12) * 7) * (t > 1.12)); place(c, [x * 0.85 + 0.1 + s[0], 1.0 + s[1], 4.6], [x * 0.9 + 0.05, lerp(0.35, 1.2, smooth(range(t, 0.4, 0.95))), 0]); return { bloom: 0.45 }; } };
}
function hang(m, i, k, swing = 0) { // hands on rungs i and i+1; k moves the lower hand up two rungs
  const odd = i % 2, lo = i, e = easeInOut(k), hA = rungAt(lo + 2 * e), hB = rungAt(lo + 1); hA.z += 0.12 * Math.sin(Math.PI * k); const mid = rungAt(lo + 0.5 + e); m.root.rotation.set(swing, Math.PI, 0); m.root.position.set(0, mid.y - 1.92, mid.z + 0.2);
  m.root.updateMatrixWorld(true); const L = odd ? hA : hB, Rr = odd ? hB : hA; L.x = -0.17; Rr.x = 0.17; ikArm(m, 'l', L, V(-1.2, mid.y - 1, mid.z + 0.5), V(0, 0.3, -1)); ikArm(m, 'r', Rr, V(1.2, mid.y - 1, mid.z + 0.5), V(0, 0.3, -1));
}
function climb(m, t, rate, i0) { const n = Math.floor(t * rate), k = range(t * rate - n, 0.15, 1), f = Math.sin(t * rate * Math.PI) * 0.35; m.setPose({ neck: [-0.35, 0, 0], spine: [-0.06, 0, f * 0.15], lHip: [-0.25 + f, 0, 0.1], rHip: [-0.25 - f, 0, -0.1], lKn: [0.6 - f * 0.6, 0, 0], rKn: [0.6 + f * 0.6, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0] }); hang(m, i0 + n, k); return rungAt(i0 + n + easeInOut(k)); }
function ladderSet(makeStage) { const scene = makeStage({ shadowSize: 6, sunDir: [5, 8, 2] }), la = ladder(), w = castleWall(7, 7.2); w.rotation.y = 0; w.position.set(0, 0, LADDER.len * LADDER.s + 0.45); scene.add(la, w); return scene; }
function ladderWide({ makeStage }) {
  const scene = ladderSet(makeStage), kn = makeHuman('knight'); scene.add(kn.root); const c = cam(46);
  return { scene, camera: c, update(t) { const h = climb(kn, t, 1.7, 7), s = shake(t, 0.9), k = t / 3.2; place(c, [lerp(6.6, 5.6, k) + s[0], h.y - 0.6 + s[1], h.z - 2.2], [0, h.y - 0.75, h.z + 0.25]); return { bloom: 0.4 }; } };
}
function ladderClose({ makeStage }) {
  const scene = ladderSet(makeStage), kn = makeHuman('knight'); scene.add(kn.root); const c = cam(40);
  return { scene, camera: c, update(t) { const h = climb(kn, t, 1.7, 9), s = shake(t, 0.9), k = t / 2.8; place(c, [lerp(1.7, 1.1, k) + s[0], h.y - 1.1 + s[1], h.z - 2.3], [0, h.y - 0.45, h.z + 0.15]); return { dof: { focus: 2.7, aperture: 0.001, maxblur: 0.005 }, bloom: 0.4 }; } };
}
function tshirt({ makeStage }) {
  const scene = ladderSet(makeStage), m = dress(makeHuman('plain'), { top: 0xf2f2f2, fore: 'skin', legs: 0x2f4f86 }); if (m.armor?.vest) m.armor.vest.visible = false; scene.add(m.root); const c = cam(42);
  return { scene, camera: c, update(t) { const sl = 1.5, w = Math.sin(t * 13), f = Math.sin(t * 9) * 0.5; m.setPose({ neck: [-0.1, lerp(0, 1.0, smooth(range(t, 0.3, 0.8))), 0], head: [0, 0.4 * smooth(range(t, 0.3, 0.8)), 0], lHip: [-0.6 + f, 0, 0.15], rHip: [-0.6 - f, 0, -0.15], lKn: [1 - f, 0, 0], rKn: [1 + f, 0, 0], lSh: [-2.7, 0, 0.3], rSh: [-2.7, 0, -0.3] }); m.setMouth(0.35 + 0.5 * range(t, 1.0, sl));
    if (t < sl) { hang(m, 7, 0, w * 0.02); m.root.position.y += w * 0.012; } else { hang(m, 7, 0, 0); m.setPose({ neck: [-0.2, 1, 0], head: [0, 0.4, 0], lSh: [-2.6 + w * 0.3, 0, 0.5], rSh: [-2.6 - w * 0.3, 0, -0.5], lHip: [-0.8 + f, 0, 0.2], rHip: [-0.8 - f, 0, -0.2], lKn: [1, 0, 0], rKn: [1, 0, 0] }); m.root.position.y -= 7 * (t - sl) ** 2; }
    const h = rungAt(7.5), s = shake(t, 0.9); place(c, [2.5 + s[0], h.y - 0.7 + s[1], h.z - 2.9], [0, h.y - 0.72, h.z + 0.1]); return { bloom: 0.4 }; } };
}
export const FADES = [[6.52, 6.66, 6.72, 6.88]];
export const SHOTS = [
  { start: 0, end: 2.16, build: hook },
  { start: 2.16, end: 4.28, build: turtles },
  { start: 4.28, end: 6.68, build: craneShot },
  { start: 6.68, end: 9.48, build: scaleShot },
  { start: 9.48, end: 11.56, build: fireShot },
  { start: 11.56, end: 13.96, build: spread },
  { start: 13.96, end: 15.72, build: pack },
  { start: 15.72, end: 16.68, build: runShot },
  { start: 16.68, end: 18.6, build: rollShot },
  { start: 18.6, end: 21.8, build: ladderWide },
  { start: 21.8, end: 24.6, build: ladderClose },
  { start: 24.6, end: DURATION + 1, build: tshirt },
];
