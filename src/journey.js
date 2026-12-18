// Walk through the castle one chamber at a time. No scrolling: each click takes you deeper.
(() => {
  const D = window.DR || {};
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = document.documentElement;
  const scenes = $$('.scene');
  const order = scenes.map(s => s.id);
  const nodes = $$('.path .node');
  const nextBtn = $('.next'), wipe = $('.wipe'), flashEl = $('.flash'), stage = $('#stage');
  const hudRoom = $('[data-hud-room]'), hudDepth = $('[data-hud-depth]'), hudEmb = $('[data-hud-emblem]'), backBtn = $('[data-act="back"]');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const seen = new Set(['gate']);
  const done = new Set(['gate', 'prologue', 'hero', 'throne']); // chambers whose "next" shows right away
  let cur = 'gate', busy = false;
  const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));

  // ---------- fit the virtual stage + 3D tilt ----------
  const root = document.documentElement;
  function fit() {
    const port = innerWidth / innerHeight < 0.9;
    document.body.classList.toggle('port', port);
    const vw = port ? 720 : 1600, vh = port ? 1280 : 900;
    const padY = port ? 120 : 130, padX = port ? 8 : 40;
    root.style.setProperty('--s', Math.min((innerWidth - padX) / vw, (innerHeight - padY) / vh).toFixed(4));
  }
  addEventListener('resize', fit); fit();
  let tx = 0, ty = 0, cx = 0, cy = 0;
  addEventListener('pointermove', e => { tx = (e.clientX / innerWidth - .5); ty = (e.clientY / innerHeight - .5); });
  addEventListener('deviceorientation', e => { if (e.gamma == null) return; tx = Math.max(-.5, Math.min(.5, e.gamma / 50)); ty = Math.max(-.5, Math.min(.5, (e.beta - 45) / 60)); });
  (function tilt() {
    cx += (tx - cx) * .06; cy += (ty - cy) * .06;
    root.style.setProperty('--ry', (cx * 14).toFixed(2) + 'deg');
    root.style.setProperty('--rx', (-cy * 10).toFixed(2) + 'deg');
    requestAnimationFrame(tilt);
  })();
  // embers rising behind the cards
  const ec = $('#embers'), ex = ec.getContext('2d'); let parts = [];
  function sizeE() { ec.width = innerWidth / 3 | 0; ec.height = innerHeight / 3 | 0; ex.imageSmoothingEnabled = false; }
  addEventListener('resize', sizeE); sizeE();
  for (let i = 0; i < 70; i++) parts.push({ x: Math.random(), y: Math.random(), v: .0006 + Math.random() * .0016, w: Math.random() * 6.28, s: Math.random() < .2 ? 2 : 1, c: Math.random() < .5 ? '#ff7a1a' : Math.random() < .5 ? '#ffb43a' : '#b01828' });
  (function ember() {
    if (!reduce && cur !== 'gate' && cur !== 'throne') {
      ex.clearRect(0, 0, ec.width, ec.height);
      for (const p of parts) {
        p.y -= p.v; p.w += .03; if (p.y < -.02) { p.y = 1.02; p.x = Math.random(); }
        ex.globalAlpha = Math.min(1, p.y * 1.4); ex.fillStyle = p.c;
        ex.fillRect((p.x + Math.sin(p.w) * .01) * ec.width | 0, p.y * ec.height | 0, p.s, p.s);
      }
    } else ex.clearRect(0, 0, ec.width, ec.height);
    requestAnimationFrame(ember);
  })();

  // pixel wipe cells
  for (let i = 0; i < 144; i++) { const c = document.createElement('i'); c.style.transitionDelay = (Math.random() * 0.28).toFixed(3) + 's'; wipe.appendChild(c); }
  const wipeOn = async on => { wipe.classList.toggle('on', on); await wait(on ? 360 : 30); };

  function flash(kind = '') { flashEl.className = 'flash ' + kind; void flashEl.offsetWidth; flashEl.classList.add('go'); }
  function shake() { stage.classList.remove('shake'); void stage.offsetWidth; stage.classList.add('shake'); }
  function slam(scene, text, bad) {
    let s = $('[data-slam]', scene); if (!s) { s = document.createElement('div'); s.className = 'slam'; s.dataset.slam = ''; scene.appendChild(s); }
    s.innerHTML = ''; const b = document.createElement('b'); b.textContent = text; if (bad) b.className = 'bad'; s.appendChild(b);
    setTimeout(() => b.classList.add('out'), 1500);
  }
  function swapShot(scene, name, zoom) {
    const img = $('[data-shot]', scene), bg = $('.bg', scene);
    return new Promise(res => {
      const n = new Image(); n.src = '/shots/' + name + '.webp';
      const go = () => { img.src = n.src; if (bg) bg.src = n.src; img.style.transform = zoom ? 'scale(1.08)' : ''; requestAnimationFrame(() => setTimeout(() => img.style.transform = '', 60)); res(); };
      n.decode ? n.decode().then(go, go) : (n.onload = go);
    });
  }
  function typeOut(el, text, speed = 22) {
    return new Promise(res => {
      if (reduce) { el.textContent = text; return res(); }
      el.textContent = ''; let i = 0; const chars = [...text];
      const tick = () => { el.textContent += chars[i++] || ''; if (i < chars.length) setTimeout(tick, speed); else res(); };
      tick();
    });
  }
  function preload(names) { names.forEach(n => { const i = new Image(); i.src = '/shots/' + n + '.webp'; }); }

  function updateHud() {
    const s = $('#' + cur), idx = order.indexOf(cur);
    hudRoom.textContent = s.dataset.room;
    hudDepth.textContent = idx === 0 ? D.brand : (D.depth || '').replace('{n}', idx).replace('{t}', order.length - 1);
    hudEmb.src = '/ui/emblem_' + (s.dataset.emblem || 'castle_core') + '.png';
    backBtn.hidden = idx === 0;
    nodes.forEach((n, i) => { n.classList.toggle('here', order[i] === cur); n.classList.toggle('seen', seen.has(order[i])); });
    nextBtn.hidden = !(done.has(cur) && idx > 0 && idx < order.length - 1);
    html.classList.toggle('on-gate', cur === 'gate' || cur === 'throne');
  }

  async function go(id, opts = {}) {
    if (busy || id === cur || !order.includes(id)) return;
    busy = true;
    const from = $('#' + cur), to = $('#' + id);
    if (!opts.instant) await wipeOn(true);
    from.classList.remove('is-on');
    to.classList.add('is-on'); cur = id; seen.add(id);
    if (window.DRCastle) {
      if (id === 'gate' || id === 'throne') { DRCastle.resume(); DRCastle.replay(); DRCastle.center(id === 'throne'); }
      else DRCastle.pause();
    }
    updateHud();
    if (!opts.noHash) history.replaceState(null, '', id === 'gate' ? location.pathname : '#' + id);
    if (!opts.instant) await wipeOn(false);
    busy = false;
    enterScene(id);
    const f = $('button, a', to); if (f && opts.focus !== false && !matchMedia('(hover: none)').matches) f.focus({ preventScroll: true });
  }
  const advance = () => { const i = order.indexOf(cur); if (i < order.length - 1) go(order[i + 1]); };

  // ---------- per-chamber logic ----------
  const entered = new Set();
  function enterScene(id) {
    const s = $('#' + id);
    if (id === 'prologue' && !entered.has(id)) { const p = $('[data-type]', s); typeOut(p, D.prologue || p.textContent, 18); preload(['recruit', 'haggle', 'sign', 'sealed']); }
    if (id === 'recruit') preload(['fusing', 'rankup', 'awaken']);
    if (id === 'spire') preload(['map', 'march']);
    if (id === 'lookout') preload(['siege', 'lightsout', 'triple', 'cyran', 'king']);
    if (id === 'battle') preload(['firsthero', 'title']);
    entered.add(id);
  }

  // recruit: haggle → contract → seal
  const rc = $('#recruit');
  $$('[data-choice]', rc).forEach(b => b.addEventListener('click', async () => {
    const c = +b.dataset.choice, r = (D.replies || [])[c] || {};
    $$('[data-choice]', rc).forEach(x => x.disabled = true);
    await typeOut($('[data-line]', rc), '“' + r.say + '”', 20);
    $('.panel', rc).classList.add('compact');
    if (r.shot) await swapShot(rc, r.shot, true);
    slam(rc, r.pop, r.bad); if (!r.bad) flash('gold'); else shake();
    await wait(700);
    $('[data-act="hire"]', rc).hidden = false;
    $$('[data-choice]', rc).forEach(x => x.disabled = false);
  }));
  // signature pad
  const sig = $('[data-sig]', rc), sctx = sig.getContext('2d');
  let drawing = false, ink = 0, lastP = null;
  sctx.lineCap = 'round'; sctx.lineJoin = 'round'; sctx.strokeStyle = '#2a0a10'; sctx.lineWidth = 4;
  const pos = e => [e.offsetX * sig.width / sig.offsetWidth, e.offsetY * sig.height / sig.offsetHeight];
  sig.addEventListener('pointerdown', e => { e.preventDefault(); drawing = true; lastP = pos(e); sig.setPointerCapture(e.pointerId); });
  sig.addEventListener('pointermove', e => { if (!drawing) return; const p = pos(e); sctx.beginPath(); sctx.moveTo(...lastP); sctx.lineTo(...p); sctx.stroke(); ink += Math.hypot(p[0] - lastP[0], p[1] - lastP[1]); lastP = p; if (ink > 120) $('[data-act="seal"]', rc).disabled = false; });
  addEventListener('pointerup', () => drawing = false);

  // spire / lookout / battle actions
  const tiersShown = { v: false };
  const actions = {
    enter: async () => {
      if (busy) return;
      if (window.DRCastle && !reduce && cur === 'gate') { busy = true; flash(); await DRCastle.enter(); busy = false; }
      go('prologue');
    },
    next: advance,
    back: () => { const i = order.indexOf(cur); if (i > 0) go(order[i - 1]); },
    codex: () => { const c = $('.codex'); c.hidden = false; $('.codex-x', c).focus({ preventScroll: true }); },
    'codex-close': () => { $('.codex').hidden = true; },
    hire: async () => {
      $('[data-step="talk"]', rc).hidden = true; $('[data-act="hire"]', rc).hidden = true; $('.panel', rc).classList.add('compact');
      await swapShot(rc, 'sign'); $('[data-step="contract"]', rc).hidden = false;
    },
    clear: () => { sctx.clearRect(0, 0, sig.width, sig.height); ink = 0; $('[data-act="seal"]', rc).disabled = true; },
    seal: async () => {
      $('[data-step="contract"]', rc).hidden = true;
      await swapShot(rc, 'sealed', true); flash('red'); shake();
      $('[data-step="after"]', rc).hidden = false; done.add('recruit'); updateHud();
    },
    fuse: async e => {
      const s = $('#spire'); e.currentTarget.hidden = true;
      flash(); shake(); await wait(500); await swapShot(s, 'rankup', true); flash('gold');
      await wait(500); $('[data-act="awaken"]', s).hidden = false;
    },
    awaken: async e => {
      const s = $('#spire'); e.currentTarget.hidden = true;
      flash('gold'); shake(); await swapShot(s, 'awaken', true); done.add('spire'); updateHud();
    },
    march: async e => {
      const s = $('#lookout'); e.currentTarget.hidden = true;
      await swapShot(s, 'march', true); await wait(900);
      const t = $('.tiers', s); t.hidden = false;
      $$('.tier', t).forEach((el, i) => el.style.animationDelay = (i * 0.09) + 's');
      done.add('lookout'); updateHud();
    },
    battle: async e => {
      const s = $('#battle'); e.currentTarget.hidden = true;
      flash(); shake(); await swapShot(s, 'lightsout', true); await wait(1300);
      flash(); shake(); await swapShot(s, 'triple', true); await wait(900);
      $('[data-step="boss"]', s).hidden = false;
    },
    boss: async e => {
      const s = $('#battle'); e.currentTarget.hidden = true;
      flash('red'); shake(); await swapShot(s, 'cyran', true); await wait(1500);
      flash('red'); shake(); await swapShot(s, 'king', true);
      done.add('battle'); updateHud();
    },
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-act]'); if (a && actions[a.dataset.act]) { e.preventDefault(); actions[a.dataset.act]({ currentTarget: a }); return; }
    const g = e.target.closest('[data-go]'); if (g) { e.preventDefault(); go(g.dataset.go); }
  });
  nodes.forEach((n, i) => n.addEventListener('click', () => { if (seen.has(order[i]) || done.has(cur)) go(order[i]); }));
  addEventListener('keydown', e => {
    if (!$('.codex').hidden) { if (e.key === 'Escape') actions['codex-close'](); return; }
    if (e.target.matches('input,textarea')) return;
    if (e.key === 'ArrowRight' && !nextBtn.hidden) advance();
    if (e.key === 'ArrowLeft') actions.back();
    if (e.key === 'Escape' && cur !== 'gate') go('gate');
  });
  $('.codex').addEventListener('click', e => {
    const tab = e.target.closest('[data-tab]');
    if (tab) { $$('.btab').forEach(b => b.classList.toggle('on', b === tab)); $$('.bpage').forEach(p => p.classList.toggle('on', p.dataset.page === tab.dataset.tab)); return; }
    if (e.target.classList.contains('codex') || e.target.classList.contains('world')) actions['codex-close']();
  });

  // deep link (#recruit etc.)
  const start = location.hash.slice(1);
  if (order.includes(start) && start !== 'gate') { order.slice(0, order.indexOf(start)).forEach(id => seen.add(id)); go(start, { instant: true, noHash: true }); }
  else updateHud();
  addEventListener('hashchange', () => { const h = location.hash.slice(1) || 'gate'; if (order.includes(h)) go(h, { noHash: true }); });
})();
