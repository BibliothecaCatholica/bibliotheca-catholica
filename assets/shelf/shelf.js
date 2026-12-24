// My Shelf prototype v2: our own code on three.js (MIT). Not derived from any other shelf or reader.
// A bright quiet room, one book facing out at the centre with its neighbours tucked beside it,
// and a reader that opens the book from above with our own text on curved, turning pages.
import * as THREE from '/assets/shelf/three.module.min.js';
import { createCandle } from '/assets/shelf/candle.js';

// the books come from data/shelf-books.json, which tools/build_shelf.py writes from data/library.json
const BOOKS = await fetch('/data/shelf-books.json').then((r) => r.json()).then((d) => d.books).catch(() => []);
BOOKS.forEach((b) => { b.img = b.tier === 'museum' ? '/assets/shelf/covers/' + b.id + '.webp' : '/assets/covers/' + b.ed + '.webp'; b.plainImg = '/assets/covers/' + b.ed + '.webp'; b.read = '/#/read/' + b.id + '/' + b.ed; b.sub = b.sub || ''; b.art = b.art || ''; });

const $ = (s) => document.querySelector(s);
const q = new URLSearchParams(location.search);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hasGL = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
const weak = (navigator.deviceMemory && navigator.deviceMemory <= 2) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
const manual = q.has('manual');
const lowPower = weak || (matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 500);
let started = false;

// ---- plain list: also the fallback
BOOKS.forEach((b) => {
  const li = document.createElement('li'); li.className = 'tile';
  const a = document.createElement('a'); a.href = b.read;
  const im = new Image(); im.src = b.img; im.width = 480; im.height = 720; im.loading = 'lazy'; im.alt = 'Painted cover of ' + b.title;
  const t = document.createElement('b'); t.textContent = b.title; const w = document.createElement('i'); w.textContent = b.who;
  a.append(im, t, w); li.append(a); $('#tiles').append(li);
});
const wantPlain = q.get('3d') !== '1' && (q.get('plain') === '1' || reduce || !hasGL || weak);
if (wantPlain) document.body.classList.add('is-plain');
$('#to3d').addEventListener('click', () => { if (!hasGL) return; document.body.classList.remove('is-plain'); start(); });
if (!wantPlain) start();

