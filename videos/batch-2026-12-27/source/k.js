// Shared helpers for this batch (materials, lathes, flows). Every film has its own scenes and props.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { steelTextures, rng } from './textures.js';
import { glowSprite } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { rbox } from './trainprops.js';
export { THREE, rng, glowSprite, kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, rbox, mergeGeometries };
export const S = (color, roughness = 0.6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
export const P = (color, roughness = 0.4, metalness = 0, extra = {}) => new THREE.MeshPhysicalMaterial({ color, roughness, metalness, clearcoat: 0.8, clearcoatRoughness: 0.15, ...extra });
export const B = (color, extra = {}) => new THREE.MeshBasicMaterial({ color, ...extra });
let ST; const st = () => ST = ST || steelTextures(5);
export const steel = (color = 0xc6ccd4, rough = 0.34, extra = {}) => new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: rough, roughnessMap: st().rough, ...extra });
export const chrome = (color = 0xe6ebf2, rough = 0.07, extra = {}) => new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: rough, ...extra });
export const mesh = (g, m, p = [0, 0, 0], sh = true) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.castShadow = o.receiveShadow = sh; return o; };
export const grp = (...o) => { const g = new THREE.Group(); if (o.length) g.add(...o); return g; };
export const sph = (r, m, p, s = [1, 1, 1], n = 40) => { const o = mesh(new THREE.SphereGeometry(r, n, n * 0.7 | 0), m, p); o.scale.set(...s); return o; };
export const cyl = (r, h, m, p, ax = 'y', n = 48, r2 = r) => { const o = mesh(new THREE.CylinderGeometry(r2, r, h, n), m, p); if (ax === 'x') o.rotation.z = -Math.PI / 2; if (ax === 'z') o.rotation.x = Math.PI / 2; return o; };
// profile [[radius, height], ...] turned round the y axis
export const lathe = (pts, m, seg = 96, a0 = 0, a1 = Math.PI * 2) => mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg, a0, a1), m);
export const tube = (pts, r, m, seg = 60, rs = 16, closed = false) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => p.isVector3 ? p : V(...p)), closed), seg, r, rs, closed), m);
export const torus = (R, r, m, p = [0, 0, 0], n = 96) => mesh(new THREE.TorusGeometry(R, r, 18, n), m, p);
export const extr = (pts, d, m, bevel = 0.02, holes = []) => { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))); holes.forEach(h => { const q = new THREE.Path(); q.absarc(h[0], h[1], h[2], 0, Math.PI * 2, true); s.holes.push(q); }); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 40 }); g.translate(0, 0, -d / 2); return mesh(g, m); };
export const poly = (n, r, a = 0) => Array.from({ length: n }, (_, i) => [Math.cos(a + i / n * 2 * Math.PI) * r, Math.sin(a + i / n * 2 * Math.PI) * r]);
// n instances; f(i, t, o) fills the helper object o (position, scale, rotation); return false hides it
export function inst(n, geo, mat, f, sh = true) { const m = new THREE.InstancedMesh(geo, mat, n), o = new THREE.Object3D(); m.castShadow = sh; m.receiveShadow = sh; m.frustumCulled = false; m.set = t => { for (let i = 0; i < n; i++) { o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.setScalar(1); if (f(i, t, o) === false) o.scale.setScalar(0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); } m.instanceMatrix.needsUpdate = true; }; try { m.set(0); } catch (e) { } return m; }
export function mood(scene, { top, mid, horizon, floor, key = 1, hemi = 1, env = 1, ground = true }) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(horizon); u.floorC.value.set(floor); scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity *= hemi; if (o.isDirectionalLight) o.intensity *= key; if (!ground && o.material?.isShadowMaterial) o.visible = false; }); scene.environmentIntensity = env; }
export const floor = (scene, mat, y = 0, w = 80) => { const f = mesh(new THREE.PlaneGeometry(w, w).rotateX(-Math.PI / 2), mat, [0, y, 0]); f.castShadow = false; scene.add(f); return f; };
export const look = (c, p, l, roll = 0) => place(c, p, l, roll);
export const tex = (w, h, draw, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
// soft noise texture for floors, sand, asphalt
export const speckle = (a, b, n = 9000, s = 512, seed = 3, r0 = 0.6, r1 = 2.2) => tex(s, s, (x) => { const r = rng(seed); x.fillStyle = a; x.fillRect(0, 0, s, s); for (let i = 0; i < n; i++) { x.globalAlpha = 0.15 + r() * 0.5; x.fillStyle = b[r() * b.length | 0]; const q = r0 + r() * r1; x.beginPath(); x.arc(r() * s, r() * s, q, 0, 7); x.fill(); } });
export const arrow = (color, len = 1, r = 0.05) => { const m = P(color, 0.35, 0, { emissive: color, emissiveIntensity: 0.35 }), g = grp(cyl(r, len - r * 4, m, [0, (len - r * 4) / 2, 0]), mesh(new THREE.ConeGeometry(r * 2.4, r * 4.4, 32), m, [0, len - r * 2, 0])); g.mat = m; return g; };
export const glass = (color = 0xdff1ff, op = 0.22, extra = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.04, metalness: 0, transparent: true, opacity: op, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide, ...extra });
export const hide = (o, v) => { o.visible = v; };
export const sharp = (focus, ap = 0.0012, max = 0.008) => ({ focus, aperture: ap, maxblur: max });
