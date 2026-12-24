import * as THREE from 'three';
import { makeHuman, standArmor } from './human.js';
import { gunArm, bullet, sword, shield, mace, arrow, bow, stand, glowSprite, sparks, streak, rippleOverlay } from './props.js';
import { materials } from './materials.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';

import { train, track, car, snail, questionBox, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z } from './trainprops.js';

export const CAPTIONS = [
  [0.00, 'Could a knight\'s'],
  [0.56, 'armor stop a train?'],
  [1.84, 'This steel can'],
  [2.64, 'shrug off swords'],
  [3.76, 'and even many'],
  [4.48, 'arrows'],
  [5.20, 'Because the plate'],
  [5.92, 'spreads each blow'],
  [6.96, 'across his whole'],
  [7.76, 'chest'],
  [8.24, 'But a freight'],
  [8.80, 'train can weigh'],
  [9.63, 'five thousand tons'],
  [10.88, 'At sixty miles'],
  [12.00, 'an hour'],
  [12.80, 'it launches the knight'],
  [13.84, 'to full speed'],
  [14.64, 'in a split'],
  [15.20, 'second'],
  [15.68, 'The armor can'],
  [16.32, 'spread that hit'],
  [17.28, 'but it can\'t'],
  [17.84, 'soften it'],
  [18.48, 'There\'s no crumple'],
  [19.44, 'zone'],
  [20.00, 'so his body'],
  [20.72, 'takes the entire'],
  [21.60, 'jolt'],
  [22.24, 'And the train?'],
  [23.20, 'It slows down'],
  [24.00, 'by less than'],
  [24.64, 'the speed of a'],
  [25.28, 'snail'],
  [25.92, 'So what should we'],
  [26.64, 'put in front'],
  [27.12, 'of it next?', 28.29],
];
export const DURATION = 28.48;
// a dip to black on the 'But'
export const FADES = [[8.04, 8.16, 8.2, 8.34]];

const toWorld = (obj, v) => obj.localToWorld(v.clone());
function surfaceHit(scene, target, from, to) {
  scene.updateMatrixWorld(true);
  const rc = new THREE.Raycaster(from, to.clone().sub(from).normalize(), 0, 10);
  const hits = rc.intersectObject(target, false);
  if (!hits.length) return { point: to.clone(), normal: from.clone().sub(to).normalize() };
  const n = hits[0].face.normal.clone().transformDirection(target.matrixWorld);
  return { point: hits[0].point, normal: n };
}
function idle(t, k = 1) { return Math.sin(t * 1.6) * 0.012 * k; }

