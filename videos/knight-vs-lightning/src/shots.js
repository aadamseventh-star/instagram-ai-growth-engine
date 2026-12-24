import { THREE, makeHuman, standArmor, sword, stand, glowSprite, sparks, streak, rippleOverlay, materials, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm, train, track, car, snail, dust, RAIL_Y, TIE_Y, GAUGE, NOSE_Z, lerpPose, toWorld, surfaceHit, idle, STAND, standPose, proud, railScene, speedLines, CROUCH, AIR, REST_POSE, jump, run, dress, mood } from "./common.js";
import { rod, turtle, horse, crane, floorScale, balance, fireKit, backpack, LADDER, rungAt, ladder, castleWall, coin, bigWheel, bigRail, warnSign, CAR, carriage, scenery, arrow3d, label, planet, stars, bolt, crackle, rain, clouds } from "./props2.js";
export const CAPTIONS = [
  [0.00, 'Would a knight\'s'],
  [0.56, 'armor save you'],
  [1.36, 'from lightning?'],
  [2.16, 'A metal suit'],
  [3.12, 'sounds like the worst'],
  [4.00, 'thing to wear'],
  [4.64, 'in a storm'],
  [5.36, 'But electricity would'],
  [6.40, 'rather flow through'],
  [7.28, 'steel than skin'],
  [8.80, 'so most of it'],
  [9.52, 'races around the outside'],
  [11.20, 'That\'s the same'],
  [11.76, 'trick that protects'],
  [12.80, 'you inside a car'],
  [14.16, 'But armor is full'],
  [15.04, 'of gaps'],
  [15.92, 'and at every gap'],
  [16.96, 'the current can'],
  [17.52, 'jump to your body'],
  [18.56, 'And lightning heats'],
  [19.52, 'the air to five'],
  [20.40, 'times hotter than'],
  [21.36, 'the surface of the sun'],
  [22.56, 'So the armor'],
  [23.20, 'might steer some'],
  [23.92, 'of it away'],
  [24.64, 'but it won\'t'],
  [25.28, 'save you'],
  [25.84, 'Get in the car'],
  [26.80, 'And leave the sword'],
  [27.68, 'outside', 28.71],
];
export const DURATION = 28.91;

function storm(makeStage, { hy = 6.5, rn = 500, lit = 0.75 } = {}) { const scene = makeStage({ shadowSize: 4, sunDir: [-4, 7, 5] }); mood(scene, { top: 0x1b2333, mid: 0x36455c, horizon: 0x71839a, floor: 0x3a4556, key: lit, hemi: 0.85, env: 0.65 }); const cl = clouds(hy), ra = rain(rn); scene.add(cl, ra); const fl = new THREE.PointLight(0xbcd6ff, 0, 30, 1.2); scene.add(fl); fl.position.set(0.5, 3, 2.5); scene.userData.fl = fl;
  return { scene, cl, ra, flash: v => { cl.flash(v); fl.intensity = 40 * v; } }; }
