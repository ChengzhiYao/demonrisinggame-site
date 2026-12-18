// Hero: a pixel-art scene that starts flat (2D) and lifts into voxels (3D).
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js';
{
  const W = 128, H = 72;
  const canvas = document.getElementById('hero-canvas');
  if (canvas) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- build the pixel art ----------
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const px = []; // {x,y,c,z,d}
  const grid = new Array(W * H).fill(null);
  const put = (x, y, c, z, d) => {
    if (x < 0 || y < 0 || x >= W || y >= H) return;
    grid[y * W + x] = { x, y, c, z, d };
  };
  const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  const hex = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

  // sky
  const s0 = hex('#0d0414'), s1 = hex('#2a0a24'), s2 = hex('#5c1222');
  for (let y = 0; y < H; y++) {
    const t = y / (H * 0.62);
    const c = t < 0.6 ? mix(s0, s1, t / 0.6) : mix(s1, s2, Math.min(1, (t - 0.6) / 0.4));
    for (let x = 0; x < W; x++) {
      const band = ((y + (x % 3 === 0 ? 1 : 0)) % 4 === 0) ? 0.94 : 1; // dithering
      put(x, y, c.map(v => Math.round(v * band)), -70, 1);
    }
  }
  for (let i = 0; i < 60; i++) {
    const x = Math.floor(rnd() * W), y = Math.floor(rnd() * 34);
    put(x, y, rnd() < 0.3 ? [255, 210, 220] : [170, 120, 160], -69, 1);
  }
  // blood moon
  const mx = 92, my = 17, mr = 13;
  for (let y = my - mr; y <= my + mr; y++) for (let x = mx - mr; x <= mx + mr; x++) {
    const d = Math.hypot(x - mx, y - my);
    if (d <= mr) {
      let c = d < mr * 0.55 ? hex('#ff7a45') : d < mr * 0.85 ? hex('#e0402e') : hex('#9c1a24');
      const cr = Math.sin(x * 1.7) * Math.cos(y * 1.3);
      if (cr > 0.75 && d < mr - 2) c = mix(c, [120, 20, 30], 0.5);
      put(x, y, c, -55, 2);
    } else if (d <= mr + 2.5) {
      const cur = grid[y * W + x];
      if (cur) cur.c = mix(cur.c, [200, 40, 50], 0.35 * (1 - (d - mr) / 2.5));
    }
  }
  // far mountains
  for (let x = 0; x < W; x++) {
    const h = 44 + Math.round(Math.sin(x * 0.11) * 4 + Math.sin(x * 0.31 + 1) * 2 + Math.sin(x * 0.05) * 3);
    for (let y = h; y < H; y++) put(x, y, y === h ? hex('#4a1636') : hex('#24091f'), -35, 3);
  }
  // castle
  const cx = 52, base = 60;
  const stone = hex('#3a1846'), stone2 = hex('#2a1036'), edge = hex('#5a2a6a');
  const block = (x0, y0, w, h, z, d) => {
    for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) {
      let c = ((x + y * 3) % 7 === 0) ? stone2 : stone;
      if (x === x0 || y === y0) c = edge;
      put(x, y, c, z, d);
    }
    for (let x = x0; x < x0 + w; x += 2) put(x, y0 - 1, edge, z, d); // crenellations
  };
  block(cx - 22, base - 16, 44, 16, 0, 8);            // wall
  block(cx - 8, base - 30, 16, 30, 4, 10);            // keep
  block(cx - 26, base - 26, 7, 26, 6, 7);             // left tower
  block(cx + 19, base - 26, 7, 26, 6, 7);             // right tower
  block(cx - 3, base - 40, 6, 12, 8, 6);              // spire base
  for (let i = 0; i < 6; i++) for (let x = cx - 3 + Math.floor(i / 2); x < cx + 3 - Math.floor(i / 2); x++) put(x, base - 41 - i, edge, 8, 6);
  for (const tx of [cx - 26, cx + 19]) for (let i = 0; i < 4; i++) for (let x = tx + i; x < tx + 7 - i; x++) put(x, base - 27 - i, edge, 6, 7);
  // windows
  const win = hex('#ffc94a');
  [[cx - 4, base - 24], [cx + 2, base - 24], [cx - 4, base - 17], [cx + 2, base - 17], [cx - 24, base - 18], [cx + 21, base - 18], [cx - 15, base - 9], [cx + 13, base - 9], [cx - 1, base - 36]]
    .forEach(([x, y]) => { put(x, y, win, 9, 2); put(x + 1, y, win, 9, 2); put(x, y + 1, win, 9, 2); put(x + 1, y + 1, win, 9, 2); });
  // gate
  for (let y = base - 9; y < base; y++) for (let x = cx - 3; x < cx + 3; x++) put(x, y, hex('#0a0208'), 5, 2);
  // banners
  const banner = (x0, y0) => {
    for (let y = y0; y < y0 + 8; y++) for (let x = x0; x < x0 + 3; x++) put(x, y, hex('#b3182a'), 9, 1);
    put(x0 + 1, y0 + 8, hex('#b3182a'), 9, 1);
    put(x0 + 1, y0 + 3, hex('#f2e6c8'), 10, 1);
  };
  banner(cx - 13, base - 15); banner(cx + 10, base - 15); banner(cx - 24, base - 13); banner(cx + 21, base - 13);
  // flag on spire
  for (let y = base - 54; y < base - 46; y++) put(cx, y, hex('#1a0812'), 8, 1);
  for (let y = base - 54; y < base - 50; y++) for (let x = cx + 1; x < cx + 6; x++) put(x, y, hex('#d01f30'), 8, 1);
  // ground: rock + lava
  for (let y = base; y < H; y++) for (let x = 0; x < W; x++) {
    const n = Math.sin(x * 0.5 + y * 1.3) + Math.sin(x * 0.17 - y * 0.7) * 1.4;
    let c = n > 1.3 ? hex('#ffb020') : n > 0.8 ? hex('#ff5a1a') : n > 0.3 ? hex('#7a1a14') : ((x + y) % 5 ? hex('#1c0a12') : hex('#2a0f18'));
    const lava = n > 0.8;
    put(x, y, c, 14 + (y - base) * 4, lava ? 1 : 3 + Math.floor(rnd() * 3));
  }
  // path to gate
  for (let y = base; y < H; y++) for (let x = cx - 3 - Math.floor((y - base) / 2); x < cx + 3 + Math.floor((y - base) / 2); x++) put(x, y, (x + y) % 3 ? hex('#3b2230') : hex('#4a2c3a'), 14 + (y - base) * 4, 2);
  // bats
  [[30, 12], [38, 9], [70, 26], [108, 34], [20, 24]].forEach(([x, y]) => { put(x - 1, y - 1, [10, 2, 8], -20, 1); put(x, y, [10, 2, 8], -20, 1); put(x + 1, y - 1, [10, 2, 8], -20, 1); });

  for (const g of grid) if (g) px.push(g);

  // ---------- three.js ----------
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#0d0414');
  scene.fog = new THREE.Fog('#1a0618', 1000, 2000);
  const camera = new THREE.PerspectiveCamera(6, 1, 1, 4000);

  const geo = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshLambertMaterial({ vertexColors: false });
  const mesh = new THREE.InstancedMesh(geo, mat, px.length);
  const col = new THREE.Color();
  px.forEach((p, i) => { col.setRGB(p.c[0] / 255, p.c[1] / 255, p.c[2] / 255, THREE.SRGBColorSpace); mesh.setColorAt(i, col); });
  scene.add(mesh);

  const amb = new THREE.AmbientLight('#ffffff', 3.2);
  scene.add(amb);
  const moonLight = new THREE.DirectionalLight('#ff6a4a', 0);
  moonLight.position.set(60, 60, 40); scene.add(moonLight);
  const fill = new THREE.DirectionalLight('#7a5cff', 0);
  fill.position.set(-80, 20, 60); scene.add(fill);
  const lavaLight = new THREE.PointLight('#ff6a1a', 0, 120, 1.5);
  lavaLight.position.set(0, -32, 40); scene.add(lavaLight);

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), pos = new THREE.Vector3(), scl = new THREE.Vector3();
  const ease = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  function layout(k) { // k: 0 = flat, 1 = full 3D
    px.forEach((p, i) => {
      const jitter = ((p.x * 31 + p.y * 17) % 7) / 7; // stagger
      const kk = Math.min(1, Math.max(0, (k * 1.35) - jitter * 0.35));
      const e = ease(kk);
      pos.set(p.x - W / 2 + 0.5, H / 2 - p.y - 0.5, p.z * e);
      scl.set(1, 1, 0.02 + (p.d - 0.02) * e);
      m4.compose(pos, q, scl); mesh.setMatrixAt(i, m4);
    });
    mesh.instanceMatrix.needsUpdate = true;
  }

  let w = 0, h = 0;
  function resize() {
    w = canvas.clientWidth; h = canvas.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  addEventListener('resize', resize); resize();

  // camera: far + narrow fov looks flat; near + wide fov looks 3D
  const fitDist = (fov) => {
    const vfov = fov * Math.PI / 180;
    const needH = Math.max(H, W / camera.aspect) * 0.5;
    return needH / Math.tan(vfov / 2);
  };
  let mouseX = 0, mouseY = 0;
  addEventListener('pointermove', (e) => { mouseX = e.clientX / innerWidth - 0.5; mouseY = e.clientY / innerHeight - 0.5; });

  const HOLD = 2.6, MORPH = 3.2;
  const start = performance.now();
  const hero = document.getElementById('hero');
  let done = false;
  function frame(now) {
    const t = reduce ? 99 : (now - start) / 1000;
    const k = Math.min(1, Math.max(0, (t - HOLD) / MORPH));
    const e = ease(k);
    if (k < 1 || !done) layout(k);
    if (k >= 1) done = true;
    if (t > HOLD && hero) hero.classList.add('is-3d');
    const fov = 6 + (38 - 6) * e;
    camera.fov = fov; camera.updateProjectionMatrix();
    const dist = fitDist(fov) * (1 - 0.18 * e);
    const orbit = e * (0.42 + Math.sin(t * 0.25) * 0.08 * e) + mouseX * 0.12 * e;
    const tilt = e * (0.22 + mouseY * 0.06);
    scene.fog.near = dist + 25; scene.fog.far = dist + 240;
    camera.position.set(Math.sin(orbit) * dist, 6 * e + Math.sin(tilt) * dist * 0.35, Math.cos(orbit) * dist);
    camera.lookAt(0, -2 * e, 0);
    amb.intensity = 3.2 - 1.5 * e;
    moonLight.intensity = 3.2 * e; fill.intensity = 1.8 * e;
    lavaLight.intensity = (600 + Math.sin(t * 3) * 120) * e;
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
  layout(0);
  requestAnimationFrame(frame);
}
}
