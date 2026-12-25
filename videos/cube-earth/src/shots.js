import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import * as Y from "./props4.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if Earth'],
  [0.56, 'was a cube?'],
  [1.36, 'In the middle'],
  [1.84, 'of each side'],
  [2.80, 'life feels normal'],
  [4.00, 'But walk toward'],
  [4.72, 'the edge'],
  [5.44, 'and flat ground'],
  [6.40, 'feels like climbing'],
  [7.44, 'a mountain'],
  [8.16, 'Because gravity still'],
  [9.12, 'pulls you toward'],
  [10.00, 'the center'],
  [10.56, 'So all the water'],
  [11.36, 'slides into six'],
  [12.32, 'giant round seas'],
  [13.44, 'The air slides'],
  [14.32, 'with it'],
  [14.88, 'So the corners'],
  [15.68, 'stick right out'],
  [16.40, 'into space'],
  [17.20, 'And it can\'t'],
  [17.92, 'last'],
  [18.48, 'Gravity would crush'],
  [19.36, 'it back into'],
  [19.92, 'a ball'],
  [20.64, 'So'],
  [20.80, 'would you live'],
  [21.28, 'in the middle'],
  [21.84, 'or on the edge?'],
  [22.88, 'Think about it'],
];
export const DURATION = 23.64;

