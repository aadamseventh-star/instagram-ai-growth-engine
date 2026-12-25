import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
import * as X from "./props3.js";
import { std, sph, cyl, rbox } from "./trainprops.js";
import { rng } from "./textures.js";
export const CAPTIONS = [
  [0.00, 'What if the Earth'],
  [0.72, 'suddenly stopped spinning?'],
  [2.16, 'You might think'],
  [2.76, 'you\'d just stumble'],
  [3.76, 'But at the equator'],
  [4.88, 'the ground is moving'],
  [6.00, 'a thousand miles'],
  [7.04, 'an hour'],
  [7.68, 'And so are you'],
  [8.64, 'So when the ground stops'],
  [9.92, 'you don\'t'],
  [10.48, 'You'],
  [10.72, 'your car'],
  [11.36, 'and your house'],
  [12.00, 'all go flying east'],
  [13.44, 'The air keeps'],
  [14.24, 'going too'],
  [15.04, 'with winds stronger'],
  [16.08, 'than any tornado'],
  [17.20, 'Then the ocean arrives'],
  [18.56, 'So where is'],
  [19.28, 'the safest place to stand?'],
  [20.88, 'Right at the pole'],
  [21.92, 'where the ground'],
  [22.56, 'barely moves'],
  [23.60, 'This guy just'],
  [24.24, 'spilled his coffee', 25.70],
];
export const DURATION = 25.90;

