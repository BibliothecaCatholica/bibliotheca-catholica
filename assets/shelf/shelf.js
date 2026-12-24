// My Shelf prototype v2: our own code on three.js (MIT). Not derived from any other shelf or reader.
// A bright quiet room, one book facing out at the centre with its neighbours tucked beside it,
// and a reader that opens the book from above with our own text on curved, turning pages.
import * as THREE from '/assets/shelf/three.module.min.js';

const BOOKS = [
  { id: 'jerome-isaiah-prologue', ed: 'cc-pl24-1845-isaiah-prologue-en', title: 'Commentary on Isaiah', sub: 'Prologue', spine: 'Isaiah', who: 'Saint Jerome', art: 'Saint Jerome, Jusepe de Ribera', t: .22, h: 1.52, lc: 0x5e2a2c },
  { id: 'ambrose-on-holy-virginity', ed: 'ia-onholyvirginity00ambr-nb3', title: 'On Holy Virginity', sub: '', spine: 'Holy Virginity', who: 'Saint Ambrose', art: 'Saint Ambrose, Francisco de Goya', t: .25, h: 1.46, lc: 0x34452f },
  { id: 'book-of-judges-douay-rheims', ed: 'ebible-dra-judges', title: 'The Book of Judges', sub: 'Douay-Rheims', spine: 'Judges', who: 'Douay-Rheims', art: 'Samson Captured by the Philistines, Guercino', t: .2, h: 1.5, lc: 0x4a3626 },
  { id: 'book-of-tobias-douay-rheims', ed: 'ebible-dra-tobias', title: 'The Book of Tobias', sub: 'Douay-Rheims', spine: 'Tobias', who: 'Douay-Rheims', art: 'Tobias Curing His Father\u2019s Blindness, Bernardo Strozzi', t: .18, h: 1.44, lc: 0x3a4654 },
  { id: 'fourth-book-of-kings-douay-rheims', ed: 'ebible-dra-kings-4', title: 'The Fourth Book of Kings', sub: 'Douay-Rheims', spine: 'Fourth Kings', who: 'Douay-Rheims', art: 'Elijah Taken Up in a Chariot of Fire, Giuseppe Angeli', t: .23, h: 1.49, lc: 0x5b3a34 },
  { id: 'book-of-wisdom-douay-rheims', ed: 'ebible-dra-wisdom', title: 'The Book of Wisdom', sub: 'Douay-Rheims', spine: 'Wisdom', who: 'Douay-Rheims', art: 'The Martyrdom of Saint Gennaro, Mattia Preti', t: .19, h: 1.47, lc: 0x6b5a3e },
  { id: 'ecclesiastes-douay-rheims', ed: 'ebible-dra-ecclesiastes', title: 'Ecclesiastes', sub: 'Douay-Rheims', spine: 'Ecclesiastes', who: 'Douay-Rheims', art: 'Saint Jerome, Hendrick ter Brugghen', t: .16, h: 1.43, lc: 0x2f3f38 },
  { id: 'prophecy-of-micheas-douay-rheims', ed: 'ebible-dra-micheas', title: 'The Prophecy of Micheas', sub: 'Douay-Rheims', spine: 'Micheas', who: 'Douay-Rheims', art: 'The Adoration of the Shepherds, Giovanni Girolamo Savoldo', t: .17, h: 1.46, lc: 0x4f3038 },
  { id: 'peter-1-douay-rheims', ed: 'ebible-dra-peter-1', title: 'First Epistle of St. Peter', sub: 'Douay-Rheims', spine: 'First Peter', who: 'Douay-Rheims', art: 'The Tears of Saint Peter, Jusepe de Ribera', t: .17, h: 1.5, lc: 0x6e4a2e },
  { id: 'peter-2-douay-rheims', ed: 'ebible-dra-peter-2', title: 'Second Epistle of St. Peter', sub: 'Douay-Rheims', spine: 'Second Peter', who: 'Douay-Rheims', art: 'Saint Peter Repentant, Georges de La Tour', t: .16, h: 1.48, lc: 0x2b2420 },
  { id: 'corinthians-1-douay-rheims', ed: 'ebible-dra-corinthians-1', title: 'First Epistle to the Corinthians', sub: 'Douay-Rheims', spine: 'First Corinthians', who: 'Douay-Rheims', art: 'The Resurrection, Cecco del Caravaggio', t: .24, h: 1.52, lc: 0x3c4a4c },
  { id: 'apocalypse-douay-rheims', ed: 'ebible-dra-apocalypse', title: 'The Apocalypse of St. John', sub: 'Douay-Rheims', spine: 'Apocalypse', who: 'Douay-Rheims', art: 'The Immaculate Conception, Guido Reni', t: .27, h: 1.53, lc: 0x41485a },
];
BOOKS.forEach((b) => { b.img = '/assets/shelf/covers/' + b.id + '.webp'; b.read = '/#/read/' + b.id + '/' + b.ed; });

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
  const im = new Image(); im.src = b.img; im.width = 640; im.height = 960; im.loading = 'lazy'; im.alt = 'Painted cover of ' + b.title;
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
  const imgs = await Promise.all(BOOKS.map((b) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = b.img; })));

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
  const floorLit = new THREE.MeshStandardMaterial({ color: 0x2a1512, roughness: .85 });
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
  const books = BOOKS.map((b, i) => {
    const color = new THREE.Color(b.lc);
    const [coverTex, coverORM] = coverMaps(imgs[i]); const [spineTex, spineORM] = spineMaps(b, color);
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
    const holder = new THREE.Group(); holder.add(g); shelfGroup.add(holder);
    const o = { b, i, holder, W, H, T, x: 0, y: H / 2, z: 0, ry: Math.PI / 2, rz: 0 };
    holder.traverse((m) => { m.userData.book = i; });
    return o;
  });
  const lean = (i) => (i % 5 === 3 ? -.05 : 0);

  // ---- candle: only in the candle light
  const candle = new THREE.Group(); candle.visible = false; scene.add(candle);
  const brass = new THREE.MeshStandardMaterial({ color: 0xc9a24b, roughness: .3, metalness: 1 });
  { const pts = [[0, 0], [.17, 0], [.18, .012], [.165, .03], [.1, .04], [.06, .06], [.04, .1], [.034, .16], [.05, .2], [.07, .215], [.06, .235], [.052, .24]].map(([r, y]) => new THREE.Vector2(r, y)); const holder = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), brass); holder.castShadow = false; candle.add(holder);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.085, .011, 10, 28), brass); ring.position.set(-.2, .09, 0); ring.rotation.y = 0; ring.rotation.x = 0; candle.add(ring); }
  const wax = new THREE.Mesh(new THREE.CylinderGeometry(.04, .044, .42, 28), new THREE.MeshStandardMaterial({ color: 0xf0dfb8, roughness: .5, emissive: 0x9a5f20, emissiveIntensity: .85 })); wax.position.y = .45; candle.add(wax);
  const flameGeo = (() => { const pts = []; for (let i = 0; i <= 14; i++) { const t = i / 14; const r = Math.sin(Math.PI * Math.pow(t, .62)) * .03 * (1 - .15 * t); pts.push(new THREE.Vector2(Math.max(r, 0), t * .13)); } return new THREE.LatheGeometry(pts, 18); })();
  const flameCols = (g, top, mid, base) => { const pos = g.attributes.position, cols = []; for (let i = 0; i < pos.count; i++) { const t = Math.min(Math.max(pos.getY(i) / .13, 0), 1); const c = t < .18 ? base.clone().lerp(mid, t / .18) : mid.clone().lerp(top, (t - .18) / .82); cols.push(c.r, c.g, c.b); } g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(cols), 3)); return g; };
  const flame = new THREE.Mesh(flameCols(flameGeo.clone(), new THREE.Color(2.2, .16, .01), new THREE.Color(2.2, .5, .04), new THREE.Color(.15, .3, 1.5)), new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: .82, toneMapped: false })); flame.position.y = .67; candle.add(flame);
  const core = new THREE.Mesh(flameCols(flameGeo.clone(), new THREE.Color(2.6, 1.5, .4), new THREE.Color(3, 2.4, 1.2), new THREE.Color(1.2, 1.4, 2.2)), new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: .95, toneMapped: false })); core.scale.set(.5, .6, .5); core.position.y = .672; candle.add(core);
  const wick = new THREE.Mesh(new THREE.CylinderGeometry(.0035, .004, .05, 8), new THREE.MeshStandardMaterial({ color: 0x120c0a, roughness: 1 })); wick.position.y = .675; candle.add(wick);
  { const rim = new THREE.Mesh(new THREE.TorusGeometry(.041, .009, 10, 28), new THREE.MeshStandardMaterial({ color: 0xf6e8c6, roughness: .5, emissive: 0xb87a2c, emissiveIntensity: .7 })); rim.rotation.x = Math.PI / 2; rim.position.y = .657; candle.add(rim);
    const topGlow = new THREE.Mesh(new THREE.CylinderGeometry(.0415, .043, .07, 28, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.25, .72, .28), transparent: true, opacity: .55, toneMapped: false })); topGlow.position.y = .62; candle.add(topGlow); }
  const gc = (() => { const [c, x] = mk(128, 128); const g = x.createRadialGradient(64, 64, 1, 64, 64, 64); g.addColorStop(0, 'rgba(255,170,70,.75)'); g.addColorStop(.35, 'rgba(255,120,30,.25)'); g.addColorStop(1, 'rgba(255,90,10,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: gc, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); glow.scale.set(1.6, 1.6, 1); glow.position.y = .74; candle.add(glow);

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
    const lines = raw.split('\n').map((s) => s.trim()).filter((s) => !/^\*{3}.*\*{3}$/.test(s));
    const blocks = []; let para = null; let body = false;
    const flush = () => { if (para) { blocks.push(para); para = null; } };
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
      if (!para) para = { type: 'prose', text: '' }; para.text += (para.text ? ' ' : '') + t; body = true;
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
  function typeset(raw, bible) {
    const blocks = parseBlocks(raw, bible); const pages = [[]]; let y = TS.top; const over = []; const lh = TS.lh;
    const put = (items, keep) => {
      if (keep && y > TS.top && y + items.reduce((t, q) => t + q.h, 0) + keep > TS.bottom + 1) { pages.push([]); y = TS.top; }
      for (let i = 0; i < items.length; i++) {
        const it = items[i]; let need = it.h;
        if (it.ops.length === 0 && y === TS.top) continue;
        if (i === 0 && items.length > 1 && it.ops.length) need = it.h + (it.dropNeed ? lh * 2 : items[1].h);
        if (i === items.length - 2 && items.length > 2) need = it.h + items[i + 1].h;
        if (i === items.length - 1 && keep) need += keep;
        if (y + need > TS.bottom + 1 && y > TS.top) { pages.push([]); y = TS.top; if (it.ops.length === 0) continue; }
        it.ops.forEach((o) => { pages[pages.length - 1].push({ ...o, y: y + o.y }); const r = o.x + mw(o.t, o.f, o.sp); if (r > TS.L + TS.W + 1.5 && !o.cap) over.push(o.t + ' ' + Math.round(r)); }); y += it.h;
      }
    };
    const space = (h) => ({ h, ops: [] });
    let dropNext = true;
    blocks.forEach((b, bi) => {
      if (pages.length > 15) return;
      if (b.type === 'head' || b.type === 'sub') {
        const big = b.big; const f = b.type === 'sub' ? font(500, 28, true) : font(600, big ? 40 : 27); const sp = b.type === 'sub' ? 0 : (big ? 1 : 2.6); const txt = b.type === 'head' && !big ? b.text.toUpperCase() : b.text;
        const ls = wrapCentered(txt, f, sp, TS.W); const items = [space(lh * (b.type === 'sub' ? .1 : .6))];
        ls.forEach((l) => items.push({ h: big ? lh * 1.35 : lh * 1.12, ops: [{ t: l, x: TS.L + (TS.W - mw(l, f, sp)) / 2, y: big ? 40 : 28, f, c: b.type === 'sub' ? '#6b4a2a' : '#2a1c16', sp }] }));
        if (big) items.push({ h: lh * .9, ops: [{ t: '\u2720', x: TS.L + TS.W / 2 - 9, y: 20, f: font(500, 24), c: '#8a1f2c', sp: 0 }] });
        items.push(space(lh * .7)); put(items, lh * 3); dropNext = true; return;
      }
      if (b.type === 'chapter') {
        const f1 = font(500, 18, false, FONT_T), f2 = font(600, 40), nm = b.name.toUpperCase(); const sp1 = 4;
        const items = [space(lh * .9), { h: lh * .8, ops: [{ t: nm, x: TS.L + (TS.W - mw(nm, f1, sp1)) / 2, y: 20, f: f1, c: '#6b4a2a', sp: sp1 }] }, { h: lh * 1.45, ops: [{ t: 'Chapter ' + (ROM[b.num] || b.num), x: TS.L + (TS.W - mw('Chapter ' + (ROM[b.num] || b.num), f2, 0.5)) / 2, y: 44, f: f2, c: '#2a1c16', sp: .5 }] }, { h: lh * .55, ops: [{ t: '\u2766', x: TS.L + TS.W / 2 - 7, y: 16, f: font(500, 20), c: '#8a1f2c', sp: 0 }] }, space(lh * .6)];
        put(items, lh * 3); dropNext = true; return;
      }
      // paragraph
      let drop = dropNext && /[A-Za-z\u00C0-\u024F]/.test((b.type === 'verses' ? b.items[0].t : b.text)[0] || ''); dropNext = false;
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
    });
    return { pages: pages.filter((p) => p.length).slice(0, 14), over };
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
      x.textAlign = 'center'; x.font = font(500, 19, false, FONT_T); x.letterSpacing = '4px'; x.fillStyle = '#7a6a58'; x.fillText(((k % 2 === 0) ? ctxData.title : ctxData.who).toUpperCase(), 320 + 2, 78); x.letterSpacing = '0px';
    }
    if (n >= 0) { x.textAlign = 'center'; x.font = font(400, 20, false, FONT_T); x.fillStyle = '#7a6a58'; x.fillText(String(n), 320, 916); }
    const gut = x.createLinearGradient(0, 0, 90, 0); gut.addColorStop(0, 'rgba(70,45,20,.34)'); gut.addColorStop(.3, 'rgba(70,45,20,.08)'); gut.addColorStop(1, 'rgba(70,45,20,0)');
    if (k === undefined || k % 2 === 0) { x.fillStyle = gut; x.fillRect(0, 0, 90, 960); }
    return c;
  }

  async function loadText(b) {
    try { const r = await fetch('/data/texts/' + b.ed + '.txt'); if (!r.ok) throw 0; const s = await r.text(); const i = s.indexOf('*** START OF THE HOSTED TEXT'); return (i >= 0 ? s.slice(s.indexOf('\n', i) + 1) : s).trim(); } catch (e) { return 'The text opens in the reading room.'; }
  }

  async function buildReader(i) {
    const b = BOOKS[i]; const o = books[i]; const text = await loadText(b);
    const isBible = /^ebible-dra-/.test(b.ed); const ts = typeset(text, isBible); if (ts.over.length) console.warn('overflow', b.id, ts.over); const tp = ts.pages;
    const contents = [{ kind: 'title', data: b }, { kind: 'note', data: 'Set from our hosted edition. Open the whole text with the book icon above.' }];
    tp.forEach((ops) => contents.push({ kind: 'text', data: { ops, title: b.title, who: b.who } }));
    if (contents.length % 2) contents.push({ kind: 'note', data: '' });
    const N = contents.length / 2; const nums = contents.map((_, k) => (k >= 2 ? k - 1 : -1));
    const canv = contents.map((c, k) => pageCanvas(c.kind, nums[k], null, c.data, k));
    // second pass: let each side show the other faintly through the paper
    const tex2 = contents.map((c, k) => { const side = k % 2 ? k - 1 : k + 1; const cv = pageCanvas(c.kind, nums[k], canv[side], c.data, k); if (k % 2) { const [, x] = [0, cv.getContext('2d')]; const g = x.createLinearGradient(550, 0, 640, 0); g.addColorStop(0, 'rgba(70,45,20,0)'); g.addColorStop(1, 'rgba(70,45,20,.3)'); x.fillStyle = g; x.fillRect(550, 0, 90, 960); } return tex(cv); });
    const group = new THREE.Group(); reader.add(group);
    const leather = new THREE.MeshStandardMaterial({ color: new THREE.Color(b.lc), map: weaveColor, bumpMap: weave, bumpScale: 1.4, roughness: .8 });
    const [coverTex, coverORM] = coverMaps(imgs[i]);
    const coverMat = new THREE.MeshPhysicalMaterial({ map: coverTex, roughnessMap: coverORM, metalnessMap: coverORM, metalness: 1, roughness: 1, clearcoat: .25, clearcoatRoughness: .45 });
    const endHex = '#' + new THREE.Color(b.lc).offsetHSL(0, -.04, .07).getHexString(); const endTex = (() => { const [c, x] = mk(320, 480); x.fillStyle = endHex; x.fillRect(0, 0, 320, 480); for (let k = 0; k < 900; k++) { x.fillStyle = 'rgba(' + (rnd() > .5 ? '40,5,12' : '170,70,80') + ',' + rnd() * .08 + ')'; x.fillRect(rnd() * 320, rnd() * 480, 3 + rnd() * 24, 1 + rnd() * 3); } x.strokeStyle = '#c9a24b'; x.lineWidth = 2; x.strokeRect(18, 18, 284, 444); x.lineWidth = 1; x.strokeRect(26, 26, 268, 428); return tex(c); })();
    const endMat = new THREE.MeshStandardMaterial({ map: endTex, roughness: .85 });
    // case: back board (right) and the cover board (hinged)
    const backBoard = new THREE.Mesh(new THREE.BoxGeometry(PW + .05, .02, PH + .05), [leather, leather, endMat, leather, leather, leather]); backBoard.position.set(PW / 2 + .015, -.07, 0); backBoard.receiveShadow = backBoard.castShadow = true; group.add(backBoard);
    const spineStrip = new THREE.Mesh(new THREE.BoxGeometry(.05, .03, PH + .05), leather); spineStrip.position.set(0, -.085, 0); group.add(spineStrip);
    const pivot = new THREE.Group(); group.add(pivot);
    const board = new THREE.Mesh(new THREE.BoxGeometry(PW + .05, .02, PH + .05), [leather, leather, coverMat, endMat, leather, leather]); board.position.set(PW / 2 + .015, -.01, 0); board.castShadow = board.receiveShadow = true; pivot.add(board);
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
    R = { i, b, group, N, leaves, pivot, board, blockR, blockL, backBoard, theta: 0, thetaT: 0, cur: 0, total: contents.length, curSmooth: 0 };
    poseReader(true);
  }

  function poseLeaf(L, yR, yL) {
    // a page turned by rolling its free edge over a small cylinder: always a visible sheet, never rising far
    const th = L.theta, p = L.pos; const k = THREE.MathUtils.clamp(th / Math.PI, 0, 1); const base = THREE.MathUtils.lerp(yR, yL, k);
    const c = Math.max(PW * Math.cos(th), 0); const sn = Math.sin(th); const r = .075 * Math.pow(Math.max(sn, 0), .85) + .00008; const bow = Math.cos(th) * Math.cos(th);
    for (let j = 0; j <= SEG; j++) {
      const u = j / SEG, s = u * PW; let X, Y;
      if (s <= c) { X = s; Y = 0; } else { const d = s - c, a = d / r; if (a < Math.PI) { X = c + r * Math.sin(a); Y = r * (1 - Math.cos(a)); } else { X = c - (d - Math.PI * r); Y = 2 * r; } }
      Y += base + .022 * Math.pow(1 - u, 3) * bow;
      p[j * 6] = X; p[j * 6 + 1] = Y; p[j * 6 + 2] = -PH / 2; p[j * 6 + 3] = X; p[j * 6 + 4] = Y; p[j * 6 + 5] = PH / 2;
    }
    const mv = th > .02 && th < Math.PI - .02; if (mv !== L.moving) { L.moving = mv; [L.mf, L.mb].forEach((m) => { m.transparent = mv; m.opacity = mv ? .9 : 1; m.emissiveIntensity = mv ? .22 : 0; m.needsUpdate = true; }); }
    L.geo.attributes.position.needsUpdate = true; L.geo.computeVertexNormals(); L.geo.computeBoundingSphere();
  }
  function poseReader(snap) {
    if (!R) return; const N = R.N; let sum = 0; R.leaves.forEach((L) => { sum += L.theta; }); const f = sum / (Math.PI * N);
    const tR = .006 + .054 * (1 - f), tL = .006 + .054 * f; const topR = -.06 + tR, topL = -.06 + tL;
    R.blockL.visible = R.theta > 2.3; R.blockR.scale.y = tR; R.blockR.position.set(PW / 2, -.06 + tR / 2, 0); R.blockL.scale.y = tL; R.blockL.position.set(-PW / 2, -.06 + tL / 2, 0);
    R.leaves.forEach((L) => { poseLeaf(L, topR + .0006 * (N - L.k), topL + .0006 * (L.k + 1)); });
    const kb = THREE.MathUtils.clamp(R.theta / Math.PI, 0, 1); R.pivot.position.y = THREE.MathUtils.lerp(.03, -.08, kb); R.pivot.rotation.z = R.theta;
    // keep the open cover flat on the left: its inside face sits at the base of the left block
    void snap;
  }

  // ---- state
  let sel = 0, mode = 'shelf', light = 'day', lightK = { v: 0 }, fadeBusy = false;
  const titles = $('#titles'); const tis = BOOKS.map((b) => { const d = document.createElement('div'); d.className = 'ti'; d.innerHTML = '<h2></h2><p></p>'; d.querySelector('h2').textContent = b.title; d.querySelector('p').textContent = b.sub && b.sub !== b.who ? b.who + ' \u00b7 ' + b.sub : b.who; titles.append(d); return d; });
  const listmenu = $('#listmenu'); BOOKS.forEach((b, i) => { const bt = document.createElement('button'); bt.type = 'button'; bt.setAttribute('role', 'menuitem'); bt.textContent = b.title; bt.addEventListener('click', () => { go(i); toggleMenu(listmenu, $('#listbtn'), false); }); listmenu.append(bt); });
  function placeTitles() { const step = Math.min(innerWidth * .62, 860); tis.forEach((d, i) => { const dx = (i - sel) * step; d.style.transform = 'translateX(calc(-50% + ' + dx + 'px))'; d.classList.toggle('cur', i === sel); d.classList.toggle('side', Math.abs(i - sel) === 1); }); }
  function toggleMenu(m, btn, on) { const open = on === undefined ? m.hidden : on; m.hidden = !open; btn.setAttribute('aria-expanded', String(open)); }
  $('#lampbtn').addEventListener('click', () => { toggleMenu($('#lightmenu'), $('#lampbtn')); toggleMenu(listmenu, $('#listbtn'), false); });
  $('#listbtn').addEventListener('click', () => { toggleMenu(listmenu, $('#listbtn')); toggleMenu($('#lightmenu'), $('#lampbtn'), false); });
  document.querySelectorAll('[data-light]').forEach((bt) => bt.addEventListener('click', () => { setLight(bt.dataset.light); toggleMenu($('#lightmenu'), $('#lampbtn'), false); }));

  const LIGHTS = {
    day: { bg: 0xe8e4db, sun: 2.4, sunC: 0xfff3e0, hemi: .8, env: 1.1, expo: 1, shadow: .2, candle: 0 },
    lamp: { bg: 0xd8c4a2, sun: 1.9, sunC: 0xffd8a0, hemi: .7, env: .55, expo: 1, shadow: .3, candle: 0 },
    candle: { bg: 0x140a0c, sun: 0, sunC: 0xffffff, hemi: .34, env: .36, expo: 1.3, shadow: 0, candle: 1 },
  };
  function setLight(m) {
    light = m; body.classList.remove('m-day', 'm-lamp', 'm-candle'); body.classList.add('m-' + m);
    document.querySelectorAll('[data-light]').forEach((x) => x.setAttribute('aria-checked', String(x.dataset.light === m)));
    const L = LIGHTS[m]; scene.background.set(L.bg); scene.fog.color.set(L.bg); floorBasic.color.set(L.bg);
    candle.visible = !!L.candle; floor.material = L.candle ? floorLit : floorBasic; groundShadow.visible = !L.candle; groundShadow.material.opacity = L.shadow;
    sun.intensity = L.sun; sun.color.set(L.sunC); hemi.intensity = L.hemi; scene.environmentIntensity = L.env; renderer.toneMappingExposure = L.expo; key.intensity = L.candle ? 16 : 0; key.castShadow = !!L.candle && !lowPower;
    if (L.candle) { candle.position.set(camera.aspect < .8 ? .62 : 1.35, 0, 1.4); key.position.set(candle.position.x, .78, candle.position.z); }
    try { localStorage.setItem('bc-shelf-light', m); } catch (e) { /* private mode */ }
    if (snap()) render();
  }
  const snap = () => (manual && !smooth) || reduce; let smooth = false;

  function go(i, fromUser) { if (mode !== 'shelf' || i < 0 || i >= BOOKS.length) return; sel = i; placeTitles(); $('#credit').textContent = 'Cover: ' + BOOKS[i].art + '.'; if (snap()) { settle(); } void fromUser; }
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
    books.forEach((o) => { const t = layoutTarget(o); const rr = kk(i2r(o), dt); o.x += (t.x - o.x) * a; o.y += (t.y - o.y) * a; o.z += (t.z - o.z) * a; o.ry += (t.ry - o.ry) * rr; o.rz += (t.rz - o.rz) * a; o.holder.position.set(o.x, o.y, o.z); o.holder.rotation.set(0, o.ry, o.rz); });
    // camera
    if (mode === 'shelf') { const tx = 0, ty = 1.0, tz = cam.dShelf; camState.x += (tx - camState.x) * a; camState.y += (ty - camState.y) * a; camState.z += (tz - camState.z) * a; camState.lx = camState.x; camState.ly = camera.aspect < .8 ? .55 : .98; camState.lz = 0; camState.up = 0; const px = reduce ? 0 : pointer.x * .12; camera.up.set(0, 1, 0); camera.position.set(camState.x + px, camState.y + 0.1, camState.z); camera.lookAt(camState.lx, camState.ly, camState.lz); }
    else { const portrait = camera.aspect < .8; const d = portrait ? cam.dReadSingle : cam.dRead; const kb0 = R ? THREE.MathUtils.clamp(R.theta / Math.PI, 0, 1) : 1; const cx = portrait ? (R && R.cur % 2 === 0 ? PW / 2 : -PW / 2) : PW / 2 * (1 - kb0); const b = kk(4, dt); camState.x += (cx - camState.x) * b; camState.y += (d - camState.y) * b; camState.z = 0; camera.up.set(0, 0, -1); camera.position.set(camState.x, camState.y, camState.y * .16); camera.lookAt(camState.x, 0, 0); }
    // reader animation
    if (R) { const b = kk(3.2, dt); R.theta += (R.thetaT - R.theta) * b; R.leaves.forEach((L) => { L.theta += (L.target - L.theta) * kk(4.2, dt); }); poseReader(); }
    // candle flicker and light
    if (candle.visible) {
      const t = time; const slow = .5 + .5 * Math.sin(t * 1.7 + 1.3 * Math.sin(t * .63)); const gust = Math.max(0, Math.sin(t * .37 + 2.1 * Math.sin(t * .21))) ** 6;
      const fl = reduce ? 1 : 1 + .045 * Math.sin(t * 2.3 + Math.sin(t * .9) * 2) + .035 * (slow - .5) * 2 - .09 * gust + .012 * Math.sin(t * 13.1) * (1 - gust);
      const k = camera.aspect < .8 ? .4 : 1; const sway = reduce ? 0 : Math.sin(t * 1.1 + Math.sin(t * .5)) * .035 + gust * .03;
      flame.scale.set(1 - .05 * (fl - 1) * 6 - gust * .15, 1 + .5 * (fl - 1), 1 - .05 * (fl - 1) * 6); flame.rotation.z = sway * 3; core.scale.setScalar(.55 * (1 + .25 * (fl - 1))); core.rotation.z = sway * 3; glow.material.opacity = .85 * fl;
      if (mode === 'reader') { key.position.set(2 + sway * 2, 2.6, 1.2); key.intensity = 20 * fl; } else { key.position.set(candle.position.x + sway, .78, candle.position.z); key.intensity = 15 * k * fl; }
    }
    sun.position.set(-2.2, 6.4, 3.0); const L0 = LIGHTS[light];
    if (mode === 'reader') { sun.position.set(-1.6, 4.4, 2.4); if (!L0.candle) { sun.intensity = L0.sun * .26; hemi.intensity = L0.hemi * .36; scene.environmentIntensity = L0.env * .25; } } else if (!L0.candle) { sun.intensity = L0.sun; hemi.intensity = L0.hemi; scene.environmentIntensity = L0.env; }
  }
  const i2r = (o) => (o.i === sel ? 3.4 : 5);

  // ---- reader control
  async function openReader() {
    if (mode !== 'shelf' || fadeBusy) return; fadeBusy = true; const i = sel;
    canvas.classList.add('fade'); if (!snap()) await new Promise((r) => setTimeout(r, 330));
    await buildReader(i); mode = 'reader'; body.classList.add('reading'); shelfGroup.visible = false; reader.visible = true; candle.position.set(2.2, 0, 1.0);
    floor.visible = false; groundShadow.visible = false; scene.fog.near = 30; scene.fog.far = 60; refloor();
    $('#fullbtn').href = BOOKS[i].read; R.cur = 0; R.thetaT = 0; R.theta = 0; poseReader(); camState.x = 0; camState.y = camera.aspect < .8 ? cam.dReadSingle : cam.dRead; if (snap()) { settle(); }
    canvas.style.touchAction = camera.aspect >= .8 ? 'none' : 'pan-y'; canvas.classList.remove('fade'); fadeBusy = false; updatePager();
    setTimeout(() => { if (R && R.i === i) { R.thetaT = Math.PI; if (snap()) settle(); } }, snap() ? 0 : 450);
  }
  function refloor() { const L = LIGHTS[light]; floor.visible = mode === 'shelf'; groundShadow.visible = mode === 'shelf' && !L.candle; }
  function closeReader() {
    if (mode !== 'reader' || fadeBusy) return; fadeBusy = true; canvas.classList.add('fade');
    const done = () => { reader.remove(R.group); R.group.traverse((m) => { if (m.geometry) m.geometry.dispose(); }); R = null; mode = 'shelf'; body.classList.remove('reading'); shelfGroup.visible = true; reader.visible = false; scene.fog.near = 9; scene.fog.far = 26; refloor(); canvas.style.touchAction = ''; camera.up.set(0, 1, 0); camState.x = 0; camState.y = 1.0; camState.z = cam.dShelf; canvas.classList.remove('fade'); fadeBusy = false; if (snap()) settle(); };
    if (snap()) done(); else setTimeout(done, 330);
  }
  function turn(dir) {
    if (!R) return; const portrait = camera.aspect < .8; const step = portrait ? 1 : 2; let n = R.cur + dir * step;
    if (R.thetaT < Math.PI * .5) { if (dir > 0) { R.thetaT = Math.PI; if (snap()) settle(); } return; }
    n = Math.max(0, Math.min(R.total - 1, n)); if (!portrait && n % 2) n -= 1; R.cur = n; const flipped = Math.floor((n + 1) / 2); R.leaves.forEach((L) => { L.target = L.k < flipped ? Math.PI : 0; }); updatePager(); if (snap()) settle();
  }
  const flippedCount = () => (R ? Math.floor((R.cur + 1) / 2) : 0);
  function setFlipped(n) { if (!R) return; n = Math.max(0, Math.min(R.N, n)); R.cur = n * 2; R.leaves.forEach((L) => { L.target = L.k < n ? Math.PI : 0; }); updatePager(); if (snap()) settle(); }
  const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hitP = new THREE.Vector3();
  function pageX(e) { const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, camera); return ray.ray.intersectPlane(plane, hitP) ? hitP.x : 0; }
  let drag = null;
  function dragStart(e) { // grab a corner of a page and pull it across (two-page view only)
    if (mode !== 'reader' || !R || camera.aspect < .8 || R.thetaT < Math.PI * .5) return; const x = pageX(e); const n = flippedCount();
    if (x > PW * .35 && x < PW * 1.05 && n < R.N) drag = { leaf: R.leaves[n], side: 1, n, moved: false, x0: e.clientX }; else if (x < -PW * .35 && x > -PW * 1.05 && n > 0) drag = { leaf: R.leaves[n - 1], side: -1, n, moved: false, x0: e.clientX };
  }
  function dragMove(e) { if (!drag) return; if (Math.abs(e.clientX - drag.x0) > 6) drag.moved = true; if (!drag.moved) return; const x = pageX(e); const th = Math.acos(THREE.MathUtils.clamp(x / PW, -1, 1)); drag.leaf.theta = drag.leaf.target = th; drag.last = x; if (snap()) { poseReader(); render(); } }
  function dragEnd() { const d = drag; drag = null; if (!d || !d.moved) return false; const x = d.last === undefined ? 0 : d.last; const done = d.side > 0 ? x < PW * .25 : x > -PW * .25; setFlipped(d.side > 0 ? d.n + (done ? 1 : 0) : d.n - (done ? 1 : 0)); return true; }
  function updatePager() { if (!R) return; const p = $('#pager'); const portrait = camera.aspect < .8; const a = R.cur - 1, b = R.cur; p.textContent = R.cur <= 1 ? BOOKS[R.i].title : (portrait ? 'Page ' + (R.cur - 1) : 'Pages ' + Math.max(1, a) + '\u2013' + Math.min(R.total - 2, b)); }
  function settle() { for (let i = 0; i < 4; i++) update(1); render(); }
  function render() { renderer.render(scene, camera); }

  // ---- input
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); const pointer = { x: 0, y: 0 }; let down = null; let wheelAcc = 0, wheelT = 0;
  const meshes = []; books.forEach((o) => o.holder.traverse((m) => { if (m.isMesh) meshes.push(m); }));
  const bookOf = (m) => { while (m && m.userData.book === undefined) m = m.parent; return m ? m.userData.book : -1; };
  function pick(ev) { const r = canvas.getBoundingClientRect(); ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, camera); const h = ray.intersectObjects(meshes, false)[0]; return h ? bookOf(h.object) : -1; }
  canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; canvas.setPointerCapture(e.pointerId); dragStart(e); });
  canvas.addEventListener('pointermove', (e) => { pointer.x = (e.clientX / innerWidth) * 2 - 1; pointer.y = (e.clientY / innerHeight) * 2 - 1; dragMove(e); if (mode === 'shelf' && e.pointerType === 'mouse' && !down) { const h = pick(e); canvas.style.cursor = h >= 0 ? 'pointer' : 'default'; } });
  canvas.addEventListener('pointerup', (e) => {
    if (dragEnd()) { down = null; return; } drag = null; const d = down; down = null; if (!d) return; const dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) { if (mode === 'shelf') go(sel + (dx < 0 ? 1 : -1)); else turn(dx < 0 ? 1 : -1); return; }
    if (Math.abs(dx) > 8 || Math.abs(dy) > 8) return;
    if (mode === 'shelf') { const h = pick(e); if (h === sel) openReader(); else if (h >= 0) go(h); }
    else { const r = canvas.getBoundingClientRect(); turn(e.clientX - r.left > r.width / 2 ? 1 : -1); }
  });
  canvas.addEventListener('wheel', (e) => { const v = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY; if (!v) return; e.preventDefault(); wheelAcc += v; const now = performance.now(); if (now - wheelT < 350) return; if (Math.abs(wheelAcc) > 30) { const dir = wheelAcc > 0 ? 1 : -1; wheelAcc = 0; wheelT = now; if (mode === 'shelf') go(sel + dir); else turn(dir); } }, { passive: false });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (!$('#lightmenu').hidden || !listmenu.hidden) { toggleMenu($('#lightmenu'), $('#lampbtn'), false); toggleMenu(listmenu, $('#listbtn'), false); } else closeReader(); return; } if (e.target.closest && e.target.closest('.menu')) return; if (e.key === 'ArrowRight') { mode === 'shelf' ? go(sel + 1) : turn(1); e.preventDefault(); } else if (e.key === 'ArrowLeft') { mode === 'shelf' ? go(sel - 1) : turn(-1); e.preventDefault(); } else if ((e.key === 'Enter' || e.key === ' ') && document.activeElement === canvas && mode === 'shelf') { openReader(); e.preventDefault(); } });
  $('#prev').addEventListener('click', () => go(sel - 1)); $('#next').addEventListener('click', () => (mode === 'shelf' ? go(sel + 1) : turn(1)));
  $('#closebtn').addEventListener('click', closeReader);

  // ---- go
  try { const m = localStorage.getItem('bc-shelf-light'); if (m && LIGHTS[m] && !q.get('light')) light = m; } catch (e) { /* ignore */ }
  if (q.get('light') && LIGHTS[q.get('light')]) light = q.get('light');
  fit(); new ResizeObserver(() => { fit(); if (manual) render(); }).observe(canvas); setLight(light);
  // start composed, with the neighbours already tucked
  sel = Math.min(BOOKS.length - 1, Math.max(0, +(q.get('book') || 3))); books.forEach((o) => { const t = layoutTarget(o); o.x = t.x; o.y = t.y; o.z = t.z; o.ry = t.ry; o.rz = t.rz; }); camState.z = cam.dShelf; placeTitles(); $('#credit').textContent = 'Cover: ' + BOOKS[sel].art + '.';
  const stats = { init: Math.round(performance.now() - t0), frames: 0, ms: 0 };
  window.__shelf = { sheet: async (i) => { const b = BOOKS[i]; const text = await loadText(b); const ts = typeset(text, /^ebible-dra-/.test(b.ed)); const [c, x] = mk(Math.min(ts.pages.length, 7) * 330, Math.ceil(ts.pages.length / 7) * 490); x.fillStyle = '#888'; x.fillRect(0, 0, c.width, c.height); ts.pages.forEach((ops, k) => { x.drawImage(pageCanvas('text', k + 1, null, { ops, title: b.title, who: b.who }, k + 2), (k % 7) * 330, Math.floor(k / 7) * 490, 320, 480); }); return { url: c.toDataURL('image/jpeg', .8), over: ts.over, pages: ts.pages.length }; }, typeset, dragStart, dragMove, dragEnd, setFlipped, parseBlocks, loadText, smooth: (v) => { smooth = v; }, go, openReader, closeReader, turn, setLight, update, render, settle, stats, books, THREE, get R() { return R; }, get mode() { return mode; }, scene, camera, renderer };
  if (q.has('open')) { await openReader(); if (q.get('page')) { for (let i = 0; i < +q.get('page'); i++) { await new Promise((r) => setTimeout(r, 0)); turn(1); } } }
  if (manual) { settle(); return; }
  let last = performance.now(), run = true; document.addEventListener('visibilitychange', () => { run = !document.hidden; last = performance.now(); if (run) requestAnimationFrame(loop); });
  function loop(now) { if (!run) return; const dt = Math.min(.05, (now - last) / 1000); last = now; const s = performance.now(); update(dt); render(); stats.ms += performance.now() - s; stats.frames++; requestAnimationFrame(loop); }
  requestAnimationFrame(loop);
}