const { hud, noGround, guy, pivot } = Y;
const tiny = (s = 0.2, o) => { const m = guy(o), g = new THREE.Group(); m.root.scale.setScalar(s); g.add(m.root); g.m = m; return g; };
// t < 0: a normal round Earth (last shot); t = 0: it snaps into a cube (hook)
function snap(makeStage, off) {
  const { scene, st } = Y.space(makeStage), q = Y.cubeEarth(1.5), pl = Y.planet(1.86), c = cam(40), fl = glowSprite(0xbfe4ff, 1), rg = Y.ringWave(0x8fd0ff, 3); scene.add(q, pl, fl, rg); q.rotation.order = pl.rotation.order = 'YXZ';
  return { scene, camera: c, update(t0) { const t = t0 + off, T = -0.12, u = t - T, on = u >= 0; q.visible = on; pl.visible = !on; q.air.visible = q.clouds.visible = u > 0.09; q.sea.visible = u > 0.05; const w = on ? 0.35 * Math.exp(-u * 7) * Math.cos(u * 26) : 0; q.morph(clamp(Math.exp(-Math.max(0, u) * 22) + w * 0.4, 0, 1)); q.scale.setScalar(1 + (on ? 0.2 * Math.exp(-u * 6) * Math.cos(u * 20) : 0)); q.rotation.set(0.5, 0.62 + 0.75 * t, 0); pl.rotation.set(0.5, 0.62 + 0.75 * t, 0); pl.scale.setScalar(1 + 0.05 * Math.sin(t * 60) * range(t, -0.5, T)); const f = Math.exp(-Math.abs(u) * (on ? 7 : 14)); fl.scale.setScalar(0.01 + 9 * f); fl.position.set(0, 0, 1.8); fl.material.opacity = 0.75 * f; rg.position.z = 0; rg.quaternion.copy(c.quaternion); rg.update(u, 5, 1.3); st.rotation.y = t * 0.05; const s = shake(t, 1 + 10 * f); place(c, [s[0], 0.25 + s[1], 12.4 - 1.0 * range(t, 0, 1.4)], [0, 0, 0]); return { bloom: 0.8 }; } };
}
const hook = ({ makeStage }) => snap(makeStage, 0), loop = ({ makeStage }) => snap(makeStage, -0.92);
function middle({ makeStage }) {
  const scene = makeStage({ shadowSize: 7, sunDir: [-5, 9, 6] }), m = guy({ top: 0xf2b632 }), h1 = X.house(0xf0d9a8, 0xb8412c), g = new THREE.Mesh(new THREE.PlaneGeometry(140, 140).rotateX(-Math.PI / 2), std(0x79b356, 1)), c = cam(44), cl = Y.cloudField(10, 7, { r0: 24, r1: 40, H: 16 }), mg = X.mug(), sea = Y.seaTop(60, 0.95, 70), h = hud(scene, 1024, 260); g.position.y = -0.02; g.receiveShadow = true; cl.position.y = 13; sea.position.set(0, -0.0, -38); scene.add(g, h1, m.root, cl, sea); h1.position.set(-2.5, 0, -4.5); for (let i = 0; i < 9; i++) { const t = X.palm(3.6 + i % 3, i + 1); t.position.set((i % 2 ? 1 : -1) * (2.7 + i * 0.7), 0, -5 - (i % 4) * 1.2); scene.add(t); } m.j.rWr.add(mg); mg.position.set(0, -0.09, 0.07); mg.rotation.x = 1.55;
  return { scene, camera: c, update(t) { sea.update(t); const w = Math.sin(t * 11); standPose(m, t, { lSh: [0, 0, 0.16 + 2.4 * smooth(range(t, 0.5, 0.8))], lEl: [-0.3, 0, 0.45 * w], rSh: [-0.5, 0, -0.15], rEl: [-1.5, 0, 0], neck: [0, 0.2 * Math.sin(t * 2), 0.06] }); m.setMouth(0.4); h.write('0° SLOPE', '#8dff9a'); h.at(c, 0, 0.67, 0.09, easeOut(range(t, 1.2, 1.4))); const s = shake(t, 1); place(c, [0.5 - 0.25 * t + s[0], 1.6 + s[1], 4.9 - 0.3 * t], [0, 1.4, 0]); return { bloom: 0.35 }; } };
}
function slope(makeStage, o = {}) { const scene = makeStage({ shadowSize: 6, sunDir: [-3, 9, 7] }), W = new THREE.Group(), r = rng(7), g = new THREE.Mesh(new THREE.PlaneGeometry(90, 90, 60, 60).rotateX(-Math.PI / 2), std(o.col || 0xa9824f, 1)), p = g.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, 0.12 * Math.sin(p.getX(i) * 1.7) * Math.cos(p.getZ(i) * 1.3) * (Math.abs(p.getZ(i)) > 1.2 ? 1 : 0)); g.geometry.computeVertexNormals(); g.receiveShadow = true; W.add(g); const L = []; for (let i = 0; i < 50; i++) { const q = 0.15 + r() * 0.6, k = new THREE.Mesh(new THREE.IcosahedronGeometry(q, 1), std([0x8a6a48, 0x9c7b55, 0x75563a][i % 3], 0.95)); k.castShadow = k.receiveShadow = true; const fr = r() < 0.3; if (fr) k.scale.setScalar(0.3); k.position.set(0, q * (fr ? 0.05 : 0.25), (fr ? 1.0 + r() * 0.8 : -1.6 - r() * 12)); W.add(k); L.push([k, r() * 24]); } noGround(scene); scene.add(W); return { scene, W, slide: d => L.forEach(([k, x]) => { k.position.x = ((x - d) % 24 + 24) % 24 - 12; }) }; }
const walk = (m, t, lean, k = 1) => { const a = t * 6, s = Math.sin(a), c = Math.cos(a), P = x => Math.max(0, x); m.setPose({ drop: -0.05, spine: [lean, 0, 0], neck: [-lean * 0.7, 0, 0], lHip: [-0.3 - lean * 0.6 - 0.5 * s * k, 0, 0.05], rHip: [-0.3 - lean * 0.6 + 0.5 * s * k, 0, -0.05], lKn: [0.35 + 0.7 * P(c), 0, 0], rKn: [0.35 + 0.7 * P(-c), 0, 0], lSh: [0.6 * s, 0, 0.15], rSh: [-0.6 * s, 0, -0.15], lEl: [-0.8, 0, 0], rEl: [-0.8, 0, 0] }); };
function climb1({ makeStage }) {
  const { scene, W, slide } = slope(makeStage, { col: 0x9aa552 }), m = guy(), c = cam(46), h = hud(scene, 1024, 260); scene.add(m.root); m.root.rotation.y = Math.PI / 2; m.j.root.add(new THREE.Group()); const bp = backpack(); bp.scale.setScalar(0.75); m.j.chest.add(bp);
  return { scene, camera: c, update(t) { const a = lerp(0.03, 0.42, smooth(range(t, 0.1, 1.8))); W.rotation.z = a; slide(t * 1.3); walk(m, t, 0.12 + a * 0.6); m.setMouth(0.15 + 0.5 * range(t, 0.9, 1.6)); h.write(Math.round(a * 57.3) + '° SLOPE', '#ffe14a'); h.at(c, 0, 0.67, 0.09, easeOut(range(t, 0.1, 0.3))); const s = shake(t, 1.5); place(c, [0.3 + s[0], 1.35 + s[1], 4.6], [0.15, 1.2, 0]); return { bloom: 0.35 }; } };
}
function climb2({ makeStage }) {
  const { scene, W, slide } = slope(makeStage), m = guy(), p = new THREE.Group(), c = cam(46), h = hud(scene, 1024, 260); mood(scene, { top: 0x12295c, mid: 0x3a6cb4, horizon: 0x8fb8e6, floor: 0x5f86b8 }); p.add(m.root); W.add(p); const d = dust(16, 4, 0.3, 1);
  scene.add(d); return { scene, camera: c, update(t) { const slip = 0.55 * Math.exp(-Math.max(0, t - 1.35) * 5) * (t > 1.35 ? Math.sin((t - 1.35) * 12) : 0); W.rotation.z = lerp(0.72, 0.8, t / 2.2); slide(t * 0.9 - 0.8 * smooth(range(t, 1.3, 1.5))); const a = t * 5.5, s1 = Math.sin(a); p.position.set(-0.45 - 0.25 * Math.abs(slip), 0.0, 0); p.rotation.z = -0.62; m.root.rotation.set(0, Math.PI / 2, 0); m.setPose({ drop: -0.32, spine: [1.0, 0, 0], neck: [-0.85, 0.3 * Math.sin(t * 3), 0], lSh: [-1.35 - 0.5 * s1, 0, 0.1], rSh: [-1.35 + 0.5 * s1, 0, -0.1], lEl: [-0.35, 0, 0], rEl: [-0.35, 0, 0], lHip: [-1.0 - 0.4 * s1, 0, 0.08], rHip: [-1.0 + 0.4 * s1, 0, -0.08], lKn: [1.15 - 0.2 * s1, 0, 0], rKn: [1.15 + 0.2 * s1, 0, 0], lAn: [-0.2, 0, 0], rAn: [-0.2, 0, 0] }); m.setMouth(0.7); h.write(Math.round(W.rotation.z * 57.3) + '° SLOPE', '#ff6b4a'); h.at(c, 0, 0.67, 0.09 * (1 + 0.05 * Math.sin(t * 12))); d.position.set(-0.6, -0.1, 0.4); d.update(t - 1.35); const s = shake(t, 2.5); place(c, [0.2 + s[0], 0.75 + s[1], 4.5], [0.0, 0.6, 0]); return { bloom: 0.35 }; } };
}
function centre({ makeStage }) {
  const { scene, st } = Y.space(makeStage), q = Y.cubeEarth(1.5), c = cam(40), A = [], M = [], gl = glowSprite(0xff8a20, 2.4), P = new THREE.Group(); scene.add(P); P.add(q); q.sea.visible = false; q.air.visible = false; q.clouds.visible = false; P.add(gl); gl.material.depthTest = false; const N = [[0, 1, 0], [1, 0, 0], [0, 0, 1], [0, -1, 0], [-1, 0, 0]]; N.slice(0, 3).forEach((n, j) => { for (const [a, b] of [[0, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]]) { const nv = V(...n), u = V(n[1], n[2], n[0]), v = u.clone().cross(nv), o = nv.clone().multiplyScalar(1.5).addScaledVector(u, a * 1.05).addScaledVector(v, b * 1.05), dir = o.clone().negate().normalize(), ar = Y.arrow3d(0xe8281e, 0.62); ar.quaternion.setFromUnitVectors(V(0, 0, 1), dir); ar.o = o; ar.d = dir; ar.i = j * 5 + A.length % 5; P.add(ar); A.push(ar); } });
  for (const [x, z] of [[0, 0], [1.1, 0], [-1.1, 0]]) { const g = tiny(0.32); const pos = V(x, 1.5, z); g.position.copy(pos); g.quaternion.setFromUnitVectors(V(0, 1, 0), pos.clone().normalize()); P.add(g); M.push(g); g.visible = false; } P.rotation.order = 'YXZ';
  return { scene, camera: c, update(t) { P.rotation.set(0.5, 0.55 + 0.3 * t, 0); const k = 0.8 + 0.2 * Math.sin(t * 8); gl.material.opacity = 0.7 * k; gl.scale.setScalar(2.6 * k); A.forEach((a, i) => { const e = easeOut(range(t, 0.1 + i * 0.03, 0.4 + i * 0.03)), b = 0.08 * Math.sin(t * 9 + i); a.visible = e > 0.01; a.scale.setScalar(1.15 * Math.max(0.01, e)); a.position.copy(a.o).addScaledVector(a.d, -0.78 + b); }); st.rotation.y = t * 0.05; const s = shake(t, 1); place(c, [s[0], 0.25 + s[1], 12.2 - 0.4 * t], [0, 0, 0]); return { bloom: 0.8 }; } };
}
function puddles({ makeStage }) {
  const { scene, st } = Y.space(makeStage), q = Y.cubeEarth(1.5), c = cam(40), h = hud(scene, 1024, 260); scene.add(q); q.air.visible = false; q.rotation.order = 'YXZ';
  return { scene, camera: c, update(t) { q.rotation.set(0.5, 0.55 + 0.5 * t, 0); const k = easeInOut(range(t, 0.25, 1.5)), w = 0.03 * Math.exp(-Math.max(0, t - 1.5) * 4) * Math.sin(Math.max(0, t - 1.5) * 16); q.sea.scale.setScalar(lerp(1.42, 1.045, k) + w); q.clouds.scale.setScalar(1.0); q.clouds.visible = t > 1.2; h.write('6 SEAS', '#7fd0ff'); h.at(c, 0, 0.67, 0.095, easeOut(range(t, 1.7, 1.95))); st.rotation.y = 0.2 + t * 0.05; const s = shake(t, 1); place(c, [s[0], 0.25 + s[1], 12.2 - 0.3 * t], [0, 0, 0]); return { bloom: 0.6 }; } };
}
function airy({ makeStage }) {
  const { scene, st } = Y.space(makeStage), q = Y.cubeEarth(1.5), c = cam(34); scene.add(q); q.rotation.order = 'YXZ'; const m = q.air.material;
  return { scene, camera: c, update(t) { q.rotation.set(0.55, 0.75 + 0.3 * t, 0); const k = easeInOut(range(t, 0, 0.9)); q.air.scale.setScalar(lerp(1.5, 1.0, k)); m.opacity = 0.3 + 0.12 * k; m.emissiveIntensity = 0.45; q.clouds.scale.setScalar(1.0); const z = easeInOut(range(t, 0.55, 1.45)); st.rotation.y = 0.4 + t * 0.05; const s = shake(t, 1); place(c, [lerp(0, 0.2, z) + s[0], lerp(0.25, 1.9, z) + s[1], lerp(12.4, 8.4, z)], [0, lerp(0, 1.2, z), 0]); return { bloom: 0.7 }; } };
}
function corner({ makeStage }) {
  const { scene, st } = Y.space(makeStage, { sunDir: [-4, 5, 6] }), c = cam(48), m = guy({ top: 0xf3f6fa, fore: 0xf3f6fa, legs: 0xf3f6fa }), pk = new THREE.Group(), h = hud(scene, 1100, 260); Y.helmet(m); scene.add(pk, m.root); const s0 = std(0x8a6a48, 1), q = Y.cubeEarth(8); q.quaternion.setFromUnitVectors(V(1, 1, 1).normalize(), V(0, 1, 0)); q.rotateOnWorldAxis(V(0, 1, 0), 0.55); q.position.y = -8 * 1.732 + 0.03; pk.add(q, cyl(0.42, 0.34, s0, [0, -0.17, 0], 'y', 12)); const fl = new THREE.Group(); fl.add(cyl(0.02, 1.5, std(0xe8edf2, 0.3, 0.6), [0, 0.75, 0], 'y')); fl.add(rbox(0.6, 0.38, 0.02, std(0xe0462e, 0.6), [0.32, 1.3, 0], 0.01)); fl.position.set(0.42, 0, 0.05); scene.add(fl);
  return { scene, camera: c, update(t) { const w = Math.sin(t * 7); standPose(m, t, { lSh: [0, 0, 0.5 + 0.12 * w], rSh: [0, 0, -0.5 + 0.12 * w], neck: [0.25 * range(t, 0.2, 0.7), 0.35 * Math.sin(t * 2), 0], spine: [0.05, 0, 0.04 * w] }); m.setMouth(0.3); h.write('NO AIR', '#ff6b4a'); h.at(c, 0, 0.7, 0.1, easeOut(range(t, 0.9, 1.1))); st.rotation.y = 0.3 + t * 0.03; const s = shake(t, 1), k = easeInOut(range(t, 0.2, 2.3)); place(c, [lerp(1.1, -0.9, k) + s[0], lerp(2.0, 4.2, k) + s[1], lerp(4.2, 8.6, k)], [0, lerp(1.0, -0.6, k), 0]); return { bloom: 0.6 }; } };
}
function crush({ makeStage }) {
  const { scene, st } = Y.space(makeStage), q = Y.cubeEarth(1.5), c = cam(40), pl = Y.planet(1.88), A = [], sp = sparks(160, { speed: 4.2, gravity: 0, life: 1.0, size: 0.09 }), fl = glowSprite(0xffb060, 1); scene.add(q, pl, sp, fl); q.rotation.order = pl.rotation.order = 'YXZ'; const cor = []; for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) { const a = Y.arrow3d(0xffd23a, 0.8), d = V(x, y, z).normalize(); a.quaternion.setFromUnitVectors(V(0, 0, 1), d.clone().negate()); a.d = d; q.add(a); A.push(a); }
  return { scene, camera: c, update(t) { const T = 2.55, k = easeIn(range(t, 0.95, T)) * 0.6 + 0.4 * smooth(range(t, 0.95, T)), u = t - T, on = u < 0; q.visible = on; pl.visible = !on; q.morph(k, 0.75 * range(t, 0.5, 2.3)); q.air.visible = q.clouds.visible = t < 0.95; q.sea.visible = k < 0.12; q.rotation.set(0.5, 0.6 + 0.55 * t, 0); pl.rotation.copy(q.rotation); pl.scale.setScalar(1 + (on ? 0 : 0.18 * Math.exp(-u * 6) * Math.cos(u * 22))); A.forEach((a, i) => { const e = easeOut(range(t, 0.25 + i * 0.04, 0.55 + i * 0.04)); a.visible = e > 0.01 && t < 2.0; a.scale.setScalar(1.3 * Math.max(0.01, e)); a.position.copy(a.d).multiplyScalar(lerp(2.62, 1.9, k) + 1.0 + 0.08 * Math.sin(t * 12)); }); sp.update(u); const f = u > -0.15 ? Math.exp(-Math.max(0, u) * 5) * range(u, -0.15, 0) : 0; fl.position.z = 2; fl.scale.setScalar(0.01 + 9 * f); fl.material.opacity = 0.8 * f; st.rotation.y = 0.5 + t * 0.05; const s = shake(t, 1 + 6 * range(t, 0.8, 2.5) * (on ? 1 : 0) + 14 * f); place(c, [s[0], 0.25 + s[1], 12.2], [0, 0, 0]); return { bloom: 0.9 }; } };
}
function choose({ makeStage }) {
  const { scene, st } = Y.space(makeStage), q = Y.cubeEarth(1.5), c = cam(40), a = hud(scene, 900, 260), b = hud(scene, 900, 260), M = tiny(0.42, { top: 0xf2b632 }), N = tiny(0.42), P = new THREE.Group(); P.rotation.order = 'YXZ'; scene.add(P); P.add(q, M, N); const i1 = sph(0.4, std(0xe8d49a, 1), [0, 1.62, 0.0], [1, 0.12, 1]); P.add(i1); M.position.set(0, 1.66, 0); const e = V(1.5, 1.5, 0); N.position.copy(e); N.quaternion.setFromUnitVectors(V(0, 1, 0), e.clone().normalize());
  return { scene, camera: c, update(t) { P.rotation.set(0.38, -0.3 - 0.12 * t, 0); const w = Math.sin(t * 12); M.m.setPose({ ...STAND, lSh: [0, 0, 2.6 + 0.3 * w], rSh: [0, 0, -2.6 + 0.3 * w] }); N.m.setPose({ ...STAND, lSh: [0, 0, 1.5 + 0.4 * w], rSh: [0, 0, -1.5 + 0.4 * w], spine: [0, 0, 0.12 * w] }); a.write('MIDDLE?', '#8dff9a'); a.at(c, -0.42, 0.74, 0.08, easeOut(range(t, 0.6, 0.8))); b.write('EDGE?', '#ff8a6a'); b.at(c, 0.46, 0.74, 0.08, easeOut(range(t, 1.25, 1.45))); st.rotation.y = 0.7; const s = shake(t, 1); place(c, [0.2 + s[0], 0.9 + s[1], 11.6 - 0.25 * t], [0.1, 0.75, 0]); return { bloom: 0.6 }; } };
}
export const FADES = [];
export const SHOTS = [
  { start: 0, end: 1.32, build: hook },
  { start: 1.32, end: 4.0, build: middle },
  { start: 4.0, end: 5.95, build: climb1 },
  { start: 5.95, end: 8.08, build: climb2 },
  { start: 8.08, end: 10.54, build: centre },
  { start: 10.54, end: 13.4, build: puddles },
  { start: 13.4, end: 14.88, build: airy },
  { start: 14.88, end: 17.18, build: corner },
  { start: 17.18, end: 20.52, build: crush },
  { start: 20.52, end: 22.72, build: choose },
  { start: 22.72, end: DURATION + 1, build: loop },
];