const guy = () => dress(makeHuman('plain'), { top: 0xe0462e, fore: 'skin', legs: 0x2f4f86 });
const flail = (m, t, k = 1, x = {}) => { const w = (f, p) => Math.sin(t * f + p) * k; m.setPose({ spine: [0.1 + 0.06 * w(9, 0), 0.1 * w(7, 1), 0], neck: [0.1 + 0.1 * w(8, 0), 0.15 * w(6, 1), 0], lSh: [-0.6 + 0.6 * w(11, 0), 0, 1.55 + 0.4 * w(10, 1)], rSh: [-0.6 + 0.6 * w(11, 2), 0, -1.55 - 0.4 * w(10, 3)], lEl: [-0.6 + 0.3 * w(12, 1), 0, 0], rEl: [-0.6 + 0.3 * w(12, 2), 0, 0], lHip: [-0.6 + 0.5 * w(10, 0), 0, 0.2], rHip: [-0.4 - 0.5 * w(10, 0), 0, -0.2], lKn: [0.9 + 0.4 * w(9, 1), 0, 0], rKn: [0.8 + 0.4 * w(9, 3), 0, 0], lAn: [0.4, 0, 0], rAn: [0.4, 0, 0], ...x }); };
function space(makeStage, R = 2) { const scene = makeStage({ shadowSize: 4, sunDir: [-4, 4, 6], sun: 2.7 }); mood(scene, { top: 0x04060f, mid: 0x070b1a, horizon: 0x0b1330, floor: 0x04060f, hemi: 0.6, env: 0.5 }); scene.children.forEach(o => { if (o.material?.isShadowMaterial) o.visible = false; }); const pl = planet(R), st = stars(), cl = new THREE.Group(); pl.children[pl.children.length - 1].material.depthTest = true; pl.children[pl.children.length - 1].position.z = -1.5; pl.ball.children.slice().forEach(o => cl.add(o)); pl.add(cl); pl.rotation.z = -0.2; scene.add(pl, st); return { scene, pl, st, cl }; }
function hook({ makeStage }) {
  const { scene, pl, st, cl } = space(makeStage), c = cam(38), TS = 1.0;
  return { scene, camera: c, update(t) { const v = 5.2, a = Math.min(t, TS) * v, u = Math.max(0, t - TS), w = Math.exp(-u * 9) * Math.sin(u * 45) * 0.05; pl.ball.rotation.y = a + (u > 0 ? w : 0); cl.rotation.y = Math.min(t, TS) * v + (1 - Math.exp(-u * 1.1)) / 1.1 * v * 0.85; const s = shake(t, u > 0 ? 1 + 26 * Math.exp(-u * 5) : 1); place(c, [s[0], 0.4 + s[1], lerp(9.6, 8.8, smooth(t / 2.1))], [0, -0.05, 0]); return { bloom: 0.55 }; } };
}
function field(scene) { const gr = new THREE.Mesh(new THREE.PlaneGeometry(120, 120).rotateX(-Math.PI / 2), std(0x86b85c, 1)); gr.receiveShadow = true; scene.add(gr); return gr; }
function street(scene, { x = 0 } = {}) { const g = new THREE.Group(), rd = new THREE.Mesh(new THREE.PlaneGeometry(120, 3).rotateX(-Math.PI / 2), std(0x4a4d54, 0.95)); rd.position.set(0, 0.012, -2.3); rd.receiveShadow = true; g.add(rd); for (let i = -14; i < 14; i++) { const d = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.01, 0.12), std(0xf4e9c0, 0.8)); d.position.set(i * 2.6, 0.02, -2.3); g.add(d); } scene.add(g); return g; }
function stumble({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-5, 9, 6] }); field(scene); street(scene); const h = X.house(), ca = car(), pa = X.palm(4.6, 2), m = guy(), c = cam(46); h.position.set(-1.2, 0, -6.2); ca.rotation.y = Math.PI / 2; ca.position.set(3.6, 0.02, -2.3); pa.position.set(2.6, 0, -5.2); scene.add(h, ca, pa, m.root);
  return { scene, camera: c, update(t) { const T0 = 0.5, u = t - T0, k = u > 0 ? Math.exp(-u * 3.2) * Math.sin(u * 11) : 0; m.root.position.set(-0.3 + (u > 0 ? 0.28 * (1 - Math.exp(-u * 6)) : 0), 0, 0); standPose(m, t, { spine: [0.1 * Math.abs(k), 0, -0.5 * k], neck: [0, 0.2, 0.3 * k], lSh: [0, 0, 0.16 + 1.1 * Math.abs(k)], rSh: [0, 0, -0.16 - 1.1 * Math.abs(k)], lHip: [0, 0, 0.07 + 0.3 * Math.max(0, k)], rHip: [0, 0, -0.07 - 0.3 * Math.max(0, k)] }); m.setMouth(0.5 * Math.abs(k)); const s = shake(t, u > 0 ? 1 + 8 * Math.exp(-u * 6) : 1); place(c, [0.4 + s[0], 1.5 + s[1], 4.6], [0, 1.35, 0]); return { bloom: 0.35 }; } };
}
function equator({ makeStage }) {
  const { scene, pl, st, cl } = space(makeStage), c = cam(38), ring = new THREE.Mesh(new THREE.TorusGeometry(2.03, 0.028, 12, 128), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.25, 0.2) })), rg = new THREE.Group(); ring.rotation.x = Math.PI / 2; pl.add(ring, rg); for (let i = 0; i < 6; i++) { const a = arrow3d(0xffc81e, 0.7), h = i * Math.PI / 3; a.position.set(Math.sin(h) * 2.16, 0, Math.cos(h) * 2.16); a.rotation.y = h + Math.PI / 2 + 0.16; rg.add(a); } const tx = X.textPlane(1024, 300); scene.add(tx); tx.position.set(0, 2.75, 0.5);
  return { scene, camera: c, update(t) { const a = t * 1.25; pl.ball.rotation.y = a; cl.rotation.y = a; rg.rotation.y = a; ring.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.3, 0.8)))); rg.visible = t > 0.75; const v = Math.round(1000 * easeOut(range(t, 1.7, 2.6)) / 10) * 10, q = easeOut(range(t, 1.65, 1.95)); tx.visible = q > 0.01; tx.scale.setScalar(0.62 * Math.max(0.01, q)); tx.write(v.toLocaleString('en-US') + ' MPH', '#ffe14a', '#10131a', 0.54); const s = shake(t, 0.8), k = smooth(t / 3.8); place(c, [s[0], lerp(1.1, 0.7, k) + s[1], lerp(10.2, 9.4, k)], [0, 0.25, 0]); return { bloom: 0.6 }; } };
}
function soAreYou({ makeStage }) {
  const { scene, pl, st, cl } = space(makeStage, 2.2), m = guy(), c = cam(44), ar = arrow3d(0x18d04a, 1.0), sl = speedLines(scene, 0, 1); pl.rotation.set(0, 0, 0); pl.position.y = -2.2; scene.add(m.root, ar); ar.rotation.y = Math.PI / 2; const L = []; for (let i = 0; i < 16; i++) { const s = streak(0xffffff); scene.add(s); L.push(s); }
  return { scene, camera: c, update(t) { pl.ball.rotation.set(Math.PI / 2, 0, 0); pl.ball.rotation.order = 'ZXY'; pl.ball.rotation.z = -t * 0.5; cl.rotation.copy(pl.ball.rotation); standPose(m, t, { neck: [0, 0.3 * Math.sin(t * 3), 0] }); m.root.rotation.y = 0.35; m.setMouth(0.35); const q = easeOut(range(t, 0.1, 0.4)); ar.scale.setScalar(Math.max(0.01, q * 0.72)); ar.position.set(0.3 + 0.04 * Math.sin(t * 12), 1.0, 0.1); L.forEach((s, i) => { const x = 3 - ((i * 1.37 + t * 14) % 6), y = 0.2 + (i * 0.618 % 1) * 2.4, z = -0.6 - (i * 0.37 % 1); s.set(V(x, y, z), V(x + 0.7, y, z), 0.008, 0.35); }); const s = shake(t, 1.5); place(c, [0.2 + s[0], 1.15 + s[1], lerp(4.4, 4.9, t)], [0.1, 0.95, 0]); return { bloom: 0.5 }; } };
}
const TUMBLE = (o, x, y, z, a, b, c) => { o.position.set(x, y, z); o.rotation.set(a, b, c); };
function pivot(o, y) { const g = new THREE.Group(); o.position.y -= y; g.add(o); return g; }
function launch({ makeStage }) { // the ground freezes, he keeps the speed
  const scene = makeStage({ shadowSize: 6, sunDir: [-5, 9, 6] }), sn = scenery(6), sg = new THREE.Group(), rd = new THREE.Group(), m = pivot(guy().root, 1), h = guy(); m.clear(); h.root.position.y = -1; m.add(h.root); sg.add(sn); sg.rotation.y = Math.PI / 2; scene.add(sg, m, rd); for (let i = 0; i < 30; i++) { const s = rbox(1.6, 0.04, 1.5, std(i % 2 ? 0xc9c4b8 : 0xb3ada0, 0.9), [i * 1.62 - 24, 0.02, 0], 0.015); s.receiveShadow = true; rd.add(s); } const c = cam(48), d = dust(26, 5, 0.7, 1.8); scene.add(d); const L = []; for (let i = 0; i < 18; i++) { const s = streak(0xffffff); scene.add(s); L.push(s); }
  return { scene, camera: c, update(t) { const TS = 0.75, u = Math.max(0, t - TS), g = t < TS ? 0 : 0; const fly = u > 0 ? 13 * (0.12 * u + 0.88 * Math.max(0, u - 0.25) ** 1.6) : 0; sn.update(fly); rd.position.x = -(fly % 3.24); if (u <= 0) { standPose(h, t, { neck: [0, 0.35, 0] }); h.setMouth(0.15); TUMBLE(m, 0, 1, 0, 0, 0.55, 0); } else { flail(h, t, 1); h.setMouth(0.95); const k = easeOut(u / 0.9); m.rotation.order = 'ZYX'; TUMBLE(m, 0.25 * k, 1 + 0.75 * k, 0, 0, lerp(0.55, 1.2, k), -1.25 * k - 0.35 * u); } d.position.set(-fly, 0.1, 0); d.update(u - 0.02); L.forEach((s, i) => { const x = 4 - ((i * 1.37 + t * 22) % 8), y = 0.3 + (i * 0.618 % 1) * 3.4, z = -1.2 + (i * 0.37 % 1) * 1.6; s.set(V(x, y, z), V(x + 1.1, y, z), 0.008, 0.45 * smooth(range(u, 0.25, 0.5))); }); const s = shake(t, u > 0 ? 2 + 16 * Math.exp(-u * 5) : 0.8); place(c, [0.2 + s[0], 1.4 + s[1], 4.9], [0.15, 1.45, 0]); return { bloom: 0.35 }; } };
}
function flying({ makeStage }) { // you, your car, your house
  const scene = makeStage({ shadowSize: 11, sunDir: [-5, 10, 8] }), sn = scenery(11), sg = new THREE.Group(), h = guy(), m = new THREE.Group(), ca = car(), cg = new THREE.Group(), ho = X.house(), hg = new THREE.Group(), c = cam(52); sg.add(sn); sg.rotation.y = Math.PI / 2; h.root.position.y = -1; m.add(h.root); ca.position.set(0, -0.7, 1.95); cg.add(ca); ho.position.y = -1.7; hg.add(ho); scene.add(sg, m, cg, hg); const L = []; for (let i = 0; i < 24; i++) { const s = streak(0xffffff); scene.add(s); L.push(s); }
  return { scene, camera: c, update(t) { sn.update(6 + t * 34); flail(h, t); h.setMouth(0.95); m.rotation.order = cg.rotation.order = hg.rotation.order = 'ZYX'; const a = range(t, 0, 0.35), b = easeOut(range(t, 0.22, 0.85)), k = easeOut(range(t, 0.85, 1.6)); TUMBLE(m, lerp(0, -0.55, b) + 0.15 * Math.sin(t * 3), lerp(2.7, 1.75, b), 1.6, 0, 1.1, -1.35 - t * 0.9); TUMBLE(cg, lerp(-6.5, 0.55, b) + 0.2 * Math.sin(t * 2), 3.55 + 0.15 * Math.sin(t * 4), -0.6, 0, Math.PI / 2 - 0.25, -0.5 - t * 1.3); TUMBLE(hg, lerp(-11, -0.3, k) + 0.3 * Math.sin(t * 1.7), 6.7 + 0.2 * Math.sin(t * 3), -3.2, 0, 0.45, -0.35 - t * 0.55); L.forEach((s, i) => { const x = 6 - ((i * 1.37 + t * 30) % 12), y = 0.3 + (i * 0.618 % 1) * 8, z = -3 + (i * 0.37 % 1) * 5; s.set(V(x, y, z), V(x + 1.6, y, z), 0.012, 0.4); }); const z = easeInOut(range(t, 0.2, 1.5)), s = shake(t, 5); place(c, [0.2 + s[0], lerp(1.9, 2.2, z) + s[1], lerp(6.0, 11.5, z)], [0, lerp(2.5, 3.7, z), 0]); return { bloom: 0.35 }; } };
}
function twister() { const g = new THREE.Group(), R = []; for (let i = 0; i < 26; i++) { const u = i / 25, r = 0.25 + u * u * 2.3 + u * 0.4, m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.16 + u * 0.24, 10, 40), new THREE.MeshStandardMaterial({ color: new THREE.Color(0x6d7480).lerp(new THREE.Color(0x9aa2ae), u), roughness: 1, transparent: true, opacity: 0.82 })); m.position.y = u * 8.5; g.add(m); R.push(m); } g.update = (t, push) => R.forEach((m, i) => { const u = i / 25; m.rotation.set(Math.PI / 2 + 0.16 * Math.sin(t * 9 + i * 0.6), 0.16 * Math.cos(t * 9 + i * 0.6), 0); m.position.x = 0.3 * Math.sin(t * 5 + i * 0.35) + push * (0.4 + u * u * 3.2); m.position.z = 0.25 * Math.cos(t * 5 + i * 0.35); m.position.y = u * 8.5 * (1 - 0.1 * push); }); return g; }
function wind({ makeStage }) { // even the tornado gets blown away
  const scene = makeStage({ shadowSize: 9, sunDir: [-5, 9, 6], sun: 1.7 }); mood(scene, { top: 0x5a6b82, mid: 0x8494a8, horizon: 0xb5bfca, floor: 0x8a97a5, key: 0.95 }); field(scene).material.color.set(0x7f9a5c); const P = [[-0.95, 0.2, 4.4, 1], [1.75, -1.2, 5.2, 2], [2.6, -4.5, 5, 3], [-3.2, -5, 5, 4]].map(([x, z, h, s]) => { const p = X.palm(h, s); p.position.set(x, 0, z); scene.add(p); return p; }), tw = twister(); tw.position.set(-0.6, 0, -8); scene.add(tw); const L = [], c = cam(52); for (let i = 0; i < 50; i++) { const s = streak(0xffffff); scene.add(s); L.push(s); }
  const ho = horse(), hg = new THREE.Group(); ho.position.y = -1.2; hg.add(ho); scene.add(hg); const r = rng(4), D = []; for (let i = 0; i < 34; i++) { const o = rbox(0.12 + r() * 0.5, 0.05 + r() * 0.08, 0.1 + r() * 0.25, std([0x8a5a34, 0xb8412c, 0x5f8f3a, 0xd9c79a][i % 4], 0.9), [0, 0, 0], 0.01); o.castShadow = true; scene.add(o); D.push([o, r() * 14, 0.3 + r() * 5.5, -4 + r() * 5, 9 + r() * 8, r() * 6]); } const m = guy(); scene.add(m.root);
  return { scene, camera: c, update(t) { const g = smooth(range(t, 0.1, 0.7)); P.forEach((p, i) => p.bend(1.15 * g + 0.07 * Math.sin(t * 13 + i), t + i)); tw.update(t, 0); const bl = easeIn(range(t, 1.9, 3.1)); tw.update(t, bl * 2.2); tw.position.x = lerp(-1.0, -0.4, t / 2) + bl * 12; L.forEach((s, i) => { const v = 20 + (i % 5) * 4, x = 8 - ((i * 1.37 + (4 - t) * v) % 16), y = 0.15 + (i * 0.618 % 1) * 7, z = -5 + (i * 0.37 % 1) * 7; s.set(V(x, y, z), V(x - 1.8, y, z), 0.011, 0.5 * g); }); D.forEach(([o, x, y, z, v, a]) => { o.position.set(((x + t * v) % 14) - 7, y + 0.3 * Math.sin(t * 4 + a), z); o.rotation.set(a + t * 7, a, t * 9 + a); o.visible = g > 0.3; }); const hx = range(t, 0.7, 2.6); hg.rotation.order = 'ZYX'; TUMBLE(hg, lerp(-6, 6.5, hx), 3.9 + 0.4 * Math.sin(t * 3), -1.5, 0, Math.PI / 2, -t * 1.6);
    const w = Math.sin(t * 26) * 0.05; m.root.rotation.order = 'ZYX'; m.root.position.set(-0.77 + 0.34 * g, 1.35 * g, 0.28); m.root.rotation.set(0, 0, 0); m.root.rotation.z = 0; m.root.rotation.set(0, -Math.PI / 2 * g, (1.45 + w) * 0 ); m.root.rotation.z = (Math.PI / 2 - 0.12 + w) * g; m.setPose({ neck: [-0.4 * g, 0, 0], lSh: [-2.95 * g, 0, 0.1], rSh: [-2.95 * g, 0, -0.1], lHip: [0.1 + w * 4, 0, 0.12], rHip: [0.1 - w * 4, 0, -0.12], lKn: [0.25, 0, 0], rKn: [0.3, 0, 0] }); m.setMouth(0.95); const s = shake(t, 3 + 3 * g), k = t / 3.7; place(c, [lerp(0.6, 0.2, k) + s[0], 1.7 + s[1], lerp(7.4, 8.2, k)], [0.1, 2.55, 0]); return { bloom: 0.3 }; } };
}
function ocean({ makeStage }) {
  const scene = makeStage({ shadowSize: 10, sunDir: [6, 10, 6] }); field(scene).material.color.set(0xe3cf9a); const w = X.wave(60, 10), h = X.house(), p = [[5.6, -1.9], [3.2, 0.2], [2.6, -3.2]].map(([x, z], i) => { const q = X.palm(4, i + 3); q.position.set(x, 0, z); scene.add(q); return q; }), c = cam(56); scene.add(w, h); h.position.set(4.4, 0, 2.6); h.rotation.y = Math.PI / 2;
  return { scene, camera: c, update(t) { w.position.x = lerp(-6, 2.0, easeIn(t / 1.36) * 0.5 + 0.5 * t / 1.36); w.update(t * 1.1); p.forEach((q, i) => q.bend(0.55 + 0.05 * Math.sin(t * 12 + i), t)); const s = shake(t, 4 + 6 * t); place(c, [14 + s[0], 1.3 + s[1], 0.2], [2, lerp(3.4, 4.2, t / 1.36), 0.5]); return { bloom: 0.35 }; } };
}
function where({ makeStage }) { // tilt from the equator up to the pole
  const { scene, pl, st, cl } = space(makeStage), c = cam(38), ps = X.polePost(), tx = X.textPlane(512, 512); pl.rotation.z = 0; ps.scale.setScalar(0.3); ps.position.y = 1.99; pl.add(ps); scene.add(tx); tx.write('?', '#ffe14a', null, 0.85);
  return { scene, camera: c, update(t) { pl.ball.rotation.y = 0.6 + t * 0.35; cl.rotation.y = t * 0.35; ps.rotation.y = t * 0.35; const k = easeInOut(range(t, 0.7, 2.2)), a = lerp(0.05, 1.0, k), d = lerp(9.4, 4.2, k), s = shake(t, 0.8); place(c, [s[0], Math.sin(a) * d + s[1], Math.cos(a) * d], [0, lerp(0, 1.85, k), 0]); const q = easeOut(range(t, 0.3, 0.6)) * (1 - smooth(range(t, 1.2, 1.5))); tx.visible = q > 0.01; tx.scale.setScalar(1.1 * Math.max(0.01, q)); tx.position.set(0, 2.75, 0.5); return { bloom: 0.55 }; } };
}
function polar(makeStage) { const scene = makeStage({ shadowSize: 4, sunDir: [-5, 5, 5] }), g = X.holeGround(0.09, { snow: true, depth: 0.05 }), ps = X.polePost(), m = X.parka(dress(makeHuman('plain'), { top: 0xe8641b, fore: 0xe8641b, legs: 0x23304a })), mg = X.mug(); scene.add(g, ps, m.root, mg); ps.position.set(0.62, 0, -0.25); g.position.set(0.62, 0, -0.25); m.root.position.set(-0.3, 0, 0); const sf = []; const r = rng(3); for (let i = 0; i < 60; i++) { const s = sph(0.018, std(0xffffff, 0.8), [0, 0, 0], [1, 1, 1], 8); scene.add(s); sf.push([s, (r() - 0.5) * 5, r() * 4, (r() - 0.5) * 4 - 0.5]); } const snow = t => sf.forEach(([s, x, y, z], i) => s.position.set(x + 0.2 * Math.sin(t + i), ((y - t * 0.5) % 4 + 4) % 4, z)); const hold = (tilt = 0, up = 0) => { m.root.updateMatrixWorld(true); const p = m.j.rWr.localToWorld(V(0, -0.075, 0.0)); mg.position.set(p.x + 0.0, p.y + 0.045, p.z + 0.075); mg.rotation.set(tilt, -0.6, 0); }; return { scene, ps, m, mg, snow, hold }; }
const HOLD = { ...STAND, rSh: [-0.35, 0, -0.18], rEl: [-1.55, 0, 0.35], lSh: [0.1, 0, 0.2] };
function pole({ makeStage }) {
  const { scene, ps, m, mg, snow, hold } = polar(makeStage), c = cam(42), tx = X.textPlane(1024, 300); scene.add(tx); tx.position.set(0.1, 2.5, -0.3);
  return { scene, camera: c, update(t) { snow(t); const sip = smooth(range(t, 1.0, 1.5)) * (1 - smooth(range(t, 2.2, 2.6))); m.setPose(lerpPose(HOLD, { ...HOLD, rSh: [-0.75, 0, -0.1], rEl: [-1.95, 0, 0.55], neck: [0.05, 0, 0] }, sip)); m.j.chest.rotation.x += idle(t); m.setMouth(0.05); hold(-0.45 * sip); const q = easeOut(range(t, 1.1, 1.4)); tx.visible = q > 0.01; tx.scale.setScalar(0.42 * Math.max(0.01, q)); tx.write('~0 MPH', '#7dff9a', '#10131a', 0.6); const k = smooth(t / 2.7), s = shake(t, 0.8); place(c, [lerp(0.9, 0.35, k) + s[0], 1.5 + s[1], lerp(5.2, 4.3, k)], [0.1, 1.32, 0]); return { bloom: 0.4 }; } };
}
function spill({ makeStage }) {
  const { scene, ps, m, mg, snow, hold } = polar(makeStage), c = cam(36), br = mg.coffee, D = []; const r = rng(7); for (let i = 0; i < 22; i++) { const s = sph(0.016 + r() * 0.014, br, [0, 0, 0], [1, 1, 1], 12); scene.add(s); D.push([s, (r() - 0.5) * 0.5, 0.5 + r() * 0.9, 0.5 + r() * 0.7]); } const pud = sph(0.22, std(0x5a2f16, 0.6), [0, 0, 0], [1, 0.04, 0.8]); scene.add(pud);
  return { scene, camera: c, update(t) { snow(t + 3); const T0 = 0.55, u = t - T0, k = u > 0 ? Math.exp(-u * 5) * Math.sin(u * 24) : 0, d = smooth(range(t, 0.95, 1.3)); m.setPose({ ...HOLD, spine: [0.08 * k, 0, 0.06 * k], rSh: [-0.35 - 0.3 * k, 0, -0.18], neck: [0.42 * d, -0.22 * d, 0] }); m.setMouth(0.55 * d); hold(u > 0 ? lerp(1.35 * easeOut(u / 0.15), 0.9, smooth(u / 0.8)) : 0); mg.liquid.visible = u < 0.12; const p = mg.position; D.forEach(([s, x, y, z], i) => { const v = u - 0.03 - i * 0.004; s.visible = v > 0; const yy = p.y + 0.05 + y * v - 4.9 * v * v; s.position.set(p.x + x * v, Math.max(0.02, yy), p.z + 0.05 + z * v); s.visible = v > 0 && yy > 0.0; }); pud.position.set(p.x, 0.015, p.z + 0.45); pud.visible = u > 0.55; pud.scale.setScalar(1).multiply(V(1, 0.04, 0.8)).multiplyScalar(smooth(range(u, 0.55, 0.8)) + 0.001); const q = smooth(range(t, 0, 0.5)), s = shake(t, u > 0 ? 1 + 8 * Math.exp(-u * 6) : 0.7); place(c, [0.1 + s[0], 1.55 + s[1], lerp(3.9, 3.6, t / 2.3)], [-0.32, 1.22, 0]); return { bloom: 0.4 }; } };
}
export const FADES = [[3.62, 3.72, 3.78, 3.92]];
export const SHOTS = [
  { start: 0, end: 2.12, build: hook },
  { start: 2.12, end: 3.74, build: stumble },
  { start: 3.74, end: 7.66, build: equator },
  { start: 7.66, end: 8.62, build: soAreYou },
  { start: 8.62, end: 10.46, build: launch },
  { start: 10.46, end: 13.42, build: flying },
  { start: 13.42, end: 17.18, build: wind },
  { start: 17.18, end: 18.54, build: ocean },
  { start: 18.54, end: 20.86, build: where },
  { start: 20.86, end: 23.58, build: pole },
  { start: 23.58, end: DURATION + 1, build: spill },
];
