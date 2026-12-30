import * as THREE from 'three';
// torque-free rigid body (Euler's equations, midpoint rule). Returns f(t) -> orientation
export function spin(I, w0, T, q0) {
  const dt = 1 / 1500, E = w => [(I[1] - I[2]) * w[1] * w[2] / I[0], (I[2] - I[0]) * w[2] * w[0] / I[1], (I[0] - I[1]) * w[0] * w[1] / I[2]];
  let w = [...w0]; const q = (q0 || new THREE.Quaternion()).clone(), out = [q.clone()], r = new THREE.Quaternion();
  for (let i = 1; i <= T / dt + 12; i++) { const a = E(w), m = w.map((v, k) => v + a[k] * dt / 2), b = E(m); w = w.map((v, k) => v + b[k] * dt); const s = Math.hypot(...m) || 1e-9, h = s * dt / 2, u = Math.sin(h) / s; q.multiply(r.set(m[0] * u, m[1] * u, m[2] * u, Math.cos(h))).normalize(); if (i % 6 === 0) out.push(q.clone()); }
  const f = t => { const x = Math.max(0, Math.min(out.length - 1.001, t * 250)), i = Math.floor(x); return out[i].clone().slerp(out[i + 1], x - i); };
  f.flips = []; let p = 1; out.forEach((o, i) => { const x = new THREE.Vector3(1, 0, 0).applyQuaternion(o).x; if (x * p < 0) { f.flips.push(i / 250); p = -p; } }); return f;
}
