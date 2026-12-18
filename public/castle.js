// Voxel castle gate for the first chamber. Starts flat (2D pixel art), unfolds into 3D,
// and flies through the gate when the visitor enters. window.DRCastle = { ready, enter(), pause(), resume() }
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js';

const W = 192, H = 108;
const canvas = document.getElementById('castle');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- palette (taken from the game's title screen) ----------
const C = {
  sky0: '#12040c', sky1: '#2a0814', sky2: '#5a1220', sky3: '#8a2228', sky4: '#b8402c',
  moon: '#d8503a', moonD: '#b03a2c', moonL: '#f07a48', moonS: '#9a2e26',
  star: '#f4c8b0', mtn: '#2a0a16', mtn2: '#3d1020',
  wall: '#3a2a5e', wallL: '#4c3878', wallD: '#2a1d46', wallX: '#241a3c',
  roof: '#5b3f96', roofL: '#7454b4', roofD: '#3a2868',
  bone: '#efe0c0', boneD: '#c8b490', eye: '#ffa02a', eyeH: '#ffe070',
  win: '#ffc93c', winD: '#e09020', gate: '#0c0408', bars: '#3a2a34',
  ban: '#b01828', banD: '#7a0e1c', banL: '#d8303a', gold: '#e8b04a',
  lava: '#ff7a1a', lavaL: '#ffb43a', lavaD: '#c8400e', rock: '#3a0e0a', rockL: '#5a1a10',
  bridge: '#4a3a52', bridgeL: '#5e4c68', torch: '#ffb030', flame: '#ff6a1a', bat: '#14060c',
};

// ---------- pixel canvas ----------
const px = new Map(); // key x,y -> {c, z, d, glow}
const set = (x, y, c, z = 0, d = 1, glow = 0) => {
  x |= 0; y |= 0; if (x < 0 || y < 0 || x >= W || y >= H) return;
  px.set(x + ',' + y, { x, y, c, z, d, glow });
};
const rect = (x0, y0, x1, y1, f, z, d, glow) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) set(x, y, typeof f === 'function' ? f(x, y) : f, z, d, glow); };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// sky
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
  const t = y / 70;
  const c = t < .25 ? C.sky0 : t < .5 ? C.sky1 : t < .75 ? C.sky2 : t < .95 ? C.sky3 : C.sky4;
  const dither = (x + y) % 2 === 0 && (Math.abs(t - .25) < .04 || Math.abs(t - .5) < .04 || Math.abs(t - .75) < .04);
  set(x, y, dither ? (t < .5 ? C.sky1 : C.sky2) : c, -40, 1);
}
for (let i = 0; i < 70; i++) { const x = rnd() * W, y = rnd() * 40; set(x, y, C.star, -39, 1, 1); }
// blood moon
const mx = 128, my = 30, mr = 22;
for (let y = my - mr; y <= my + mr; y++) for (let x = mx - mr; x <= mx + mr; x++) {
  const d = Math.hypot(x - mx, y - my); if (d > mr) continue;
  let c = C.moon; if (d > mr - 2) c = C.moonD; else if (x - mx + y - my < -mr * .6) c = C.moonL;
  const n = Math.sin(x * .9) * Math.cos(y * .7) + Math.sin((x + y) * .31);
  if (n > 1.1) c = C.moonS;
  set(x, y, c, -36, 1, 1);
}
// mountains
for (let x = 0; x < W; x++) {
  const h1 = 62 + Math.sin(x * .045) * 7 + Math.sin(x * .13) * 3;
  const h2 = 70 + Math.sin(x * .07 + 2) * 5 + Math.sin(x * .21) * 2;
  for (let y = h1 | 0; y < 78; y++) set(x, y, C.mtn, -30, 2);
  for (let y = h2 | 0; y < 80; y++) set(x, y, C.mtn2, -22, 2);
}
// lava field (ground plane, slopes toward the camera)
for (let y = 78; y < H; y++) for (let x = 0; x < W; x++) {
  const n = Math.sin(x * .35 + y * .8) + Math.sin(x * .11 - y * .5) * 1.3 + (rnd() - .5) * .7;
  const c = n > 1.2 ? C.lavaL : n > .3 ? C.lava : n > -.6 ? C.lavaD : n > -1.4 ? C.rockL : C.rock;
  set(x, y, c, (y - 78) * 1.4 - 6, 2, n > -.6 ? 1 : 0);
}

