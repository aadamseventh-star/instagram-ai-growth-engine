import * as THREE from 'three';
import { makeHuman, standArmor, lerpPose } from './human.js';
import { sword, stand, glowSprite, sparks, streak, rippleOverlay } from './props.js';
import { materials } from './materials.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { train, track, car, snail, questionBox, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z } from './trainprops.js';
export const toWorld = (obj, v) => obj.localToWorld(v.clone());
export function surfaceHit(scene, target, from, to) {
  scene.updateMatrixWorld(true);
  const rc = new THREE.Raycaster(from, to.clone().sub(from).normalize(), 0, 10);
  const hits = rc.intersectObject(target, false);
  if (!hits.length) return { point: to.clone(), normal: from.clone().sub(to).normalize() };
  const n = hits[0].face.normal.clone().transformDirection(target.matrixWorld);
  return { point: hits[0].point, normal: n };
}
export function idle(t, k = 1) { return Math.sin(t * 1.6) * 0.012 * k; }

// relaxed standing pose
export const STAND = {
  lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0],
  lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07],
};
export function standPose(h, t, extra = {}) {
  const p = { ...STAND, ...extra };
  p.chest = [idle(t) + (extra.chest?.[0] || 0), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  h.setPose(p);
}


export const REST = V(0, 0, 0);
// arms crossed behind a proud chest
export function proud(h, t, x = {}) {
  h.setPose({ ...STAND, lHip: [0, 0, 0.13], rHip: [0, 0, -0.13], lAn: [0, 0, -0.13], rAn: [0, 0, 0.13], chest: [-0.05 + idle(t), 0, 0], ...x });
  for (const [s, k] of [[1, 'l'], [-1, 'r']]) {
    h.root.updateMatrixWorld(true);
    ikArm(h, k, h.root.localToWorld(V(s * 0.24, 1.0, 0.06)), h.root.localToWorld(V(s * 0.9, 1.15, -0.25)), h.root.localToWorld(V(-s, 0, 0)).sub(h.root.localToWorld(REST.clone())));
  }
}
export function railScene(makeStage, { wagons = 0, shadowSize = 7, sunDir = [-4, 7, 5] } = {}) {
  const scene = makeStage({ shadowSize, sunDir });
  const tr = track(); scene.add(tr);
  const tn = train(wagons); scene.add(tn);
  return { scene, tr, tn };
}
// knight pinned to the nose: root sits at the nose, limbs trail
export function pinned(kn, t, amp = 1) {
  const w = (f, p) => Math.sin(t * f + p) * 0.07 * amp;
  kn.setPose({
    spine: [0.1 + w(17, 0), 0, w(13, 1)], chest: [-0.1, 0, w(11, 2)], neck: [0.25 + w(23, 0) * 1.5, w(19, 1), 0], head: [0.12, 0, w(21, 2)],
    lSh: [-0.35 + w(15, 0), 0, 1.25 + w(12, 1)], rSh: [-0.35 + w(14, 2), 0, -1.3 + w(13, 0)], lEl: [-0.5 + w(18, 1), 0, 0], rEl: [-0.45 + w(16, 3), 0, 0],
    lHip: [-0.75 + w(12, 3), 0, 0.28], rHip: [-0.55 + w(13, 1), 0, -0.3], lKn: [0.75 + w(17, 2), 0, 0], rKn: [0.5 + w(15, 1), 0, 0], lAn: [0.3, 0, 0], rAn: [0.3, 0, 0],
  });
}
export const PIN = V(0, 0.62, NOSE_Z + 0.27);
export function speedLines(scene, n, seed) {
  const L = [];
  for (let i = 0; i < n; i++) { const s = streak(0xffffff); s.material.blending = THREE.NormalBlending; scene.add(s); const h = (k) => { const v = Math.sin(seed * 91 + i * 127.1 + k * 311.7) * 43758.5; return v - Math.floor(v); }; L.push([s, (i % 2 ? 1 : -1) * (1.7 + h(1) * 2.4), 0.6 + h(2) * 4, h(3) * 14, 0.8 + h(4) * 1.4]); }
  return (t, v, op) => { for (const [s, x, y, z0, len] of L) { const z = 6 - ((z0 + t * v) % 14); s.set(V(x, y, z), V(x, y, z - len), 0.012, op); } };
}


export const CROUCH = { drop: -0.2, spine: [0.45, 0, 0], neck: [-0.3, 0, 0], lHip: [-0.95, 0, 0.1], rHip: [-0.95, 0, -0.1], lKn: [1.35, 0, 0], rKn: [1.35, 0, 0], lAn: [-0.45, 0, 0], rAn: [-0.45, 0, 0], lSh: [0.6, 0, 0.25], rSh: [0.6, 0, -0.25], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0] };
export const AIR = { spine: [-0.08, 0, 0], lHip: [-0.35, 0, 0.12], rHip: [-0.1, 0, -0.12], lKn: [0.75, 0, 0], rKn: [0.5, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0], lSh: [-0.6, 0, 1.7], rSh: [-0.6, 0, -1.7], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0] };
export const REST_POSE = { lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07] };
// a jump: crouch before t0, airborne for `air` seconds, crouch on landing. Returns the height.
export function jump(h, t, t0, air, height, extra = {}) {
  const u = (t - t0) / air; let p, y = 0;
  if (u <= 0) p = lerpPose(REST_POSE, CROUCH, smooth(range(t, t0 - 0.4, t0 - 0.08)) * (1 - 0.6 * range(t, t0 - 0.08, t0)));
  else if (u < 1) { y = height * 4 * u * (1 - u); p = lerpPose(lerpPose(CROUCH, AIR, smooth(u * 4)), REST_POSE, smooth(range(u, 0.7, 1))); }
  else { const k = (t - t0 - air); p = lerpPose(REST_POSE, CROUCH, Math.sin(range(k, 0, 0.4) * Math.PI) * 0.8); }
  h.setPose({ ...p, ...extra }); return y;
}
export function run(h, t, rate = 2.6) {
  const a = t * rate * Math.PI * 2, s = Math.sin(a), c = Math.cos(a), k = x => Math.max(0, x);
  h.setPose({ drop: -0.05 + 0.06 * Math.abs(c), spine: [0.22, 0.12 * s, 0], chest: [0.05, -0.2 * s, 0], neck: [-0.15, 0.08 * s, 0],
    lHip: [-0.35 - 0.8 * s, 0, 0.05], rHip: [-0.35 + 0.8 * s, 0, -0.05], lKn: [0.35 + 1.1 * k(c), 0, 0], rKn: [0.35 + 1.1 * k(-c), 0, 0], lAn: [-0.1, 0, 0], rAn: [-0.1, 0, 0],
    lSh: [0.85 * s, 0, 0.16], rSh: [-0.85 * s, 0, -0.16], lEl: [-1.35, 0, 0], rEl: [-1.35, 0, 0] });
}
// recolour a plain human: shirt, forearms, trousers
export function dress(h, { top, fore, legs }) {
  const M = materials(), mk = c => c === 'skin' ? M.skin : new THREE.MeshStandardMaterial({ color: c, roughness: 0.85 });
  const SH = new THREE.MeshStandardMaterial({ color: 0x23262b, roughness: 0.6 }), T = mk(top), F = mk(fore), L = mk(legs), set = (g, m) => g.children.forEach(c => { if (c.isMesh && (c.material === M.cloth || c.material === M.clothGrey)) c.material = m; });
  set(h.j.spine, T); set(h.j.chest, T); for (const k of 'lr') { set(h.j[k + 'Sh'], T); set(h.j[k + 'El'], F); set(h.j[k + 'Hip'], L); set(h.j[k + 'Kn'], L); set(h.j[k + 'An'], L); h.j[k + 'An'].traverse(o => { if (o.isMesh && o.material === M.skin) o.material = SH; }); }
  return h;
}
export function mood(scene, { top, mid, horizon, floor, key = 1, hemi = 1, env = 1 }) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(horizon); u.floorC.value.set(floor);
  scene.traverse(o => { if (o.isHemisphereLight) o.intensity *= hemi; if (o.isDirectionalLight) o.intensity *= key; }); scene.environmentIntensity = env;
}
export function person(outfit) { const h = makeHuman(outfit); return h; }
export { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, questionBox, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose };
