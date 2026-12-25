import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import * as Y from "./props4.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if the ocean'],
  [0.80, 'vanished'],
  [1.36, 'while you were'],
  [1.84, 'swimming?'],
  [2.48, 'The sea floor'],
  [3.36, 'is more than'],
  [3.92, 'two miles below'],
  [4.80, 'you'],
  [5.20, 'So you drop'],
  [6.08, 'And you keep'],
  [6.64, 'dropping'],
  [7.12, 'for over a minute'],
  [8.00, 'Whales and sharks'],
  [8.96, 'are falling right'],
  [9.84, 'beside you'],
  [10.56, 'Below'],
  [11.04, 'millions of lost'],
  [11.76, 'shipwrecks suddenly'],
  [12.72, 'appear'],
  [13.20, 'And if you'],
  [13.60, 'were over the deepest'],
  [14.56, 'trench?'],
  [15.28, 'You\'d fall for three'],
  [16.24, 'whole minutes'],
  [17.12, 'Survive that'],
  [17.92, 'and it gets'],
  [18.56, 'worse'],
  [19.20, 'The ocean makes'],
  [20.08, 'about half of Earth\'s'],
  [21.12, 'oxygen'],
  [21.76, 'So next time'],
  [22.32, 'you swim'],
  [23.04, 'look down'],
  [23.52, 'and ask yourself'],
];
export const DURATION = 24.60;

const { hud, noGround, guy, pivot, flail, arch } = Y;
const fogged = (s, c = 0x6fa6d8, a = 12, b = 75) => { s.fog = new THREE.Fog(c, a, b); return s; };
// a round piece of sea with a rock-walled abyss under it
function abyss(R = 13, D = 46) { const g = new THREE.Group(), w = X.shaft(R, D); w.material.roughness = 1; const b = Y.seabed(40, 4, { amp: 1.3 }); b.position.y = -D + 0.5; const sh = new THREE.Shape(); sh.absarc(0, 0, 60, 0, 7); const h = new THREE.Path(); h.absarc(0, 0, R, 0, Math.PI * 2, true); sh.holes.push(h); const top = new THREE.Mesh(new THREE.ShapeGeometry(sh, 64).rotateX(-Math.PI / 2), std(0xe8d49a, 1)); top.receiveShadow = true; g.add(w, b, top); const r = rng(5); for (let i = 0; i < 26; i++) { const a = r() * 6.283, q = 0.5 + r() * 1.3; const o = new THREE.Mesh(new THREE.IcosahedronGeometry(q, 1), std([0x6e5035, 0x84613f, 0x5b412c][i % 3], 1)); o.position.set(Math.cos(a) * R, -r() * 14 - 1, Math.sin(a) * R); g.add(o); } g.bed = b; g.wall = w; return g; }
const swim = (m, t, k = 1) => { const a = t * 5.5; m.setPose({ neck: [-0.75, 0.1 * Math.sin(a), 0], lSh: [-2.7 + 1.0 * Math.sin(a) * k, 0, 0.5 + 0.5 * Math.cos(a) * k], rSh: [-2.7 + 1.0 * Math.sin(a + Math.PI) * k, 0, -0.5 - 0.5 * Math.cos(a + Math.PI) * k], lEl: [-0.4, 0, 0], rEl: [-0.4, 0, 0], lHip: [0.3 * Math.sin(a * 2), 0, 0.12], rHip: [-0.3 * Math.sin(a * 2), 0, -0.12], lKn: [0.25, 0, 0], rKn: [0.25, 0, 0], lAn: [0.9, 0, 0], rAn: [0.9, 0, 0] }); };
const trunks = () => guy({ top: 0x18a79d, legs: 0xf2a21c });
// t < 0: swimming (last shot); t = 0: the water is already dropping away under him
function vanish(makeStage, off) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-4, 9, 5] }), A = abyss(), sea = Y.seaTop(40, 0.93, 90), p = pivot(trunks(), 1.0), c = cam(50), dr = Y.drops(110, 4, 9), cl = Y.cloudField(12, 7, { r0: 30, r1: 48, H: 20 }); cl.position.y = 14; noGround(scene); fogged(scene, 0x9cc4e8, 22, 90); scene.add(A, sea, p, cl, dr);
  return { scene, camera: c, update(t0) { const t = t0 + off, v = Math.max(0, t + 0.12), d = 26 * v * v + 1.2 * smooth(range(t, -0.3, 0)); sea.update(t + 5, 1 + 2 * range(t, -0.4, 0)); sea.position.y = -d; sea.scale.setScalar(1); sea.visible = d < 44; sea.material.opacity = 0.93 * (1 - range(d, 26, 44)); const bob = 0.06 * Math.sin(t * 3); const F = Math.max(0, t - 1.25), y = 0.05 + bob * (t < 0 ? 1 : 0) - 7 * F * F; const k = smooth(range(t, -0.05, 0.3)); p.position.set(0, y, 0); if (t < 0.1) swim(p.m, t + 3, 1); else if (t < 1.25) p.m.setPose({ neck: [lerp(-0.75, 0.55, smooth(range(t, 0.25, 0.6))), 0, 0], lSh: [-0.5 + 0.1 * Math.sin(t * 16), 0, 1.35], rSh: [-0.5 - 0.1 * Math.sin(t * 16), 0, -1.35], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0], lHip: [-0.3 + 0.5 * Math.sin(t * 17), 0, 0.12], rHip: [-0.3 - 0.5 * Math.sin(t * 17), 0, -0.12], lKn: [0.8, 0, 0], rKn: [0.8, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0] }); else flail(p.m, t, 1, { lSh: [0, 0, 2.6], rSh: [0, 0, -2.6], neck: [-0.3, 0, 0] }); p.rotation.set(lerp(1.35, 0.25, k), 0.35, 0); p.m.setMouth(t < 0 ? 0.25 : 0.15 + 0.75 * smooth(range(t, 0.5, 0.8))); dr.field(-t * 5); dr.visible = t > -0.02 && t < 0.9; dr.position.y = -3.6 - d * 0.35; const s = shake(t, 1.5 + 6 * range(t, 0, 0.1) * Math.exp(-Math.max(0, t) * 3)), q = smooth(range(t, -0.4, 0.25)), z = smooth(range(t, 1.2, 1.9)); place(c, [1.2 + s[0], lerp(1.5, 3.1, q) + 0.9 * z + s[1], lerp(4.0, 4.9, q) - 1.4 * z], [0, lerp(0.15, -0.75, q) - 3.2 * z, 0]); return { bloom: 0.35 }; } };
}
const hook = ({ makeStage }) => vanish(makeStage, 0), loop = ({ makeStage }) => vanish(makeStage, -1.55);
function depth({ makeStage }) { // sinking along the wall of the empty sea
  const scene = makeStage({ shadowSize: 6, sunDir: [-2, 6, 9] }), w = X.shaft(9, 70), p = pivot(trunks()), c = cam(50), h = hud(scene, 1100, 300), b = Y.seabed(40, 7, { amp: 1.2 }), T = []; noGround(scene); fogged(scene, 0x7fb0dc, 14, 46); scene.add(w, p, b); b.position.y = -44; const ln = rbox(0.07, 46, 0.05, std(0xffffff, 0.5, 0, { emissive: 0xffffff, emissiveIntensity: 0.4 }), [1.3, -21, 0], 0.01); scene.add(ln); for (let i = 0; i < 24; i++) scene.add(rbox(i % 5 ? 0.35 : 0.8, 0.07, 0.05, ln.material, [1.3, -i * 1.9, 0], 0.01)); for (let i = 0; i < 40; i++) { const a = 2.2 + (i * 0.618 % 1) * 1.9, y = -i * 1.1, q = 0.4 + (i * 0.37 % 1) * 0.9; const o = new THREE.Mesh(new THREE.IcosahedronGeometry(q, 1), std([0x6e5035, 0x84613f, 0x5b412c][i % 3], 1)); o.position.set(Math.sin(a) * 8.7, y, Math.cos(a) * 8.7); scene.add(o); }
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0.15, 2.45)), y = -41.5 * k; flail(p.m, t, 1); p.position.set(-0.5, 0.4 - 0.4 * t, 0); p.rotation.set(1.0, 0.3, 0.1 * Math.sin(t * 5)); p.m.setMouth(0.85); h.write((2.3 * k).toFixed(1) + ' MILES', '#ffe14a'); h.at(c, 0, 0.67, 0.12, easeOut(range(t, 0.1, 0.3))); const s = shake(t, 2); place(c, [0.3 + s[0], y + 1.0 + s[1], 5.4], [0, y - 0.6 - 1.2 * Math.sin(k * Math.PI), 0]); return { bloom: 0.4 }; } };
}
function wallFall(makeStage, o = {}) { const scene = makeStage({ shadowSize: 3, sunDir: [2, 9, 5], ...o }), w = X.shaft(o.R || 7, 80), p = pivot(trunks()), wi = Y.wind(scene, 26, 4, 1.0, 0xbfe6ff), dr = Y.drops(60, 8, 7); w.position.y = 0; w.position.y = 0; noGround(scene); scene.add(w, p, dr); const fly = d => { w.tex.offset.y = -d / 7; wi(d, 0.35, 1.8); dr.field(d * 0.12); }; return { scene, w, p, wi, dr, fly }; }
function dropA({ makeStage }) {
  const { scene, p, fly, w } = wallFall(makeStage), c = cam(52); w.position.y = 5;
  return { scene, camera: c, update(t) { fly(12 * t + 8 * t * t); flail(p.m, t + 4, 1); p.rotation.set(1.2, 0.25 * Math.sin(t * 2), 0.15 * Math.sin(t * 3)); p.m.setMouth(0.9); const s = shake(t, 3 + 2 * t); place(c, [0.6 + s[0], -1.6 + s[1], 2.6], [0, 0.32, 0]); return { bloom: 0.4 }; } };
}
function dropB({ makeStage }) {
  const { scene, p, fly, w } = wallFall(makeStage, { R: 6 }), c = cam(56), h = hud(scene, 900, 300), b = Y.seabed(40, 7, { amp: 1.2 }); fogged(scene, 0x5f8fbc, 10, 70); w.position.y = 10; scene.add(b); p.rotation.set(1.45, 0, 0);
  return { scene, camera: c, update(t) { fly(30 * t); b.position.y = -50 + 6 * t; arch(p.m, t); p.rotation.set(1.45, 0.3 * Math.sin(t * 2), 0.1 * Math.sin(t * 3)); const n = Math.round(lerp(30, 72, easeOut(range(t, 0.05, 1.25)))); h.write(n < 60 ? `0:${String(n).padStart(2, '0')}` : `1:${String(n - 60).padStart(2, '0')}`, n < 60 ? '#ffe14a' : '#ff6b4a', '#10131a', 0.7); h.at(c, 0, 0.66, 0.135); const s = shake(t, 4); place(c, [s[0], 3.6 + s[1], -1.0], [0, 0, -0.1]); return { bloom: 0.35 }; } };
}
function friends({ makeStage }) {
  const { scene, p, fly, w } = wallFall(makeStage, { R: 19 }), c = cam(54), wh = Y.whale(), s1 = Y.shark(), s2 = Y.shark(), F = [0xff8a1f, 0x3fb7e8, 0xf5d020, 0xe8577a, 0x8dd35f].map(Y.fish), tu = turtle(); fogged(scene, 0x6fa6d8, 12, 50); w.position.y = 20; scene.add(wh, s1, s2, tu, ...F); wh.scale.setScalar(0.95); tu.scale.setScalar(0.8);
  return { scene, camera: c, update(t) { fly(22 * t); flail(p.m, t + 2, 0.8, { neck: [-0.2, 1.1 * Math.sin(t * 2.6), 0] }); p.position.set(0, -0.55, 0.9); p.rotation.set(1.1, 0.35, 0); p.m.setMouth(0.85); wh.position.set(0.7, 2.6 + 0.2 * Math.sin(t * 2), -10.5); wh.rotation.set(0.35 + 0.1 * Math.sin(t * 2), 0.75 + 0.1 * t, 0.25 * Math.sin(t * 1.5)); wh.swim(t * 5, 1.2); s1.position.set(lerp(-3.0, -0.95, easeOut(range(t, 0.25, 0.9))), 1.3 + 0.1 * Math.sin(t * 4), -0.6); s1.rotation.set(0.3, 0.9 + 0.2 * Math.sin(t * 9), 0.3); s2.position.set(1.45, -1.55 + 0.15 * Math.sin(t * 5 + 1), -0.5); s2.rotation.set(-0.4, -0.7 + 0.2 * Math.sin(t * 9 + 2), -0.3); tu.position.set(-1.05, -1.5 + 0.1 * Math.sin(t * 3), 0.3); tu.rotation.set(0.5, 1 + t, 0.4); F.forEach((f, i) => { f.position.set(Math.sin(i * 2.4) * 1.15, 1.9 - i * 0.72 + 0.12 * Math.sin(t * 6 + i), 0.5 + 0.4 * Math.cos(i * 3)); f.rotation.set(0.3, i * 2 + 0.6 * Math.sin(t * 20 + i), 0.5 * Math.sin(t * 7 + i)); f.scale.setScalar(1.15); }); const s = shake(t, 3); place(c, [s[0], -0.35 + s[1], 5.1], [0, 0.15, 0]); return { bloom: 0.35 }; } };
}
function wrecks({ makeStage }) {
  const scene = makeStage({ shadowSize: 12, sunDir: [-7, 10, 5] }), b = Y.seabed(110, 4, { amp: 1.4, seg: 130 }), W = [], c = cam(50), h = hud(scene, 1120, 300), h2 = hud(scene, 1500, 230), r = rng(9); noGround(scene); fogged(scene, 0x9cc4e8, 16, 66); scene.add(b); mood(scene, { top: 0x4f93d8, mid: 0x7fb4e6, horizon: 0x9cc4e8, floor: 0x9cc4e8 }); const w0 = wreck0(); for (let i = 0; i < 17; i++) { const a = i ? w0.clone() : w0, x = i ? (i % 2 ? 1 : -1) * (3.2 + r() * 14) : -0.9, z = i ? -3 - i * 2.6 : 0.5; a.position.set(x, b.h(x, z) - 0.15, z); a.rotation.set(0.1 * (r() - 0.5), i ? r() * 6.28 : 0.55, (r() - 0.5) * 0.55); W.push(a); scene.add(a); }
  return { scene, camera: c, update(t) { const k = easeOut(range(t, 0, 0.55)); W.forEach((a, i) => { const e = easeOut(range(t, 0.05 + i * 0.05, 0.5 + i * 0.05)); a.position.y = b.h(a.position.x, a.position.z) - 0.15 - 3 * (1 - e); }); h.write('3,000,000', '#ffe14a', '#10131a', 0.7); h.at(c, 0, 0.7, 0.12, easeOut(range(t, 0.5, 0.75))); h2.write('SHIPWRECKS (EST.)', '#ffffff', '#1d5f9c', 0.55); h2.at(c, 0, 0.51, 0.065, easeOut(range(t, 1.15, 1.4))); const s = shake(t, 1.5); place(c, [2.6 - 0.9 * t + s[0], 5.6 - 0.3 * t + s[1], 13.5 - 0.7 * t], [-0.3, 1.6, -1]); return { bloom: 0.35 }; } };
}
const wreck0 = () => Y.wreck(2);
function trench({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [2, 9, 2] }), w = X.shaft(4.4, 80), p = pivot(trunks()), c = cam(58), R = [], r = rng(3); mood(scene, { top: 0x0b1a33, mid: 0x0b1a33, horizon: 0x0b1a33, floor: 0x02040a, hemi: 0.9, env: 0.6 }); noGround(scene); fogged(scene, 0x02040c, 5, 46); scene.add(w, p); w.position.y = 6; for (let i = 0; i < 60; i++) { const a = r() * 6.283, q = 0.6 + r() * 1.1, o = new THREE.Mesh(new THREE.IcosahedronGeometry(q, 1), std([0x4e4a55, 0x3d3a46, 0x5f5a66][i % 3], 1)); o.a = a; o.y0 = r() * 60; o.position.set(Math.cos(a) * 4.5, 0, Math.sin(a) * 4.5); scene.add(o); R.push(o); } w.material.color.set(0x7f86a0); 
  return { scene, camera: c, update(t) { const d = 14 * t + 5 * t * t; w.tex.offset.y = -d / 7; R.forEach(o => { o.position.y = (o.y0 + d) % 60 - 54; }); flail(p.m, t + 3, 1); p.position.y = 0.6 - 0.9 * t; p.rotation.set(1.45, 0.35 * Math.sin(t * 2), 0.2 * Math.sin(t * 3)); const s = shake(t, 4); place(c, [s[0], 4.3 + s[1], -1.0], [0, 0, -0.05]); return { bloom: 0.4, exposure: 1.15 }; } };
}
function three({ makeStage }) {
  const { scene, p, fly, w } = wallFall(makeStage, { R: 6 }), c = cam(48), h = hud(scene, 900, 300), h2 = hud(scene, 1200, 230), J = []; mood(scene, { top: 0x050a18, mid: 0x07122a, horizon: 0x0c1f44, floor: 0x02040a, hemi: 0.6, env: 0.5, key: 0.7 }); w.material.color.set(0x55607f); w.position.y = 20; for (let i = 0; i < 9; i++) { const g = new THREE.Group(), cc = [0x4fd8ff, 0xb77bff, 0x6affc8][i % 3], m = std(cc, 0.2, 0, { transparent: true, opacity: 0.75, emissive: cc, emissiveIntensity: 1.1 }); const d = new THREE.Mesh(new THREE.SphereGeometry(0.2, 24, 14, 0, 7, 0, 1.7), m); g.add(d); for (let k = 0; k < 5; k++) g.add(rod(V(Math.cos(k * 1.26) * 0.12, 0, Math.sin(k * 1.26) * 0.12), V(Math.cos(k * 1.26) * 0.16, 0.75, Math.sin(k * 1.26) * 0.16), 0.008, m, 6)); g.scale.y = 1; scene.add(g); J.push(g); }
  return { scene, camera: c, update(t) { fly(30 * t); flail(p.m, t, 0.35, { neck: [-0.4, 0.6 * Math.sin(t * 2), 0], lSh: [-1.0, 0, 0.7], rSh: [-1.0, 0, -0.7], lEl: [-1.7, 0, 0], rEl: [-1.7, 0, 0] }); p.rotation.set(1.35, 1.2, 0.05 * Math.sin(t * 2)); p.position.y = 0.05; p.m.setMouth(0.15); J.forEach((g, i) => { g.position.set((i % 2 ? 1 : -1) * (0.9 + (i * 0.37 % 1) * 1.1), ((i * 0.77 + t * 0.7) % 5) - 2.4, -0.8 - (i * 0.61 % 1) * 1.8); g.rotation.z = 0.2 * Math.sin(t * 3 + i); }); const n = Math.round(lerp(75, 183, easeInOut(range(t, 0.1, 1.5)))); h.write(`${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`, '#ff6b4a', '#10131a', 0.7); h.at(c, 0, 0.69, 0.135); h2.write('36,000 FT DEEP', '#8fe0ff', '#0d2a52', 0.6); h2.at(c, 0, 0.49, 0.07, easeOut(range(t, 0.25, 0.45))); const s = shake(t, 2); place(c, [s[0], -0.2 + s[1], 3.9], [0, 0.15, 0]); return { bloom: 0.9, exposure: 1.2 }; } };
}
function bounce({ makeStage }) {
  const scene = makeStage({ shadowSize: 9, sunDir: [-5, 10, 6] }), b = Y.seabed(80, 4, { amp: 1.2 }), wh = Y.whale(), p = pivot(trunks()), d = dust(20, 4, 0.7, 2), c = cam(50); noGround(scene); fogged(scene, 0x9cc4e8, 18, 70); scene.add(b, wh, p, d); wh.position.set(-0.2, 1.25, -0.6); wh.rotation.set(0, 0.95, 0.12); wh.scale.setScalar(1.15);
  return { scene, camera: c, update(t) { const T = 0.45, u = t - T; let y, x = 0; if (u < 0) y = 2.95 - u * 13; else { const v = Math.min(u, 1.02); y = 2.95 + 5.2 * v - 5.1 * v * v; x = 1.15 * u; } const sq = u > 0 ? 0.3 * Math.exp(-u * 4) * Math.cos(u * 14) : 0; wh.scale.set(1.15 * (1 + sq * 0.4), 1.15 * (1 - sq), 1.15); wh.swim(t * 6, 0.4 + (u > 0 ? 1.5 * Math.exp(-u * 2) : 0)); p.position.set(x, y, 0.55); p.rotation.set(u < 0 ? 1.4 : 1.4 - u * 5.5, 0.5, 0); flail(p.m, t, 1); p.m.setMouth(0.95); d.position.set(0, 2.6, 0.6); d.update(u); const s = shake(t, 1.5 + (u > 0 ? 9 * Math.exp(-u * 6) : 0)); place(c, [0.4 + s[0], 3.8 + s[1], 13.5], [0, 2.3, 0]); return { bloom: 0.35 }; } };
}
function gauge(scene) { const c = document.createElement('canvas'); c.width = 900; c.height = 190; const x = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const h = hud(scene, 900, 190); h.material.map = t; h.set = v => { x.clearRect(0, 0, 900, 190); x.fillStyle = '#10131a'; x.beginPath(); x.roundRect(4, 4, 892, 182, 50); x.fill(); x.fillStyle = '#2b3240'; x.beginPath(); x.roundRect(255, 50, 600, 90, 30); x.fill(); x.fillStyle = v > 0.7 ? '#5ad1ff' : '#ff6b4a'; x.beginPath(); x.roundRect(255, 50, 600 * v, 90, 30); x.fill(); x.font = '900 100px Cap, sans-serif'; x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText('O', 60, 92); x.font = '900 62px Cap, sans-serif'; x.fillText('2', 145, 122); x.font = '900 66px Cap, sans-serif'; x.textAlign = 'center'; x.fillText(Math.round(v * 100) + '%', 555, 98); x.textAlign = 'left'; t.needsUpdate = true; }; return h; }
function oxygen({ makeStage }) {
  const { scene, st } = Y.space(makeStage), e = Y.planet(2), c = cam(40), g = gauge(scene), dry = std(0xb98a55, 0.95); scene.add(e); const d = new THREE.Mesh(new THREE.SphereGeometry(1.985, 96, 64), dry); e.ball.add(d); const im = e.ball.material.map.image, k2 = document.createElement('canvas'); k2.width = 2048; k2.height = 1024; const q = k2.getContext('2d'); q.drawImage(im, 0, 0); const px = q.getImageData(0, 0, 2048, 1024), o = px.data; for (let i = 0; i < o.length; i += 4) if (o[i + 2] > 150 && o[i] < 80) { const n = 18 * Math.sin(i * 0.0007) + 14 * Math.sin((i >> 2) % 2048 * 0.05) * Math.sin(i / 8192 * 0.06); o[i] = 176 + n; o[i + 1] = 128 + n; o[i + 2] = 78 + n * 0.6; } q.putImageData(px, 0, 0); const mt = new THREE.CanvasTexture(k2); mt.colorSpace = THREE.SRGBColorSpace; const m2 = std(0xffffff, 0.9, 0, { map: mt, transparent: true, opacity: 0 }); const s2 = new THREE.Mesh(new THREE.SphereGeometry(2.006, 96, 64), m2); e.ball.add(s2);
  return { scene, camera: c, update(t) { e.rotation.y = 0.5 + t * 0.35; const k = smooth(range(t, 0.25, 1.5)); m2.opacity = k; e.children[1].material.opacity = 0.32 * (1 - 0.8 * k); g.set(1 - 0.5 * smooth(range(t, 0.8, 2.0))); g.at(c, 0, 0.67, 0.095, easeOut(range(t, 0.15, 0.4))); st.rotation.y = t * 0.04; const s = shake(t, 0.8 + 2 * k); place(c, [s[0], 0.25 + s[1], 11.4 - 0.5 * t], [0, 0.05, 0]); return { bloom: 0.6 }; } };
}
function calm({ makeStage }) { // from above: something big under the swimmer
  const scene = makeStage({ shadowSize: 6, sunDir: [-3, 9, 4] }), sea = Y.seaTop(40, 0.72, 100, 0x1f93d2), dp = new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2), std(0x0a4a86, 1)), p = pivot(trunks()), wh = Y.whale(), c = cam(50); noGround(scene); dp.position.y = -9; scene.add(sea, dp, p, wh); wh.scale.setScalar(0.8);
  return { scene, camera: c, update(t) { sea.update(t + 2, 1); swim(p.m, t, 1); p.position.set(0, 0.0, -0.4 + 0.35 * t); p.rotation.set(1.4, 0, 0.08 * Math.sin(t * 5.5)); wh.position.set(lerp(-2.2, 1.6, t / 1.3), -2.6, lerp(-5, 4.0, t / 1.3)); wh.rotation.set(0, 0.35, 0); wh.swim(t * 5, 1); const s = shake(t, 1.2); place(c, [s[0], 6.2 + s[1], -0.9], [0, 0, 0.1]); return { bloom: 0.35 }; } };
}
export const FADES = [];
export const SHOTS = [
  { start: 0, end: 2.42, build: hook },
  { start: 2.42, end: 5.12, build: depth },
  { start: 5.12, end: 6.55, build: dropA },
  { start: 6.55, end: 7.96, build: dropB },
  { start: 7.96, end: 10.52, build: friends },
  { start: 10.52, end: 13.15, build: wrecks },
  { start: 13.15, end: 15.15, build: trench },
  { start: 15.15, end: 17.08, build: three },
  { start: 17.08, end: 18.98, build: bounce },
  { start: 18.98, end: 21.74, build: oxygen },
  { start: 21.74, end: 23.05, build: calm },
  { start: 23.05, end: DURATION + 1, build: loop },
];
