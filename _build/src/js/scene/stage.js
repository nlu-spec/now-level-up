/* Now Level Up — scroll-driven 3D stage (single fixed canvas, one renderer for the whole page).
   Motif: the brand's upward arrow + a rising staircase ("level up").
   Poses are keyed to page sections (data-pose) and interpolated by scroll position. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Shape, ExtrudeGeometry, MeshPhysicalMaterial, MeshStandardMaterial,
  Mesh, InstancedMesh, BoxGeometry, IcosahedronGeometry, TorusGeometry, EdgesGeometry, LineSegments, LineBasicMaterial,
  BufferGeometry, Float32BufferAttribute, Points, PointsMaterial, DirectionalLight, PointLight, PMREMGenerator,
  Object3D, ACESFilmicToneMapping, SRGBColorSpace,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { store } from '../store.js';
import { clamp, lerp, smooth, mq } from '../lib.js';

const RED = 0xff4433;

/* ---- pose tables (desktop) with optional portrait overrides (m) ---- */
const P = {
  hero:  { a: { x: 2.7, y: -0.1, z: 0, rx: 0.18, ry: -0.55, rz: 0, s: 1.2, o: 1 }, c: { x: 0, y: 0, z: 9.5 }, st: 0, ob: 0, dust: 1, m: { a: { x: 0.2, y: 2.5, s: 0.95 }, c: { z: 11 } } },
  intro: { a: { x: 4.2, y: 2.4, z: -2, rx: 0.1, ry: 0.9, rz: 0.2, s: 0.5, o: 0.5 }, c: { x: 0, y: 0, z: 9.5 }, st: 0, ob: 0, dust: 1, m: { a: { x: 0.8, y: 4.2, s: 0.5, o: 0.35 } } },
  svc:   { a: { x: 4, y: 0, z: -3, rx: 0, ry: 0, rz: 0, s: 0.3, o: 0 }, c: { x: 0, y: 0, z: 9 }, st: 0, ob: 1, dust: 0.8, m: { c: { z: 11.5 } } },
  void:  { a: { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 0.01, o: 0 }, c: { x: 0, y: 0, z: 9 }, st: 0, ob: 0, dust: 0 },
  why:   { a: { x: 3.8, y: 2.6, z: -1, rx: 0.1, ry: 0.4, rz: 0, s: 0.55, o: 0.9 }, c: { x: 0, y: -3.5, z: 10 }, st: 1, ob: 0, dust: 0.6, m: { a: { x: 1.6, y: 4, s: 0.45 }, c: { z: 13 } } },
  proc:  { a: { x: 3.8, y: 2.4, z: -1, rx: 0.1, ry: 0.4, rz: 0, s: 0.55, o: 0.9 }, c: { x: 0, y: -3.5, z: 10 }, st: 1, ob: 0, dust: 0.6, m: { a: { x: 1.6, y: 4, s: 0.45 }, c: { z: 13 } } },
  cta:   { a: { x: 0, y: 0.2, z: -1, rx: 0.1, ry: 0.5, rz: 0, s: 2.2, o: 1 }, c: { x: 0, y: 0, z: 9.5 }, st: 0, ob: 0, dust: 1, m: { a: { y: 0.2, s: 1.45 }, c: { z: 11 } } },
  inner: { a: { x: 3.6, y: 0.2, z: -1, rx: 0.15, ry: -0.5, rz: 0, s: 0.95, o: 1 }, c: { x: 0, y: 0, z: 9.5 }, st: 0, ob: 0, dust: 1, m: { a: { x: 0.4, y: 3.4, s: 0.75 }, c: { z: 11.5 } } },
  innerEnd: { a: { x: 4.8, y: 3.4, z: -3, rx: 0.1, ry: 0.9, rz: 0.3, s: 0.45, o: 0.25 }, c: { x: 0, y: 0, z: 9.5 }, st: 0, ob: 0, dust: 0.7, m: { a: { x: 1.2, y: 4.6, s: 0.35, o: 0.15 } } },
};
const KEYS = { a: ['x', 'y', 'z', 'rx', 'ry', 'rz', 's', 'o'], c: ['x', 'y', 'z'] };

function resolve(name, portrait) {
  const p = P[name] || P.void;
  const out = { a: { ...p.a }, c: { ...p.c }, st: p.st, ob: p.ob, dust: p.dust };
  if (portrait && p.m) { if (p.m.a) Object.assign(out.a, p.m.a); if (p.m.c) Object.assign(out.c, p.m.c); }
  return out;
}

function arrowGeometry() {
  const s = new Shape();
  s.moveTo(0, 1.7); s.lineTo(1.0, 0.35); s.lineTo(0.34, 0.35); s.lineTo(0.34, -1.55);
  s.lineTo(-0.34, -1.55); s.lineTo(-0.34, 0.35); s.lineTo(-1.0, 0.35); s.closePath();
  const g = new ExtrudeGeometry(s, { depth: 0.55, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.07, bevelSegments: 4, curveSegments: 1 });
  g.center();
  return g;
}

export function createStage({ canvasHost, pageKind = 'home' }) {
  const small = mq('(max-width: 820px)').matches;
  let dprCap = small ? 1.5 : 2;
  const renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance', stencil: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, dprCap));
  renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05; renderer.outputColorSpace = SRGBColorSpace;
  renderer.setClearColor(0x000000, 0);
  canvasHost.appendChild(renderer.domElement);
  renderer.domElement.setAttribute('aria-hidden', 'true');

  const scene = new Scene();
  const camera = new PerspectiveCamera(36, 1, 0.1, 80);
  const pmrem = new PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  const envTex = pmrem.fromScene(envScene, 0.04).texture;
  scene.environment = envTex; scene.environmentIntensity = 0.9;
  envScene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });

  const key = new DirectionalLight(0xffffff, 2.4); key.position.set(5, 6, 6); scene.add(key);
  const rim = new PointLight(0x5857f9, 60, 30, 2); rim.position.set(-6, 2, 3); scene.add(rim);

  const root = new Group(); scene.add(root);
  const disposables = [envTex];

  /* arrow + outline ghost */
  const arrow = new Group(); root.add(arrow);
  const aGeo = arrowGeometry();
  const aMat = new MeshPhysicalMaterial({ color: RED, roughness: 0.28, metalness: 0.08, clearcoat: 1, clearcoatRoughness: 0.12, transparent: true });
  const aMesh = new Mesh(aGeo, aMat); arrow.add(aMesh);
  const eGeo = new EdgesGeometry(aGeo, 25);
  const eMat = new LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.35 });
  const ghost = new LineSegments(eGeo, eMat); ghost.scale.setScalar(1.14); ghost.position.z = -0.35; arrow.add(ghost);
  arrow.rotation.order = 'YXZ';
  const arrowBase = new Group(); arrowBase.rotation.z = -Math.PI / 4; arrowBase.add(aMesh, ghost); arrow.add(arrowBase);
  disposables.push(aGeo, aMat, eGeo, eMat);

  /* staircase — instanced, one draw call */
  const N = small ? 14 : 22;
  const sGeo = new BoxGeometry(1, 1, 1);
  const sMat = new MeshStandardMaterial({ color: 0x1c1c22, roughness: 0.5, metalness: 0.35, transparent: true });
  const stairs = new InstancedMesh(sGeo, sMat, N); stairs.frustumCulled = false;
  const tmp = new Object3D();
  for (let i = 0; i < N; i++) {
    tmp.position.set(i * 1.05 - 6, i * 0.62 - 7.4, -2.4 - i * 0.05);
    tmp.scale.set(2.3, 0.22, 3.2); tmp.rotation.set(0, -0.35, 0); tmp.updateMatrix(); stairs.setMatrixAt(i, tmp.matrix);
  }
  const stairGroup = new Group(); stairGroup.add(stairs); root.add(stairGroup);
  disposables.push(sGeo, sMat);

  /* discipline objects: design / technology / marketing */
  const objs = new Group(); root.add(objs);
  const matD = new MeshStandardMaterial({ color: 0xffffff, roughness: 0.2, metalness: 0.6, flatShading: true, transparent: true });
  const matR = new MeshStandardMaterial({ color: RED, roughness: 0.3, metalness: 0.2, transparent: true });
  const matI = new MeshStandardMaterial({ color: 0x5857f9, roughness: 0.3, metalness: 0.3, transparent: true });
  const gIco = new IcosahedronGeometry(1.5, 1); const gBox = new BoxGeometry(1, 1, 1); const gTor = new TorusGeometry(1.15, 0.38, 16, small ? 40 : 72);
  const design = new Mesh(gIco, matD);
  const tech = new Group();
  [[-0.9, -0.9, 0], [0.2, 0.0, 0.3], [1.1, 0.9, 0]].forEach(([x, y, z], i) => { const m = new Mesh(gBox, i === 1 ? matR : matD); m.position.set(x, y, z); m.scale.setScalar(i === 1 ? 1.3 : 1.0); tech.add(m); });
  const mkt = new Mesh(gTor, matR);
  const mktRing = new Mesh(gTor, matI); mktRing.scale.setScalar(0.55); mkt.add(mktRing);
  [design, tech, mkt].forEach((o) => { objs.add(o); o.scale.setScalar(0); });
  objs.position.set(3.6, 0, -1);
  disposables.push(matD, matR, matI, gIco, gBox, gTor);

  /* dust */
  const DN = small ? 220 : 520;
  const dpos = new Float32Array(DN * 3);
  for (let i = 0; i < DN; i++) { dpos[i * 3] = (Math.random() - 0.5) * 26; dpos[i * 3 + 1] = (Math.random() - 0.5) * 18; dpos[i * 3 + 2] = (Math.random() - 0.5) * 14 - 2; }
  const dGeo = new BufferGeometry(); dGeo.setAttribute('position', new Float32BufferAttribute(dpos, 3));
  const dMat = new PointsMaterial({ color: 0xffffff, size: small ? 0.045 : 0.035, transparent: true, opacity: 0.5, sizeAttenuation: true, depthWrite: false });
  const dust = new Points(dGeo, dMat); root.add(dust);
  disposables.push(dGeo, dMat);

  /* ---- state ---- */
  const cur = resolve('void', false); // current (damped) values
  let target = resolve(pageKind === 'home' ? 'hero' : 'inner', false);
  Object.assign(cur.a, target.a); Object.assign(cur.c, target.c); cur.st = target.st; cur.ob = target.ob; cur.dust = target.dust;
  let anchors = []; let portrait = false; let W = 1; let H = 1;
  let pointer = { x: 0, y: 0, sx: 0, sy: 0 };
  let running = false; let last = performance.now(); let tAbs = 0; let scrollY = 0;
  const frames = []; let governed = false;

  function resize() {
    W = window.innerWidth; H = window.innerHeight;
    portrait = W / H < 0.9;
    renderer.setSize(W, H, false);
    camera.aspect = W / H; camera.fov = portrait ? 44 : 36; camera.updateProjectionMatrix();
  }
  resize();
  window.addEventListener('resize', resize);
  window.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') { pointer.x = (e.clientX / W - 0.5) * 2; pointer.y = (e.clientY / H - 0.5) * 2; } }, { passive: true });

  /** anchors built from [data-pose] sections: hold the pose across the middle 60% of a section, blend in the gaps */
  function measure() {
    const sy = window.scrollY;
    anchors = Array.from(document.querySelectorAll('[data-pose]')).map((el) => {
      const r = el.getBoundingClientRect(); const top = r.top + sy; const h = r.height;
      return { name: el.getAttribute('data-pose'), start: top + h * 0.2, end: top + h * 0.8, top, h };
    }).sort((a, b) => a.top - b.top);
  }
  function targetFor(y) {
    if (!anchors.length) return target;
    const probe = y + H * 0.5;
    if (probe <= anchors[0].end) return resolve(anchors[0].name, portrait);
    for (let i = 0; i < anchors.length - 1; i++) {
      const A = anchors[i]; const B = anchors[i + 1];
      if (probe <= B.start) {
        const t = smooth(clamp((probe - A.end) / Math.max(1, B.start - A.end)));
        return mix(resolve(A.name, portrait), resolve(B.name, portrait), t);
      }
      if (probe <= B.end) return resolve(B.name, portrait);
    }
    return resolve(anchors[anchors.length - 1].name, portrait);
  }
  function mix(A, B, t) {
    const o = { a: {}, c: {}, st: lerp(A.st, B.st, t), ob: lerp(A.ob, B.ob, t), dust: lerp(A.dust, B.dust, t) };
    KEYS.a.forEach((k) => { o.a[k] = lerp(A.a[k], B.a[k], t); });
    KEYS.c.forEach((k) => { o.c[k] = lerp(A.c[k], B.c[k], t); });
    return o;
  }

  function step(now) {
    if (!running) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now; tAbs += dt;
    scrollY = window.scrollY;
    target = targetFor(scrollY);
    const k = 1 - Math.exp(-dt * 5.5);
    KEYS.a.forEach((key) => { cur.a[key] = lerp(cur.a[key], target.a[key], k); });
    KEYS.c.forEach((key) => { cur.c[key] = lerp(cur.c[key], target.c[key], k); });
    cur.st = lerp(cur.st, target.st, k); cur.ob = lerp(cur.ob, target.ob, k); cur.dust = lerp(cur.dust, target.dust, k);
    pointer.sx = lerp(pointer.sx, pointer.x, k * 0.6); pointer.sy = lerp(pointer.sy, pointer.y, k * 0.6);

    const vis = cur.a.o > 0.02 || cur.st > 0.02 || cur.ob > 0.02 || cur.dust > 0.02;
    renderer.domElement.style.visibility = vis ? 'visible' : 'hidden';
    if (!vis) { return; }

    const sp = scrollY / Math.max(1, document.documentElement.scrollHeight - H); // 0..1 page progress

    /* arrow */
    arrow.position.set(cur.a.x, cur.a.y + Math.sin(tAbs * 0.9) * 0.08, cur.a.z);
    arrow.rotation.set(cur.a.rx + pointer.sy * 0.12, cur.a.ry + pointer.sx * 0.25 + tAbs * 0.12 + scrollY * 0.0006, cur.a.rz);
    arrow.scale.setScalar(Math.max(0.0001, cur.a.s));
    aMat.opacity = clamp(cur.a.o); aMat.visible = cur.a.o > 0.01; eMat.opacity = 0.35 * cur.a.o; arrow.visible = cur.a.o > 0.01;

    /* stairs: rise with scroll / process progress */
    const rise = store.proc * 1.0 + sp * 2.0;
    stairGroup.visible = cur.st > 0.01; sMat.opacity = clamp(cur.st) * 0.9;
    stairGroup.position.set(-rise * 2.6, -rise * 1.6, 0);

    /* disciplines: crossfade by service index (0..2.999) */
    const f = store.svc; objs.visible = cur.ob > 0.01;
    [design, tech, mkt].forEach((o, i) => {
      const w = clamp(1 - Math.abs(f - i)) * clamp(cur.ob);
      const sc = smooth(w); o.scale.setScalar(Math.max(0.0001, sc * (portrait ? 0.62 : 0.8))); o.visible = w > 0.01;
      o.rotation.set(tAbs * 0.25 + f * 0.9 + i, tAbs * 0.35 + pointer.sx * 0.4, i * 0.6);
    });
    matD.opacity = matR.opacity = matI.opacity = 1;
    objs.position.set(portrait ? 0.6 : 4.6, portrait ? 3.2 : 0, -1.5);

    /* dust */
    dMat.opacity = 0.5 * clamp(cur.dust); dust.visible = cur.dust > 0.02;
    dust.rotation.y = tAbs * 0.015 + sp * 1.2; dust.position.y = sp * 3;

    /* camera */
    camera.position.set(cur.c.x + pointer.sx * 0.35, cur.c.y - pointer.sy * 0.2 + store.proc * 0.5, cur.c.z);
    camera.lookAt(0, cur.c.y * 0.35, 0);

    renderer.render(scene, camera);

    /* quality governor: if sustained frame time is high, lower pixel ratio once */
    if (!governed) {
      frames.push(dt); if (frames.length > 90) {
        const avg = frames.reduce((a, b) => a + b, 0) / frames.length; frames.length = 0;
        if (avg > 0.026 && renderer.getPixelRatio() > 1) { renderer.setPixelRatio(1); renderer.setSize(W, H, false); governed = true; }
      }
    }
  }
  let raf = 0;
  const loop = (now) => { step(now); raf = requestAnimationFrame(loop); };
  function start() { if (running) return; running = true; last = performance.now(); raf = requestAnimationFrame(loop); }
  function stop() { running = false; cancelAnimationFrame(raf); }
  const onVis = () => (document.hidden ? stop() : start());
  document.addEventListener('visibilitychange', onVis);

  function renderOnce() { measure(); target = targetFor(window.scrollY); Object.assign(cur.a, target.a); Object.assign(cur.c, target.c); cur.st = target.st; cur.ob = target.ob; cur.dust = target.dust; running = true; step(performance.now()); running = false; }

  renderer.domElement.addEventListener('webglcontextlost', (e) => { e.preventDefault(); stop(); document.documentElement.classList.add('no-webgl'); });

  function dispose() {
    stop(); document.removeEventListener('visibilitychange', onVis); window.removeEventListener('resize', resize);
    disposables.forEach((d) => d && d.dispose && d.dispose());
    pmrem.dispose(); renderer.dispose(); renderer.forceContextLoss && renderer.forceContextLoss();
    renderer.domElement.remove();
  }
  window.addEventListener('pagehide', dispose, { once: true });

  return { start, stop, measure, renderOnce, dispose };
}

export function hasWebGL() {
  try {
    const c = document.createElement('canvas');
    return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl')));
  } catch (e) { return false; }
}
