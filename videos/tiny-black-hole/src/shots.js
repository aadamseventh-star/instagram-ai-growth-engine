import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import * as Y from "./props4.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if a tiny'],
  [0.80, 'black hole hit'],
  [1.60, 'you?'],
  [1.92, 'It\'s smaller than'],
  [2.72, 'an atom'],
  [3.36, 'but heavier than'],
  [4.16, 'a mountain'],
  [4.80, 'You\'d think it sucks'],
  [5.60, 'you in'],
  [6.16, 'But it\'s moving'],
  [6.96, 'way too fast'],
  [7.92, 'It goes straight'],
  [8.72, 'through you'],
  [9.28, 'in about a millionth'],
  [10.24, 'of a second'],
  [10.88, 'The real danger'],
  [11.76, 'is what comes'],
  [12.56, 'next'],
  [13.12, 'A shock wave'],
  [14.16, 'that tears through'],
  [15.04, 'you like a bullet'],
  [16.00, 'A lighter one?'],
  [16.96, 'You might not'],
  [17.44, 'even notice'],
  [18.32, 'So'],
  [18.56, 'would you want'],
  [19.04, 'a warning?'],
  [19.92, 'You\'d have no'],
  [20.56, 'time to run'],
  [21.44, 'And right now'],
  [22.24, 'nobody can promise'],
  [23.20, 'you it won\'t'],
  [23.84, 'happen'],
  [24.32, 'So'],
];
export const DURATION = 24.72;

