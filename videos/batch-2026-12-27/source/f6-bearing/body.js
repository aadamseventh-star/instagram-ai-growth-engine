// "How did the balls get inside?" Bench-top macro film: brushed steel on a teal workbench.
const PR = 1.9, R = 0.494, GAP = 0.58, W2 = 0.62, N = 7;
const Li = 1.61, Lo = 2.19, STEEL = steel(0xc9d0d9, 0.3), STEEL2 = steel(0xaeb6c2, 0.36), BALL = chrome(0xf2f5fa, 0.05), CAGE = steel(0xd9a441, 0.32, { side: THREE.DoubleSide });
const arc = (cx, cy, r, a, b, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const t = a + (b - a) * i / n; return [cx + Math.cos(t) * r, cy + Math.sin(t) * r]; });
// ring sections: a deep groove of the ball's radius in each ring, axis = y
const gr = R + 0.012, gi = Math.acos((PR - Li) / gr), go = Math.acos((Lo - PR) / gr);
const inner = (m = STEEL) => lathe([[1.0, -W2 + 0.06], [1.06, -W2], [Li - 0.05, -W2], [Li, -W2 + 0.05], ...arc(PR, 0, gr, Math.PI + gi, Math.PI - gi).filter(p => p[0] < Li + 1e-6), [Li, W2 - 0.05], [Li - 0.05, W2], [1.06, W2], [1.0, W2 - 0.06], [1.0, -W2 + 0.06]], m, 160);
const outer = (m = STEEL2) => lathe([[2.74, W2 - 0.07], [2.67, W2], [Lo + 0.05, W2], [Lo, W2 - 0.05], ...arc(PR, 0, gr, go, -go).filter(p => p[0] > Lo - 1e-6), [Lo, -W2 + 0.05], [Lo + 0.05, -W2], [2.67, -W2], [2.74, -W2 + 0.07], [2.74, W2 - 0.07]], m, 160);
function cageHalf(s) { // pressed ribbon that bulges over every ball
  const n = 420, p = [], ix = [], rr = [[PR - 0.2, 0.03], [PR + 0.2, 0.03]];
  const h = a => { let d = 9; for (let i = 0; i < N; i++) { const q = Math.atan2(Math.sin(a - i / N * 6.28319), Math.cos(a - i / N * 6.28319)) * PR; d = Math.min(d, Math.abs(q)); } const rb = R + 0.035; return Math.max(0.02, d < rb ? Math.sqrt(rb * rb - d * d) : 0); };
  for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2; for (const [q] of rr) p.push(Math.sin(a) * q, s * h(a), Math.cos(a) * q); for (const [q] of rr) p.push(Math.sin(a) * q, s * (h(a) + 0.045), Math.cos(a) * q); }
  for (let i = 0; i < n; i++) { const a = i * 4, b = a + 4; ix.push(a, b, a + 1, a + 1, b, b + 1, a + 2, a + 3, b + 2, a + 3, b + 3, b + 2, a, a + 2, b, b, a + 2, b + 2, a + 1, b + 1, a + 3, b + 1, b + 3, a + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const o = grp(mesh(g, CAGE));
  for (let i = 0; i < N; i++) { const a = (i + 0.5) / N * 6.28319; o.add(sph(0.075, chrome(0xffe2a0, 0.2), [Math.sin(a) * PR, s * 0.07, Math.cos(a) * PR], [1, 0.6, 1], 20)); } return o;
}
const PACK = 2 * Math.asin(R * 1.012 / PR);
function bearing({ cage = false, balls = true } = {}) { // front (towards +z) is where the crescent opens
  const g = new THREE.Group(), o = outer(), i = inner(), B7 = Array.from({ length: N }, () => sph(R, BALL, [0, 0, 0], [1, 1, 1], 48)); g.add(o, i, ...B7); g.o = o; g.i = i; g.b = B7;
  if (cage) { g.c1 = cageHalf(1); g.c2 = cageHalf(-1); g.add(g.c1, g.c2); }
  // k: 0 packed at the front with the inner ring pushed back, 1 evenly spread and centred; spin turns the ball set
  g.pose = (k, spin = 0, e = null) => { B7.forEach((b, j) => { const a = lerp((j - 3) * PACK, (j - 3) / N * 6.28319, k) + spin; b.position.set(Math.sin(a) * PR, 0, Math.cos(a) * PR); b.visible = balls; }); i.position.z = -(e ?? GAP * (1 - smooth(range(k, 0, 0.45)))); };
  g.spin = a => { g.pose(1, a * 0.4 + (cage ? 0 : 0)); i.rotation.y = a; if (g.c1) { g.c1.rotation.y = g.c2.rotation.y = a * 0.4 + 0; } };
  g.pose(1); return g;
}
const bench = tex(1024, 1024, (x, w, h) => { x.fillStyle = '#1d6f78'; x.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 5000; i++) { x.globalAlpha = 0.05 + r() * 0.08; x.fillStyle = r() > 0.5 ? '#2f8f97' : '#125059'; x.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 3); } x.globalAlpha = 0.35; x.strokeStyle = '#8fd8da'; x.lineWidth = 2; for (let i = 0; i <= 16; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, h); x.moveTo(0, i * 64); x.lineTo(w, i * 64); x.stroke(); } });
function set(makeStage, o = {}) { const scene = makeStage({ shadowSize: 6, sunDir: [-4, 8, 3], sun: 2.6, ...o }); mood(scene, { top: 0x0c3d49, mid: 0x1a6673, horizon: 0x6fb7bd, floor: 0x1a5a64, hemi: 0.9, env: 1.05 }); const b = bench.clone(); b.repeat.set(10, 10); b.needsUpdate = true; floor(scene, S(0xffffff, 0.62, 0, { map: b }), -W2 - 0.005); return scene; }
const clack = (t, t0, h, f = 5, d = 5) => t < t0 ? 0 : h * Math.abs(Math.sin((t - t0) * f)) * Math.exp(-(t - t0) * d);
// a ball falls on the gap and is refused; the ring keeps turning
function hookShot(makeStage, off = 0, end = false) {
  const scene = set(makeStage), g = bearing({ cage: false }), c = cam(40), x = sph(R, chrome(0xffb057, 0.12), [0, 3, 0], [1, 1, 1], 48); scene.add(g, x);
  return { scene, camera: c, update(t0) { const t = t0 + off; if (end) { const e = GAP * (smooth(range(t0, 0.35, 0.75)) - smooth(range(t0, 1.5, 1.95))); g.pose(e > 0.02 ? 1 - e / GAP : 1, 0, e); g.b.forEach((b, j) => { const a = lerp((j - 3) / N * 6.28319, (j - 3) * PACK, smooth(range(e / GAP, 0, 1))); b.position.set(Math.sin(a) * PR, 0, Math.cos(a) * PR); }); x.visible = t0 > 2.0; } else g.spin(t * 2.2);
    const u = end ? t0 - 2.05 : t; const T = 0.34, y0 = W2 + R * 0.62; const y = u < T ? y0 + 2.0 * (1 - (Math.max(0, u) / T) ** 2) : y0 + clack(u, T, 1.0, 5.2, 2.2); x.position.set(u < T ? 0 : -0.12 * (u - T), y, PR + (u < T ? 0 : 1.15 * range(u, T, T + 1.1) * 0.35)); const k = end ? 0 : t; look(c, [2.6 - 0.35 * k, 6.7 - 0.25 * k, 7.3 - 0.45 * k], [0, -0.35, 0.35]); return { dof: sharp(9.4, 0.0009, 0.006), bloom: 0.25 }; } };
}
const hook = ({ makeStage }) => hookShot(makeStage), loop = ({ makeStage }) => hookShot(makeStage, 0, true);
// the ball is wider than the gap: two gauge bars show it
function gauge({ makeStage }) {
  const scene = set(makeStage), g = bearing(), c = cam(31), x = sph(R, chrome(0xffb057, 0.12), [0, 0, 0], [1, 1, 1], 48), m1 = P(0xff4b32, 0.3, 0, { emissive: 0xff3010, emissiveIntensity: 0.5 }), m2 = P(0xffd23c, 0.3, 0, { emissive: 0xffb000, emissiveIntensity: 0.45 });
  g.pose(1, Math.PI / N); const bar = (m, w) => { const q = grp(rbox(0.07, 0.07, w, m, [0, 0, 0], 0.02), rbox(0.36, 0.07, 0.06, m, [0, 0, w / 2], 0.02), rbox(0.36, 0.07, 0.06, m, [0, 0, -w / 2], 0.02)); scene.add(q); return q; }, a = bar(m1, Lo - Li), b = bar(m2, 2 * R); scene.add(g, x);
  return { scene, camera: c, update(t) { const k = easeOut(range(t, 0.05, 0.4)), z = (Li + Lo) / 2; x.position.set(0, lerp(2.6, W2 + 0.95, k), z); a.position.set(0.0, W2 + 0.06, z); a.scale.set(1, 1, easeOut(range(t, 0.2, 0.55)) + 0.001); b.position.set(0.0, W2 + 0.95 + R + 0.08, z); b.scale.set(1, 1, easeOut(range(t, 0.5, 0.85)) + 0.001); look(c, [6.2 - t * 0.3, 3.4, 4.4], [0, 0.55, z - 0.15]); return { dof: sharp(7.2, 0.0012, 0.006) }; } };
}
// no door, no seam, no screws: a scanning light goes all the way round
function around({ makeStage }) {
  const scene = set(makeStage, { sun: 2.2 }), g = bearing(), c = cam(37), h = torus(2.86, 0.045, B(0x8ff6ff), [0, 0, 0]), p = grp(g, h); scene.add(p); const gl = glowSprite(0x9ff4ff, 1.4); scene.add(gl); h.rotation.x = Math.PI / 2;
  return { scene, camera: c, update(t) { g.pose(1, t * 0.5); const a = easeInOut(range(t, 0, 2.7)) * Math.PI * 2; p.rotation.x = Math.PI / 2 - 0.35; p.position.y = 2.4; p.rotation.z = a * 0.5; h.position.y = lerp(-0.8, 0.8, 0.5 + 0.5 * Math.sin(t * 4.2 - 1.4)); gl.visible = false; look(c, [Math.sin(a * 0.5 - 0.7) * 2.6, 3.3, 11.2], [0, 1.75, 0]); return { dof: sharp(11.2, 0.0004, 0.004), bloom: 0.4 }; } };
}
function heat({ makeStage }) {
  const scene = set(makeStage), g = grp(), m = steel(0xaeb6c2, 0.4), m2 = steel(0xc9d0d9, 0.34), c = cam(40), x = sph(R, chrome(0xffb057, 0.12), [0, 0, 0]), F = []; g.add(outer(m), inner(m2)); scene.add(g, x);
  const noz = grp(cyl(0.16, 1.4, steel(0xd6a24a, 0.25), [0, 0.7, 0], 'y', 32, 0.1), cyl(0.3, 0.9, P(0x1c4fb8), [0, 1.7, 0])); noz.rotation.z = -2.0; noz.position.set(-3.55, 1.3, 1.6); noz.rotation.z = 0.85; scene.add(noz); for (let i = 0; i < 22; i++) { const s = glowSprite(i % 3 ? 0x5aa8ff : 0xff9a3a, 1); scene.add(s); F.push(s); } m.color.set(0x6a4038); m.emissive.set(0xff2400); m2.emissive.set(0xff2400);
  return { scene, camera: c, update(t) { const k = range(t, 0.05, 0.6); m.emissiveIntensity = 0.55 * k; m2.emissiveIntensity = 0.1 * k; F.forEach((s, i) => { const u = (i / 22 + t * 3.2) % 1; s.position.set(lerp(-3.45, -2.3, u) + 0.05 * Math.sin(i * 7), lerp(1.2, 0.3, u) + 0.05 * Math.sin(i * 3 + t * 20), 1.6 - 0.25 * u); s.scale.setScalar(0.18 + 0.75 * u * (1 - u * 0.5)); s.material.opacity = 0.8 * (1 - u); }); x.position.set(0.2, W2 + R * 0.62 + 0.05 * Math.abs(Math.sin(t * 22)), PR); look(c, [1.0, 6.6, 7.6], [-0.35, -0.2, 0.3]); return { bloom: 0.8 }; } };
}
function hammer({ makeStage }) {
  const scene = set(makeStage), g = bearing({ balls: false }), c = cam(40), x = sph(R, chrome(0xffb057, 0.12), [0, 0, 0]), h = grp(cyl(0.42, 1.5, steel(0x8c95a1, 0.3), [0, 0, 0], 'y', 40), cyl(0.3, 0.2, steel(0xd5dbe3, 0.2), [0, -0.8, 0]), rbox(4.6, 0.3, 0.36, S(0xb77a43, 0.55), [2.4, 0.1, 0], 0.12)), hp = grp(h); h.position.x = -4.2; hp.position.set(4.2, W2 + R * 1.62 + 0.9, PR); scene.add(g, x, hp);
  return { scene, camera: c, update(t) { const T = 0.2, a = t < T ? 0.95 * (1 - easeIn(t / T)) : 0.42 * Math.sin(range(t, T, T + 0.45) * Math.PI * 0.8); hp.rotation.z = -a; const y0 = W2 + R * 0.62; const u = t - T; x.position.set(u < 0 ? 0 : -3.4 * u, u < 0 ? y0 : y0 + 4.6 * u - 5 * u * u, PR + (u < 0 ? 0 : 1.6 * u)); g.position.y = u > 0 ? 0.07 * Math.abs(Math.sin(u * 26)) * Math.exp(-u * 9) : 0; look(c, [1.7, 5.2, 8.4], [0, 0.35, 0.4]); return {}; } };
}
const pin = () => { const g = grp(cyl(0.2, 2.6, steel(0xe1b25a, 0.24), [0, 1.3, 0]), cyl(0.34, 1.6, P(0xe2452e, 0.35), [0, 3.1, 0])); return g; };
function push({ makeStage }) { // the trick starts: one push
  const scene = set(makeStage), g = bearing({ balls: false }), c = cam(40), q = pin(); scene.add(g, q); q.rotation.x = 0.3;
  return { scene, camera: c, update(t) { const d = easeOut(range(t, 0, 0.35)), k = easeInOut(range(t, 0.55, 1.15)); g.pose(1, 0, GAP * k); q.position.set(0, lerp(2.6, -0.1, d), 0.78 - GAP * k + 0.02); look(c, [2.2 - 0.5 * t, 6.4 + 0.3 * t, 7.0], [0, -0.3, 0.1]); return { dof: sharp(9.4, 0.0008, 0.005) }; } };
}
const halfRing = (m, r0, r1, a0, a1) => { const o = mesh(new THREE.RingGeometry(r0, r1, 90, 1, a0, a1 - a0).rotateX(-Math.PI / 2), m, [0, W2 + 0.02, 0], false); return o; };
function crescent(color, op) { // the open space between the two rings
  const s = new THREE.Shape(); s.absarc(0, 0, Lo - 0.015, 0, Math.PI * 2); const h = new THREE.Path(); h.absarc(0, GAP - 0.005, Li + 0.012, 0, Math.PI * 2, true); s.holes.push(h); return mesh(new THREE.ShapeGeometry(s, 90).rotateX(-Math.PI / 2), B(color, { transparent: true, opacity: op, depthWrite: false }), [0, W2 + 0.012, 0], false);
}
function gaps({ makeStage }) { // straight down: closed on one side, wide on the other
  const scene = set(makeStage), g = bearing({ balls: false }), c = cam(40), cr = crescent(0x35ff9a, 0), a1 = arrow(0xff4b32, 1.3, 0.09), a2 = arrow(0x35e88a, 1.3, 0.09), x = sph(R, chrome(0xffb057, 0.12), [0, 0, 0]); scene.add(g, cr, a1, a2, x); g.pose(1, 0, GAP); a1.rotation.x = Math.PI / 2; a2.rotation.x = -Math.PI / 2;
  return { scene, camera: c, update(t) { a1.scale.setScalar(easeOut(range(t, 0.1, 0.35)) + 0.001); a2.scale.setScalar(easeOut(range(t, 1.0, 1.25)) + 0.001); a1.position.set(0, W2 + 0.1, -3.65 + 0.07 * Math.sin(t * 9)); a2.position.set(0, W2 + 0.1, 3.7 + 0.07 * Math.sin(t * 9)); cr.material.opacity = 0.85 * range(t, 1.0, 1.3) * (0.75 + 0.25 * Math.sin(t * 8)); x.position.set(lerp(3.6, 0, smooth(range(t, 1.5, 2.1))), W2 + 1.2, (Li + Lo) / 2 + 0.02); x.visible = t > 1.5; look(c, [0, 11.6, 3.4], [0, 0, 0.55]); return {}; } };
}
function drop({ makeStage }) { // seven balls fall into the crescent, one after another
  const scene = set(makeStage), g = bearing(), c = cam(40); scene.add(g); g.pose(0); const order = [3, 2, 4, 1, 5, 0, 6], S0 = g.b.map(b => b.position.clone());
  return { scene, camera: c, update(t) { order.forEach((j, n) => { const T = 0.08 + n * 0.29, u = range(t, T, T + 0.26), b = g.b[j]; b.visible = t > T; const f = easeIn(u) ** 0.7; const sl = smooth(range(u, 0.6, 1)); const a = (j - 3) * PACK; b.position.set(Math.sin(a * lerp(0.75, 1, sl)) * PR, lerp(4.2, 0, f) + clack(t, T + 0.26, 0.14, 18, 14), Math.cos(a * lerp(0.75, 1, sl)) * PR); }); look(c, [1.9 - 0.45 * t, 7.0 + 0.4 * t, 7.4 - 0.3 * t], [0, -0.25, 0.45]); return { dof: sharp(9.9, 0.0007, 0.005) }; } };
}
function full({ makeStage }) { // the eighth is refused
  const scene = set(makeStage), g = bearing(), c = cam(40), x = sph(R, chrome(0xffb057, 0.12), [0, 0, 0]); scene.add(g, x); g.pose(0);
  return { scene, camera: c, update(t) { const T = 0.32, u = t - T, y0 = 1.02; x.position.set(u < 0 ? 0.5 : 0.5 + 3.0 * u, u < 0 ? lerp(4, y0, easeIn(t / T)) : Math.max(-W2 + R, y0 + 3.0 * u - 7 * u * u), 1.8 + (u < 0 ? 0 : 2.6 * u)); look(c, [1.2, 7.4, 7.0], [0, -0.2, 0.5]); return {}; } };
}
function spread({ makeStage }) { // hero: balls slide round, the ring snaps to the centre
  const scene = set(makeStage), g = bearing(), c = cam(40), gl = torus(PR, 0.03, B(0x52ffb0, { transparent: true, opacity: 0 }), [0, W2 + 0.03, 0]); gl.rotation.x = Math.PI / 2; scene.add(g, gl);
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0.15, 2.3)); g.pose(k); if (t > 2.3) g.spin((t - 2.3) * 0.0); gl.material.opacity = Math.max(0, 1 - Math.abs(t - 2.5) * 2.2); gl.scale.setScalar(1 + 0.35 * range(t, 2.35, 3)); look(c, [0.6 - 0.2 * t, lerp(8.4, 10.6, smooth(t / 3)), lerp(6.4, 4.2, smooth(t / 3))], [0, -0.1, 0.35]); return { bloom: 0.4 }; } };
}
function cageIn({ makeStage }) {
  const scene = set(makeStage, { sun: 2.4 }), g = bearing({ cage: true }), c = cam(37), p = grp(g); scene.add(p);
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0.25, 1.15)), l = range(t, 1.7, 4.1); p.position.y = 2.2; p.rotation.x = 0.55 + 0.12 * smooth(l); g.pose(1); g.c1.position.y = lerp(2.4, 0, k); g.c2.position.y = lerp(-2.4, 0, k); if (t > 1.7) g.spin(5.5 * (t - 1.7) ** 1.3); look(c, [lerp(4.6, 2.2, smooth(t / 4)), 5.0, lerp(10.4, 9.6, smooth(t / 4))], [0, 1.75, 0]); return { dof: sharp(11, 0.0004, 0.004) }; } };
}
function fan({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-4, 3, 6] }), c = cam(42), f = grp(), w = P(0xa8552e, 0.35, 0, { emissive: 0x7a3a1c, emissiveIntensity: 0.4 }), br = steel(0xe0b060, 0.25); mood(scene, { top: 0xdfe9ee, mid: 0xe9eef0, horizon: 0xf3f1ea, floor: 0xd9cdbb, ground: false, env: 0.9 }); const ceil = mesh(new THREE.PlaneGeometry(40, 40).rotateX(Math.PI / 2), S(0xf2eee6, 0.9, 0, { emissive: 0xcfe0dc, emissiveIntensity: 0.55 }), [0, 3.4, 0]); scene.add(ceil); for (let i = 0; i < 3; i++) { const b = grp(rbox(2.7, 0.05, 0.62, w, [2.1, 0, 0], 0.02), rbox(0.7, 0.05, 0.16, br, [0.65, 0.01, 0], 0.02)); b.children[0].rotation.x = 0.2; b.rotation.y = i * 2.0944; f.add(b); } f.add(cyl(0.5, 0.32, br, [0, 0.05, 0])); const b = bearing({ cage: true }); b.scale.setScalar(0.16); b.position.y = -0.18; const cap = cyl(0.62, 0.1, w, [0, 0.25, 0]); f.add(cap); scene.add(f, cyl(0.07, 3, br, [0, 1.7, 0]), b, cyl(0.45, 0.3, w, [0, 3.2, 0], 'y', 40, 0.6));
  return { scene, camera: c, update(t) { f.rotation.y = t * 9; b.spin(t * 9); look(c, [1.2, -5.0, 5.4], [0, 0.1, 0]); return {}; } };
}
function bike({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-4, 6, 5] }), c = cam(36), w = grp(), k = S(0x1b1d21, 0.85), rim = steel(0xd5dae2, 0.22); mood(scene, { top: 0x4d9fe6, mid: 0x86c2f0, horizon: 0xd6ecf7, floor: 0x7fb765 }); floor(scene, S(0x7fb05c, 0.95), 0); const road = mesh(new THREE.PlaneGeometry(3.4, 60).rotateX(-Math.PI / 2).rotateY(Math.PI / 2), S(0x70757c, 0.95), [0, 0.01, 0]); scene.add(road); w.add(torus(1.62, 0.13, k), torus(1.46, 0.07, rim), cyl(0.2, 0.62, rim, [0, 0, 0], 'z')); for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283, s = cyl(0.012, 1.42, rim, [Math.cos(a) * 0.76, Math.sin(a) * 0.76, i % 2 ? 0.12 : -0.12], 'y', 6); s.rotation.z = a - Math.PI / 2; w.add(s); } const b = bearing({ cage: true }); b.scale.setScalar(0.12); b.rotation.x = Math.PI / 2; b.position.set(0, 1.76, 0.36); w.position.y = 1.76; const fk = P(0xe2452e, 0.3); scene.add(w, b, tube([[-0.02, 1.76, 0.5], [0.35, 3.0, 0.42], [0.62, 4.0, 0.3]], 0.075, fk), tube([[-0.02, 1.76, -0.5], [0.35, 3.0, -0.42], [0.62, 4.0, -0.3]], 0.075, fk), rbox(0.3, 0.2, 0.9, fk, [0.63, 4.0, 0], 0.05));
  return { scene, camera: c, update(t) { w.rotation.z = t * 7; b.spin(t * 7); look(c, [-2.6, 2.4, 7.2], [0.1, 1.75, 0]); return { dof: sharp(7.4, 0.001, 0.006) }; } };
}
function washer({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-3, 6, 7] }), c = cam(34), g = grp(), w = P(0xf6f8fa, 0.3), dk = S(0x2a2e35, 0.4), dr = grp(); mood(scene, { top: 0xcfe3ea, mid: 0xdcebf0, horizon: 0xeef5f6, floor: 0xb9c9ce }); floor(scene, S(0xb7c7cc, 0.4), 0); const back = mesh(new THREE.PlaneGeometry(40, 20), S(0x9cc7cf, 0.8), [0, 8, -2.6]); scene.add(back); g.add(extr([[-2, 0], [2, 0], [2, 4.6], [-2, 4.6]], 0.3, w, 0.08, [[0, 2.1, 1.32]]).translateZ(1.6), rbox(4.1, 4.7, 0.2, w, [0, 2.33, -1.5], 0.08), rbox(0.2, 4.7, 3.1, w, [-2, 2.33, 0], 0.08), rbox(0.2, 4.7, 3.1, w, [2, 2.33, 0], 0.08), rbox(4.2, 0.2, 3.4, w, [0, 4.7, 0.05], 0.08), torus(1.36, 0.14, steel(0xe3e8ee, 0.16), [0, 2.1, 1.85]), rbox(1.2, 0.34, 0.08, dk, [-0.95, 4.1, 1.83], 0.04), cyl(0.25, 0.2, steel(0xe3e8ee, 0.2), [1.3, 4.1, 1.9], 'z')); const drum = mesh(new THREE.CylinderGeometry(1.4, 1.4, 2.4, 60, 1, true).rotateX(Math.PI / 2), steel(0xbfc8d2, 0.3, { side: THREE.DoubleSide }), [0, 0, 0.3]); dr.add(drum, mesh(new THREE.CircleGeometry(1.4, 60), steel(0xaab3bf, 0.35), [0, 0, -0.9])); [0xe2452e, 0xf6c12b, 0x2f77d0, 0xf4f4f4, 0x33a06a].forEach((q, i) => { const a = i * 1.257; const cl = sph(0.5, S(q, 0.95), [Math.cos(a) * 0.82, Math.sin(a) * 0.82, 0.35], [1, 0.8, 1.1], 40), pp = cl.geometry.attributes.position; for (let j = 0; j < pp.count; j++) { const x = pp.getX(j), y = pp.getY(j), z = pp.getZ(j), f = 1 + 0.16 * Math.sin(x * 11 + i * 2) * Math.cos(y * 9 + i) + 0.1 * Math.sin(z * 17 + x * 13); pp.setXYZ(j, x * f, y * f, z * f); } cl.geometry.computeVertexNormals(); dr.add(cl); }); for (let i = 0; i < 3; i++) { const a = i * 2.094; const f = rbox(0.16, 0.3, 2.2, steel(0xd5dbe3, 0.3), [Math.cos(a) * 1.28, Math.sin(a) * 1.28, 0.3], 0.05); f.rotation.z = a + 1.57; dr.add(f); } dr.position.set(0, 2.1, 0.2); const b = bearing({ cage: true }); b.scale.setScalar(0.16); b.rotation.x = Math.PI / 2; b.position.set(0, 2.1, -0.5); g.add(dr, b); scene.add(g);
  return { scene, camera: c, update(t) { dr.rotation.z = -t * 8; b.spin(t * 8); g.position.x = 0.02 * Math.sin(t * 50); look(c, [2.4, 3.6, 11.5], [0, 1.85, 0]); return {}; } };
}
export const SHOTS = [
  [0, hook], [1.42, gauge], [3.0, around], [5.8, heat], [6.55, hammer], [7.38, push], [9.27, gaps], [12.0, drop], [14.2, full], [15.55, spread], [18.65, cageIn], [22.85, fan], [24.1, bike], [24.75, washer], [26.2, loop],
];