// relaxed standing pose
const STAND = {
  lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0],
  lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07],
};
function standPose(h, t, extra = {}) {
  const p = { ...STAND, ...extra };
  p.chest = [idle(t) + (extra.chest?.[0] || 0), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  h.setPose(p);
}


const REST = V(0, 0, 0);
// arms crossed behind a proud chest
function proud(h, t, x = {}) {
  h.setPose({ ...STAND, lHip: [0, 0, 0.13], rHip: [0, 0, -0.13], lAn: [0, 0, -0.13], rAn: [0, 0, 0.13], chest: [-0.05 + idle(t), 0, 0], ...x });
  for (const [s, k] of [[1, 'l'], [-1, 'r']]) {
    h.root.updateMatrixWorld(true);
    ikArm(h, k, h.root.localToWorld(V(s * 0.24, 1.0, 0.06)), h.root.localToWorld(V(s * 0.9, 1.15, -0.25)), h.root.localToWorld(V(-s, 0, 0)).sub(h.root.localToWorld(REST.clone())));
  }
}
function railScene(makeStage, { wagons = 0, shadowSize = 7, sunDir = [-4, 7, 5] } = {}) {
  const scene = makeStage({ shadowSize, sunDir });
  const tr = track(); scene.add(tr);
  const tn = train(wagons); scene.add(tn);
  return { scene, tr, tn };
}
// knight pinned to the nose: root sits at the nose, limbs trail
function pinned(kn, t, amp = 1) {
  const w = (f, p) => Math.sin(t * f + p) * 0.07 * amp;
  kn.setPose({
    spine: [0.1 + w(17, 0), 0, w(13, 1)], chest: [-0.1, 0, w(11, 2)], neck: [0.25 + w(23, 0) * 1.5, w(19, 1), 0], head: [0.12, 0, w(21, 2)],
    lSh: [-0.35 + w(15, 0), 0, 1.25 + w(12, 1)], rSh: [-0.35 + w(14, 2), 0, -1.3 + w(13, 0)], lEl: [-0.5 + w(18, 1), 0, 0], rEl: [-0.45 + w(16, 3), 0, 0],
    lHip: [-0.75 + w(12, 3), 0, 0.28], rHip: [-0.55 + w(13, 1), 0, -0.3], lKn: [0.75 + w(17, 2), 0, 0], rKn: [0.5 + w(15, 1), 0, 0], lAn: [0.3, 0, 0], rAn: [0.3, 0, 0],
  });
}
const PIN = V(0, 0.62, NOSE_Z + 0.27);
function speedLines(scene, n, seed) {
  const L = [];
  for (let i = 0; i < n; i++) { const s = streak(0xffffff); s.material.blending = THREE.NormalBlending; scene.add(s); const h = (k) => { const v = Math.sin(seed * 91 + i * 127.1 + k * 311.7) * 43758.5; return v - Math.floor(v); }; L.push([s, (i % 2 ? 1 : -1) * (1.7 + h(1) * 2.4), 0.6 + h(2) * 4, h(3) * 14, 0.8 + h(4) * 1.4]); }
  return (t, v, op) => { for (const [s, x, y, z0, len] of L) { const z = 6 - ((z0 + t * v) % 14); s.set(V(x, y, z), V(x, y, z - len), 0.012, op); } };
}

// 1: hook, the knight stands proud while the train grows behind him
function hook({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 2 });
  const kn = makeHuman('knight'); kn.root.position.y = TIE_Y; kn.root.rotation.y = 0.16; scene.add(kn.root);
  const c = cam(44);
  return { scene, camera: c, update(t) {
    proud(kn, t, { neck: [0, lerp(0.05, -0.5, smooth(range(t, 0.7, 1.3))), 0], head: [0, lerp(0, -0.35, smooth(range(t, 0.7, 1.3))), 0] });
    tn.position.z = -27 + t * 11; tn.roll(t * 11); tn.lamps(0.75);
    const k = t / 1.84, s = shake(t, 1 + 2.5 * k);
    place(c, [0.62 + s[0], 0.8 + s[1], lerp(4.1, 3.5, k)], [0.17, lerp(1.35, 1.45, k), 0]);
    return { dof: { focus: 3.7, aperture: 0.0006, maxblur: 0.005 }, bloom: 0.6 };
  } };
}
// 2: a sword bounces off his chest
function swordShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5, sunDir: [-2, 6, 5] });
  const kn = makeHuman('knight'); kn.root.position.set(-0.2, 0, 0); kn.root.rotation.y = 0.3; scene.add(kn.root);
  const man = makeHuman('chainmail'); man.root.position.set(0.5, 0, 0.78); man.root.rotation.y = Math.PI + 0.75; scene.add(man.root);
  const sw = sword(); man.j.rWr.add(sw); sw.position.set(0, -0.07, 0); sw.rotation.x = Math.PI / 2;
  const TH = 0.92, sp = sparks(150, { speed: 2.2, spread: 1.5, gravity: -5, life: 0.6, size: 0.035, seed: 8, dir: V(-0.2, 0.5, 1) }); scene.add(sp);
  const fl = glowSprite(0xffd9a0, 0.5); scene.add(fl);
  const HP = V(-0.12, 1.34, 0.19); sp.position.copy(HP); fl.position.copy(HP);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    const it = t - TH, rec = it > 0 ? Math.sin(Math.min(1, it / 0.5) * Math.PI) : 0, sw1 = easeIn(range(t, 0.3, TH));
    proud(kn, t, { spine: [-0.04 * rec, 0, 0], neck: [0, 0.35, 0], head: [0.1 * rec, 0.1, 0] });
    man.setPose({ drop: -0.05, spine: [0.1 + 0.12 * sw1, lerp(-0.3, 0.3, sw1), 0], chest: [0.05, lerp(-0.2, 0.25, sw1), 0], neck: [0.05, 0.1, 0], lSh: [0.15, 0, 0.3], lEl: [-0.5, 0, 0],
      lHip: [-0.4, 0, 0.1], lKn: [0.5, 0, 0], lAn: [-0.1, 0, 0], rHip: [0.3, 0, -0.1], rKn: [0.2, 0, 0], rAn: [-0.2, 0, 0] });
    man.setMouth(0.3 + 0.6 * sw1); man.root.updateMatrixWorld(true);
    // hand and blade are placed in world space so the blade really lands on the breastplate
    const H1 = V(0.42, 1.36, 0.5), hand = V(...kf(t, [[0, [0.62, 1.8, 0.75]], [0.35, [0.68, 1.9, 0.82]], [TH, H1.toArray()], [TH + 0.35, [0.36, 1.5, 0.62]], [1.9, [0.38, 1.46, 0.62]]], easeInOut));
    const aim = V(...kf(t, [[0, [0.3, 1, 0.4]], [0.35, [0.5, 1, 0.5]], [TH, HP.clone().sub(H1).normalize().toArray()], [TH + 0.35, [-0.25, 1, 0.15]], [1.9, [-0.2, 1, 0.15]]], easeInOut));
    ikArm(man, 'r', hand, V(1.4, 1.1, 1.0), aim);
    // blade runs along sword +y: orient in the wrist frame
    sw.parent.updateMatrixWorld(true);
    const pq = sw.parent.getWorldQuaternion(new THREE.Quaternion()).invert();
    sw.quaternion.copy(pq.multiply(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), aim.normalize())));
    sp.update(it); fl.material.opacity = it > 0 ? Math.max(0, 1 - it * 5) : 0; fl.scale.setScalar(0.5 + Math.max(0, it));
    const k = easeInOut(range(t, 0, 1.86)), s = shake(t, it > 0 ? 1 + 5 * Math.exp(-it * 6) : 0.6);
    place(c, [lerp(-0.5, -0.4, k) + s[0], 1.4 + s[1], lerp(3.6, 3.3, k)], [0.17, 1.28, 0.3]);
    return { dof: { focus: 2.5, aperture: 0.002, maxblur: 0.006 }, bloom: 0.6 };
  } };
}
// 3: arrows glance off
function arrowShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const kn = makeHuman('knight'); kn.root.rotation.y = 0.1; scene.add(kn.root); proud(kn, 0);
  const A = [[V(-0.6, 1.5, 2.6), V(0.08, 1.36, 0), 0.28, V(1.6, 1.4, 1.3)], [V(0.9, 1.4, 2.6), V(-0.07, 1.27, 0), 0.62, V(-1.5, 1.7, 1.2)], [V(-0.2, 1.7, 2.6), V(0.03, 1.42, 0), 0.95, V(0.7, 2.2, 1.2)]].map(([from, aim, th, out], i) => {
    const hit = surfaceHit(scene, kn.armor.plate, from, aim), a = arrow(); scene.add(a);
    const sp = sparks(60, { speed: 1.5, spread: 1.3, gravity: -4, life: 0.4, size: 0.02, seed: 60 + i, dir: hit.normal }); sp.position.copy(hit.point); scene.add(sp);
    return { from, hit, th, out, a, sp, dir: hit.point.clone().sub(from).normalize() };
  });
  const c = cam(34);
  return { scene, camera: c, update(t) {
    let j = 0;
    for (const { hit, th, out, a, sp, dir } of A) {
      const it = t - th; sp.update(it);
      if (it < 0) { a.position.copy(hit.point).addScaledVector(dir, it * 14); a.quaternion.setFromUnitVectors(V(0, 0, 1), dir); }
      else {
        const s = it * 0.5; a.position.copy(hit.point).addScaledVector(out, s).add(V(0, -2.5 * s * s, 0));
        const ax = V(0, 0, 1).cross(out).normalize(); a.quaternion.setFromAxisAngle(ax, it * 7).multiply(new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), dir)); j += Math.exp(-it * 9);
      }
      a.visible = it > -0.5;
    }
    proud(kn, t, { neck: [0.06 * j, 0.12, 0], head: [0.05, lerp(-0.1, 0.15, smooth(range(t, 0.4, 1.2))), 0], spine: [-0.02 * j, 0, 0] });
    const s = shake(t, 0.7 + 1.5 * j, 5), k = t / 1.45;
    place(c, [lerp(-0.45, -0.3, k) + s[0], 1.5 + s[1], lerp(2.35, 2.05, k)], [0.0, 1.33, 0]);
    return { dof: { focus: 1.5, aperture: 0.004, maxblur: 0.008 }, bloom: 0.5 };
  } };
}
// 4: a mace lands and the force ripples out over the whole plate
function maceShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const kn = makeHuman('knight'); scene.add(kn.root); proud(kn, 0);
  const hit = surfaceHit(scene, kn.armor.plate, V(0.6, 1.36, 0.9), V(0.06, 1.32, 0));
  const PV = V(0.72, 1.42, 0.5), piv = new THREE.Group(); piv.position.copy(PV); scene.add(piv);
  const mc = mace(); mc.rotation.z = Math.PI / 2; const d = hit.point.clone().sub(PV), yaw = Math.atan2(d.z, -d.x); mc.position.x = 0.53 + 0.08 - Math.hypot(d.x, d.z); piv.add(mc);
  const rp = rippleOverlay(kn.armor.plate), u = rp.material.uniforms, TH = 0.55;
  const sp = sparks(60, { speed: 1.4, spread: 1.4, gravity: -4, life: 0.4, size: 0.02, seed: 77, dir: hit.normal }); sp.position.copy(hit.point); scene.add(sp);
  const c = cam(34), cen = kn.armor.plate.worldToLocal(hit.point.clone());
  return { scene, camera: c, update(t) {
    const it = t - TH, rec = it > 0 ? Math.sin(Math.min(1, it / 0.6) * Math.PI) : 0;
    proud(kn, t, { spine: [-0.05 * rec, 0.05 * rec, 0], neck: [0.05, 0.25, 0], head: [0.15 * smooth(range(it, 0.2, 0.7)), 0.05, 0] });
    const sw = it < 0 ? easeIn(range(t, 0, TH)) : 1 - 1.1 * easeOut(range(it, 0.05, 0.8));
    piv.rotation.set(0, yaw - 1.6 * (1 - sw), 0.12 * (1 - sw)); sp.update(it);
    u.uCenter.value.copy(cen); u.uAmp.value = it > 0 ? Math.min(1, it * 8) : 0; u.uRadius.value = it > 0 ? 0.03 + easeOut(range(it, 0, 2.3)) * 0.5 : 0;
    u.uRings.value = 300; u.uSpot.value = 0.045; u.uSpotAmp.value = 0.9; u.uTime.value = t * 0.8; u.uBlot.value = 0.4 * smooth(range(it, 1, 2.2));
    const k = easeInOut(range(t, 0, 3)), s = shake(t, it > 0 ? 0.6 + 4 * Math.exp(-it * 5) : 0.5, 3);
    place(c, [lerp(-0.5, -0.2, k) + s[0], lerp(1.5, 1.45, k) + s[1], lerp(2.0, 1.75, k)], [0.05, 1.38, 0]);
    return { dof: { focus: c.position.distanceTo(hit.point), aperture: 0.004, maxblur: 0.008 }, bloom: 0.5 };
  } };
}
// 5: the whole freight train
function reveal({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 4, shadowSize: 14, sunDir: [6, 11, 7] });
  const c = cam(46);
  return { scene, camera: c, update(t) {
    const z = -3 + t * 4.2; tn.position.z = z; tn.roll(z); tn.lamps(0.6);
    const k = easeInOut(range(t, 0, 2.65)), s = shake(t, 2.2);
    place(c, [lerp(3.4, 7.2, k) + s[0], lerp(0.9, 5.2, k) + s[1], z + lerp(6.5, 11.5, k)], [lerp(0.1, -0.9, k), lerp(2.0, 1.2, k), z - lerp(1, 7, k)]);
    return { dof: { focus: 9, aperture: 0.0002, maxblur: 0.004 }, bloom: 0.6 };
  } };
}
// 6: the last second, seen from ahead of him
function closing({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 2, shadowSize: 6 });
  const kn = makeHuman('knight'); kn.root.position.y = TIE_Y; scene.add(kn.root);
  const c = cam(44);
  return { scene, camera: c, update(t) {
    const turn = smooth(range(t, 0.25, 0.7)), T = 1.95;
    tn.position.z = lerp(-30, -1.2, (t / T) ** 1.1); tn.roll(tn.position.z); tn.lamps(0.85);
    kn.root.rotation.y = lerp(0.25, 0.55, turn);
    proud(kn, t, { neck: [0, lerp(0, 0.6, turn), 0], head: [0, lerp(0, 0.5, turn), 0], drop: -0.05 * range(t, 1.2, 1.7), lKn: [0.25 * range(t, 1.2, 1.7), 0, 0], rKn: [0.25 * range(t, 1.2, 1.7), 0, 0] });
    const k = t / T, s = shake(t * 1.6, 1.5 + 5 * k * k);
    place(c, [lerp(-0.75, -0.95, k) + s[0], lerp(0.6, 0.7, k) + s[1], lerp(4.3, 3.7, k)], [-0.2, lerp(1.35, 1.6, k), 0]);
    return { dof: { focus: 3.2, aperture: 0.0005, maxblur: 0.004 }, bloom: 0.7 };
  } };
}
// 7: impact in slow motion from the side; the camera is swept along
function impact({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 1, shadowSize: 7, sunDir: [6, 8, 4] });
  const kn = makeHuman('knight'); scene.add(kn.root);
  const TH = 0.16, HZ = 0, du = dust(34, 4, 0.55, 1.5); scene.add(du);
  const sp = sparks(260, { speed: 5.5, spread: 1.6, gravity: -5, life: 1.1, size: 0.07, seed: 15, dir: V(0.5, 0.5, 1) }); scene.add(sp);
  const fl = glowSprite(0xfff0cc, 1.8); scene.add(fl);
  const c = cam(46);
  return { scene, camera: c, update(t) {
    const it = t - TH, tz = it < 0 ? it * 9 - PIN.z : -PIN.z + it * 0.9 + 3.2 * it * it * 0.5; // slow motion, then ramping up
    tn.position.z = tz; tn.roll(tz); tn.lamps(0.6);
    const kz = Math.max(0, tz + PIN.z), a = easeOut(range(it, 0, 0.5));
    kn.root.position.set(0, lerp(TIE_Y, PIN.y, a), kz);
    if (it < 0) proud(kn, t, { drop: -0.05, neck: [0, 0.5, 0] });
    else {
      proud(kn, 0, { drop: -0.05 }); const q0 = Object.fromEntries(Object.entries(kn.j).map(([k, o]) => [k, o.quaternion.clone()]));
      pinned(kn, t, 0.8); for (const k in q0) if (k !== 'root') { const q1 = kn.j[k].quaternion.clone(); kn.j[k].quaternion.copy(q0[k]).slerp(q1, a); }
      kn.j.neck.rotation.x += -0.8 * Math.sin(range(it, 0, 0.7) * Math.PI);
    }
    du.position.set(0, 1.3, 0.1); du.update(it); sp.position.set(0.1, 1.5, 0.05); sp.update(it * 0.55);
    fl.position.set(0.2, 1.5, 0.2); fl.material.opacity = it > 0 ? Math.max(0, 1 - it * 5) : 0;
    const s = shake(t * 1.5, it > 0 ? 1 + 12 * Math.exp(-it * 3.5) : 1, 2), k = easeInOut(range(t, 0, 2.85));
    place(c, [lerp(5.2, 4.1, k) + s[0], lerp(1.5, 1.35, k) + s[1], kz + lerp(1.4, 3.9, k)], [0, 1.6 + s[1], kz + lerp(-0.1, -0.25, k)]);
    return { dof: { focus: c.position.distanceTo(kn.root.position), aperture: 0.0004, maxblur: 0.004 }, bloom: 0.7 };
  } };
}
function rideScene(makeStage, opt) {
  const r = railScene(makeStage, { wagons: 1, shadowSize: 5, ...opt });
  const kn = makeHuman('knight'); kn.root.position.copy(PIN); r.scene.add(kn.root); pinned(kn, 0);
  r.scene.updateMatrixWorld(true);
  const rp = rippleOverlay(kn.armor.plate); rp.material.uniforms.uCenter.value.copy(kn.armor.plate.worldToLocal(surfaceHit(r.scene, kn.armor.plate, V(0, 1.95, 3), V(0, 1.95, 0)).point));
  return { ...r, kn, u: rp.material.uniforms, lines: speedLines(r.scene, 16, 3) };
}
// 8: pinned to the nose, the force spreads over the plate
function ride({ makeStage }) {
  const { scene, tr, tn, kn, u, lines } = rideScene(makeStage); const c = cam(36);
  return { scene, camera: c, update(t) {
    pinned(kn, t, 1); tr.update(-t * 8.3); tn.roll(t * 16); tn.lamps(0.35); lines(t, 26, 0.35);
    u.uAmp.value = 1; u.uRadius.value = 0.05 + easeOut(range(t, 0, 1.6)) * 0.5; u.uRings.value = 260; u.uSpot.value = 0.06; u.uTime.value = t; u.uBlot.value = 0.8 * smooth(range(t, 1.4, 2.4));
    const k = easeInOut(range(t, 0, 2.8)), s = shake(t * 2, 2.6);
    place(c, [lerp(1.3, 0.55, k) + s[0], lerp(1.75, 1.95, k) + s[1], lerp(3.6, 2.35, k)], [0, lerp(1.75, 1.88, k), 0]);
    return { dof: { focus: c.position.distanceTo(V(0, 1.9, 0.1)), aperture: 0.0012, maxblur: 0.006 }, bloom: 0.55 };
  } };
}
// 9: what a crumple zone does
function crumple({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [5, 8, 4] });
  const M = materials(), wall = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.7, 0.6), new THREE.MeshStandardMaterial({ color: 0xc9c6bf, roughness: 0.9 })); wall.position.set(0, 0.85, 0.3); wall.castShadow = wall.receiveShadow = true; scene.add(wall);
  const cr = car(); scene.add(cr);
  const TH = 0.42, sp = sparks(90, { speed: 2.6, spread: 1.5, gravity: -5, life: 0.7, size: 0.045, seed: 23, dir: V(0.8, 0.6, -0.6) }); sp.position.set(0.7, 0.6, -0.05); scene.add(sp);
  const du = dust(16, 9, 0.35, 0.9); du.position.set(0.3, 0.5, -0.1); scene.add(du);
  const c = cam(48);
  return { scene, camera: c, update(t) {
    const it = t - TH, k = it > 0 ? easeOut(range(it, 0, 0.8)) : 0; cr.crumple(k);
    cr.position.z = (it < 0 ? it * 8 : 0) - cr.front; sp.update(it * 0.7); du.update(it);
    const s = shake(t, it > 0 ? 1 + 6 * Math.exp(-it * 4) : 1, 4), q = t / 1.55;
    place(c, [lerp(6.4, 5.6, q) + s[0], lerp(2.0, 1.8, q) + s[1], lerp(-0.2, -0.5, q)], [0, 0.55, lerp(-1.3, -1.15, q)]);
    return { dof: { focus: 5.6, aperture: 0.0008, maxblur: 0.005 }, bloom: 0.5 };
  } };
}
// 10: the jolt goes straight into him
function jolt({ makeStage }) {
  const { scene, tr, tn, kn, u, lines } = rideScene(makeStage, { sunDir: [4, 7, 5] }); const c = cam(34);
  return { scene, camera: c, update(t) {
    const beat = Math.exp(-((t * 1.6) % 1) * 4);
    pinned(kn, t * 1.25, 1.7 + beat); tr.update(-t * 8.3); tn.roll(t * 16); tn.lamps(0.35); lines(t, 26, 0.3);
    u.uAmp.value = 0.75 + 0.25 * beat; u.uRadius.value = 0.65; u.uRings.value = 150; u.uSpot.value = 0.12 + 0.05 * beat; u.uTime.value = t * 1.4; u.uBlot.value = 0.9;
    const k = easeInOut(range(t, 0, 2.2)), s = shake(t * 2.4, 3 + 3 * beat);
    place(c, [lerp(-1.5, -0.95, k) + s[0], lerp(2.25, 2.1, k) + s[1], lerp(1.75, 1.35, k)], [0, lerp(1.95, 2.0, k), -0.02]);
    return { dof: { focus: c.position.distanceTo(V(0, 2.0, 0.1)), aperture: 0.003, maxblur: 0.008 }, bloom: 0.6 };
  } };
}
// 11: the train doesn't care
function passing({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 4, shadowSize: 9, sunDir: [6, 8, 6] });
  const kn = makeHuman('knight'); tn.add(kn.root); kn.root.position.copy(PIN);
  const c = cam(54);
  return { scene, camera: c, update(t) {
    pinned(kn, t, 1); tn.position.z = -13 + t * 17; tn.roll(t * 17); tn.lamps(0.7);
    const s = shake(t * 2, 2 + 5 * range(t, 0.4, 0.8));
    place(c, [2.7 + s[0], 0.75 + s[1], 6.2], [lerp(1.0, 0.1, range(t, 0, 0.7)), 2.0 + s[1], -2.5]);
    return { dof: { focus: 9, aperture: 0.0002, maxblur: 0.003 }, bloom: 0.6 };
  } };
}
// 12: the snail, faster than the speed the train lost
function snailShot({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 4, shadowSize: 0.5, sunDir: [3, 5, 2] });
  const X = 4.4, t2 = track(); t2.position.x = X; scene.add(t2);
  const sn = snail(), g = new THREE.Group(); g.add(sn); g.scale.setScalar(1.5); scene.add(g);
  const key = scene.userData.key; key.target.position.set(X + GAUGE, 0, 0); key.position.set(X + 3.75, 5, 2);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const z = -0.02 + t * 0.016; g.position.set(X + GAUGE, RAIL_Y, z); sn.update(t);
    tn.position.z = 6 + t * 15; tn.roll(t * 15); tn.lamps(0.5);
    const k = easeInOut(range(t, 0, 2.6)), s = shake(t, 0.12);
    place(c, [X + GAUGE + lerp(0.43, 0.35, k) + s[0], RAIL_Y + 0.085 + s[1], z + lerp(0.23, 0.2, k)], [X + GAUGE - 0.01, RAIL_Y + 0.026, z + 0.012]);
    return { dof: { focus: c.position.distanceTo(g.position), aperture: 0.03, maxblur: 0.014 }, bloom: 0.4 };
  } };
}
// 13: over to the viewer; same framing as the hook, so it loops
function next({ makeStage }) {
  const { scene, tr, tn } = railScene(makeStage, { wagons: 2 });
  const q = questionBox(); scene.add(q);
  const c = cam(44);
  return { scene, camera: c, update(t) {
    const pop = range(t, 0.05, 0.5), e = 1 + Math.sin(pop * Math.PI * 1.5) * 0.28 * (1 - pop) - (1 - easeOut(pop));
    q.scale.setScalar(Math.max(0.001, e)); q.position.set(-0.05, 1.3 + Math.sin(t * 3) * 0.05, 0); q.rotation.set(0, 0.35 + Math.sin(t * 1.7) * 0.5, 0);
    tn.position.z = -50 + t * 8.6; tn.roll(t * 11); tn.lamps(0.75);
    const k = t / 2.7, s = shake(t, 1);
    place(c, [0.62 + s[0], 0.8 + s[1], lerp(4.5, 4.1, k)], [0.17, 1.35, 0]);
    return { dof: { focus: 3.6, aperture: 0.0006, maxblur: 0.005 }, bloom: 0.5 };
  } };
}

export const SHOTS = [
  { start: 0, end: 1.84, build: hook },
  { start: 1.84, end: 3.7, build: swordShot },
  { start: 3.7, end: 5.16, build: arrowShot },
  { start: 5.16, end: 8.18, build: maceShot },
  { start: 8.18, end: 10.85, build: reveal },
  { start: 10.85, end: 12.8, build: closing },
  { start: 12.8, end: 15.65, build: impact },
  { start: 15.65, end: 18.44, build: ride },
  { start: 18.44, end: 19.98, build: crumple },
  { start: 19.98, end: 22.2, build: jolt },
  { start: 22.2, end: 23.2, build: passing },
  { start: 23.2, end: 25.82, build: snailShot },
  { start: 25.82, end: DURATION + 1, build: next },
];