const { hud, noGround, guy, clamp: _c } = { ...Y };
const calm = (m, t, x = {}) => standPose(m, t, x);
const recoil = (m, t, k) => m.setPose({ spine: [-0.32 * k, 0, 0], chest: [-0.12 * k, 0, 0], neck: [0.15 * k, 0, 0], lSh: [-1.15 * k, 0, 0.35 + 0.5 * k], rSh: [-1.15 * k, 0, -0.35 - 0.5 * k], lEl: [-0.25 - 1.0 * k, 0, 0], rEl: [-0.25 - 1.0 * k, 0, 0], lHip: [-0.25 * k, 0, 0.1], rHip: [0.25 * k, 0, -0.1], lKn: [0.35 * k, 0, 0], rKn: [0.25 * k, 0, 0], lAn: [-0.1 * k, 0, -0.1], rAn: [0, 0, 0.1] });
const park = (makeStage, o = {}) => { const scene = makeStage({ shadowSize: 6, sunDir: [-4, 9, 6], ...o }), g = new THREE.Mesh(new THREE.PlaneGeometry(140, 140).rotateX(-Math.PI / 2), std(0x79b356, 1)); g.position.y = -0.02; g.receiveShadow = true; scene.add(g); const r = rng(6); for (let i = 0; i < 16; i++) { const t = new THREE.Group(), s = 0.9 + r() * 0.7; t.add(cyl(0.14, 1.5, std(0x6f4f33, 0.9), [0, 0.75, 0], 'y'), sph(1, std([0x4f9a45, 0x5fae4d, 0x3f873e][i % 3], 0.9), [0, 2.2, 0], [1, 1.1, 1], 18), sph(0.7, std(0x62b352, 0.9), [0.5, 2.7, 0.2], [1, 1, 1], 16)); t.scale.setScalar(s); t.position.set((i % 2 ? 1 : -1) * (2.6 + r() * 11), 0, -5 - r() * 14); t.traverse(q => { q.castShadow = true; }); scene.add(t); } const cl = Y.cloudField(9, 7, { r0: 26, r1: 40, H: 16 }); cl.position.y = 15; scene.add(cl); return scene; };
// t < 0: a glint in the sky grows (last shot); t = 0: it is right in front of him (hook)
function hit(makeStage, off) {
  const scene = park(makeStage), m = guy(), h = Y.hole(0.34), c = cam(40), tr = streak(0xffb060), L = new THREE.PointLight(0xff9a40, 0, 9), fl = glowSprite(0xffe0b0, 1); scene.add(m.root, h, tr, L, fl);
  return { scene, camera: c, update(t0) { const t = t0 + off, P = t < 0 ? V(-0.66, 1.72, 1.0).lerp(V(-13, 13, -34), easeIn(-t / 1.6) * 0.35 + 0.65 * (-t / 1.6)) : V(-0.66, 1.72, 1.0).lerp(V(-0.02, 1.32, 0.14), easeInOut(range(t, 0, 1.45))); h.position.copy(P); h.update(t + 9, c); h.scale.setScalar(t < 0 ? 1 : 1 - 0.6 * smooth(range(t, 0.5, 1.45))); const k = smooth(range(t, -0.35, 0.1)); recoil(m, t, k); if (k < 1) { m.j.neck.rotation.y = (1 - k) * 0.9 * Math.sin((t + 1.6) * 3.2); } m.j.neck.rotation.y += -0.35 * k; m.root.rotation.y = -0.12; m.setMouth(0.1 + 0.85 * k); tr.set(P, P.clone().add(V(-2.4, 2.2, -6).multiplyScalar(t < 0 ? 0.8 : 0.35 * (1 - range(t, 0, 0.8)))), 0.05, t < 0 ? 0.55 : 0.4 * (1 - range(t, 0, 0.8))); L.position.copy(P); L.intensity = 9 * range(t, -0.4, 0) * (1 - 0.92 * range(t, 0.2, 1.0)); h.halo.material.opacity = 0.55 * (1 - 0.6 * range(t, 0.4, 1.2)); const f = range(t, 1.42, 1.5) * (1 - range(t, 1.5, 1.85)); fl.position.set(0, 1.32, 0.3); fl.scale.setScalar(0.01 + 4 * f); fl.material.opacity = f; const s = shake(t, 1.2 + 2 * k + 14 * f), q = range(t, 0, 1.9), z = smooth(range(t, -1.6, 0)); place(c, [lerp(1.0, 0.35, z) + s[0], 1.5 + s[1], lerp(4.6, 3.9, z) - 0.9 * q], [lerp(0, -0.16, z) + 0.1 * q, lerp(1.45, 1.36, z), 0.2]); return { bloom: 1.0 }; } };
}
const hook = ({ makeStage }) => hit(makeStage, 0), loop = ({ makeStage }) => hit(makeStage, -1.5);
function tiny({ makeStage }) {
  const { scene, st } = Y.space(makeStage), a = Y.atom(), h = Y.hole(0.05), c = cam(38), A = hud(scene, 900, 260), B = hud(scene, 1200, 260), ar = Y.arrow3d(0xffe14a, 0.6); scene.add(a, h, ar); a.scale.setScalar(0.85);
  return { scene, camera: c, update(t) { a.update(t * 1.3); a.rotation.y = t * 0.6; h.position.set(0.6, -0.85, 1.1); h.update(t, c); const e = easeOut(range(t, 0.3, 0.55)); ar.visible = e > 0.01; ar.scale.setScalar(Math.max(0.01, e)); ar.position.set(0.6, 0.0 + 0.05 * Math.sin(t * 9), 1.1); ar.rotation.set(Math.PI / 2, 0, 0); A.write('ATOM', '#8fe0ff'); A.at(c, 0, 0.62, 0.095, easeOut(range(t, 0.75, 0.95))); B.write('BLACK HOLE', '#ffb14a'); B.at(c, -0.36, -0.36, 0.07, e); st.rotation.y = t * 0.05; const s = shake(t, 0.8); place(c, [s[0], 0.1 + s[1], lerp(6.9, 6.1, t / 1.5)], [0, -0.05, 0]); return { bloom: 0.8 }; } };
}
function heavy({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-4, 8, 6] }), b = Y.scales(), mt = Y.mountain(0.62), h = Y.hole(0.06), c = cam(42); scene.add(b); b.pans[0].add(mt); mt.position.y = 0.03; b.pans[1].add(h); h.position.y = 0.16; 
  return { scene, camera: c, update(t) { const a = lerp(-0.42, 0.42, easeInOut(range(t, 0.25, 0.75))) + 0.1 * Math.exp(-Math.max(0, t - 0.75) * 4) * Math.sin(Math.max(0, t - 0.75) * 18); b.tilt(a); h.update(t, c); const s = shake(t, t > 0.7 ? 1 + 6 * Math.exp(-(t - 0.7) * 5) : 1); place(c, [0.4 + s[0], 2.3 + s[1], 9.0 - 0.4 * t], [0, 1.45, 0]); return { bloom: 0.7 }; } };
}
function noodle({ makeStage }) { // the myth: spaghetti
  const scene = park(makeStage), m = guy(), h = Y.hole(0.42), p = Y.pivot(m, 0.95), c = cam(46), L = new THREE.PointLight(0xff9a40, 16, 9); scene.add(p, h, L); p.rotation.order = 'ZYX';
  return { scene, camera: c, update(t) { const k = easeIn(range(t, 0.1, 1.35)); h.position.set(0.82, 1.85, 0); L.position.set(0.9, 1.7, 0.9); h.update(t, c); p.position.set(lerp(-0.85, 0.35, k), lerp(1.0, 1.55, k), 0); p.rotation.set(0, 0.35, -0.55 * smooth(range(t, 0, 0.7)) - 0.35 * k); p.scale.set(1 - 0.55 * k, 1 + 0.75 * k, 1 - 0.55 * k); m.setPose({ lSh: [0, 0, 2.75], rSh: [0, 0, -2.75], lEl: [-0.1, 0, 0], rEl: [-0.1, 0, 0], neck: [-0.2, 0.2 * Math.sin(t * 20), 0], lHip: [0.2 * Math.sin(t * 15), 0, 0.12], rHip: [-0.2 * Math.sin(t * 15), 0, -0.12], lKn: [0.4, 0, 0], rKn: [0.4, 0, 0], lAn: [0.5, 0, 0], rAn: [0.5, 0, 0] }); m.setMouth(0.95); const s = shake(t, 3); place(c, [0.1 + s[0], 1.45 + s[1], 4.5], [0.05, 1.35, 0]); return { bloom: 0.9 }; } };
}
function zip({ makeStage }) {
  const scene = park(makeStage), m = guy(), h = Y.hole(0.22), c = cam(46), S = Array.from({ length: 7 }, () => streak(0xffb060)), t1 = hud(scene, 1500, 260); scene.add(m.root, h, ...S);
  return { scene, camera: c, update(t) { const pass = [0.28, 0.95], u = pass.reduce((b, p) => (t >= p - 0.12 ? p : b), pass[0]), s2 = u === pass[0] ? 1 : -1, k = (t - u + 0.12) / 0.26, x = s2 * lerp(-6, 6, k), y = u === pass[0] ? 1.55 : 1.15, z = 0.75; h.visible = k > 0 && k < 1.1; h.position.set(x, y, z); h.update(t, c); const f = Math.exp(-Math.max(0, t - u) * 5) * (t > u - 0.1 ? 1 : 0); S.forEach((q, i) => q.set(V(clamp(x, -6, 6), y + (i - 3) * 0.05, z), V(-s2 * 6, y + (i - 3) * 0.05, z), 0.02, 0.6 * f)); calm(m, t, { neck: [0, clamp(s2 * (k * 2 - 1), -1, 1) * 1.0, 0], spine: [-0.12 * f, 0, 0], lSh: [-0.6 * f, 0, 0.3 + 0.6 * f], rSh: [-0.6 * f, 0, -0.3 - 0.6 * f] }); m.setMouth(0.2 + 0.6 * f); t1.write('100+ MILES A SECOND', '#ffb14a', '#10131a', 0.44); t1.at(c, 0, 0.68, 0.085, easeOut(range(t, 0.3, 0.5))); const s = shake(t, 1.5 + 14 * f); place(c, [s[0], 1.4 + s[1], 3.6], [0, 1.22, 0]); return { bloom: 0.9 }; } };
}
const lab = (makeStage) => { const scene = makeStage({ shadowSize: 3, sunDir: [-3, 6, 5] }); mood(scene, { top: 0x071026, mid: 0x0e2148, horizon: 0x1c3f78, floor: 0x0a1836, hemi: 0.8, env: 0.7 }); return scene; };
function through({ makeStage }) {
  const scene = lab(makeStage), m = X.ghost(guy(), 0.24), c = cam(34), h = Y.hole(0.085), tr = streak(0xffb060), t1 = hud(scene, 1200, 260), rg = Y.ringWave(0xffa040, 3); X.organs(m); scene.add(m.root, h, tr, rg); rg.rotation.y = Math.PI / 2;
  return { scene, camera: c, update(t) { calm(m, t, { lSh: [0, 0, 0.35], rSh: [0, 0, -0.35] }); m.setMouth(0.5); const x = kf(t, [[0, -1.5], [0.55, -0.35], [1.7, 0.35], [2.1, 1.6], [2.9, 3]], k => k); h.position.set(x, 1.34, 0.06); h.update(t, c); tr.set(V(x, 1.34, 0.06), V(-2.4, 1.34, 0.06), 0.014, 0.75); rg.position.set(clamp(x, -0.3, 0.3), 1.34, 0.06); rg.update(t - 0.6, 0.55, 0.9); const b = 1 + 0.12 * Math.sin(t * 13); m.org.heart.scale.set(b, 1.15 * b, 0.9 * b); t1.write((0.000001 * range(t, 0.55, 1.7)).toFixed(6) + ' SEC', '#ffe14a', '#10131a', 0.56); t1.at(c, 0, 0.66, 0.095, easeOut(range(t, 0.1, 0.3))); const s = shake(t, 1); place(c, [0.25 * Math.sin(t * 0.8) + s[0], 1.4 + s[1], 3.0 - 0.18 * t], [0, 1.24, 0]); return { bloom: 1.0, exposure: 1.15 }; } };
}
function wake({ makeStage }) { // looking along the path: the wave opens up
  const scene = lab(makeStage), c = cam(44), h = Y.hole(0.13), tr = streak(0xffb060), R = Array.from({ length: 9 }, () => { const q = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 12, 72), new THREE.MeshBasicMaterial({ color: 0xff3b20, transparent: true, depthWrite: false, toneMapped: false })); scene.add(q); return q; }), w = hud(scene, 700, 300); scene.add(h, tr); noGround(scene);
  return { scene, camera: c, update(t) { const x = lerp(-2.0, 1.55, easeOut(range(t, 0, 2.2))); h.position.set(x, 1.3, 0); h.update(t, c); tr.set(V(x, 1.3, 0), V(-6, 1.3, 0), 0.02, 0.8); R.forEach((q, i) => { const d = i * 0.42 + 0.25 - ((t * 0.9) % 0.42), X0 = x - d; q.position.set(X0, 1.3, 0); q.rotation.y = Math.PI / 2; q.scale.setScalar(0.12 + d * 0.42 * (0.4 + 0.6 * range(t, 0, 1.4))); q.material.opacity = 0.95 * Math.max(0, 1 - d / 4); }); w.write('!', '#ff4a30', null, 0.9); w.at(c, 0, 0.62, 0.17 * (1 + 0.08 * Math.sin(t * 12)), easeOut(range(t, 0.05, 0.25))); const s = shake(t, 2.5); place(c, [2.4 + s[0], 1.75 + s[1], 4.4], [-0.1, 1.28, 0]); return { bloom: 1.1 }; } };
}
function shock({ makeStage }) {
  const scene = lab(makeStage), m = X.ghost(guy(), 0.26), c = cam(40), rg = Y.ringWave(0xff3b20, 5), r2 = Y.ringWave(0xff7a40, 4), sp = sparks(90, { speed: 3, gravity: -2, life: 0.9, size: 0.05 }), fl = glowSprite(0xff5a30, 1), p = Y.pivot(m, 0.0); X.organs(m); scene.add(p, rg, r2, sp, fl);
  return { scene, camera: c, update(t) { const T = 1.75, u = t - T, k = u > 0 ? easeOut(range(u, 0, 0.9)) : 0; for (const [q, s2] of [[rg, 1.5], [r2, 1.0]]) q.position.set(0, 1.34 , 0.12 - 0.6 * k); rg.visible = r2.visible = u < 0.12; rg.update((t * 0.75) % 1.3 + 0.02, 1.05, 1.0); r2.update(((t + 0.4) * 0.75) % 1.3, 0.75, 1.0); const j = Math.sin(t * 60) * 0.03 * range(t, 0.1, 1.6); recoil(m, t, 0.5 + 0.4 * range(t, 0, 1.5)); m.root.position.x = j; m.setMouth(0.9); m.ghost.emissive.setHex(0x9fd0ff).lerp(new THREE.Color(0xff3020), 0.75 * range(t, 0.1, 1.5)); if (u > 0) { p.position.set(0, 0.55 * Math.sin(Math.PI * range(u, 0, 1.0)), -2.6 * k); p.rotation.x = -1.0 * k; m.setPose({ spine: [0.35, 0, 0], neck: [0.4, 0, 0], lSh: [-1.5, 0, 0.35], rSh: [-1.5, 0, -0.35], lHip: [-1.0, 0, 0.15], rHip: [-0.8, 0, -0.15], lKn: [0.4, 0, 0], rKn: [0.3, 0, 0] }); } else { p.position.set(0, 0, 0); p.rotation.x = 0; } sp.position.set(0, 1.34, 0.2); sp.update(u); const f = u > 0 ? Math.exp(-u * 6) : 0; fl.position.set(0, 1.34, 0.3); fl.scale.setScalar(0.5 + 5 * f + 0.25 * Math.sin(t * 20)); fl.material.opacity = 0.35 + 0.65 * f; const s = shake(t, 2 + 6 * range(t, 0.3, 1.6) + 22 * f); place(c, [0.75 + s[0], 1.45 + s[1], 3.3], [0, 1.2, -0.4 * k]); return { bloom: 1.1, exposure: 1.15 }; } };
}
function lighter({ makeStage }) {
  const scene = park(makeStage), m = guy({ top: 0xf2b632 }), c = cam(36), h = Y.hole(0.028), tr = streak(0xffd9a0), mg = X.mug(), q = hud(scene, 420, 300); scene.add(m.root, h, tr); m.j.rWr.add(mg); mg.position.set(0.0, -0.09, 0.07); mg.rotation.x = 1.55;
  return { scene, camera: c, update(t) { const d = smooth(range(t, 0.1, 0.5)); calm(m, t, { rSh: [lerp(-0.7, -1.05, d), 0, -0.12], rEl: [lerp(-1.4, -1.95, d), 0, 0], neck: [lerp(0, -0.12, d), 0.25 * Math.sin(t * 2), 0] }); m.setMouth(0.05); m.root.updateMatrixWorld(true); ikArm(m, 'r', V(-0.03, lerp(1.3, 1.5, d), lerp(0.42, 0.27, d)), V(-0.8, 1.0, 0.3), V(0, 0, 1)); const x = lerp(-2.4, 2.4, range(t, 0.75, 1.2)); h.position.set(x, 1.3, 0.1); h.visible = t > 0.75 && t < 1.25; h.update(t, c); tr.set(V(x, 1.3, 0.1), V(Math.max(-2.4, x - 1.6), 1.3, 0.1), 0.008, h.visible ? 0.9 : 0); q.write('...', '#ffffff', '#10131a', 0.7); q.at(c, 0.4, 0.5, 0.09, easeOut(range(t, 1.4, 1.6))); const s = shake(t, 0.8); place(c, [-0.35 + s[0], 1.5 + s[1], 3.0], [0, 1.28, 0]); return { bloom: 0.6 }; } };
}
function alarm({ makeStage }) {
  const scene = park(makeStage), m = guy(), c = cam(40), w = warnSign(), L = new THREE.PointLight(0xff2010, 0, 12); mood(scene, { top: 0x5a1018, mid: 0x9a2a22, horizon: 0xe0664a, floor: 0x7a2a22, hemi: 0.8, env: 0.8 }); scene.add(m.root, w, L); m.root.rotation.y = -0.15;
  return { scene, camera: c, update(t) { const f = 0.5 + 0.5 * Math.sin(t * 16); w.position.set(-0.8, 0, -0.9); w.scale.setScalar(0.72 * easeOut(range(t, 0.45, 0.7)) * (1 + 0.06 * f) + 0.001); w.visible = t > 0.45; L.position.set(0, 2.4, 1.6); L.intensity = 30 * f; const k = smooth(range(t, 0.5, 0.8)); m.setPose({ ...STAND, neck: [-0.25 * k, 0.5 * Math.sin(t * 7) * (1 - k), 0], lSh: [-0.35 * k, 0, 0.16 + 2.2 * k], rSh: [-0.35 * k, 0, -0.16 - 2.2 * k], lEl: [-0.25 - 1.9 * k, 0, 0], rEl: [-0.25 - 1.9 * k, 0, 0] }); m.setMouth(0.15 + 0.75 * k); const s = shake(t, 1 + 3 * k); place(c, [0.4 + s[0], 1.55 + s[1], 4.4 - 0.3 * t], [0, 1.6, 0]); return { bloom: 0.6 }; } };
}
function flee({ makeStage }) {
  const scene = park(makeStage), m = guy(), h = Y.hole(0.4), c = cam(50), tr = streak(0xffb060), jg = X.jungle(5, { near: 3.4 }), L = new THREE.PointLight(0xff9a40, 20, 9); scene.children.filter(o => o.isGroup).forEach(o => scene.remove(o)); scene.add(jg, m.root, h, tr, L);
  return { scene, camera: c, update(t) { jg.update(t * 9); run(m, t, 3.2); m.setMouth(0.85); m.root.position.set(0, 0, 0); const z = lerp(-16, 0.6, easeIn(range(t, 0.05, 1.5)) * 0.6 + 0.4 * range(t, 0.05, 1.5)), y = lerp(4.6, 1.55, range(t, 0, 1.4)); h.position.set(lerp(-1.7, -0.75, t / 1.5), y, z); h.update(t, c); L.position.copy(h.position); tr.set(h.position, V(-1.9, y + 1.2, z - 7), 0.06, 0.6); m.j.neck.rotation.y = -0.7 * smooth(range(t, 0.3, 0.6)); const s = shake(t, 5); place(c, [1.0 + s[0], 1.35 + s[1], 4.4], [-0.15, 1.35, 0]); return { bloom: 0.9 }; } };
}
function flyby({ makeStage }) {
  const { scene, st } = Y.space(makeStage), e = Y.planet(1.5), h = Y.hole(0.12), c = cam(40), tr = streak(0xffb060); scene.add(e, h, tr);
  return { scene, camera: c, update(t) { e.rotation.y = 0.8 + t * 0.35; const k = range(t, 0.1, 1.7), P = V(lerp(-2.6, 2.4, k), lerp(2.4, -1.9, k), lerp(0.4, 2.6, k)); h.position.copy(P); h.update(t, c); const Q = V(lerp(-2.6, 2.4, Math.max(0, k - 0.4)), lerp(2.4, -1.9, Math.max(0, k - 0.4)), lerp(0.4, 2.6, Math.max(0, k - 0.4))); tr.set(P, Q, 0.022, 0.75); st.rotation.y = 0.6 + t * 0.06; const s = shake(t, 1); place(c, [s[0], 0.2 + s[1], 9.2 - 0.5 * t], [0, 0, 0]); return { bloom: 0.9 }; } };
}
export const FADES = [];
export const SHOTS = [
  { start: 0, end: 1.9, build: hook },
  { start: 1.9, end: 3.34, build: tiny },
  { start: 3.34, end: 4.8, build: heavy },
  { start: 4.8, end: 6.15, build: noodle },
  { start: 6.15, end: 7.9, build: zip },
  { start: 7.9, end: 10.86, build: through },
  { start: 10.86, end: 13.1, build: wake },
  { start: 13.1, end: 15.96, build: shock },
  { start: 15.96, end: 18.3, build: lighter },
  { start: 18.3, end: 19.9, build: alarm },
  { start: 19.9, end: 21.42, build: flee },
  { start: 21.42, end: 23.22, build: flyby },
  { start: 23.22, end: DURATION + 1, build: loop },
];