async function start() {
  if (started) return; started = true;
  const t0 = performance.now();
  const canvas = $('#gl'); const body = document.body;
  try { await Promise.all([document.fonts.load('600 40px "Cormorant Garamond"'), document.fonts.load('italic 30px "Cormorant Garamond"'), document.fonts.load('26px "EB Garamond"'), document.fonts.load('italic 26px "EB Garamond"')]); } catch (e) { /* system serif */ }

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: !lowPower, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, lowPower ? 1.5 : 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = lowPower ? THREE.PCFShadowMap : THREE.VSMShadowMap;
  const maxAniso = renderer.capabilities.getMaxAnisotropy();
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xe8e4db); scene.fog = new THREE.Fog(0xe8e4db, 9, 26);
  const camera = new THREE.PerspectiveCamera(30, 1, .1, 60);

  // ---- drawn textures
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
  const tex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, maxAniso); return t; };
  const rnd = (() => { let s = 11; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const weave = (() => { // cloth weave: grey, tiles
    const [c, x] = mk(128, 128); x.fillStyle = '#b4b4b4'; x.fillRect(0, 0, 128, 128);
    for (let i = 0; i < 128; i += 4) for (let j = 0; j < 128; j += 4) { const v = ((i + j) / 4) % 2 ? 200 : 150; x.fillStyle = 'rgb(' + v + ',' + v + ',' + v + ')'; x.fillRect(i, j, 4, 3); x.fillStyle = 'rgba(0,0,0,.25)'; x.fillRect(i, j + 3, 4, 1); x.fillRect(i + 3, j, 1, 4); }
    for (let k = 0; k < 900; k++) { x.fillStyle = 'rgba(' + (rnd() > .5 ? '255,255,255' : '0,0,0') + ',' + rnd() * .12 + ')'; x.fillRect(rnd() * 128, rnd() * 128, 1 + rnd() * 5, 1); }
    const t = tex(c, false); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(8, 12); return t;
  })();
  const weaveColor = (() => { const t = weave.clone(); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; })();
  const grain = (() => { const [c, x] = mk(256, 256); const d = x.createImageData(256, 256); for (let i = 0; i < d.data.length; i += 4) { const v = 100 + rnd() * 120; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); x.filter = 'blur(.8px)'; x.drawImage(c, 0, 0); const t = tex(c, false); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 4); return t; })();
  const edgeStripes = (vertical) => { const [c, x] = mk(256, 256); x.fillStyle = '#efe6d0'; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 256; i += 2) { x.fillStyle = 'rgba(120,95,55,' + (.1 + rnd() * .25) + ')'; vertical ? x.fillRect(i, 0, 1, 256) : x.fillRect(0, i, 256, 1); } return tex(c); };
  const stripV = edgeStripes(true), stripH = edgeStripes(false);
  [weave, weaveColor, stripV, stripH].forEach((t) => { t.userData.shared = true; });

  const FONT_D = '"Cormorant Garamond", Georgia, serif', FONT_T = '"EB Garamond", Georgia, serif';
  const font = (w, s, it, fam = FONT_D) => (it ? 'italic ' : '') + w + ' ' + s + 'px ' + fam;
  const gild = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#f6e3a0'); g.addColorStop(.4, '#d4ac55'); g.addColorStop(1, '#8a6422'); return g; };
  const spaced = (x, s, px, cx, y, fill) => { x.fillStyle = fill; x.letterSpacing = px + 'px'; x.fillText(s, cx + px / 2, y); x.letterSpacing = '0px'; };
  function wrapLines(x, text, maxW) { const out = []; text.split('\n').forEach((para) => { if (!para.trim()) { out.push(''); return; } let l = ''; para.split(/\s+/).forEach((w) => { const t = l ? l + ' ' + w : w; if (x.measureText(t).width > maxW && l) { out.push(l); l = w; } else l = t; }); out.push(l); }); return out; }

  // cover: the painting fills the whole front; only a fine gilt line and worn edges
  function coverMaps(img) {
    const [c, x] = mk(640, 960); x.drawImage(img, 0, 0, 640, 960);
    const [o, ox] = mk(640, 960); ox.fillStyle = 'rgb(0,150,0)'; ox.fillRect(0, 0, 640, 960); // roughness .6, no metal
    const hinge = x.createLinearGradient(0, 0, 60, 0); hinge.addColorStop(0, 'rgba(0,0,0,.5)'); hinge.addColorStop(.4, 'rgba(0,0,0,.1)'); hinge.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = hinge; x.fillRect(0, 0, 60, 960);
    const wear = x.createLinearGradient(0, 0, 0, 960); void wear;
    x.strokeStyle = gild(x, 0, 960); x.lineWidth = 2.5; x.strokeRect(26, 26, 588, 908);
    ox.strokeStyle = 'rgb(0,70,255)'; ox.lineWidth = 2.5; ox.strokeRect(26, 26, 588, 908);
    for (let k = 0; k < 260; k++) { const edge = rnd(); const px = edge < .5 ? rnd() * 640 : (rnd() > .5 ? rnd() * 8 : 640 - rnd() * 8), py = edge < .5 ? (rnd() > .5 ? rnd() * 7 : 960 - rnd() * 7) : rnd() * 960; x.fillStyle = 'rgba(205,185,150,' + (.08 + rnd() * .22) + ')'; x.fillRect(px, py, 1 + rnd() * 5, 1 + rnd() * 3); }
    return [tex(c), tex(o, false)];
  }
  function spineMaps(b, colorHex) {
    const cw = Math.round(b.t * 700), ch = Math.round(b.h * 700); const [c, x] = mk(cw, ch), [o, ox] = mk(cw, ch);
    x.fillStyle = '#' + colorHex.getHexString(); x.fillRect(0, 0, cw, ch);
    x.globalCompositeOperation = 'multiply'; x.globalAlpha = .55; const pat = x.createPattern(weave.image, 'repeat'); x.fillStyle = pat; x.fillRect(0, 0, cw, ch); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
    const sh = x.createLinearGradient(0, 0, cw, 0); sh.addColorStop(0, 'rgba(0,0,0,.45)'); sh.addColorStop(.3, 'rgba(255,255,255,.07)'); sh.addColorStop(.72, 'rgba(0,0,0,.04)'); sh.addColorStop(1, 'rgba(0,0,0,.45)'); x.fillStyle = sh; x.fillRect(0, 0, cw, ch);
    const fade = x.createLinearGradient(0, 0, 0, ch); fade.addColorStop(0, 'rgba(235,215,175,.16)'); fade.addColorStop(.35, 'rgba(235,215,175,0)'); fade.addColorStop(1, 'rgba(0,0,0,.12)'); x.fillStyle = fade; x.fillRect(0, 0, cw, ch);
    ox.fillStyle = 'rgb(0,175,0)'; ox.fillRect(0, 0, cw, ch);
    const both = (fn) => { fn(x, true); fn(ox, false); };
    const fillG = (cx, y0, y1) => (cx === x ? gild(x, y0, y1) : 'rgb(0,60,255)');
    const bandY = [ch * .09, ch * .165, ch * .83, ch * .905];
    bandY.forEach((y) => { x.fillStyle = 'rgba(0,0,0,.35)'; x.fillRect(0, y - 6, cw, 3); x.fillStyle = 'rgba(255,255,255,.1)'; x.fillRect(0, y + 14, cw, 2); both((cx) => { cx.fillStyle = fillG(cx, y, y + 4); cx.fillRect(8, y - 1, cw - 16, 2.5); cx.fillRect(8, y + 5, cw - 16, 1.4); }); });
    function vtext(text, cy, size, it, spacing, maxLen) {
      let fs = size; x.font = font(600, fs, it); const w = x.measureText(text).width + spacing * text.length; if (w > maxLen) fs *= maxLen / w;
      both((cx) => { cx.save(); cx.translate(cw / 2, cy); cx.rotate(Math.PI / 2); cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.font = font(600, fs, it); cx.letterSpacing = spacing + 'px'; if (cx === x) { cx.shadowColor = 'rgba(0,0,0,.6)'; cx.shadowBlur = 3; cx.shadowOffsetY = 1; } cx.fillStyle = fillG(cx, -fs, fs); cx.fillText(text, 0, 0); cx.restore(); });
    }
    vtext(b.spine.toUpperCase(), ch * .42, Math.min(cw * .44, 56), false, 5, ch * .4);
    vtext(b.who.split(' ').pop().toUpperCase(), ch * .745, Math.min(cw * .24, 24), false, 3, ch * .13);
    both((cx) => { cx.fillStyle = fillG(cx, 0, 60); [ch * .125, ch * .945, ch * .5 + ch * .31].forEach((yy, k) => { if (k === 2) return; cx.save(); cx.translate(cw / 2, yy); cx.rotate(Math.PI / 4); cx.fillRect(-6, -6, 12, 12); cx.restore(); }); });
    return [tex(c), tex(o, false)];
  }

  // ---- a clean infinite room: seamless floor that fades into the same colour
  const floorBasic = new THREE.MeshBasicMaterial({ color: 0xe8e4db });
  const oakMaps = (() => {
    const [wc, wx] = mk(256, 256), [rc, rx] = mk(256, 256);
    wx.fillStyle = '#24140e'; wx.fillRect(0, 0, 256, 256);
    rx.fillStyle = '#a2a2a2'; rx.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 256; y++) {
      const wave = Math.sin(y * 0.17) * 0.5 + Math.sin(y * 0.53 + Math.sin(y * 0.04) * 3.0) * 0.35 + (rnd() - 0.5) * 0.4;
      wx.fillStyle = wave < 0 ? `rgba(10,5,3,${Math.min(0.42, Math.abs(wave) * 0.25)})` : `rgba(88,46,24,${Math.min(0.28, wave * 0.18)})`;
      wx.fillRect(0, y, 256, 1);
      const rv = Math.round(156 - wave * 28);
      rx.fillStyle = `rgb(${rv},${rv},${rv})`;
      rx.fillRect(0, y, 256, 1);
    }
    for (let k = 0; k < 220; k++) {
      wx.fillStyle = `rgba(16,8,4,${0.08 + rnd() * 0.16})`;
      wx.fillRect(rnd() * 256, rnd() * 256, 18 + rnd() * 90, 1);
    }
    const wt = tex(wc, true), rt = tex(rc, false);
    wt.wrapS = wt.wrapT = rt.wrapS = rt.wrapT = THREE.RepeatWrapping;
    wt.repeat.set(18, 18); rt.repeat.set(18, 18);
    return { map: wt, roughnessMap: rt };
  })();
  const floorLit = new THREE.MeshStandardMaterial({ color: 0xffffff, map: oakMaps.map, roughnessMap: oakMaps.roughnessMap, roughness: .72, metalness: .04 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), floorBasic); floor.rotation.x = -Math.PI / 2; floor.position.y = -.0005; floor.receiveShadow = true; scene.add(floor);
  const groundShadow = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.ShadowMaterial({ opacity: .2 })); groundShadow.rotation.x = -Math.PI / 2; groundShadow.receiveShadow = true; scene.add(groundShadow);

  // ---- reflections for gilt and varnish, from a small room we draw ourselves
  const envScene = new THREE.Scene(); { const room = new THREE.Mesh(new THREE.BoxGeometry(14, 8, 14), new THREE.MeshBasicMaterial({ color: 0xd6cfc0, side: THREE.BackSide })); envScene.add(room); const panel = (w, h, p, r) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(9, 8.6, 8), side: THREE.DoubleSide })); m.position.set(...p); m.rotation.set(...r); envScene.add(m); }; panel(5, 3, [-4, 3, 4], [0, .6, 0]); panel(4, 4, [0, 3.9, 0], [Math.PI / 2, 0, 0]); panel(3, 2, [5, 2, 2], [0, -1.1, 0]); }
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(envScene, .03).texture; scene.environmentIntensity = .7; pm.dispose();

  // ---- lights
  const sun = new THREE.DirectionalLight(0xfff3e0, 2.4); sun.position.set(-2.2, 6.4, 3.0); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024); const sc = sun.shadow.camera; sc.left = -5; sc.right = 5; sc.top = 5; sc.bottom = -5; sc.near = 1; sc.far = 18; sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; sun.shadow.radius = 9; sun.shadow.blurSamples = 20; scene.add(sun);
  const hemi = new THREE.HemisphereLight(0xfffaf0, 0xcfc6b8, .9); scene.add(hemi);
  const key = new THREE.PointLight(0xff9a40, 0, 0, 2); key.castShadow = false; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -.0008; key.shadow.normalBias = .02; scene.add(key);

  // ---- books
  const ST = .012, shelfGroup = new THREE.Group(); scene.add(shelfGroup);
  const meshes = []; function refreshMeshes() { meshes.length = 0; books.forEach((o) => { if (o.built) o.holder.traverse((m) => { if (m.isMesh) meshes.push(m); }); }); }
  const WIN = lowPower ? 4 : 8; const imgCache = new Map();
  const loadImg = (b) => { if (b.tier === 'plain') return Promise.resolve(null); if (!imgCache.has(b.id)) imgCache.set(b.id, new Promise((res) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = b.img; })); return imgCache.get(b.id); };
  // a book with no painted cover is bound in cloth: its spine colour, a faint weave, thin gilt lines, and its title in gilt
  const blankCover = (b) => {
    const [c, x] = mk(640, 960); const col = new THREE.Color(b.lc); x.fillStyle = '#' + col.getHexString(); x.fillRect(0, 0, 640, 960);
    for (let k = 0; k < 5200; k++) { x.fillStyle = 'rgba(' + (rnd() > .5 ? '255,235,200' : '0,0,0') + ',' + (.015 + rnd() * .04) + ')'; if (rnd() > .5) x.fillRect(rnd() * 640, rnd() * 960, 1 + rnd() * 9, 1); else x.fillRect(rnd() * 640, rnd() * 960, 1, 1 + rnd() * 9); }
    const g = x.createLinearGradient(0, 0, 640, 960); g.addColorStop(0, 'rgba(255,235,200,.07)'); g.addColorStop(1, 'rgba(0,0,0,.18)'); x.fillStyle = g; x.fillRect(0, 0, 640, 960);
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; const gold = '#cda24f';
    x.strokeStyle = gold; x.lineWidth = 1.6; x.strokeRect(54, 54, 532, 852); x.lineWidth = .8; x.strokeRect(62, 62, 516, 836);
    x.fillStyle = gold; x.font = font(600, 56); const ls = wrapLines(x, b.title.toUpperCase().length > 0 ? b.title : b.title, 440); const y0 = 380 - (ls.length - 1) * 33;
    ls.forEach((l, i) => { x.font = font(600, ls.length > 3 ? 44 : 54); x.fillText(l.toUpperCase(), 320, y0 + i * 66); });
    x.strokeStyle = gold; x.lineWidth = 1; const yl = y0 + (ls.length - 1) * 66 + 46; x.beginPath(); x.moveTo(250, yl); x.lineTo(390, yl); x.stroke();
    x.font = font(500, 28, true); x.fillText(b.who, 320, yl + 60); x.font = font(500, 36); x.fillText('\u2720', 320, 800);
    return c;
  };
  const books = BOOKS.map((b, i) => ({ b, i, holder: new THREE.Group(), W: 1, H: b.h, T: b.t, x: 0, y: b.h / 2, z: 0, ry: Math.PI / 2, rz: 0, built: false, busy: false, placed: false }));
  books.forEach((o) => { o.holder.visible = false; shelfGroup.add(o.holder); });
  function buildBook(o, img) {
    const b = o.b, i = o.i;
    const color = new THREE.Color(b.lc);
    const [coverTex, coverORM] = coverMaps(img || blankCover(b)); const [spineTex, spineORM] = spineMaps(b, color);
    const cloth = new THREE.MeshStandardMaterial({ color, map: weaveColor, bumpMap: weave, bumpScale: 1.4, roughness: .78 });
    const W = 1, H = b.h, T = b.t, B = .022;
    const g = new THREE.Group();
    const pv = new THREE.MeshStandardMaterial({ map: stripV, roughness: .95 }), ph = new THREE.MeshStandardMaterial({ map: stripH, roughness: .95 }), paper = new THREE.MeshStandardMaterial({ color: 0xe9ddc2, roughness: .95 });
    const pages = new THREE.Mesh(new THREE.BoxGeometry(W - .05, H - .07, T - B * 2 - .004), [pv, paper, ph, ph, paper, paper]); pages.castShadow = pages.receiveShadow = true; g.add(pages);
    const back = new THREE.Mesh(new THREE.BoxGeometry(W, H, B), cloth); back.position.z = -T / 2 + B / 2; back.castShadow = back.receiveShadow = true; g.add(back);
    const spineMat = new THREE.MeshStandardMaterial({ map: spineTex, roughnessMap: spineORM, metalnessMap: spineORM, metalness: 1, roughness: 1, bumpMap: weave, bumpScale: .8 });
    const spine = new THREE.Mesh(new THREE.BoxGeometry(.034, H, T), [cloth, spineMat, cloth, cloth, cloth, cloth]); spine.position.x = -W / 2; spine.castShadow = spine.receiveShadow = true; g.add(spine);
    // raised bands across the spine
    [.09, .165, .83, .905].forEach((f) => { const band = new THREE.Mesh(new THREE.BoxGeometry(.016, .02, T * .98), cloth); band.position.set(-W / 2 - .02, H / 2 - f * H, 0); band.castShadow = true; g.add(band); });
    const hinge = new THREE.Group(); hinge.position.set(-W / 2, 0, T / 2 - B / 2); g.add(hinge);
    const endpaper = new THREE.MeshStandardMaterial({ color: new THREE.Color(b.lc).offsetHSL(0, -.04, .07), roughness: .85 });
    const coverMat = new THREE.MeshPhysicalMaterial({ map: coverTex, roughnessMap: coverORM, metalnessMap: coverORM, metalness: 1, roughness: 1, clearcoat: .25, clearcoatRoughness: .45 });
    const front = new THREE.Mesh(new THREE.BoxGeometry(W, H, B), [cloth, cloth, cloth, cloth, coverMat, endpaper]); front.position.x = W / 2; front.castShadow = front.receiveShadow = true; hinge.add(front);
    const holder = o.holder; holder.add(g); holder.traverse((m) => { m.userData.book = i; });
    o.own = [coverTex, coverORM, spineTex, spineORM]; o.built = true; holder.visible = true; refreshMeshes();
  }
  function disposeBook(o) {
    o.holder.traverse((m) => { if (m.geometry) m.geometry.dispose(); if (m.material) [].concat(m.material).forEach((x) => x.dispose()); }); o.own.forEach((t) => t && t.dispose()); o.holder.clear(); o.holder.visible = false; o.built = false; o.placed = false; refreshMeshes();
  }
  function stream() {
    books.forEach((o) => { const d = Math.abs(o.i - sel); if (d <= WIN && !o.built && !o.busy) { o.busy = true; loadImg(o.b).then((img) => { o.busy = false; if (!o.built && Math.abs(o.i - sel) <= WIN + 2) buildBook(o, img); }); } else if (d > WIN + 3 && o.built) disposeBook(o); });
  }
  const streamNow = () => { stream(); return Promise.all(books.filter((o) => o.busy).map((o) => loadImg(o.b))).then(() => new Promise((r) => setTimeout(r, 0))); };
  const lean = (i) => (i % 5 === 3 ? -.05 : 0);

  // ---- candle: its look lives in candle.js (a replaceable module)
  const candleObj = createCandle({ THREE, mk, key, reduce }); const candle = candleObj.group; candle.visible = false; scene.add(candle);
  // candle light is only a warm glow from beyond the frame: its light and flicker are kept, but the candlestick and flame are never drawn
  candle.traverse((o) => { if (o.isMesh || o.isSprite || o.isPoints || o.isLine) o.visible = false; }); const glowX = () => (camera.aspect < .8 ? 2.1 : 3.6);

  // ---- reader: a book laid open under the camera
  const reader = new THREE.Group(); reader.visible = false; scene.add(reader);
  const PW = .95, PH = 1.425, SEG = 22;
  let R = null; // current reader state

  // ---- typesetting: justified lines, a drop initial, real headings, small run-on verse numbers
  const TS = { L: 80, W: 480, top: 134, bottom: 872, lh: 33.5, body: 24 };
  const mctx = mk(8, 8)[1];
  const mw = (txt, f, sp) => { mctx.font = f; mctx.letterSpacing = (sp || 0) + 'px'; return mctx.measureText(txt).width; };
  const F_BODY = font(400, TS.body, false, FONT_T), F_NUM = font(600, 13.5, false, FONT_T);
  const ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'];
  function parseBlocks(raw, bible) {
    const lines = raw.split('\n').map((s) => s.trim().replace(/_/g, '')).filter((s) => !/^\*{3}.*\*{3}$/.test(s));
    const blocks = []; let para = null; let body = false;
    const flush = () => {
      if (para && para.type === 'prose' && para.rows.length >= 4) { // a contents list or a run of short lines keeps its lines
        const avg = para.rows.reduce((n, r) => n + r.length, 0) / para.rows.length; const ends = para.rows.filter((r) => /[.!?:;]["\u201d\u2019]?$/.test(r)).length / para.rows.length;
        const chap = para.rows.filter((r) => /^(CHAPTER|Chapter|BOOK|Book|[IVXLC]{1,6}[.)]|\d{1,3}[.)])\s/.test(r)).length / para.rows.length;
        if ((avg < 50 && ends < .35) || chap > .4) para = { type: 'list', rows: para.rows };
      }
      if (para) { blocks.push(para); para = null; }
    };
    const chapRe = /^((?:[1-4] )?[A-Z][A-Za-z\u2019' ]+?) (\d{1,3})$/;
    lines.forEach((t, li) => {
      if (!t) { if (!bible) flush(); return; }
      if (bible) {
        const m = chapRe.exec(t);
        if (m && t.length < 34 && !/[.,;:]$/.test(t)) { flush(); blocks.push({ type: 'chapter', name: m[1], num: +m[2] }); body = true; return; }
        const v = /^(\d{1,3}) (.+)$/.exec(t);
        if (v && body) { if (!para) para = { type: 'verses', items: [] }; para.items.push({ n: v[1], t: v[2] }); return; }
        if (!body) { flush(); blocks.push({ type: 'head', text: t, big: true }); return; }
        if (para) para.items[para.items.length - 1].t += ' ' + t; else { para = { type: 'verses', items: [{ n: '', t }] }; }
        return;
      }
      const caps = t === t.toUpperCase() && /[A-Z]{3}/.test(t) && t.length < 110;
      const sub = !body && /^[A-Z][a-z]+\.$/.test(t);
      if (caps || sub || (!body && li < 4 && t.length < 50 && !/[.,;:]$/.test(t))) { flush(); blocks.push({ type: sub ? 'sub' : 'head', text: sub ? t.replace(/\.$/, '') : t }); return; }
      if (!para) para = { type: 'prose', text: '', rows: [] }; para.text += (para.text ? ' ' : '') + t; para.rows.push(t); body = true;
    });
    flush(); return blocks;
  }
  function mkTok(runs) { let w = 0; runs.forEach((r) => { w += mw(r.t, r.f); }); return { runs, w }; }
  function splitLong(tk) { // a word wider than the column (a web address): break it by letters
    if (tk.w <= TS.W) return [tk]; const out = []; let cur = ''; const r0 = tk.runs[tk.runs.length - 1]; const pre = tk.runs.slice(0, -1);
    for (const ch of r0.t) { if (mw(cur + ch, r0.f) > TS.W - 12) { out.push(mkTok([...(out.length ? [] : pre), { ...r0, t: cur }])); cur = ch; } else cur += ch; }
    out.push(mkTok([{ ...r0, t: cur }])); return out;
  }
  function tokensOf(block, dropFirst) {
    const toks = [];
    if (block.type === 'verses') block.items.forEach((it, k) => { it.t.split(/\s+/).filter(Boolean).forEach((w, wi) => { const runs = []; if (wi === 0 && it.n && !(k === 0 && dropFirst)) { runs.push({ t: it.n, f: F_NUM, c: '#8a1f2c', dy: -6 }, { t: '\u2009', f: F_BODY }); } runs.push({ t: w, f: F_BODY, c: '#2a1c16' }); toks.push(...splitLong(mkTok(runs))); }); });
    else block.text.split(/\s+/).filter(Boolean).forEach((w) => toks.push(...splitLong(mkTok([{ t: w, f: F_BODY, c: '#2a1c16' }]))));
    return toks;
  }
  function wrapCentered(text, f, sp, width) { const words = text.split(/\s+/); const out = []; let l = ''; words.forEach((w) => { const t = l ? l + ' ' + w : w; if (mw(t, f, sp) > width && l) { out.push(l); l = w; } else l = t; }); out.push(l); return out; }
  function typeset(raw, bible) { const r = typesetBlocks(parseBlocks(raw, bible), 0, 14); return { pages: r.pages, over: r.over }; }
  function typesetBlocks(blocks, start, maxPages, parity) {
    const pages = [[]]; const starts = [{ bi: start, fresh: true }]; let curBi = start; let y = TS.top; const over = []; const lh = TS.lh; let next = null;
    const put = (items, keep) => {
      if (keep && y > TS.top && y + items.reduce((t, q) => t + q.h, 0) + keep > TS.bottom + 1) { pages.push([]); starts.push({ bi: curBi, fresh: true }); y = TS.top; }
      for (let i = 0; i < items.length; i++) {
        const it = items[i]; let need = it.h;
        if (it.ops.length === 0 && y === TS.top) continue;
        if (i === 0 && items.length > 1 && it.ops.length) need = it.h + (it.dropNeed ? lh * 2 : items[1].h);
        if (i === items.length - 2 && items.length > 2) need = it.h + items[i + 1].h;
        if (i === items.length - 1 && keep) need += keep;
        if (y + need > TS.bottom + 1 && y > TS.top) { pages.push([]); starts.push({ bi: curBi, fresh: items.slice(0, i).every((q) => q.ops.length === 0) }); y = TS.top; if (it.ops.length === 0) continue; }
        it.ops.forEach((o) => { pages[pages.length - 1].push({ ...o, y: y + o.y }); const r = o.x + mw(o.t, o.f, o.sp); if (r > TS.L + TS.W + 1.5 && !o.cap) over.push(o.t + ' ' + Math.round(r)); }); y += it.h;
      }
    };
    const space = (h) => ({ h, ops: [] });
    let dropNext = start === 0 || ['head', 'sub', 'chapter'].includes(blocks[start - 1].type);
    for (let bi = start; bi < blocks.length; bi++) {
      const b = blocks[bi]; curBi = bi;
      if (bi > start && ((pages.length >= maxPages && (parity === undefined || pages.length % 2 === parity || pages.length >= maxPages + 5)) || (pages.length >= maxPages - 4 && b.type === 'chapter' && (parity === undefined || pages.length % 2 === parity)))) { next = bi; break; }
      one: {
      if (b.type === 'head' || b.type === 'sub') {
        const big = b.big; const f = b.type === 'sub' ? font(500, 28, true) : font(600, big ? 40 : 27); const sp = b.type === 'sub' ? 0 : (big ? 1 : 2.6); const txt = b.type === 'head' && !big ? b.text.toUpperCase() : b.text;
        const ls = wrapCentered(txt, f, sp, TS.W); const items = [space(lh * (b.type === 'sub' ? .1 : .6))];
        ls.forEach((l) => items.push({ h: big ? lh * 1.35 : lh * 1.12, ops: [{ t: l, x: TS.L + (TS.W - mw(l, f, sp)) / 2, y: big ? 40 : 28, f, c: b.type === 'sub' ? '#6b4a2a' : '#2a1c16', sp }] }));
        if (big) items.push({ h: lh * .9, ops: [{ t: '\u2720', x: TS.L + TS.W / 2 - 9, y: 20, f: font(500, 24), c: '#8a1f2c', sp: 0 }] });
        items.push(space(lh * .7)); put(items, lh * 3); dropNext = true; break one;
      }
      if (b.type === 'chapter') {
        const f1 = font(500, 18, false, FONT_T), f2 = font(600, 40), nm = b.name.toUpperCase(); const sp1 = 4;
        const items = [space(lh * .9), { h: lh * .8, ops: [{ t: nm, x: TS.L + (TS.W - mw(nm, f1, sp1)) / 2, y: 20, f: f1, c: '#6b4a2a', sp: sp1 }] }, { h: lh * 1.45, ops: [{ t: 'Chapter ' + (ROM[b.num] || b.num), x: TS.L + (TS.W - mw('Chapter ' + (ROM[b.num] || b.num), f2, 0.5)) / 2, y: 44, f: f2, c: '#2a1c16', sp: .5 }] }, { h: lh * .55, ops: [{ t: '\u2766', x: TS.L + TS.W / 2 - 7, y: 16, f: font(500, 20), c: '#8a1f2c', sp: 0 }] }, space(lh * .6)];
        put(items, lh * 3); dropNext = true; break one;
      }
      if (b.type === 'list') {
        const items = [space(lh * .3)]; b.rows.forEach((row) => wrapCentered(row, F_BODY, 0, TS.W - 22).forEach((l, n) => items.push({ h: lh, ops: [{ t: l, x: TS.L + (n ? 22 : 0), y: 24, f: F_BODY, c: '#2a1c16', sp: 0 }] })));
        items.push(space(lh * .5)); put(items, 0); dropNext = false; break one;
      }
      // paragraph
      const plen = b.type === 'verses' ? b.items.reduce((n, it) => n + it.t.length, 0) : b.text.length; let drop = dropNext && plen > 190 && /[A-Za-z\u00C0-\u024F]/.test((b.type === 'verses' ? b.items[0].t : b.text)[0] || ''); dropNext = false;
      const toks = tokensOf(b, drop); let capCh = ''; let dropW = 0;
      if (drop) { const first = toks[0]; const r = first.runs[first.runs.length - 1]; capCh = r.t[0]; r.t = r.t.slice(1); first.w = mw(first.runs.map((q) => q.t).join(''), F_BODY); const fC = font(600, 102); dropW = mw(capCh, fC) + 12; if (!r.t) toks.shift(); }
      const indent = !drop && b.type === 'prose' && bi > 0 ? 24 : 0; const lines = []; let cur = [], cw = 0, li = 0; const sw = mw(' ', F_BODY);
      const avail = (n) => TS.W - (n < 3 && drop ? dropW : 0) - (n === 0 ? indent : 0);
      toks.forEach((tk) => { const need = cur.length ? cw + sw + tk.w : tk.w; if (need > avail(li) && cur.length) { lines.push({ toks: cur, cw, li }); li++; cur = [tk]; cw = tk.w; } else { cur.push(tk); cw = need; } });
      if (cur.length) lines.push({ toks: cur, cw, li, last: true });
      const items = lines.map((ln, n) => {
        const x0 = TS.L + (ln.li < 3 && drop ? dropW : 0) + (ln.li === 0 ? indent : 0); const aw = avail(ln.li); const gaps = ln.toks.length - 1; const gap = !ln.last && gaps > 0 ? Math.min(sw * 3.2, (aw - ln.toks.reduce((s, t) => s + t.w, 0)) / gaps) : sw;
        const ops = []; let x = x0; ln.toks.forEach((tk) => { tk.runs.forEach((r) => { ops.push({ t: r.t, x, y: 24 + (r.dy || 0), f: r.f, c: r.c || '#2a1c16', sp: 0 }); x += mw(r.t, r.f); }); x += gap; });
        if (n === 0 && drop) ops.push({ t: capCh, x: TS.L, y: 24 + lh * 2 + 1, f: font(600, 102), c: '#8a1f2c', sp: 0, cap: true });
        return { h: lh, ops, dropNeed: n === 0 && drop };
      });
      if (items.length) { put(items, 0); y += lh * (b.type === 'prose' ? .35 : 0); }
      }
    }
    const keepIdx = pages.map((p, k) => (p.length ? k : -1)).filter((k) => k >= 0); return { pages: keepIdx.map((k) => pages[k]), starts: keepIdx.map((k) => starts[k]), over, next };
  }

  function pageCanvas(kind, n, other, ctxData, k) {
    const [c, x] = mk(640, 960); x.fillStyle = '#f4ecda'; x.fillRect(0, 0, 640, 960);
    for (let q = 0; q < 700; q++) { x.fillStyle = 'rgba(' + (rnd() > .5 ? '120,95,55' : '255,255,255') + ',' + rnd() * .05 + ')'; x.fillRect(rnd() * 640, rnd() * 960, 1 + rnd() * 14, 1); }
    if (other) { x.save(); x.globalAlpha = .055; x.translate(640, 0); x.scale(-1, 1); x.drawImage(other, 0, 0); x.restore(); } // the other side faintly shows through
    x.textBaseline = 'alphabetic'; x.fillStyle = '#2a1c16';
    if (kind === 'title') {
      const b = ctxData; x.textAlign = 'center'; x.fillStyle = '#8a1f2c'; x.font = font(500, 34); x.fillText('\u2720', 320, 190);
      x.font = font(600, 54); x.fillStyle = '#2a1c16'; const ls = wrapLines(x, b.title, 440); ls.forEach((l, i) => x.fillText(l, 320, 360 + i * 62));
      let y = 360 + ls.length * 62 - 10; if (b.sub && b.sub !== b.who) { x.font = font(500, 28, true); x.fillStyle = '#6b4a2a'; x.fillText(b.sub, 320, y + 34); y += 40; }
      x.strokeStyle = '#8a1f2c'; x.lineWidth = 1.4; x.beginPath(); x.moveTo(260, y + 74); x.lineTo(380, y + 74); x.stroke();
      x.font = font(600, 26); x.fillStyle = '#2a1c16'; spaced(x, b.who.toUpperCase(), 5, 320, y + 124, '#2a1c16');
      x.font = font(500, 23, true); x.fillStyle = '#6b4a2a'; x.fillText('Bibliotheca Catholica edition', 320, 862); x.fillText('Free to read', 320, 892);
    } else if (kind === 'note') {
      x.textAlign = 'center'; x.font = font(500, 22, true, FONT_T); x.fillStyle = '#6b4a2a'; const ls = wrapLines(x, ctxData, 400); ls.forEach((l, i) => x.fillText(l, 320, 560 + i * 32));
    } else if (kind === 'text') {
      x.textAlign = 'left';
      ctxData.ops.forEach((o) => { x.font = o.f; x.fillStyle = o.c; x.letterSpacing = (o.sp || 0) + 'px'; x.fillText(o.t, o.x, o.y); }); x.letterSpacing = '0px';
      x.textAlign = 'center'; x.font = font(500, 19, false, FONT_T); x.letterSpacing = '4px'; x.fillStyle = '#7a6a58'; { let hd = ((k % 2 === 0) ? ctxData.title : ctxData.who).toUpperCase(); while (hd.length > 8 && x.measureText(hd).width > 430) hd = hd.replace(/\s*\S*$/, '').replace(/[,;:]$/, '') + '\u2026'; x.fillText(hd, 320 + 2, 78); } x.letterSpacing = '0px';
    }
    if (n >= 0) { x.textAlign = 'center'; x.font = font(400, 20, false, FONT_T); x.fillStyle = '#7a6a58'; x.fillText(String(n), 320, 916); }
    const gut = x.createLinearGradient(0, 0, 90, 0); gut.addColorStop(0, 'rgba(70,45,20,.34)'); gut.addColorStop(.3, 'rgba(70,45,20,.08)'); gut.addColorStop(1, 'rgba(70,45,20,0)');
    if (k === undefined || k % 2 === 0) { x.fillStyle = gut; x.fillRect(0, 0, 90, 960); }
    return c;
  }

  // the text from where the work really begins: the site's own layout record (data/auto-layout) knows where the body starts
  async function loadText(b) {
    try {
      const [r, lr] = await Promise.all([fetch('/data/texts/' + b.ed + '.txt'), fetch('/data/auto-layout/' + encodeURIComponent(b.ed) + '.json').then((x) => (x.ok ? x.json() : null)).catch(() => null)]);
      if (!r.ok) throw 0; let s = await r.text(); const i = s.indexOf('*** START OF THE HOSTED TEXT'); if (i >= 0) s = s.slice(s.indexOf('\n', i) + 1);
      if (lr && lr.body && /^ebible-dra-/.test(b.ed) === false) {
        const bl = s.replace(/\r/g, '').split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean); let a = lr.body[0]; const z = lr.body[1];
        const ch = ((lr.structure && lr.structure.roles) || []).find((rr) => rr[0] >= a && rr[1] === 'chapter'); if (ch && ch[0] - a <= 8 && bl.slice(a, ch[0]).every((p) => p.length < 90)) a = ch[0];
        if (a < bl.length && z >= a) return bl.slice(a, z + 1).join('\n\n').trim();
      }
      return s.trim();
    } catch (e) { return 'The text opens in the reading room.'; }
  }
  // an editor's footnotes (a block that begins "(1) ...") are left out of the shelf view, with their marks in the text; the plain page keeps them
  function dropNotes(blocks) {
    blocks = blocks.filter((b) => !(b.type === 'prose' && (/^\[Illustration/.test(b.text) || /^\(Reproduced by/.test(b.text))));  // picture captions the shelf cannot show
    const noteRe = /^[\[(]\d{1,2}[\])]\s/; if (!blocks.some((b) => b.type === 'prose' && noteRe.test(b.text))) return blocks;
    return blocks.filter((b) => !(b.type === 'prose' && noteRe.test(b.text))).map((b) => (b.type === 'prose' ? { ...b, text: b.text.replace(/(?<=[\w.,;:'"\u201d\u2019])[\[(]\d{1,2}[\])](?=[\s.,;])/g, '') } : b));
  }
  // drop what is not the work itself from the front: transcription notes, licence text, and a contents list before the first paragraph
  function trimFront(blocks) {
    const txt = (x) => (x.text || (x.rows ? x.rows.join(' ') : '') || '');
    const junk = /First published \d|Public domain in the USA|copyrighted in|Transcriber.?s? Notes?|map was apparently created|Variations in spelling|typographical errors|Produced by|^Title:|^Author:|^Editor:|Release date|^Credits:|^Language:|Transcribed for Bibliotheca|OCR was cleaned|Project Gutenberg|Internet Archive|Digitized by|^\[Illustration|transcribed from|^Corrected edition \(|Google.? books|Digitized by Google|^Other information and formats|Copyright laws are changing|This eBook is made available|^COPYRIGHT, \d{4}|Printed in Great Britain|printed edition used as the base|^First published by|by the Internet Archive|^Language: |^MCM[A-Z]+$/i;
    let k = 0; for (let q = 0; q < Math.min(blocks.length, 12); q++) if (junk.test(txt(blocks[q]))) k = q + 1;   // title lines, the "First published" line, notes: the title page already says them
    const firstLong = (from) => { let p = from; while (p < blocks.length && !(blocks[p].type === 'prose' && blocks[p].text.length > 300)) p++; return p; };
    const ci = blocks.findIndex((x, j) => j >= k && j < k + 12 && x.type === 'head' && /^(TABLE OF )?CONTENTS\.?$/i.test(x.text.trim()));
    if (ci >= 0) { // a contents page set as headings: begin at the first paragraph after it, with the heading just above it
      const p = firstLong(ci + 1); if (p < blocks.length) { let j = p; while (j > ci + 1 && j > p - 2 && blocks[j - 1].type === 'head') j--; k = j; }
    }
    let p = firstLong(k);
    let last = -1; for (let j = k; j < Math.min(p, 14); j++) if (blocks[j].type === 'list' && (blocks[j].rows.length >= 6 || blocks[j].rows.filter((r) => /\s\d{1,3}$/.test(r)).length >= 3)) last = j;
    if (last >= 0 && p < blocks.length) k = last + 1;
    const rest = blocks.slice(k); // an editor's introduction before "The First Book" or "Book I" is not the work: begin at the work's own opening
    const h = rest.findIndex((x, j) => j < 16 && x.type === 'head' && /^(THE )?(FIRST BOOK|BOOK (I|ONE|THE FIRST)|PART (I|ONE)|CHAPTER (I|1))\b/i.test(x.text.trim()));
    if (h > 0 && rest.slice(0, h).some((x) => x.type === 'prose' && x.text.length > 300)) { let j = h; while (j > 0 && rest[j - 1].type === 'head') j--; return rest.slice(j); }
    return rest;
  }
  // a few books are given their opening by hand (data/shelf-books.json: startAt)
  function startAtBlock(blocks, sa) {
    const txt = (x) => (x.text || (x.rows ? x.rows.join(' ') : '') || '').trim(); let n = sa.nth || 0, at = -1;
    blocks.forEach((x, j) => { if (at < 0 && (sa.exact ? txt(x) === sa.match : txt(x).includes(sa.match))) { if (n === 0) at = j; else n--; } });
    if (at < 0) return blocks; let j = at, back = sa.back === undefined ? 2 : sa.back; while (back > 0 && j > 0 && blocks[j - 1].type === 'head') { j--; back--; } return blocks.slice(j);
  }
  // the contents menu: the book's own headings, each with the block it starts at
  function headsOf(blocks) {
    const out = []; blocks.forEach((x, bi) => {
      const prev = blocks[bi - 1]; if (x.type === 'chapter') out.push({ bi, label: 'Chapter ' + x.num });
      else if (x.type === 'head' && x.text.trim().length > 2 && !/^by\b/i.test(x.text.trim()) && !(prev && prev.type === 'head')) out.push({ bi, label: x.text.replace(/\s+/g, ' ').replace(/[\s.,;:]+$/, '').slice(0, 64) });
    });
    return out.slice(0, 600);
  }
  // a book is typeset one stretch at a time (about a dozen pages): the next stretch is set when the reader reaches the end of this one
  const bookCache = new Map();
  async function chunkOf(b, c) {
    let bc = bookCache.get(b.id);
    if (!bc) { const text = await loadText(b); const bl = parseBlocks(text, /^ebible-dra-/.test(b.ed)); bc = { blocks: /^ebible-dra-/.test(b.ed) ? bl : trimFront(dropNotes(bl)), chunks: [] }; if (b.startAt) bc.blocks = startAtBlock(bc.blocks, b.startAt); bc.heads = headsOf(bc.blocks); bookCache.set(b.id, bc); }
    while (bc.chunks.length <= c) {
      const k = bc.chunks.length; const start = k === 0 ? 0 : bc.chunks[k - 1].next; if (start === null || start === undefined) return null;
      const want = k === 0 ? 1 : 0; const r = typesetBlocks(bc.blocks, start, k === 0 ? 15 : 17); if (r.over.length) console.warn('overflow', b.id, r.over);
      let pages = r.pages, starts = r.starts, next = r.next;
      if (next !== null) { // end the stretch on a full page: the next stretch begins at the block that began the page after the last full one
        let cut = -1; for (let p = pages.length - 1; p >= Math.max(2, pages.length - 10); p--) if (starts[p].fresh && starts[p].bi > start && (p % 2 === want)) { cut = p; break; }
        if (cut < 0) for (let p = pages.length - 1; p >= Math.max(2, pages.length - 10); p--) if (starts[p].fresh && starts[p].bi > start) { cut = p; break; }
        if (cut > 0) { next = starts[cut].bi; pages = pages.slice(0, cut); starts = starts.slice(0, cut); }
      }
      bc.chunks.push({ pages, starts, next, startBlock: start });
    }
    return bc.chunks[c];
  }
  // the sides of a stretch, in leaf order (front, back, front, back...). A later stretch begins with the last three sides of the one before,
  // so that it opens on the very spread the reader is looking at, and the next turn is an ordinary page turn.
  async function contentsOf(b, c) {
    const ch = await chunkOf(b, c); if (!ch) return null; if (ch.sides) return ch;
    const blank = { kind: 'note', data: '' };
    const own = ch.pages.map((ops) => ({ kind: 'text', data: { ops, title: b.short || b.title, who: b.who } }));
    let sides, nums;
    if (c === 0) { sides = [{ kind: 'title', data: b }, { kind: 'note', data: 'Set from our hosted edition. For plain reading, use the book icon above.' }, ...own]; nums = sides.map((x, k) => (k >= 2 ? k - 1 : -1)); }
    else { const pv = await contentsOf(b, c - 1); const t0 = pv.maxCur - 2; const first = pv.lastNum + 1; sides = [0, 1, 2].map((j) => pv.sides[t0 + j] || blank).concat(own); nums = [0, 1, 2].map((j) => (pv.nums[t0 + j] === undefined ? -1 : pv.nums[t0 + j])).concat(own.map((_, j) => first + j)); }
    if (sides.length % 2) { sides.push(blank); nums.push(-1); }
    const lastReal = nums.reduce((m, v, k) => (v > 0 ? k : m), 0);
    ch.sides = sides; ch.nums = nums; ch.maxCur = lastReal + (lastReal % 2); ch.lastNum = nums[lastReal] + (lastReal % 2); ch.more = ch.next !== null && ch.next !== undefined;
    return ch;
  }
  // endpapers: combed marbling in oxblood and ivory, a pen-line of gilt, and a turn-in of the book's own cloth round the edge
  function marbled(lc) {
    const w = 384, h = 576; const [sc, sx] = mk(w, h); const im = sx.createImageData(w, h); const d = im.data; const ph = rnd() * 6, sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    const fb = (u, v, k) => Math.sin(u * 5.3 + v * 2.1 + k) * .5 + Math.sin(u * 11.7 - v * 7.9 + k * 1.7) * .27 + Math.sin(u * 23.1 + v * 19.3 - k * 2.3) * .13 + Math.sin(u * 41 - v * 37 + k) * .06;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = x / w, v = y / h; const wu = u + .1 * fb(u, v, ph), wv = v + .1 * fb(v + 3.1, u, ph + 1); const w2u = wu + .05 * fb(wv, wu, ph + 2), w2v = wv + .05 * fb(wu + 1.3, wv, ph + 3);
      const a = Math.abs(Math.sin((w2v * 2.1 + w2u * .9) * 95)), b = Math.abs(Math.sin((w2u * 1.7 - w2v * .8) * 150 + 2 * fb(w2u, w2v, ph + 4)));
      const iv = Math.pow(1 - a, 9) * .55, gd = Math.pow(1 - b, 13) * .42; const tone = .5 + .5 * fb(w2u * 2, w2v * 2, ph + 5); const n = (rnd() - .5) * 8;
      let r = 66 + 12 * tone, g = 14 + 5 * tone, bl = 24 + 6 * tone; r += (226 - r) * iv; g += (214 - g) * iv; bl += (188 - bl) * iv; r += (190 - r) * gd; g += (148 - g) * gd; bl += (70 - bl) * gd;
      const o = (y * w + x) * 4; d[o] = r + n; d[o + 1] = g + n; d[o + 2] = bl + n; d[o + 3] = 255;
    }
    sx.putImageData(im, 0, 0); const [c, x] = mk(512, 768); x.imageSmoothingEnabled = true; x.drawImage(sc, 0, 0, 512, 768);
    const col = '#' + new THREE.Color(lc).getHexString(); x.fillStyle = col; const e = 34; x.fillRect(0, 0, 512, e); x.fillRect(0, 768 - e, 512, e); x.fillRect(0, 0, e, 768); x.fillRect(512 - e, 0, e, 768);
    x.strokeStyle = '#c9a24b'; x.lineWidth = 2; x.strokeRect(e - 5, e - 5, 512 - 2 * e + 10, 768 - 2 * e + 10);
    return tex(c);
  }
  async function buildReader(i, c = 0) {
    const b = BOOKS[i]; const o = books[i]; const ch = await contentsOf(b, c); const contents = ch.sides; const nums = ch.nums; const N = contents.length / 2;
    const canv = contents.map((c, k) => pageCanvas(c.kind, nums[k], null, c.data, k));
    // second pass: let each side show the other faintly through the paper
    const tex2 = contents.map((c, k) => { const side = k % 2 ? k - 1 : k + 1; const cv = pageCanvas(c.kind, nums[k], canv[side], c.data, k); if (k % 2) { const [, x] = [0, cv.getContext('2d')]; const g = x.createLinearGradient(550, 0, 640, 0); g.addColorStop(0, 'rgba(70,45,20,0)'); g.addColorStop(1, 'rgba(70,45,20,.3)'); x.fillStyle = g; x.fillRect(550, 0, 90, 960); } return tex(cv); });
    const group = new THREE.Group(); reader.add(group);
    const leather = new THREE.MeshStandardMaterial({ color: new THREE.Color(b.lc), map: weaveColor, bumpMap: weave, bumpScale: 1.4, roughness: .8 });
    const [coverTex, coverORM] = coverMaps((await loadImg(b)) || blankCover(b));
    const coverMat = new THREE.MeshPhysicalMaterial({ map: coverTex, roughnessMap: coverORM, metalnessMap: coverORM, metalness: 1, roughness: 1, clearcoat: .25, clearcoatRoughness: .45 });
    const endTex = marbled(b.lc);
    const endMat = new THREE.MeshStandardMaterial({ map: endTex, roughness: .85 });
    // case: back board (right) and the cover board (hinged)
    const backBoard = new THREE.Mesh(new THREE.BoxGeometry(PW + .05, .03, PH + .05), [leather, leather, endMat, leather, leather, leather]); backBoard.position.set(PW / 2 + .015, -.07, 0); backBoard.receiveShadow = backBoard.castShadow = true; group.add(backBoard);
    const spineStrip = new THREE.Mesh(new THREE.BoxGeometry(.05, .03, PH + .05), leather); spineStrip.position.set(0, -.085, 0); group.add(spineStrip);
    const pivot = new THREE.Group(); group.add(pivot);
    const board = new THREE.Mesh(new THREE.BoxGeometry(PW + .05, .03, PH + .05), [leather, leather, coverMat, endMat, leather, leather]); board.position.set(PW / 2 + .015, -.01, 0); board.castShadow = board.receiveShadow = true; pivot.add(board);
    const edgeMat = [new THREE.MeshStandardMaterial({ map: stripV, roughness: .95 }), new THREE.MeshStandardMaterial({ map: stripV, roughness: .95 }), new THREE.MeshStandardMaterial({ color: 0xf2e9d4 }), new THREE.MeshStandardMaterial({ color: 0xcfc3a8 }), new THREE.MeshStandardMaterial({ map: stripH, roughness: .95 }), new THREE.MeshStandardMaterial({ map: stripH, roughness: .95 })];
    const blockR = new THREE.Mesh(new THREE.BoxGeometry(PW, 1, PH), edgeMat); blockR.receiveShadow = true; blockR.castShadow = true; group.add(blockR);
    const blockL = new THREE.Mesh(new THREE.BoxGeometry(PW, 1, PH), edgeMat); blockL.receiveShadow = true; blockL.castShadow = true; group.add(blockL);
    // leaves
    const idx = []; for (let j = 0; j < SEG; j++) { const a = j * 2, b2 = j * 2 + 1, c2 = (j + 1) * 2, d = (j + 1) * 2 + 1; idx.push(a, b2, c2, b2, d, c2); }
    const leaves = []; for (let k = 0; k < N; k++) {
      const geo = new THREE.BufferGeometry(); const pos = new Float32Array((SEG + 1) * 2 * 3), uv = new Float32Array((SEG + 1) * 2 * 2);
      for (let j = 0; j <= SEG; j++) { uv.set([j / SEG, 1, j / SEG, 0], j * 4); }
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
      const tf = tex2[2 * k]; const tb = tex2[2 * k + 1].clone(); tb.needsUpdate = true; tb.wrapS = THREE.RepeatWrapping; tb.repeat.x = -1; tb.offset.x = 1; tb.colorSpace = THREE.SRGBColorSpace;
      const mf = new THREE.MeshStandardMaterial({ map: tf, roughness: .95, emissive: 0x6a4a28, emissiveMap: tf, emissiveIntensity: 0 }); mf.shadowSide = THREE.DoubleSide; const mb = new THREE.MeshStandardMaterial({ map: tb, roughness: .95, side: THREE.BackSide, emissive: 0x6a4a28, emissiveMap: tb, emissiveIntensity: 0 });
      const f = new THREE.Mesh(geo, mf), bk = new THREE.Mesh(geo, mb); f.castShadow = true; f.receiveShadow = true; bk.receiveShadow = true; f.frustumCulled = bk.frustumCulled = false; group.add(f, bk);
      leaves.push({ k, geo, pos, theta: 0, target: 0, mf, mb, moving: false });
    }
    R = { i, b, c, maxCur: ch.maxCur, minCur: c > 0 ? 2 : 0, more: ch.more, nums, group, N, leaves, pivot, board, blockR, blockL, backBoard, theta: 0, thetaT: 0, cur: 0, total: contents.length, curSmooth: 0 };
    poseReader(true);
  }

  function poseLeaf(L, yR, yL) {
    // a page turned by rolling its free edge over a small cylinder: always a visible sheet, never rising far
    const th = L.theta, p = L.pos; const k = THREE.MathUtils.clamp(th / Math.PI, 0, 1); const base = THREE.MathUtils.lerp(yR, yL, k * k);
    const c = Math.max(PW * Math.cos(th), 0); const sn = Math.sin(th); const r = .075 * Math.pow(Math.max(sn, 0), .85) + .00008; const bow = Math.cos(th) * Math.cos(th);
    for (let j = 0; j <= SEG; j++) {
      const u = j / SEG, s = u * PW; let X, Y;
      if (s <= c) { X = s; Y = 0; } else { const d = s - c, a = d / r; if (a < Math.PI) { X = c + r * Math.sin(a); Y = r * (1 - Math.cos(a)); } else { X = c - (d - Math.PI * r); Y = 2 * r; } }
      Y += base + .022 * Math.pow(1 - u, 3) * bow;
      p[j * 6] = X; p[j * 6 + 1] = Y; p[j * 6 + 2] = -PH / 2; p[j * 6 + 3] = X; p[j * 6 + 4] = Y; p[j * 6 + 5] = PH / 2;
    }
    const mv = th > .02 && th < Math.PI - .02 && !(OP.on && th < 1); if (mv !== L.moving) { L.moving = mv; [L.mf, L.mb].forEach((m) => { m.transparent = mv; m.opacity = mv ? .9 : 1; m.emissiveIntensity = mv ? .22 : 0; m.needsUpdate = true; }); }
    L.geo.attributes.position.needsUpdate = true; L.geo.computeVertexNormals(); L.geo.computeBoundingSphere();
  }
  function poseReader(snap) {
    if (!R) return; const N = R.N; let sum = 0; R.leaves.forEach((L) => { sum += L.theta; }); const f = sum / (Math.PI * N);
    const tR = .006 + .074 * (1 - f), tL = .074 * f; const topR = -.055 + tR, topL = -.055 + tL;
    R.blockL.visible = R.theta > 2.3 && tL > .004; R.blockR.scale.y = tR; R.blockR.position.set(PW / 2, -.055 + tR / 2, 0); R.blockL.scale.y = tL; R.blockL.position.set(-PW / 2, -.055 + tL / 2, 0);
    R.leaves.forEach((L) => { poseLeaf(L, topR + .0006 * (N - L.k), topL + .0006 * (L.k + 1)); });
    const kb = THREE.MathUtils.clamp(R.theta / Math.PI, 0, 1); R.pivot.position.y = THREE.MathUtils.lerp(.05, -.08, kb); R.pivot.rotation.z = R.theta;
    // keep the open cover flat on the left: its inside face sits at the base of the left block
    void snap;
  }

  // ---- state
  let sel = 0, mode = 'shelf', light = 'day', lightK = { v: 0 }, fadeBusy = false;
  const titles = $('#titles'); const tis = BOOKS.map((b) => { const d = document.createElement('div'); d.className = 'ti'; d.innerHTML = '<h2></h2><p></p>'; d.querySelector('h2').textContent = b.title; d.querySelector('p').textContent = b.sub && b.sub !== b.who ? b.who + ' \u00b7 ' + b.sub : b.who; titles.append(d); return d; });
  const listmenu = $('#listmenu'); { const my = document.createElement('div'); my.id = 'mymenu'; my.hidden = true; listmenu.append(my); } BOOKS.forEach((b, i) => { const bt = document.createElement('button'); bt.type = 'button'; bt.setAttribute('role', 'menuitem'); bt.textContent = b.title; bt.addEventListener('click', () => { go(i); toggleMenu(listmenu, $('#listbtn'), false); }); listmenu.append(bt); });
  function placeTitles() { const step = Math.min(innerWidth * .62, 860); tis.forEach((d, i) => { const dx = (i - sel) * step; d.style.transform = 'translateX(calc(-50% + ' + dx + 'px))'; d.classList.toggle('cur', i === sel); d.classList.toggle('side', Math.abs(i - sel) === 1); d.style.display = Math.abs(i - sel) > 2 ? 'none' : ''; }); }
  function toggleMenu(m, btn, on) { const open = on === undefined ? m.hidden : on; m.hidden = !open; btn.setAttribute('aria-expanded', String(open)); }
  $('#lampbtn').addEventListener('click', () => { toggleMenu($('#lightmenu'), $('#lampbtn')); toggleMenu(listmenu, $('#listbtn'), false); });
  $('#listbtn').addEventListener('click', () => { toggleMenu(listmenu, $('#listbtn')); toggleMenu($('#lightmenu'), $('#lampbtn'), false); });
  document.querySelectorAll('[data-light]').forEach((bt) => bt.addEventListener('click', () => { setLight(bt.dataset.light); toggleMenu($('#lightmenu'), $('#lampbtn'), false); }));

  const LIGHTS = {
    day: { bg: 0xe8e4db, sun: 2.4, sunC: 0xfff3e0, hemi: .8, env: 1.1, expo: 1, shadow: .2, candle: 0 },
    lamp: { bg: 0xd8c4a2, sun: 1.9, sunC: 0xffd8a0, hemi: .7, env: .55, expo: 1, shadow: .3, candle: 0 },
    candle: { bg: 0x110809, sun: 0, sunC: 0xffffff, hemi: .42, env: .2, expo: 1.32, shadow: 0, candle: 1 },
  };
  function setLight(m) {
    light = m; body.classList.remove('m-day', 'm-lamp', 'm-candle'); body.classList.add('m-' + m);
    document.querySelectorAll('[data-light]').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.light === m)));
    const L = LIGHTS[m]; scene.background.set(L.bg); scene.fog.color.set(L.bg); floorBasic.color.set(L.bg);
    candle.visible = !!L.candle; floor.material = L.candle ? floorLit : floorBasic; groundShadow.visible = !L.candle; groundShadow.material.opacity = L.shadow;
    sun.intensity = L.sun; sun.color.set(L.sunC); hemi.color.set(L.candle ? 0x6b3d1c : 0xfffaf0); hemi.groundColor.set(L.candle ? 0x120806 : 0xcfc6b8); hemi.intensity = L.hemi; scene.environmentIntensity = L.env; renderer.toneMappingExposure = L.expo; key.intensity = L.candle ? 16 : 0; key.castShadow = !!L.candle && !lowPower;
    if (L.candle) { candle.position.set(glowX(), 0, 1.4); key.position.set(candle.position.x, .78, candle.position.z); }
    try { localStorage.setItem('bc-shelf-light', m); } catch (e) { /* private mode */ }
    if (snap()) render();
  }
  const snap = () => (manual && !smooth) || reduce; let smooth = false;

  function go(i, fromUser) { if (mode !== 'shelf' || i < 0 || i >= BOOKS.length) return; sel = i; placeTitles(); stream(); hintFor(i); $('#credit').textContent = BOOKS[i].art ? 'Cover: ' + BOOKS[i].art + '.' : ''; if (snap()) { settle(); } void fromUser; }
  const bookW = BOOKS.map((b) => b.t);

  function layoutTarget(o) {
    const s = sel, i = o.i, Ts = books[s].T;
    if (i === s) return { x: 0, y: o.H / 2, z: .85, ry: -.0, rz: 0 };
    const dir = i < s ? -1 : 1; let x = .5 + .04; const lo = Math.min(i, s) + 1, hi = Math.max(i, s) - 1; for (let j = lo; j <= hi; j++) x += books[j].T + ST; x += o.T / 2;
    return { x: dir * x, y: o.H / 2, z: -.55, ry: Math.PI / 2, rz: lean(i) * (Math.abs(i - s) === 1 ? 0 : 1) * dir };
  }
  let time = 0; const cam = { x: 0, d: 6 };
  const kk = (r, dt) => (snap() ? 1 : 1 - Math.exp(-r * dt));
  function fit() {
    const w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h;
    const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)); const ext = w / h < .8 ? 1.75 : w / h < 1.3 ? 3.1 : 3.6; const dW = (ext / 2) / (tan * camera.aspect); const dH = (2.75 / 2) / tan; cam.dShelf = Math.min(Math.max(dW, 3.4), Math.max(dH, 3.4) + (w / h < .8 ? 2 : 0)); cam.dShelf = Math.max(dW, dH); cam.dShelf = Math.min(cam.dShelf, 11);
    cam.dRead = Math.max(((2 * PW * 1.1) / 2) / (tan * camera.aspect), ((PH * 1.12) / 2) / tan); cam.dReadSingle = Math.max((PW * 1.14 / 2) / (tan * camera.aspect), ((PH * 1.12) / 2) / tan);
    camera.updateProjectionMatrix(); placeTitles();
  }
  const camState = { x: 0, y: .86, z: 6, lx: 0, ly: .72, lz: 0, up: 0 };
  function update(dt) {
    time += dt;
    const a = kk(4.6, dt);
    books.forEach((o) => { if (!o.built) return; const t = layoutTarget(o); if (!o.placed) { o.x = t.x; o.y = t.y; o.z = t.z; o.ry = t.ry; o.rz = t.rz; o.placed = true; } const rr = kk(i2r(o), dt); o.x += (t.x - o.x) * a; o.y += (t.y - o.y) * a; o.z += (t.z - o.z) * a; o.ry += (t.ry - o.ry) * rr; o.rz += (t.rz - o.rz) * a; o.holder.position.set(o.x, o.y, o.z); o.holder.rotation.set(0, o.ry, o.rz); });
    // camera
    if (OP.on) stepOP(dt);
    else if (mode === 'shelf') { const tx = 0, ty = 1.0, tz = cam.dShelf; camState.x += (tx - camState.x) * a; camState.y += (ty - camState.y) * a; camState.z += (tz - camState.z) * a; camState.lx = camState.x; camState.ly = camera.aspect < .8 ? .55 : .98; camState.lz = 0; camState.up = 0; const px = reduce ? 0 : pointer.x * .12; camera.up.set(0, 1, 0); camera.position.set(camState.x + px, camState.y + 0.1, camState.z); camera.lookAt(camState.lx, camState.ly, camState.lz); }
    else { const portrait = camera.aspect < .8; const d = portrait ? cam.dReadSingle : cam.dRead; const kb0 = R ? THREE.MathUtils.clamp(R.theta / Math.PI, 0, 1) : 1; const cx = portrait ? (R && R.cur % 2 === 0 ? PW / 2 : -PW / 2) : PW / 2 * (1 - kb0); const b = kk(4, dt); camState.x += (cx - camState.x) * b; camState.y += (d - camState.y) * b; camState.z = 0; camera.up.set(0, 0, -1); camera.position.set(camState.x, camState.y, camState.y * .16); camera.lookAt(camState.x, 0, 0); }
    // reader animation
    if (R && !OP.on) { const b = kk(3.2, dt); R.theta += (R.thetaT - R.theta) * b; R.leaves.forEach((L) => { L.theta += (L.target - L.theta) * kk(4.2, dt); }); poseReader(); }
    // candle flicker and light
    if (candle.visible) { candleObj.update({ time, reading: mode === 'reader', aspect: camera.aspect }); if (mode !== 'reader') key.intensity *= 6; }
    sun.position.set(-2.2, 6.4, 3.0); const L0 = LIGHTS[light];
    const rl = OP.on ? OP.rl : mode === 'reader' ? 1 : 0; const lr = THREE.MathUtils.lerp; sun.position.set(lr(-2.2, -1.6, rl), lr(6.4, 4.4, rl), lr(3.0, 2.4, rl));
    if (!L0.candle) { sun.intensity = L0.sun * lr(1, .26, rl); hemi.intensity = L0.hemi * lr(1, .36, rl); scene.environmentIntensity = L0.env * lr(1, .25, rl); }
  }
  const i2r = (o) => (o.i === sel ? 3.4 : 5);


  // ---- opening and closing: one continuous movement of the same book.
  // The reading book starts exactly where the shelf book stands (face out, spine left), lies down under the rising camera,
  // then its cover lifts from the right edge and turns on the spine. Everything is a pure function of progress u (0 shelf, 1 open),
  // so closing is the same movement run backwards.
  const OP = { on: false, dir: 1, t: 0, dur: 2, f: 0, rl: 0, skip: false };
  const cl = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp; const seg = (u, a, b) => cl((u - a) / (b - a), 0, 1);
  const eIO = (x) => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const PHI_F = Math.atan(.16), PHI_M = .52, CX = .49, CY = -.0325, TH = .155; // reading tilt, mid tilt, closed-book centre and thickness in the reader's own units
  const tmpV = new THREE.Vector3(), upV = new THREE.Vector3();
  const fadeQ = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, fog: false, toneMapped: false })); fadeQ.visible = false; fadeQ.renderOrder = 3; fadeQ.frustumCulled = false; scene.add(fadeQ);
  function poseBook(k) {
    const o = books[R.i], sx = 1 / (PW + .05), sy = o.T / TH, sz = o.H / (PH + .05), g = R.group;
    g.rotation.set(lerp(Math.PI / 2, 0, k), 0, 0); g.scale.set(lerp(sx, 1, k), lerp(sy, 1, k), lerp(sz, 1, k));
    g.position.set(lerp(-CX * sx, 0, k), lerp(o.H / 2, 0, k) + .45 * Math.sin(Math.PI * k), lerp(.85 - CY * sy, 0, k));
  }
  function opApply(u) {
    const portrait = camera.aspect < .8, d = portrait ? cam.dReadSingle : cam.dRead, f = OP.f, N = R.N;
    const kf = eIO(seg(u, 0, .12)), kc = eIO(seg(u, .13, .46)), c = seg(u, .53, .9), kb = eIO(c);
    poseBook(kc); R.theta = Math.PI * kb; R.thetaT = Math.PI;
    R.leaves.forEach((L) => {
      let th = 0;
      if (L.k < f) th = Math.PI * eIO(seg(seg(u, .76, 1), (L.k / f) * .6, (L.k / f) * .6 + .4));          // a saved place: the pages already read fall to the left after the cover
      else if (f === 0 && L.k < 3) th = [.2, .12, .07][L.k] * Math.sin(Math.PI * seg(c, .08 + .05 * L.k, .95)); // the first leaves lift a little with the cover and settle after it
      L.theta = L.target = th;
    });
    poseReader();
    // camera: from the shelf view, around the book, to the reading view
    const ly0 = camera.aspect < .8 ? .55 : .98, rel0y = 1.1 - ly0, D0 = Math.hypot(rel0y, cam.dShelf), phi0 = Math.atan2(cam.dShelf, rel0y);
    const cx = portrait ? lerp(PW / 2 * (1 - kb), PW / 2, eIO(seg(kb, .6, 1))) : PW / 2 * (1 - kb);
    const Dh = d * (portrait ? 1.15 : 1.2), Dpk = portrait ? cam.dRead : d * 1.45; const Dc = kb < .5 ? lerp(Dh, Dpk, eIO(kb / .5)) : lerp(Dpk, d / Math.cos(PHI_F), eIO((kb - .5) / .5));
    const D = lerp(D0, Dc, kc), phi = lerp(lerp(phi0, PHI_M, kc), PHI_F, kb), tx = lerp(0, cx, kc), ty = lerp(ly0, 0, kc);
    camera.position.set(tx, ty + D * Math.cos(phi), D * Math.sin(phi)); upV.set(0, Math.sin(phi), -Math.cos(phi)); camera.up.copy(upV); camera.lookAt(tx, ty, 0);
    // the shelf fades where it stands: a room-coloured sheet, just behind the book, grows opaque; the heading fades out first (CSS)
    tmpV.set(CX, CY, 0); R.group.localToWorld(tmpV); const dist = camera.position.distanceTo(tmpV), dp = dist + .4, fh = 2 * dp * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    camera.getWorldDirection(upV); fadeQ.position.copy(camera.position).addScaledVector(upV, dp); fadeQ.quaternion.copy(camera.quaternion); fadeQ.scale.set(fh * camera.aspect * 1.3, fh * 1.3, 1);
    fadeQ.material.color.copy(scene.background); fadeQ.material.opacity = kf; fadeQ.visible = kf > .002 && kf < .999;
    shelfGroup.visible = kf < .999; floor.visible = kf < .5; groundShadow.visible = kf < .5 && !LIGHTS[light].candle; groundShadow.material.opacity = LIGHTS[light].shadow * (1 - kf); OP.rl = kc;
    if (candle.visible) { candle.position.set(lerp(glowX(), 2.2, kc), 0, lerp(1.4, 1.0, kc)); key.position.set(candle.position.x, .78, candle.position.z); }
    if (u > .5 && OP.dir > 0) body.classList.add('reading'); if (u < .5 && OP.dir < 0) body.classList.remove('reading');
  }
  function stepOP(dt) {
    if (OP.skip) OP.t = OP.dir > 0 ? OP.dur : 0; else OP.t = cl(OP.t + OP.dir * dt, 0, OP.dur);
    opApply(OP.t / OP.dur);
    if (OP.dir > 0 ? OP.t >= OP.dur : OP.t <= 0) opFinish();
  }
  function opFinish() {
    OP.on = false; OP.skip = false; const o = books[R.i]; o.holder.visible = o.built;
    if (OP.dir > 0) {
      body.classList.remove('opening'); body.classList.add('reading'); fadeQ.visible = false; shelfGroup.visible = false; floor.visible = false; groundShadow.visible = false; scene.fog.near = 30; scene.fog.far = 60; camState.x = camera.aspect < .8 ? PW / 2 : 0; camState.y = camera.aspect < .8 ? cam.dReadSingle : cam.dRead; camState.z = 0;
      candle.position.set(2.2, 0, 1.0); R.theta = R.thetaT = Math.PI; fadeBusy = false; updatePager();
    } else {
      $('#tocmenu').hidden = true; reader.remove(R.group); disposeGroup(R.group); R = null; mode = 'shelf'; body.classList.remove('reading', 'opening'); fadeQ.visible = false; shelfGroup.visible = true; groundShadow.material.opacity = LIGHTS[light].shadow; reader.visible = false; scene.fog.near = 9; scene.fog.far = 26; refloor();
      canvas.style.touchAction = ''; camera.up.set(0, 1, 0); camState.x = 0; camState.y = 1.0; camState.z = cam.dShelf; fadeBusy = false; if (candle.visible) { candle.position.set(glowX(), 0, 1.4); key.position.set(candle.position.x, .78, candle.position.z); }
    }
  }

  // ---- reader control
  async function openReader() {
    if (mode !== 'shelf' || fadeBusy) return; fadeBusy = true; const i = sel; const spot = spotOf(BOOKS[i].id);
    if (!snap()) {
      body.classList.add('opening'); await buildReader(i, spot ? spot.c : 0); const saved = spot && (spot.c > 0 || spot.cur > 1);
      mode = 'reader'; reader.visible = true; $('#fullbtn').href = BOOKS[i].read; canvas.style.touchAction = camera.aspect >= .8 ? 'none' : 'pan-y';
      R.cur = saved ? Math.max(R.minCur, Math.min(spot.cur, R.maxCur)) : 0; const f = Math.floor((R.cur + 1) / 2); R.theta = 0; R.thetaT = Math.PI;
      books[i].holder.visible = false; Object.assign(OP, { on: true, dir: 1, t: 0, dur: saved ? 2.9 : 2.4, f: saved ? f : 0, skip: false, rl: 0 }); opApply(0); return;
    }
    canvas.classList.add('fade'); if (reduce) await new Promise((r) => setTimeout(r, 330));
    await buildReader(i, spot ? spot.c : 0); mode = 'reader'; body.classList.add('reading'); shelfGroup.visible = false; reader.visible = true; candle.position.set(2.2, 0, 1.0);
    floor.visible = false; groundShadow.visible = false; scene.fog.near = 30; scene.fog.far = 60; refloor();
    $('#fullbtn').href = BOOKS[i].read; R.cur = 0; R.thetaT = 0; R.theta = 0; poseReader(); camState.x = 0; camState.y = camera.aspect < .8 ? cam.dReadSingle : cam.dRead; if (snap()) { settle(); }
    canvas.style.touchAction = camera.aspect >= .8 ? 'none' : 'pan-y'; canvas.classList.remove('fade'); fadeBusy = false; updatePager();
    if (spot && (spot.c > 0 || spot.cur > 1)) { R.theta = R.thetaT = Math.PI; R.cur = Math.max(R.minCur, Math.min(spot.cur, R.maxCur)); R.leaves.forEach((L) => { L.theta = L.target = L.k < Math.floor((R.cur + 1) / 2) ? Math.PI : 0; }); poseReader(); updatePager(); if (snap()) settle(); } else
    setTimeout(() => { if (R && R.i === i) { R.thetaT = Math.PI; if (snap()) settle(); } }, snap() ? 0 : 450);
  }
  function refloor() { const L = LIGHTS[light]; floor.visible = mode === 'shelf'; groundShadow.visible = mode === 'shelf' && !L.candle; }
  function closeReader() {
    if (OP.on) { OP.skip = true; return; } if (mode !== 'reader' || fadeBusy) return; fadeBusy = true;
    if (!snap()) { // the same movement, run backwards: pages close, the cover comes down, the book goes back to its place
      $('#tocmenu').hidden = true; OP.f = flippedCount(); R.cur = Math.max(R.minCur, R.cur); body.classList.add('opening'); body.classList.remove('reading');
      shelfGroup.visible = true; books[R.i].holder.visible = false; Object.assign(OP, { on: true, dir: -1, t: OP.f > 0 ? 2.9 : 2.4, dur: OP.f > 0 ? 2.9 : 2.4, skip: false }); return;
    }
    canvas.classList.add('fade');
    const done = () => { $('#tocmenu').hidden = true; reader.remove(R.group); disposeGroup(R.group); R = null; mode = 'shelf'; body.classList.remove('reading'); shelfGroup.visible = true; reader.visible = false; scene.fog.near = 9; scene.fog.far = 26; refloor(); canvas.style.touchAction = ''; camera.up.set(0, 1, 0); camState.x = 0; camState.y = 1.0; camState.z = cam.dShelf; canvas.classList.remove('fade'); fadeBusy = false; if (snap()) settle(); };
    if (snap() && !reduce) done(); else setTimeout(done, 330);
  }
  function disposeGroup(g) { g.traverse((m) => { if (m.geometry) m.geometry.dispose(); if (m.material) [].concat(m.material).forEach((x) => { ['map', 'emissiveMap'].forEach((k) => { if (x[k] && !x[k].userData.shared) x[k].dispose(); }); x.dispose(); }); }); }
  async function switchChunk(c, atEnd) {
    if (!R || fadeBusy) return; fadeBusy = true; const i = R.i, old = R.group;
    await buildReader(i, c); reader.remove(old); disposeGroup(old);
    const fl = atEnd ? R.maxCur / 2 : 1; R.theta = R.thetaT = Math.PI; R.cur = atEnd ? R.maxCur : 2; R.leaves.forEach((L) => { L.theta = L.target = L.k < fl ? Math.PI : 0; });
    poseReader(); updatePager(); render(); fadeBusy = false; turn(atEnd ? -1 : 1);  // the new stretch opens on the spread just shown, then turns as any page does
  }
  async function gotoSpot(c, cur) {
    if (!R || fadeBusy || OP.on) return;
    if (c === R.c) { R.cur = Math.max(R.minCur, Math.min(cur, R.maxCur)); const f = Math.floor((R.cur + 1) / 2); R.leaves.forEach((L) => { L.target = L.k < f ? Math.PI : 0; }); updatePager(); if (snap()) settle(); return; }
    fadeBusy = true; const i = R.i, old = R.group; canvas.classList.add('fade'); if (!snap()) await new Promise((r) => setTimeout(r, 330));
    await buildReader(i, c); reader.remove(old); disposeGroup(old);
    R.theta = R.thetaT = Math.PI; R.cur = Math.max(R.minCur, Math.min(cur, R.maxCur)); const f = Math.floor((R.cur + 1) / 2); R.leaves.forEach((L) => { L.theta = L.target = L.k < f ? Math.PI : 0; });
    poseReader(); updatePager(); if (snap()) settle(); canvas.classList.remove('fade'); fadeBusy = false;
  }
  async function gotoBlock(bi) {
    if (!R) return; const b = R.b; let c = 0; for (;;) { const ch = await chunkOf(b, c); if (ch.next === null || ch.next === undefined || bi < ch.next) break; c++; }
    const ch = await contentsOf(b, c); let p = 0; ch.starts.forEach((st, j) => { if (st.bi <= bi) p = j; });
    const idx = (c === 0 ? 2 : 3) + p; await gotoSpot(c, idx % 2 ? idx + 1 : idx);
  }
  async function fillToc() {
    const box = $('#tocmenu'); box.textContent = ''; await chunkOf(R.b, 0); const bc = bookCache.get(R.b.id);
    if (!bc.heads.length) { const d = document.createElement('div'); d.className = 'mh'; d.textContent = 'This book has no chapter headings'; box.append(d); return; }
    bc.heads.forEach((h) => { const bt = document.createElement('button'); bt.type = 'button'; bt.setAttribute('role', 'menuitem'); bt.textContent = h.label; bt.addEventListener('click', () => { box.hidden = true; $('#tocbtn').setAttribute('aria-expanded', 'false'); gotoBlock(h.bi); }); box.append(bt); });
  }
  $('#tocbtn').addEventListener('click', async () => { const box = $('#tocmenu'); const open = box.hidden; box.hidden = !open; $('#tocbtn').setAttribute('aria-expanded', String(open)); toggleMenu($('#lightmenu'), $('#lampbtn'), false); if (open && R) await fillToc(); });
  function turn(dir) {
    if (!R || OP.on) return; const portrait = camera.aspect < .8; const step = portrait ? 1 : 2; let n = R.cur + dir * step;
    if (R.thetaT < Math.PI * .5) { if (dir > 0) { R.thetaT = Math.PI; if (snap()) settle(); } return; }
    if (dir > 0 && R.more && R.cur >= R.maxCur) { switchChunk(R.c + 1, false); return; }
    if (dir < 0 && R.c > 0 && R.cur <= R.minCur) { switchChunk(R.c - 1, true); return; }
    n = Math.max(R.minCur, Math.min(R.maxCur, n)); if (!portrait && n % 2) n -= 1; R.cur = n; const flipped = Math.floor((n + 1) / 2); R.leaves.forEach((L) => { L.target = L.k < flipped ? Math.PI : 0; }); updatePager(); if (snap()) settle();
  }
  const flippedCount = () => (R ? Math.floor((R.cur + 1) / 2) : 0);
  function setFlipped(n) { if (!R) return; n = Math.max(R.minCur / 2, Math.min(R.maxCur / 2, n)); R.cur = n * 2; R.leaves.forEach((L) => { L.target = L.k < n ? Math.PI : 0; }); updatePager(); if (snap()) settle(); }
  const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hitP = new THREE.Vector3();
  function pageX(e) { const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, camera); return ray.ray.intersectPlane(plane, hitP) ? hitP.x : 0; }
  let drag = null;
  function dragStart(e) { // grab a corner of a page and pull it across (two-page view only)
    if (mode !== 'reader' || !R || OP.on || camera.aspect < .8 || R.thetaT < Math.PI * .5) return; const x = pageX(e); const n = flippedCount();
    if (x > PW * .35 && x < PW * 1.05 && n * 2 < R.maxCur) drag = { leaf: R.leaves[n], side: 1, n, moved: false, x0: e.clientX }; else if (x < -PW * .35 && x > -PW * 1.05 && n * 2 > R.minCur) drag = { leaf: R.leaves[n - 1], side: -1, n, moved: false, x0: e.clientX };
  }
  function dragMove(e) { if (!drag) return; if (Math.abs(e.clientX - drag.x0) > 6) drag.moved = true; if (!drag.moved) return; const x = pageX(e); const th = Math.acos(THREE.MathUtils.clamp(x / PW, -1, 1)); drag.leaf.theta = drag.leaf.target = th; drag.last = x; if (snap()) { poseReader(); render(); } }
  function dragEnd() { const d = drag; drag = null; if (!d || !d.moved) return false; const x = d.last === undefined ? 0 : d.last; const done = d.side > 0 ? x < PW * .25 : x > -PW * .25; setFlipped(d.side > 0 ? d.n + (done ? 1 : 0) : d.n - (done ? 1 : 0)); return true; }
  function updatePager() {
    if (!R) return; const p = $('#pager'); const portrait = camera.aspect < .8; const lbl = (k) => (k >= 0 && k < R.nums.length && R.nums[k] > 0 ? R.nums[k] : 0);
    const l = lbl(R.cur - 1), r = lbl(R.cur); const n = portrait ? (R.cur % 2 ? l : r) : 0;
    p.textContent = R.c === 0 && R.cur <= 1 ? BOOKS[R.i].title : portrait ? (n ? 'Page ' + n : BOOKS[R.i].title) : (l && r ? 'Pages ' + l + '\u2013' + r : 'Page ' + (l || r || ''));
    R.shown = Math.max(l, r); saveSpot(); if (R.more && R.cur >= R.maxCur - 6) contentsOf(R.b, R.c + 1).catch(() => {});
  }
  // ---- My Shelf: what this reader has open and where, kept only on this device (localStorage), never sent anywhere
  const MY = 'bc-myshelf-v1';
  const myRead = () => { try { const d = JSON.parse(localStorage.getItem(MY) || '{}'); return d && d.books ? d : { books: {} }; } catch (e) { return { books: {} }; } };
  const myWrite = (d) => { try { localStorage.setItem(MY, JSON.stringify(d)); } catch (e) { /* private mode or full: reading still works */ } };
  const spotOf = (id) => myRead().books[id] || null;
  function saveSpot() {
    if (!R || (R.c === 0 && R.cur <= 1)) return; const d = myRead(); d.books[R.b.id] = { c: R.c, cur: R.cur, p: R.shown || 0, t: Date.now() }; d.last = R.b.id;
    const ids = Object.keys(d.books).sort((a, b2) => d.books[b2].t - d.books[a].t); ids.slice(40).forEach((k) => { delete d.books[k]; }); myWrite(d); refreshMy();
  }
  function forgetMy() { try { localStorage.removeItem(MY); } catch (e) { /* ignore */ } refreshMy(); }
  function refreshMy() {
    const d = myRead(); const ids = Object.keys(d.books).sort((a, b2) => d.books[b2].t - d.books[a].t).slice(0, 5); const box = $('#mymenu'); if (!box) return; box.textContent = '';
    if (!ids.length) { box.hidden = true; return; } box.hidden = false;
    const h = document.createElement('div'); h.className = 'mh'; h.textContent = 'Continue reading'; box.append(h);
    ids.forEach((id) => { const i = BOOKS.findIndex((x) => x.id === id); if (i < 0) return; const bt = document.createElement('button'); bt.type = 'button'; bt.setAttribute('role', 'menuitem'); bt.textContent = BOOKS[i].title + (d.books[id].p ? ' \u00b7 page ' + d.books[id].p : ''); bt.addEventListener('click', () => { toggleMenu(listmenu, $('#listbtn'), false); go(i); setTimeout(() => openReader(), snap() ? 0 : 450); }); box.append(bt); });
    const f = document.createElement('button'); f.type = 'button'; f.className = 'forget'; f.textContent = 'Forget my shelf on this device'; f.addEventListener('click', forgetMy); box.append(f);
    if (mode === 'shelf') hintFor(sel);
  }
  function hintFor(i) { const sp = spotOf(BOOKS[i].id); $('#hint').textContent = sp ? 'Tap to continue at page ' + (sp.p || 1) : 'Tap the book to open it'; }
  function settle() { for (let i = 0; i < 4; i++) update(1); render(); }
  function render() { renderer.render(scene, camera); }

  // ---- input
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); const pointer = { x: 0, y: 0 }; let down = null; let wheelAcc = 0, wheelT = 0;
  const bookOf = (m) => { while (m && m.userData.book === undefined) m = m.parent; return m ? m.userData.book : -1; };
  function pick(ev) { const r = canvas.getBoundingClientRect(); ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, camera); const h = ray.intersectObjects(meshes, false)[0]; return h ? bookOf(h.object) : -1; }
  canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; canvas.setPointerCapture(e.pointerId); dragStart(e); });
  canvas.addEventListener('pointermove', (e) => { pointer.x = (e.clientX / innerWidth) * 2 - 1; pointer.y = (e.clientY / innerHeight) * 2 - 1; dragMove(e); if (mode === 'shelf' && e.pointerType === 'mouse' && !down) { const h = pick(e); canvas.style.cursor = h >= 0 ? 'pointer' : 'default'; } });
  canvas.addEventListener('pointerup', (e) => {
    if (OP.on) { OP.skip = true; down = null; drag = null; return; } // a tap during the movement skips to its end
    if (dragEnd()) { down = null; return; } drag = null; const d = down; down = null; if (!d) return; const dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) { if (mode === 'shelf') go(sel + (dx < 0 ? 1 : -1)); else turn(dx < 0 ? 1 : -1); return; }
    if (Math.abs(dx) > 8 || Math.abs(dy) > 8) return;
    if (mode === 'shelf') { const h = pick(e); if (h === sel) openReader(); else if (h >= 0) go(h); }
    else { const r = canvas.getBoundingClientRect(); turn(e.clientX - r.left > r.width / 2 ? 1 : -1); }
  });
  canvas.addEventListener('wheel', (e) => { const v = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY; if (!v) return; e.preventDefault(); wheelAcc += v; const now = performance.now(); if (now - wheelT < 350) return; if (Math.abs(wheelAcc) > 30) { const dir = wheelAcc > 0 ? 1 : -1; wheelAcc = 0; wheelT = now; if (mode === 'shelf') go(sel + dir); else turn(dir); } }, { passive: false });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (!$('#lightmenu').hidden || !listmenu.hidden || !$('#tocmenu').hidden) { toggleMenu($('#lightmenu'), $('#lampbtn'), false); toggleMenu(listmenu, $('#listbtn'), false); $('#tocmenu').hidden = true; } else closeReader(); return; } if (e.target.closest && e.target.closest('.menu')) return; if (e.key === 'ArrowRight') { mode === 'shelf' ? go(sel + 1) : turn(1); e.preventDefault(); } else if (e.key === 'ArrowLeft') { mode === 'shelf' ? go(sel - 1) : turn(-1); e.preventDefault(); } else if ((e.key === 'Enter' || e.key === ' ') && document.activeElement === canvas && mode === 'shelf') { openReader(); e.preventDefault(); } });
  $('#prev').addEventListener('click', () => go(sel - 1)); $('#next').addEventListener('click', () => (mode === 'shelf' ? go(sel + 1) : turn(1)));
  $('#closebtn').addEventListener('click', closeReader);

  // ---- go
  try { const m = localStorage.getItem('bc-shelf-light'); if (m && LIGHTS[m] && !q.get('light')) light = m; } catch (e) { /* ignore */ }
  if (q.get('light') && LIGHTS[q.get('light')]) light = q.get('light');
  fit(); new ResizeObserver(() => { fit(); if (manual) render(); }).observe(canvas); setLight(light);
  // start composed, with the neighbours already tucked
  { const bq = q.get('book'); const bi = /^\d+$/.test(bq || '') ? +bq : BOOKS.findIndex((x) => x.id === bq); const li = q.has('book') ? -1 : BOOKS.findIndex((x) => x.id === myRead().last); sel = Math.min(BOOKS.length - 1, Math.max(0, bi >= 0 ? bi : li >= 0 ? li : Math.max(0, BOOKS.findIndex((x) => x.id === 'peter-1-douay-rheims')))); } await streamNow(); books.forEach((o) => { if (!o.built) return; const t = layoutTarget(o); o.x = t.x; o.y = t.y; o.z = t.z; o.ry = t.ry; o.rz = t.rz; o.placed = true; }); camState.z = cam.dShelf; placeTitles(); $('#credit').textContent = BOOKS[sel].art ? 'Cover: ' + BOOKS[sel].art + '.' : '';
  refreshMy(); hintFor(sel);
  const stats = { init: Math.round(performance.now() - t0), frames: 0, ms: 0 };
  window.__shelf = { gotoBlock, fillToc, trimFront, dropNotes, opening: async (i) => { const b = BOOKS[i]; await chunkOf(b, 0); const bc = bookCache.get(b.id); return bc.blocks.slice(0, 8).map((x) => x.type + ': ' + (x.text || (x.rows ? x.rows.join(' | ') : x.items ? x.items.map((q) => q.t).join(' ') : '')).slice(0, 110)); }, sheet: async (i) => { const b = BOOKS[i]; const text = await loadText(b); const ts = typeset(text, /^ebible-dra-/.test(b.ed)); const [c, x] = mk(Math.min(ts.pages.length, 7) * 330, Math.ceil(ts.pages.length / 7) * 490); x.fillStyle = '#888'; x.fillRect(0, 0, c.width, c.height); ts.pages.forEach((ops, k) => { x.drawImage(pageCanvas('text', k + 1, null, { ops, title: b.title, who: b.who }, k + 2), (k % 7) * 330, Math.floor(k / 7) * 490, 320, 480); }); return { url: c.toDataURL('image/jpeg', .8), over: ts.over, pages: ts.pages.length }; }, typeset, dragStart, dragMove, dragEnd, setFlipped, parseBlocks, loadText, smooth: (v) => { smooth = v; }, go, openReader, closeReader, turn, setLight, update, render, settle, stats, books, THREE, get R() { return R; }, get mode() { return mode; }, scene, camera, renderer };
  if (q.has('open')) { await openReader(); if (q.get('page')) { for (let i = 0; i < +q.get('page'); i++) { await new Promise((r) => setTimeout(r, 0)); turn(1); } } }
  if (manual) { settle(); return; }
  let last = performance.now(), run = true; document.addEventListener('visibilitychange', () => { run = !document.hidden; last = performance.now(); if (run) requestAnimationFrame(loop); });
  function loop(now) { if (!run) return; const dt = Math.min(.05, (now - last) / 1000); last = now; const s = performance.now(); update(dt); render(); stats.ms += performance.now() - s; stats.frames++; requestAnimationFrame(loop); }
  requestAnimationFrame(loop);
}