// ---------- castle ----------
const brick = (x, y, base, light, dark) => ((y % 4 === 0) || ((x + (y >> 2) * 3) % 7 === 0)) ? dark : ((x * 7 + y * 3) % 11 === 0 ? light : base);
const wallF = (x, y) => brick(x, y, C.wall, C.wallL, C.wallD);
const CX = 96;
function tower(x0, x1, top, base, z, d, roofH) {
  rect(x0, top, x1, base, wallF, z, d);
  for (let x = x0; x <= x1; x += 2) set(x, top - 1, C.wallD, z, d); // crenels
  const cxm = (x0 + x1) / 2, half = (x1 - x0) / 2 + 2;
  for (let i = 0; i < roofH; i++) {
    const w = half * (1 - i / roofH);
    for (let x = Math.round(cxm - w); x <= Math.round(cxm + w); x++) set(x, top - 2 - i, x < cxm - w * .3 ? C.roofL : x > cxm + w * .4 ? C.roofD : C.roof, z, d);
  }
  set(cxm, top - 2 - roofH, C.gold, z, d); set(cxm, top - 3 - roofH, C.gold, z, d);
  // windows
  for (let y = top + 3; y < base - 4; y += 6) { set(cxm, y, C.win, z + d, .3, 1); set(cxm, y + 1, C.winD, z + d, .3, 1); }
}
// outer curtain wall
rect(36, 66, 156, 84, wallF, 4, 8);
for (let x = 36; x <= 156; x += 3) { set(x, 65, C.wallD, 4, 8); set(x + 1, 65, C.wallD, 4, 8); }
// back towers (far)
tower(46, 55, 40, 66, 0, 5, 12); tower(137, 146, 40, 66, 0, 5, 12);
tower(60, 68, 30, 66, 1, 6, 14); tower(124, 132, 30, 66, 1, 6, 14);
// keep with skull face
rect(74, 34, 118, 70, wallF, 6, 10);
for (let x = 74; x <= 118; x += 3) { set(x, 33, C.wallD, 6, 10); set(x + 1, 33, C.wallD, 6, 10); }
for (let i = 0; i < 18; i++) { const w = 26 * (1 - i / 18); for (let x = Math.round(CX - w); x <= Math.round(CX + w); x++) set(x, 32 - i, x < CX - w * .3 ? C.roofL : x > CX + w * .4 ? C.roofD : C.roof, 6, 10); }
tower(88, 104, 4, 14, 7, 6, 0);
for (let i = 0; i < 10; i++) { const w = 10 * (1 - i / 10); for (let x = Math.round(CX - w); x <= Math.round(CX + w); x++) set(x, 3 - i + 0, C.roof, 7, 6); }
// skull face on keep
const skull = [
  '....XXXXXXXXXXXX....',
  '..XXXXXXXXXXXXXXXX..',
  '.XXXXXXXXXXXXXXXXXX.',
  'XXXXXXXXXXXXXXXXXXXX',
  'XXXEEEEXXXXXXEEEEXXX',
  'XXEEEEEEXXXXEEEEEEXX',
  'XXEEOOEEXXXXEEOOEEXX',
  'XXEEEEEEXXXXEEEEEEXX',
  'XXXEEEEXXXNXXEEEEXXX',
  'XXXXXXXXXNNNXXXXXXXX',
  '.XXXXXXXXXXXXXXXXXX.',
  '..XXTXTXTXTXTXTXXX..',
  '...XXXXXXXXXXXXXX...',
];
skull.forEach((row, j) => [...row].forEach((ch, i) => {
  const x = CX - 10 + i, y = 38 + j;
  if (ch === 'X') set(x, y, (i + j) % 5 ? C.bone : C.boneD, 16, 1.5);
  if (ch === 'E') set(x, y, C.eye, 15.5, 1, 1);
  if (ch === 'O') set(x, y, C.eyeH, 15.5, 1, 1);
  if (ch === 'N' || ch === 'T') set(x, y, C.wallX, 16, 1);
}));
// front towers flanking gate (closest)
tower(64, 74, 52, 86, 12, 7, 8); tower(118, 128, 52, 86, 12, 7, 8);
// gate arch + portcullis
for (let y = 68; y <= 86; y++) for (let x = 86; x <= 106; x++) {
  const top = 68 + (Math.abs(x - CX) > 7 ? Math.pow(Math.abs(x - CX) - 7, 2) * .35 : 0);
  if (y < top) continue;
  const edge = Math.abs(x - CX) > 9 || y < top + 1;
  set(x, y, edge ? C.wallD : ((x % 3 === 0 || y % 4 === 0) && y < 82 ? C.bars : C.gate), edge ? 12 : 4, edge ? 8 : 1);
}
// banners with skull
function banner(x0, y0, z) {
  rect(x0, y0, x0 + 5, y0 + 13, (x, y) => x === x0 ? C.banD : C.ban, z, .6);
  set(x0 + 1, y0 + 14, C.ban, z, .6); set(x0 + 4, y0 + 14, C.ban, z, .6); set(x0 + 2, y0 + 15, C.banD, z, .6);
  rect(x0 + 2, y0 + 4, x0 + 3, y0 + 5, C.bone, z + .5, .4); set(x0 + 1, y0 + 5, C.bone, z + .5, .4); set(x0 + 4, y0 + 5, C.bone, z + .5, .4);
  set(x0 + 2, y0 + 7, C.bone, z + .5, .4); set(x0 + 3, y0 + 7, C.bone, z + .5, .4);
  rect(x0, y0 - 1, x0 + 5, y0 - 1, C.gold, z, .6);
}
[[40, 68, 12], [52, 68, 12], [78, 50, 16.5], [109, 50, 16.5], [140, 68, 12], [150, 68, 12]].forEach(b => banner(...b));
// torches beside the gate + along the wall
const torches = [[82, 74], [110, 74], [44, 78], [148, 78]];
torches.forEach(([x, y]) => { set(x, y + 2, C.bars, 13, 1); set(x, y + 1, C.torch, 13, 1, 1); set(x, y, C.flame, 13, 1, 1); });
// bridge over lava to the gate
for (let y = 87; y < H; y++) { const w = 7 + (y - 87) * .7; for (let x = Math.round(CX - w); x <= Math.round(CX + w); x++) set(x, y, Math.abs(x - CX) > w - 1.2 ? C.bridgeL : ((x + y) % 5 ? C.bridge : C.bridgeL), (y - 78) * 1.4 - 4, 2.5); }
// bats
for (let i = 0; i < 9; i++) { const x = 20 + rnd() * 160, y = 8 + rnd() * 30; set(x, y, C.bat, -10 + i, .5); set(x - 1, y - 1, C.bat, -10 + i, .5); set(x + 1, y - 1, C.bat, -10 + i, .5); }