const strike = (t, t0, len = 0.7) => { const u = t - t0; return u < 0 || u > len ? 0 : Math.max(Math.exp(-u * 5), u > 0.18 && u < 0.42 ? 0.75 : 0) * (1 - range(u, len - 0.15, len)); };
function raise(kn, t, k) { kn.setPose({ ...STAND, lHip: [0, 0, 0.16], rHip: [0, 0, -0.16], lAn: [0, 0, -0.16], rAn: [0, 0, 0.16], chest: [-0.06 + idle(t), 0, 0], neck: [-0.15 * k, 0.1, 0], lSh: [0.1, 0, 0.35], lEl: [-0.5, 0, 0] }); kn.root.updateMatrixWorld(true); const h = kn.root.localToWorld(V(lerp(-0.42, -0.33, k), lerp(1.15, 2.0, k), lerp(0.3, 0.08, k))); ikArm(kn, 'r', h, kn.root.localToWorld(V(-1.2, 1.5, 0.1)), V(0, 0, 1)); }
function armed() { const kn = makeHuman('knight'), sw = sword(); kn.j.rWr.add(sw); sw.position.set(0, -0.07, 0); return { kn, sw }; }
function point(sw, dir) { sw.parent.updateMatrixWorld(true); const q = sw.parent.getWorldQuaternion(new THREE.Quaternion()).invert(); sw.quaternion.copy(q.multiply(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir.clone().normalize()))); }
function hook({ makeStage }) {
  const { scene, ra, flash } = storm(makeStage), { kn, sw } = armed(); scene.add(kn.root); kn.root.rotation.y = 0.12; const c = cam(46), D = V(-0.03, 1, -0.02); raise(kn, 1, 1); point(sw, D); sw.updateMatrixWorld(true); const tip = sw.localToWorld(V(0, 0.95, 0)), b = bolt(V(0.9, 7, -1.5), tip, { seed: 3 }), cr = crackle(4), gl = glowSprite(0xbfdcff, 1.6); gl.position.copy(tip); scene.add(b, cr, gl);
  return { scene, camera: c, update(t) { const TH = 1.12, a = strike(t, TH, 1.0); raise(kn, t, easeOut(range(t, 0, 0.45))); point(sw, D); ra.update(t); b.update(a, t); cr.update(a, t); gl.material.opacity = a; const e = 0.35 * strike(t, 0.12, 0.4); flash(Math.max(a, e)); const k = t / 2.1, s = shake(t, 1 + 8 * a); place(c, [0.25 + s[0], 0.7 + s[1], lerp(5.3, 4.9, k)], [-0.05, 1.75, 0]); return { bloom: 0.6 + 0.5 * a, exposure: 1 + 0.25 * a }; } };
}
function worst({ makeStage }) {
  const { scene, ra, flash } = storm(makeStage), kn = makeHuman('knight'); scene.add(kn.root); kn.root.rotation.y = 0.2; const c = cam(38), B = [[0.5, V(-3, 7, -7), V(-2.1, 0, -7), 5], [1.9, V(2.4, 7, -7), V(1.7, 0, -7), 8]].map(([t0, a, b, s]) => { const x = bolt(a, b, { seed: s, r: 0.05 }); scene.add(x); return [t0, x]; });
  return { scene, camera: c, update(t) { ra.update(t); let f = 0; for (const [t0, x] of B) { const a = strike(t, t0, 0.8); x.update(a, t); f = Math.max(f, a * 0.55); } flash(f); const lk = kf(t, [[0, 0], [0.6, 0], [0.85, 0.75], [1.7, 0.75], [2.0, -0.7]]), q = Math.sin(t * 34) * 0.012; standPose(kn, t, { spine: [0.06, 0, q], neck: [-0.2, lk * 0.7, 0], head: [-0.1, lk * 0.3, 0], lSh: [-0.35, 0, 0.12], rSh: [-0.35, 0, -0.12], lEl: [-1.9, 0.5, 0], rEl: [-1.9, -0.5, 0], lKn: [0.15 + q * 3, 0, 0], rKn: [0.15 - q * 3, 0, 0], lHip: [-0.08, 0, 0.03], rHip: [-0.08, 0, -0.03] }); const k = t / 3.2, s = shake(t, 1 + 3 * f); place(c, [lerp(0.35, 0.1, k) + s[0], 1.35 + s[1], lerp(3.9, 3.2, k)], [0, 1.25, 0]); return { bloom: 0.5 }; } };
}
function steel({ makeStage }) { // armoured and bare side by side: the current crawls over the steel
  const { scene, ra, flash } = storm(makeStage, { rn: 300 }), kn = makeHuman('knight'); scene.add(kn.root); const c = cam(42), cr = crackle(9, { n: 6 }), b = bolt(V(-0.7, 7, -1), V(0, 1.98, 0), { seed: 12, r: 0.03 }); scene.add(cr, b);
  return { scene, camera: c, update(t) { ra.update(t * 0.35); const a = t < 0.35 ? 0 : 0.7 + 0.3 * Math.sin(t * 31); standPose(kn, t, { lSh: [0, 0, 0.42], rSh: [0, 0, -0.42] }); cr.update(a, t * 0.8); b.update(t < 0.35 ? 0 : a, t * 0.8); flash(a * 0.45); const k = t / 3.4, s = shake(t, 1.5 + a); place(c, [lerp(-1.1, 0.7, k) + s[0], 1.25 + s[1], lerp(4.4, 3.9, k)], [0, 1.15, 0]); return { bloom: 0.75 }; } };
}
function outsideShot({ makeStage }) {
  const { scene, ra, flash } = storm(makeStage, { rn: 200 }), kn = makeHuman('knight'); scene.add(kn.root); const c = cam(32), cr = crackle(21, { n: 9, variants: 5 }); scene.add(cr);
  return { scene, camera: c, update(t) { ra.update(t * 0.3); const a = 0.75 + 0.25 * Math.sin(t * 27); standPose(kn, t, { lSh: [0, 0, 0.42], rSh: [0, 0, -0.42] }); cr.update(a, t * 0.8); flash(a * 0.35); const an = lerp(-0.6, 0.75, t / 2.4), s = shake(t, 1.2); place(c, [Math.sin(an) * 2.3 + s[0], 1.4 + s[1], Math.cos(an) * 2.3], [0, 1.3, 0]); return { dof: { focus: 2.2, aperture: 0.0015, maxblur: 0.006 }, bloom: 0.75 }; } };
}
const SITP = { spine: [0, 0, 0], lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: [1.35, 0, 0], rKn: [1.35, 0, 0], lSh: [-0.9, 0, 0.1], rSh: [-0.9, 0, -0.1], lEl: [-0.7, 0, 0], rEl: [-0.7, 0, 0] };
function carShot({ makeStage }) {
  const { scene, ra, flash } = storm(makeStage), ca = car(true), m = dress(makeHuman('plain'), { top: 0xe0462e, fore: 'skin', legs: 0x2f4f86 }); if (m.armor?.vest) m.armor.vest.visible = false; const g = new THREE.Group(); g.add(ca, m.root); g.position.z = 1.4; g.rotation.y = 0.0; scene.add(g); m.root.scale.setScalar(0.95); m.root.position.set(0.3, -0.33, -2.45); const il = new THREE.PointLight(0xffe2b8, 7, 2.6); il.position.set(0, 1.3, -1.7); g.add(il); const c = cam(46);
  ca.updateMatrixWorld(true); const top = V(0, 1.47, -0.75), b = bolt(V(0.8, 7.2, -3), top, { seed: 17, r: 0.04 }), gl = glowSprite(0xbfdcff, 1.4); gl.position.copy(top); scene.add(b, gl); const rim = [[top, V(-0.74, 1.47, -0.4)], [V(-0.74, 1.47, -0.4), V(-0.92, 0.9, -0.2)], [V(-0.92, 0.9, -0.2), V(-0.98, 0.02, 0.35)], [top, V(0.72, 1.47, -0.35)], [V(0.72, 1.47, -0.35), V(0.8, 0.95, 0.05)], [V(0.8, 0.95, 0.05), V(0.5, 0.92, 1.42)], [V(0.5, 0.92, 1.42), V(0.55, 0.02, 1.55)]].map(([p, q], i) => { const x = bolt(p, q, { seed: i + 30, r: 0.011, amp: 0.07, branches: 0 }); scene.add(x); return x; });
  return { scene, camera: c, update(t) { const a = Math.max(strike(t, 0.55, 1.0), strike(t, 1.75, 0.9)); ra.update(t); b.update(a, t); rim.forEach(x => x.update(a, t)); gl.material.opacity = a; flash(a * 0.8); m.setPose({ ...SITP, neck: [0, -0.35, 0], rSh: [-1.6, 0, -0.5], rEl: [-1.5, 0, 0] }); m.setMouth(0.5); const k = t / 2.95, s = shake(t, 1 + 6 * a); place(c, [lerp(-2.2, -1.5, k) + s[0], 1.75 + s[1], lerp(5.4, 4.6, k)], [0, 1.2, 0]); return { bloom: 0.55 + 0.3 * a }; } };
}
const GAPS = [['neck', 0, 0.04, 0.1], ['lSh', 0.0, -0.06, 0.08], ['rSh', 0.0, -0.06, 0.08], ['lEl', 0, 0.0, 0.07], ['rEl', 0, 0.0, 0.07], ['lKn', 0, 0.0, 0.1], ['rKn', 0, 0.0, 0.1], ['head', 0, 0.1, 0.15]];
function gaps({ makeStage }) {
  const { scene, ra, flash } = storm(makeStage, { rn: 200, lit: 1 }), kn = makeHuman('knight'); scene.add(kn.root); const c = cam(38), G = GAPS.map(([j, ...p]) => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.095, 0.011, 12, 40), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.12, 0.08), toneMapped: false, depthTest: false, transparent: true })); r.renderOrder = 8; scene.add(r); return [r, j, V(...p)]; });
  return { scene, camera: c, update(t) { ra.update(t * 0.4); flash(0.1); standPose(kn, t, { lSh: [0, 0, 0.5], rSh: [0, 0, -0.5], lEl: [-0.35, 0, 0], rEl: [-0.35, 0, 0], lHip: [0, 0, 0.15], rHip: [0, 0, -0.15] }); kn.root.updateMatrixWorld(true); const k = t / 1.8, s = shake(t, 0.7); place(c, [lerp(-0.4, 0.3, k) + s[0], 1.2 + s[1], lerp(3.9, 3.5, k)], [0, 1.0, 0]);
    G.forEach(([r, j, p], i) => { const u = easeOut(range(t, 0.3 + i * 0.09, 0.55 + i * 0.09)); r.visible = u > 0.01; r.position.copy(kn.j[j].localToWorld(p.clone())); r.lookAt(c.position); r.scale.setScalar((1.9 - 0.9 * u) * (1 + 0.07 * Math.sin(t * 9 + i))); r.material.opacity = u; }); return { bloom: 0.5 }; } };
}
function leap({ makeStage }) { // close on the armpit: the arc leaves the steel and jumps in
  const { scene, ra, flash } = storm(makeStage, { rn: 150 }), kn = makeHuman('knight'); scene.add(kn.root); kn.root.rotation.y = -0.1; const c = cam(30), cr = crackle(31, { n: 6 }); scene.add(cr); standPose(kn, 0, { lSh: [-0.2, 0, 0.95], rSh: [0, 0, -0.35], lEl: [-0.4, 0, 0], neck: [0, 0.3, 0] }); kn.root.updateMatrixWorld(true);
  const J = [['lSh', V(0.0, -0.03, 0.03), V(0.3, 1.18, 0.34)], ['neck', V(0, 0.03, 0.05), V(-0.12, 1.36, 0.34)], ['lEl', V(0, 0, 0.0), V(0.42, 1.08, 0.36)]].map(([j, p, a], i) => { const q = kn.j[j].localToWorld(p), b = bolt(a, q.clone().add(V(0, 0, 0.1)), { seed: 50 + i, r: 0.0065, amp: 0.09, branches: 3, color: 0xff7a5a }), g = glowSprite(0xff5a30, 0.4), s = sparks(70, { speed: 1.2, spread: 1.5, gravity: -3, life: 0.45, size: 0.014, seed: 5 + i, dir: V(0.2, 0.4, 1) }); g.position.copy(q).add(V(0, 0, 0.14)); s.position.copy(g.position); scene.add(b, g, s); return [b, g, s, 0.4 + i * 0.6]; });
  return { scene, camera: c, update(t) { ra.update(t * 0.3); let e = 0; for (const [b, g, s, t0] of J) { const a = t < t0 ? 0 : 0.7 + 0.3 * Math.sin(t * 37 + t0 * 9); b.update(a, t); g.material.opacity = a; s.update(((t - t0) % 0.6)); s.visible = t > t0; e = Math.max(e, t < t0 ? 0 : Math.exp(-(t - t0) * 5)); } const q = Math.sin(t * 40) * 0.02 * range(t, 0.4, 0.6); standPose(kn, 0, { lSh: [-0.2 + q, 0, 0.95 + q], rSh: [0, 0, -0.35], lEl: [-0.4 + q, 0, 0], neck: [-q * 2, 0.3, q] }); cr.update(0.7 + 0.2 * Math.sin(t * 29), t * 0.8); flash(0.25 + 0.4 * e); const k = t / 2.7, s = shake(t, 1 + 4 * e); place(c, [lerp(0.95, 0.55, k) + s[0], 1.42 + s[1], lerp(2.5, 2.1, k)], [0.12, 1.34, 0]); return { dof: { focus: 2.1, aperture: 0.0015, maxblur: 0.006 }, bloom: 0.8 }; } };
}
function sun(r) { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#ff9d1c'; x.fillRect(0, 0, 512, 256); for (let i = 0; i < 260; i++) { const h = n => { const v = Math.sin(i * 12.9 + n * 78.2) * 43758.5; return v - Math.floor(v); }; x.fillStyle = h(3) > 0.5 ? 'rgba(255,226,90,.35)' : 'rgba(240,90,10,.3)'; x.beginPath(); x.arc(h(1) * 512, h(2) * 256, 6 + h(4) * 26, 0, 7); x.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const g = new THREE.Group(), m = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(1.25, 1.1, 1), toneMapped: false })), gl = glowSprite(0xff8a20, r * 3.6); gl.material.opacity = 0.55; g.add(gl, m); g.ball = m; return g; }
function hot({ makeStage }) { // one bolt balances five suns
  const { scene, flash } = storm(makeStage, { rn: 1, hy: 7.4 }), c = cam(44), b = bolt(V(-0.75, 7.6, 0), V(-0.75, 0, 0), { seed: 71, r: 0.075, amp: 0.4, variants: 4, branches: 3 }), gl = glowSprite(0xa8ccff, 3); gl.position.set(-0.75, 2.4, -0.3); scene.add(b, gl); const S = [0, 1, 2, 3, 4].map(i => { const s = sun(0.3); s.position.set(0.72, 1.62 + i * 0.7, 0); scene.add(s); return s; });
  return { scene, camera: c, update(t) { const a = 0.8 + 0.2 * Math.sin(t * 33); b.update(a, t); gl.material.opacity = 0.3 * a; flash(0.3 * a); S.forEach((s, i) => { const u = range(t, 1.35 + i * 0.27, 1.6 + i * 0.27), z = u <= 0 ? 0.001 : 1 + 0.35 * Math.sin(u * Math.PI) - (1 - u) ** 2; s.visible = u > 0; s.scale.setScalar(Math.max(0.001, z)); s.ball.rotation.y = t * 0.6 + i; }); const k = t / 4, sh = shake(t, 1.4); place(c, [lerp(-0.2, 0.05, k) + sh[0], 2.2 + sh[1], lerp(6.6, 7.0, k)], [0, 2.35, 0]); return { bloom: 0.6 }; } };
}
function topple({ makeStage }) {
  const { scene, ra, flash } = storm(makeStage), kn = makeHuman('knight'), piv = new THREE.Group(); piv.add(kn.root); scene.add(piv); piv.rotation.order = 'YXZ'; piv.rotation.y = 0.5; const c = cam(46), b = bolt(V(1.0, 7, -1.5), V(0, 1.98, 0), { seed: 88 }), cr = crackle(14), du = dust(16, 9, 0.12, 1.1); scene.add(b, cr, du); const sm = Array.from({ length: 12 }, (_, i) => { const s = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), new THREE.MeshStandardMaterial({ color: 0x565c66, transparent: true, opacity: 0.4, roughness: 1, depthWrite: false })); scene.add(s); return s; });
  return { scene, camera: c, update(t) { const TH = 0.35, a = strike(t, TH, 0.8), F = range(t, 1.45, 2.05), fall = easeIn(F) ; ra.update(t); b.update(a, t); cr.update(a, t); flash(a); const q = a > 0 ? Math.sin(t * 60) * 0.05 : 0; kn.setPose({ spine: [q, 0, -q], neck: [-0.1 + q, q, 0], lSh: [-0.2 + q, 0, 0.9 * range(t, TH, TH + 0.1) + 0.2], rSh: [-0.2 - q, 0, -0.9 * range(t, TH, TH + 0.1) - 0.2], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0], lHip: [0, 0, 0.14], rHip: [0, 0, -0.14], lAn: [0, 0, -0.14], rAn: [0, 0, 0.14] }); const l = t - 2.05, bo = l > 0 ? 0.07 * Math.abs(Math.sin(l * 13)) * Math.exp(-l * 6) : 0; piv.rotation.x = -(Math.PI / 2 - 0.02) * fall + bo + (t > 0.9 && t < 1.45 ? 0.05 * Math.sin((t - 0.9) * 9) : 0); piv.position.set(0, 0.16 * fall, 0.75 * fall); du.visible = false; du.position.set(-0.3, 0.05, 0); du.update(l); 
    sm.forEach((s, i) => { const u = ((t - TH) * 0.55 + i / 12) % 1, on = t > TH + 0.15 && t - TH > u * 1.8; s.visible = on; const y = lerp(1.75, 0.35, fall); s.position.set(Math.sin(i * 2.4) * 0.16 + Math.sin(u * 5 + i) * 0.08, y + u * 1.3, Math.cos(i * 2.4) * 0.12 - (0.5 * fall)); s.scale.setScalar(0.5 + u * 1.9); s.material.opacity = 0.4 * (1 - u); });
    const k = smooth(range(t, 1.2, 2.4)), s = shake(t, 1 + 7 * a + (l > 0 ? 7 * Math.exp(-l * 7) : 0)); place(c, [0.3 + s[0], lerp(0.9, 1.4, k) + s[1], lerp(5.0, 4.6, k)], [0, lerp(1.6, 0.95, k), 0]); return { bloom: 0.55 + 0.4 * a, exposure: 1 + 0.2 * a + 0.6 * k }; } };
}
function getIn({ makeStage }) { // knight safe in the car, sword planted outside gets the bolt
  const { scene, ra, flash } = storm(makeStage), ca = car(true), kn = makeHuman('knight'), g = new THREE.Group(), sw = sword(); g.add(ca, kn.root); kn.root.scale.setScalar(0.93); kn.root.position.set(0.3, -0.34, -2.45); const il = new THREE.PointLight(0xffe2b8, 7, 2.6); il.position.set(0, 1.3, -1.7); g.add(il); g.position.set(0.55, 0, 0.9); g.rotation.y = -0.18; scene.add(g, sw); sw.rotation.x = Math.PI; sw.position.set(-0.95, 0.88, 1.5); const top = V(-0.95, 1.08, 1.5), b = bolt(V(-1.6, 7.4, -1.6), top, { seed: 93, r: 0.035, branches: 0 }), gl = glowSprite(0xbfdcff, 1.2), sp = sparks(160, { speed: 3, spread: 1.6, gravity: -6, life: 0.7, size: 0.035, seed: 3, dir: V(0, 1, 0.3) }); gl.position.copy(top); sp.position.copy(top); scene.add(b, gl, sp); const c = cam(50);
  return { scene, camera: c, update(t) { const TH = 1.75, a = strike(t, TH, 1.0); ra.update(t); b.update(a, t); gl.material.opacity = a; sp.update(t - TH); sp.visible = t > TH; flash(a); const w = Math.sin(t * 10) * 0.3 * (t < TH); kn.setPose({ ...SITP, neck: [0, t < TH ? -0.3 : -0.7, 0], rSh: [-2.1, 0, -0.35 + w], rEl: [-1.2, 0, w] }); const k = smooth(range(t, 0, 2.2)), s = shake(t, 1 + 9 * a); place(c, [lerp(0.1, -0.4, k) + s[0], 1.5 + s[1], lerp(4.6, 6.4, k)], [lerp(0.5, 0.05, k), 1.15, 0]); return { bloom: 0.55 + 0.4 * a }; } };
}
export const FADES = [[5.18, 5.3, 5.36, 5.5]];
export const SHOTS = [
  { start: 0, end: 2.12, build: hook },
  { start: 2.12, end: 5.32, build: worst },
  { start: 5.32, end: 8.76, build: steel },
  { start: 8.76, end: 11.16, build: outsideShot },
  { start: 11.16, end: 14.12, build: carShot },
  { start: 14.12, end: 15.9, build: gaps },
  { start: 15.9, end: 18.52, build: leap },
  { start: 18.52, end: 22.52, build: hot },
  { start: 22.52, end: 25.8, build: topple },
  { start: 25.8, end: DURATION + 1, build: getIn },
];