// ---------- three.js ----------
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
scene.background = new THREE.Color(C.sky0);
scene.fog = new THREE.Fog('#2a0814', 400, 900);
const camera = new THREE.PerspectiveCamera(6, 1, 1, 4000);
const list = [...px.values()];
const geo = new THREE.BoxGeometry(1, 1, 1);
const mat = new THREE.MeshLambertMaterial();
const mesh = new THREE.InstancedMesh(geo, mat, list.length);
const col = new THREE.Color(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3();
const glowIdx = [];
list.forEach((p, i) => { col.set(p.c); mesh.setColorAt(i, col); if (p.glow) glowIdx.push(i); });
scene.add(mesh);
const amb = new THREE.AmbientLight('#ffffff', 3.1); scene.add(amb);
const moonL = new THREE.DirectionalLight('#ff8a60', 0); moonL.position.set(60, 80, -40); scene.add(moonL);
const fill = new THREE.DirectionalLight('#8a60ff', 0); fill.position.set(-80, 30, 120); scene.add(fill);
const lavaL = new THREE.PointLight('#ff6a1a', 0, 260, 1.4); lavaL.position.set(0, -40, 60); scene.add(lavaL);
const gateL = new THREE.PointLight('#ffb030', 0, 90, 1.6); gateL.position.set(0, -26, 30); scene.add(gateL);

let k = 0; // 0 = flat, 1 = full 3D
function layout(k) {
  list.forEach((p, i) => {
    const kk = Math.min(1, Math.max(0, k * 1.25 - (p.z < 0 ? 0 : .12)));
    const e = kk * kk * (3 - 2 * kk);
    const z = p.z * e * 1.1, d = 1 + (p.d - 1) * e;
    v.set(p.x - W / 2 + .5, H / 2 - p.y - .5, z - d / 2 + .5);
    s.set(1, 1, d);
    m4.compose(v, q, s); mesh.setMatrixAt(i, m4);
  });
  mesh.instanceMatrix.needsUpdate = true;
}
layout(0);

function fitDist(fov) { const a = camera.aspect; const hh = H / 2 / Math.tan(THREE.MathUtils.degToRad(fov / 2)); return Math.max(hh, (W / 2) / a / Math.tan(THREE.MathUtils.degToRad(fov / 2))) * (a < 1 ? .62 : .9); }
function resize() { const w = canvas.clientWidth, h = canvas.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

let mxp = 0, myp = 0; addEventListener('pointermove', e => { mxp = e.clientX / innerWidth - .5; myp = e.clientY / innerHeight - .5; });
const HOLD = reduce ? 0 : 1.1, MORPH = reduce ? .01 : 2.6;
let t0 = performance.now(), entering = null, running = true, last = 0;
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

function frame(now) {
  if (!running) return;
  requestAnimationFrame(frame);
  const t = (now - t0) / 1000;
  const m = Math.min(1, Math.max(0, (t - HOLD) / MORPH));
  const e = ease(m);
  if (m < 1 || k < 1) { k = e; layout(k); }
  if (m >= .55) document.documentElement.classList.add('castle-3d');
  const fov = 6 + 30 * e;
  camera.fov = fov;
  let dist = fitDist(fov);
  const orbit = reduce ? 0 : Math.sin(t * .18) * .16 * e + mxp * .22 * e;
  const tilt = (.1 + myp * .06) * e;
  const shift = camera.aspect > 1.25 && !window.DRCastleCenter ? -W * .2 * (1 - (entering ? Math.min(1, (now - entering.t) / 900) : 0)) : 0;
  let tx = shift, ty = -6 * e, tz = 0;
  if (entering) {
    const p = Math.min(1, (now - entering.t) / 1500), pe = p * p * (3 - 2 * p);
    dist = dist * (1 - pe * .97); ty = -6 - 16 * pe; tz = 6 * pe;
    camera.fov = fov + 18 * pe;
    if (p >= 1 && !entering.done) { entering.done = true; entering.res(); }
  }
  scene.fog.near = dist * .9 + 40; scene.fog.far = dist * 1.6 + 300;
  camera.updateProjectionMatrix();
  camera.position.set(Math.sin(orbit) * dist + tx, ty + Math.sin(tilt) * dist, Math.cos(orbit) * dist + tz);
  camera.lookAt(tx, ty, tz);
  amb.intensity = 3.1 - 1.6 * e; moonL.intensity = 3.4 * e; fill.intensity = 1.6 * e; lavaL.intensity = 5200 * e; gateL.intensity = 900 * e;
  if (now - last > 90) { // flicker torches, windows, lava
    last = now;
    for (let n = 0; n < 40; n++) { const i = glowIdx[(Math.random() * glowIdx.length) | 0]; col.set(list[i].c).multiplyScalar(.75 + Math.random() * .5); mesh.setColorAt(i, col); }
    mesh.instanceColor.needsUpdate = true;
  }
  renderer.render(scene, camera);
}
requestAnimationFrame(frame);

window.DRCastle = {
  enter: () => new Promise(res => { if (reduce) return res(); entering = { t: performance.now(), res }; }),
  pause: () => { running = false; },
  resume: () => { if (!running) { running = true; entering = null; requestAnimationFrame(frame); } },
  replay: () => { entering = null; t0 = performance.now() - (HOLD + MORPH) * 1000; },
  center: on => { window.DRCastleCenter = on; },
};
document.dispatchEvent(new Event('castle-ready'));
