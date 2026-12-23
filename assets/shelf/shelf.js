// My Shelf prototype: our own code on three.js (MIT). Not derived from any other shelf or reader.
// Loads only on /assets/shelf/ (later /shelf/). The normal reading pages are untouched.
import * as THREE from '/assets/shelf/three.module.min.js';

const BOOKS = [
  { id: 'jerome-isaiah-prologue', ed: 'cc-pl24-1845-isaiah-prologue-en', title: 'Commentary on Isaiah', sub: 'Prologue', spine: 'Isaiah', who: 'Saint Jerome', art: 'Saint Jerome, Jusepe de Ribera', t: 0.22, h: 1.52, lc: 0x6a1c28 },
  { id: 'ambrose-on-holy-virginity', ed: 'ia-onholyvirginity00ambr-nb3', title: 'On Holy Virginity', sub: '', spine: 'Holy Virginity', who: 'Saint Ambrose', art: 'Saint Ambrose, Francisco de Goya', t: 0.25, h: 1.46, lc: 0x1f4a33 },
  { id: 'peter-1-douay-rheims', ed: 'ebible-dra-peter-1', title: 'First Epistle of St. Peter', sub: 'Douay-Rheims', spine: 'First Peter', who: 'Douay-Rheims', art: 'The Tears of Saint Peter, Jusepe de Ribera', t: 0.17, h: 1.5, lc: 0x5a381c },
  { id: 'prophecy-of-daniel-douay-rheims', ed: 'ebible-dra-daniel', title: 'The Prophecy of Daniel', sub: 'Douay-Rheims', spine: 'Daniel', who: 'Douay-Rheims', art: 'Daniel in the Lions\u2019 Den, Peter Paul Rubens', t: 0.2, h: 1.55, lc: 0x1e3552 },
  { id: 'book-of-tobias-douay-rheims', ed: 'ebible-dra-tobias', title: 'The Book of Tobias', sub: 'Douay-Rheims', spine: 'Tobias', who: 'Douay-Rheims', art: 'Tobias Curing His Father\u2019s Blindness, Bernardo Strozzi', t: 0.18, h: 1.44, lc: 0x2e1d16 },
  { id: 'apocalypse-douay-rheims', ed: 'ebible-dra-apocalypse', title: 'The Apocalypse of St. John', sub: 'Douay-Rheims', spine: 'Apocalypse', who: 'Douay-Rheims', art: 'The Immaculate Conception, Guido Reni', t: 0.27, h: 1.53, lc: 0x24477a },
  { id: 'fourth-book-of-kings-douay-rheims', ed: 'ebible-dra-kings-4', title: 'The Fourth Book of Kings', sub: 'Douay-Rheims', spine: 'Fourth Kings', who: 'Douay-Rheims', art: 'Elijah Taken Up in a Chariot of Fire, Giuseppe Angeli', t: 0.23, h: 1.49, lc: 0x55203f },
  { id: 'prophecy-of-micheas-douay-rheims', ed: 'ebible-dra-micheas', title: 'The Prophecy of Micheas', sub: 'Douay-Rheims', spine: 'Micheas', who: 'Douay-Rheims', art: 'The Adoration of the Shepherds, Giovanni Girolamo Savoldo', t: 0.16, h: 1.42, lc: 0x4a4a22 },
];
BOOKS.forEach((b) => { b.img = '/assets/shelf/covers/' + b.id + '.webp'; b.read = '/#/read/' + b.id + '/' + b.ed; b.work = '/work/' + b.id + '/'; });

const $ = (s) => document.querySelector(s);
const q = new URLSearchParams(location.search);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hasGL = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
const weak = (navigator.deviceMemory && navigator.deviceMemory <= 2) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
const manual = q.has('manual'); // tests: no draw loop, frames are stepped by hand
const lowPower = weak || (matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 500);

let started = false;
// Plain list (also the fallback)
const tiles = $('#tiles');
BOOKS.forEach((b) => {
  const li = document.createElement('li'); li.className = 'tile';
  const a = document.createElement('a'); a.href = b.read;
  const im = new Image(); im.src = b.img; im.width = 640; im.height = 960; im.loading = 'lazy'; im.alt = 'Painted cover of ' + b.title;
  const t = document.createElement('b'); t.textContent = b.title;
  const w = document.createElement('i'); w.textContent = b.who;
  a.append(im, t, w); li.append(a); tiles.append(li);
});
const wantPlain = q.get('3d') !== '1' && (q.get('plain') === '1' || reduce || !hasGL || weak);
if (wantPlain) document.body.classList.add('is-plain');
$('#to3d').addEventListener('click', () => { if (!hasGL) { alert('This browser cannot show the 3D shelf.'); return; } document.body.classList.remove('is-plain'); start(); });
if (!wantPlain) start();

async function start() {
  if (started) return; started = true;
  const t0 = performance.now();
  const canvas = $('#gl');
  const hint = $('#hint');
  hint.textContent = 'Lighting the candle\u2026';
  try { await Promise.all([document.fonts.load('600 40px "Cormorant Garamond"'), document.fonts.load('italic 30px "Cormorant Garamond"')]); } catch (e) { /* system serif */ }
  const imgs = await Promise.all(BOOKS.map((b) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = b.img; })));

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: !lowPower, powerPreference: 'high-performance' });
  const dpr = Math.min(window.devicePixelRatio || 1, lowPower ? 1.5 : 2);
  renderer.setPixelRatio(dpr);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = !lowPower;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const maxAniso = renderer.capabilities.getMaxAnisotropy();

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0e0508);
  scene.fog = new THREE.Fog(0x0e0508, 7, 15);
  const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 40);

  // ---- textures drawn in code
  const tex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, maxAniso); return t; };
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
  const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();

  const [gc, gx] = mk(256, 256); // leather grain
  { const d = gx.createImageData(256, 256); for (let i = 0; i < d.data.length; i += 4) { const v = 120 + rnd() * 100; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } gx.putImageData(d, 0, 0); gx.globalAlpha = .5; gx.filter = 'blur(1.2px)'; gx.drawImage(gc, 0, 0); }
  const grain = tex(gc, false); grain.wrapS = grain.wrapT = THREE.RepeatWrapping; grain.repeat.set(2, 3);

  const stripes = (vertical) => { const [c, x] = mk(256, 256); x.fillStyle = '#efe4cb'; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 256; i += 2) { x.fillStyle = 'rgba(120,95,55,' + (.1 + rnd() * .22) + ')'; vertical ? x.fillRect(i, 0, 1, 256) : x.fillRect(0, i, 256, 1); } return tex(c); };
  const stripV = stripes(true), stripH = stripes(false);

  const wood = (() => { const [c, x] = mk(1024, 256); const g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#4a2a18'); g.addColorStop(1, '#2c180e'); x.fillStyle = g; x.fillRect(0, 0, 1024, 256); for (let i = 0; i < 160; i++) { x.strokeStyle = 'rgba(' + (rnd() > .5 ? '20,10,5' : '110,70,40') + ',' + (.08 + rnd() * .2) + ')'; x.lineWidth = .6 + rnd() * 1.6; const y = rnd() * 256; x.beginPath(); x.moveTo(0, y); for (let k = 1; k <= 8; k++) x.lineTo(k * 128, y + (rnd() - .5) * 9); x.stroke(); } return tex(c); })();
  wood.wrapS = THREE.RepeatWrapping; wood.repeat.set(2, 1);
  const wallTex = (() => { const [c, x] = mk(512, 512); x.fillStyle = '#3a1119'; x.fillRect(0, 0, 512, 512); for (let i = 0; i < 4000; i++) { x.fillStyle = 'rgba(' + (rnd() > .5 ? '0,0,0' : '120,40,50') + ',' + rnd() * .07 + ')'; x.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 30, 2 + rnd() * 30); } return tex(c); })();
  wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping; wallTex.repeat.set(3, 2);

  const font = (w, s, it) => (it ? 'italic ' : '') + w + ' ' + s + 'px "Cormorant Garamond", Georgia, serif';
  const gild = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#f0d98a'); g.addColorStop(.45, '#c9a24b'); g.addColorStop(1, '#8e6a22'); return g; };
  const spaced = (x, s, px, cx, y, fill) => { x.fillStyle = fill; x.letterSpacing = px + 'px'; x.fillText(s, cx + px / 2, y); x.letterSpacing = '0px'; };
  function wrap(x, text, maxW) { const words = text.split(' '), lines = []; let l = ''; for (const w of words) { const t = l ? l + ' ' + w : w; if (x.measureText(t).width > maxW && l) { lines.push(l); l = w; } else l = t; } lines.push(l); return lines; }

  function coverCanvas(img, b) {
    const [c, x] = mk(640, 960);
    x.drawImage(img, 0, 0, 640, 960);
    const vg = x.createRadialGradient(320, 420, 260, 320, 480, 720); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(8,3,4,.55)'); x.fillStyle = vg; x.fillRect(0, 0, 640, 960);
    const bg = x.createLinearGradient(0, 640, 0, 960); bg.addColorStop(0, 'rgba(10,4,6,0)'); bg.addColorStop(1, 'rgba(10,4,6,.82)'); x.fillStyle = bg; x.fillRect(0, 600, 640, 360);
    const hinge = x.createLinearGradient(0, 0, 70, 0); hinge.addColorStop(0, 'rgba(0,0,0,.55)'); hinge.addColorStop(.35, 'rgba(0,0,0,.12)'); hinge.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = hinge; x.fillRect(0, 0, 70, 960);
    x.strokeStyle = gild(x, 0, 960); x.lineWidth = 3; x.strokeRect(30, 30, 580, 900); x.lineWidth = 1; x.strokeRect(40, 40, 560, 880);
    [[30, 30], [610, 30], [30, 930], [610, 930]].forEach(([px, py]) => { x.fillStyle = gild(x, 0, 960); x.beginPath(); x.arc(px, py, 7, 0, 7); x.fill(); });
    x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    x.font = font(600, 50); const lines = wrap(x, b.title.toUpperCase(), 500);
    let y = 960 - 120 - (lines.length - 1) * 54 - (b.sub && b.sub !== b.who ? 26 : 0);
    x.shadowColor = 'rgba(0,0,0,.7)'; x.shadowBlur = 10;
    lines.forEach((l, i) => spaced(x, l, 4, 320, y + i * 54, gild(x, y - 40, y + 20)));
    y += (lines.length - 1) * 54 + 40;
    x.font = font(500, 28, true); if (b.sub && b.sub !== b.who) { spaced(x, b.sub, 1, 320, y, '#e8d7a8'); y += 36; }
    x.shadowBlur = 0; x.font = font(600, 22); spaced(x, b.who.toUpperCase(), 6, 320, 960 - 66, '#c9a24b');
    return c;
  }
  function avgColor(img) { const [c, x] = mk(8, 8); x.drawImage(img, 0, 0, 8, 8); const d = x.getImageData(0, 0, 8, 8).data; let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; } const n = d.length / 4; return new THREE.Color(r / n / 255, g / n / 255, b / n / 255); }
  function leatherColor(img) { const c = avgColor(img).convertSRGBToLinear ? avgColor(img) : avgColor(img); const hsl = {}; c.getHSL(hsl); return new THREE.Color().setHSL(hsl.h, Math.min(.62, Math.max(.3, hsl.s * 1.25)), .15 + Math.min(.06, hsl.l * .1)); }
  function spineCanvas(b, color) {
    const cw = Math.round(b.t * 640), ch = Math.round(b.h * 640); const [c, x] = mk(cw, ch);
    const base = '#' + color.getHexString(); x.fillStyle = base; x.fillRect(0, 0, cw, ch);
    const sh = x.createLinearGradient(0, 0, cw, 0); sh.addColorStop(0, 'rgba(0,0,0,.5)'); sh.addColorStop(.25, 'rgba(255,255,255,.08)'); sh.addColorStop(.7, 'rgba(0,0,0,.05)'); sh.addColorStop(1, 'rgba(0,0,0,.5)'); x.fillStyle = sh; x.fillRect(0, 0, cw, ch);
    const band = (y) => { x.fillStyle = gild(x, y, y + 10); x.fillRect(10, y, cw - 20, 3); x.fillRect(10, y + 9, cw - 20, 1.5); };
    band(34); band(ch - 47); band(150); band(ch - 163);
    x.save(); x.translate(cw / 2, ch / 2 - 70); x.rotate(Math.PI / 2); x.textAlign = 'center'; x.textBaseline = 'middle';
    let fs = Math.min(cw * .42, 54); x.font = font(600, fs); const maxL = ch - 660; const m = x.measureText(b.spine.toUpperCase()).width + b.spine.length * 5; if (m > maxL) fs *= maxL / m;
    x.font = font(600, fs); x.shadowColor = 'rgba(0,0,0,.8)'; x.shadowBlur = 3; x.shadowOffsetY = 1;
    x.fillStyle = gild(x, -fs, fs); x.letterSpacing = '5px'; x.fillText(b.spine.toUpperCase(), 0, 0);
    x.restore();
    x.save(); x.translate(cw / 2, ch - 255); x.rotate(Math.PI / 2); x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = font(500, Math.min(cw * .24, 26), true); x.fillStyle = '#d8bf78'; x.fillText(b.who.split(' ').pop(), 0, 0); x.restore();
    x.fillStyle = gild(x, 0, 60); x.save(); x.translate(cw / 2, 92); x.rotate(Math.PI / 4); x.fillRect(-7, -7, 14, 14); x.restore();
    x.save(); x.translate(cw / 2, ch - 100); x.rotate(Math.PI / 4); x.fillRect(-7, -7, 14, 14); x.restore();
    return c;
  }
  function titlePage(b) {
    const [c, x] = mk(640, 960); x.fillStyle = '#efe4cb'; x.fillRect(0, 0, 640, 960);
    const g = x.createLinearGradient(0, 0, 640, 0); g.addColorStop(0, 'rgba(70,45,20,.28)'); g.addColorStop(.12, 'rgba(70,45,20,0)'); x.fillStyle = g; x.fillRect(0, 0, 640, 960);
    x.textAlign = 'center'; x.fillStyle = '#5a1a22'; x.font = font(500, 30); spaced(x, '\u2720', 0, 320, 150, '#8a1f2c');
    x.font = font(600, 54); const lines = wrap(x, b.title, 480); lines.forEach((l, i) => { x.fillStyle = '#2b1a14'; x.fillText(l, 320, 330 + i * 62); });
    x.font = font(500, 28, true); x.fillStyle = '#6b4a2a'; x.fillText(b.sub || '', 320, 330 + lines.length * 62 + 10);
    x.strokeStyle = '#8a1f2c'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(250, 560); x.lineTo(390, 560); x.stroke();
    x.font = font(600, 26); spaced(x, b.who.toUpperCase(), 5, 320, 620, '#2b1a14');
    x.font = font(500, 22, true); x.fillStyle = '#6b4a2a'; x.fillText('Bibliotheca Catholica edition', 320, 850); x.fillText('Free to read', 320, 884);
    return c;
  }

  const endTex = (() => { const [c, x] = mk(320, 480); x.fillStyle = '#7a2430'; x.fillRect(0, 0, 320, 480); for (let i = 0; i < 900; i++) { x.fillStyle = 'rgba(' + (rnd() > .5 ? '40,5,12' : '170,70,80') + ',' + rnd() * .08 + ')'; x.fillRect(rnd() * 320, rnd() * 480, 3 + rnd() * 24, 1 + rnd() * 3); } x.strokeStyle = '#c9a24b'; x.lineWidth = 2; x.strokeRect(18, 18, 284, 444); x.lineWidth = 1; x.strokeRect(26, 26, 268, 428); return tex(c); })();

  // ---- shelf and room
  const shelfMat = new THREE.MeshStandardMaterial({ map: wood, roughness: .55, color: 0xb08868 });
  const shelf = new THREE.Mesh(new THREE.BoxGeometry(5.4, .16, 1.55), shelfMat); shelf.position.set(0, -.08, -.12); shelf.receiveShadow = true; shelf.castShadow = true; scene.add(shelf);
  const lip = new THREE.Mesh(new THREE.BoxGeometry(5.5, .2, .08), shelfMat); lip.position.set(0, -.2, .67); lip.receiveShadow = true; scene.add(lip);
  const apron = new THREE.Mesh(new THREE.BoxGeometry(5.3, 1.4, .1), new THREE.MeshStandardMaterial({ map: wood, color: 0x6d4c36, roughness: .7 })); apron.position.set(0, -.88, .6); scene.add(apron);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 7), new THREE.MeshStandardMaterial({ map: wallTex, roughness: .95, color: 0xffffff })); wall.position.set(0, 1.6, -.95); wall.receiveShadow = true; scene.add(wall);
  const sideL = new THREE.Mesh(new THREE.BoxGeometry(.12, 4, 1.6), new THREE.MeshStandardMaterial({ map: wood, roughness: .6, color: 0x7a583f })); sideL.position.set(-2.76, 1.7, -.12); scene.add(sideL);
  const sideR = sideL.clone(); sideR.position.x = 2.76; scene.add(sideR);

  // ---- books
  const GAP = .012, SPINE_Z = .5;
  const total = BOOKS.reduce((s, b) => s + b.t + GAP, 0);
  let cursor = -total / 2 - .55; // leave the right of the shelf for the candle
  const books = BOOKS.map((b, i) => {
    const color = new THREE.Color(b.lc);
    const leather = new THREE.MeshStandardMaterial({ color, roughness: .62, bumpMap: grain, bumpScale: 1.2 });
    const pageMatV = new THREE.MeshStandardMaterial({ map: stripV, roughness: .9 }), pageMatH = new THREE.MeshStandardMaterial({ map: stripH, roughness: .9 }), paper = new THREE.MeshStandardMaterial({ color: 0xe9ddc2, roughness: .95 });
    const spineTex = tex(spineCanvas(b, color)); const coverTex = tex(coverCanvas(imgs[i], b)); const titleTex = tex(titlePage(b));
    const W = 1, H = b.h, T = b.t, B = .022;
    const g = new THREE.Group();
    const pages = new THREE.Mesh(new THREE.BoxGeometry(W - .05, H - .07, T - B * 2 - .004), [pageMatV, paper, pageMatH, pageMatH, paper, paper]); pages.position.set(.0, 0, 0); pages.castShadow = true; pages.receiveShadow = true; g.add(pages);
    const leaf = new THREE.Mesh(new THREE.PlaneGeometry(W - .05, H - .07), new THREE.MeshStandardMaterial({ map: titleTex, roughness: .9 })); leaf.position.set(0, 0, T / 2 - B - .0015); g.add(leaf);
    const back = new THREE.Mesh(new THREE.BoxGeometry(W, H, B), leather); back.position.set(0, 0, -T / 2 + B / 2); back.castShadow = true; back.receiveShadow = true; g.add(back);
    const spine = new THREE.Mesh(new THREE.BoxGeometry(.03, H, T), [leather, new THREE.MeshStandardMaterial({ map: spineTex, roughness: .5, bumpMap: grain, bumpScale: .6 }), leather, leather, leather, leather]); spine.position.set(-W / 2, 0, 0); spine.castShadow = true; spine.receiveShadow = true; g.add(spine);
    const hinge = new THREE.Group(); hinge.position.set(-W / 2, 0, T / 2 - B / 2); g.add(hinge);
    const endpaper = new THREE.MeshStandardMaterial({ map: endTex, roughness: .8 });
    const coverMat = new THREE.MeshPhysicalMaterial({ map: coverTex, roughness: .5, clearcoat: .25, clearcoatRoughness: .5, bumpMap: grain, bumpScale: .5 });
    const front = new THREE.Mesh(new THREE.BoxGeometry(W, H, B), [leather, leather, leather, leather, coverMat, endpaper]); front.position.set(W / 2, 0, 0); front.castShadow = true; front.receiveShadow = true; hinge.add(front);
    const holder = new THREE.Group(); holder.add(g); scene.add(holder);
    const home = { x: cursor + T / 2, y: H / 2, z: SPINE_Z - W / 2 };
    cursor += T + GAP;
    holder.position.set(home.x, home.y, home.z); holder.rotation.y = Math.PI / 2;
    g.rotation.z = 0; if (i === 4) { holder.rotation.z = -.07; home.x += .03; } // one leaning volume
    const o = { b, i, holder, hinge, home, pos: holder.position.clone(), ry: Math.PI / 2, open: 0, lift: 0, W, H, T, hit: [pages, back, spine, front] };
    holder.traverse((m) => { m.userData.book = i; });
    return o;
  });

  // ---- candle
  const candle = new THREE.Group(); candle.position.set(1.5, 0, .72); scene.add(candle);
  const brass = new THREE.MeshStandardMaterial({ color: 0xb08a3c, roughness: .35, metalness: .65 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(.14, .17, .04, 28), brass); base.position.y = .02; base.receiveShadow = true; candle.add(base);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(.045, .06, .16, 20), brass); stem.position.y = .12; candle.add(stem);
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(.085, .045, .04, 24), brass); cup.position.y = .22; candle.add(cup);
  const wax = new THREE.Mesh(new THREE.CylinderGeometry(.048, .05, .46, 24), new THREE.MeshStandardMaterial({ color: 0xf1e3c2, roughness: .5, emissive: 0x7a5a2a, emissiveIntensity: .25 })); wax.position.y = .47; candle.add(wax);
  const fc = (() => { const [c, x] = mk(128, 128); const g = x.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(255,248,214,1)'); g.addColorStop(.18, 'rgba(255,205,110,.95)'); g.addColorStop(.5, 'rgba(255,140,40,.35)'); g.addColorStop(1, 'rgba(255,100,20,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const flame = new THREE.Sprite(new THREE.SpriteMaterial({ map: fc, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); flame.scale.set(.22, .36, 1); flame.position.y = .78; candle.add(flame);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: fc, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .35 })); glow.scale.set(1.3, 1.3, 1); glow.position.y = .78; candle.add(glow);

  // ---- light
  const key = new THREE.PointLight(0xffa24a, 6, 0, 2); key.castShadow = !lowPower; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -.0008; key.shadow.normalBias = .02; key.shadow.camera.near = .1; key.shadow.camera.far = 14; scene.add(key);
  const hemi = new THREE.HemisphereLight(0xffd9b0, 0x2a0d13, .25); scene.add(hemi);
  const fill = new THREE.DirectionalLight(0xffc890, 0); fill.position.set(-3, 4, 5); scene.add(fill);
  const MODES = {
    candle: { color: 0xffa24a, intensity: 7, pos: [1.5, .78, .72], hemi: .5, fill: .9, expo: 1.25, flame: 1 },
    lamp: { color: 0xffd9a0, intensity: 26, pos: [1.2, 2.3, 2.6], hemi: 1.0, fill: 0, expo: 1.15, flame: 0 },
    day: { color: 0xfff2dc, intensity: 0, pos: [0, 2, 3], hemi: 1.7, fill: 3.6, expo: 1.1, flame: 0 },
  };
  let mode = 'candle'; const L = { intensity: 5.5, hemi: .32, fill: 0, expo: 1.2, flame: 1, color: new THREE.Color(0xffa24a), pos: new THREE.Vector3(1.5, .78, .72) };
  let boost = 0; // extra light on the held book
  document.querySelectorAll('[data-light]').forEach((btn) => btn.addEventListener('click', () => setMode(btn.dataset.light)));
  function setMode(m) { mode = m; document.querySelectorAll('[data-light]').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.light === m))); try { localStorage.setItem('bc-shelf-light', m); } catch (e) { /* private mode */ } if (snap()) applyLight(1, 0); }
  try { const m = localStorage.getItem('bc-shelf-light'); if (m && MODES[m] && !q.get('light')) mode = m; } catch (e) { /* ignore */ }
  if (q.get('light') && MODES[q.get('light')]) mode = q.get('light');
  document.querySelectorAll('[data-light]').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.light === mode)));
  const tmpC = new THREE.Color(), tmpV = new THREE.Vector3();
  function applyLight(k, t) {
    const M = MODES[mode];
    const heldKey = sel >= 0 ? 1 : 0;
    L.intensity += ((M.intensity + (mode === 'candle' ? heldKey * 4.5 : 0)) - L.intensity) * k;
    L.hemi += ((M.hemi + heldKey * (mode === 'candle' ? .2 : 0)) - L.hemi) * k; L.fill += (M.fill - L.fill) * k; L.expo += (M.expo - L.expo) * k; L.flame += (M.flame - L.flame) * k;
    L.color.lerp(tmpC.set(M.color), k);
    const target = tmpV.set(...M.pos); if (mode === 'candle' && sel >= 0) target.set(1.5, 1.15, 2.6 + books[sel].pos.z * .0);
    L.pos.lerp(target, k);
    const fl = reduce ? 1 : 1 + .07 * Math.sin(t * 11) + .045 * Math.sin(t * 19.3 + 1.7) + .03 * Math.sin(t * 31 + .4);
    key.color.copy(L.color); key.intensity = L.intensity * (mode === 'candle' ? fl : 1); key.position.copy(L.pos);
    hemi.intensity = L.hemi; fill.intensity = L.fill; renderer.toneMappingExposure = L.expo;
    flame.material.opacity = L.flame; glow.material.opacity = .35 * L.flame; flame.visible = glow.visible = L.flame > .02;
    flame.scale.set(.2 + .02 * fl, .34 + .05 * (fl - 1) * 4, 1);
  }

  // ---- state and motion
  let userPanned = false, PAN0 = .28; let sel = -1, hover = -1, opened = false, panX = PAN0, panTarget = PAN0, savedPan = PAN0, camBase = { d: 6, y: .85 };
  const ui = { title: $('#title'), t1: $('#t1'), t2: $('#t2'), open: $('#open'), back: $('#back'), read: $('#read'), hint, credit: $('#credit'), pick: $('#pick') };
  BOOKS.forEach((b, i) => { const bt = document.createElement('button'); bt.type = 'button'; bt.textContent = b.title; bt.addEventListener('click', () => select(i)); ui.pick.append(bt); });

  function fit() {
    const w = canvas.clientWidth, h = canvas.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h;
    const ext = w / h < .8 ? 1.55 : w / h < 1.3 ? 3.2 : 4.5; // how much shelf to show
    camBase.d = Math.max(4.4, (ext / 2) / (Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.aspect));
    camBase.d = Math.min(camBase.d, 12); camBase.y = .78 + (w / h < .8 ? .06 : 0);
    camera.updateProjectionMatrix();
    if (!userPanned && sel < 0) { PAN0 = w / h < .8 ? -.42 : .28; panX = panTarget = savedPan = PAN0; }
  }
  const maxPan = () => 1.4;
  function select(i) {
    if (sel === i) return;
    if (sel < 0) savedPan = panTarget; sel = i; opened = false;
    panTarget = 0;
    const b = BOOKS[i]; ui.t1.textContent = b.title; ui.t2.textContent = b.sub && b.sub !== b.who ? b.who + ' \u00b7 ' + b.sub : b.who; ui.title.classList.add('on');
    ui.credit.textContent = 'Cover: ' + b.art + '.'; ui.hint.classList.add('off');
    ui.open.hidden = false; ui.back.hidden = false; ui.read.hidden = true; ui.read.href = b.read; ui.open.textContent = 'Open the book';
    if (snap()) settle();
  }
  function deselect() { if (sel < 0) return; sel = -1; opened = false; panTarget = savedPan; ui.title.classList.remove('on'); ui.hint.classList.remove('off'); ui.credit.textContent = ''; ui.open.hidden = ui.back.hidden = ui.read.hidden = true; if (snap()) settle(); }
  function openBook() { if (sel < 0) return; opened = true; ui.open.hidden = true; ui.read.hidden = false; ui.title.classList.remove('on'); ui.read.focus({ preventScroll: true }); if (snap()) settle(); }
  ui.open.addEventListener('click', openBook); ui.back.addEventListener('click', () => { if (opened) { opened = false; ui.open.hidden = false; ui.read.hidden = true; ui.title.classList.add('on'); } else deselect(); if (snap()) settle(); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') { ui.back.click(); } });
  canvas.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { hover = Math.min(BOOKS.length - 1, hover + 1); if (sel >= 0) select(hover); e.preventDefault(); }
    else if (e.key === 'ArrowLeft') { hover = Math.max(0, hover < 0 ? 0 : hover - 1); if (sel >= 0) select(hover); e.preventDefault(); }
    else if (e.key === 'Enter' || e.key === ' ') { if (sel < 0 && hover >= 0) select(hover); else if (sel >= 0 && !opened) openBook(); e.preventDefault(); }
  });

  // pointer: tap to choose, drag sideways to slide the shelf on small screens
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let down = null, pointer = { x: 0, y: 0 };
  const hitsMeshes = []; books.forEach((o) => o.holder.traverse((m) => { if (m.isMesh) hitsMeshes.push(m); }));
  function pick(ev) { const r = canvas.getBoundingClientRect(); ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, camera); const h = ray.intersectObjects(hitsMeshes, false)[0]; return h ? h.object.userData.book ?? bookOf(h.object) : -1; }
  const bookOf = (m) => { while (m && m.userData.book === undefined) m = m.parent; return m ? m.userData.book : -1; };
  canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, pan: panTarget, moved: false }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', (e) => {
    pointer.x = (e.clientX / innerWidth) * 2 - 1; pointer.y = (e.clientY / innerHeight) * 2 - 1;
    if (down) { const dx = e.clientX - down.x; if (Math.abs(dx) > 8) down.moved = true; if (down.moved && sel < 0) { userPanned = true; const per = (Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.aspect * camBase.d * 2) / canvas.clientWidth; panTarget = THREE.MathUtils.clamp(down.pan - dx * per, -.6, maxPan()); } }
    else if (sel < 0 && e.pointerType === 'mouse') { const h = pick(e); if (h !== hover) { hover = h; canvas.style.cursor = h >= 0 ? 'pointer' : 'default'; if (manual) settle(); } }
  });
  canvas.addEventListener('pointerup', (e) => { const d = down; down = null; if (d && !d.moved) { const h = pick(e); if (sel < 0) { if (h >= 0) select(h); } else if (h === sel && !opened) openBook(); else if (h < 0 && !opened) deselect(); } });
  canvas.addEventListener('wheel', (e) => { if (sel < 0 && Math.abs(e.deltaX) + Math.abs(e.deltaY) > 0) { userPanned = true; panTarget = THREE.MathUtils.clamp(panTarget + (e.deltaX || e.deltaY) * .0025, -.6, maxPan()); e.preventDefault(); } }, { passive: false });

  let smooth = false; const snap = () => (manual && !smooth) || reduce;
  const kk = (rate, dt) => (snap() ? 1 : 1 - Math.exp(-rate * dt));
  let time = 0;
  function update(dt) {
    time += dt;
    panX += (panTarget - panX) * kk(5, dt);
    books.forEach((o) => {
      const isSel = o.i === sel; let tx = o.home.x, ty = o.home.y, tz = o.home.z, try_ = Math.PI / 2, op = 0, tzr = o.i === 4 ? -.07 : 0;
      if (o.i === hover && sel < 0) tz += .13;
      if (isSel) { tx = 0 + panX + (opened && camera.aspect >= .8 ? .5 : 0); ty = o.H / 2 + (opened ? -.02 : -.1); tz = opened ? (camera.aspect < .8 ? 1.3 : 1.35) : (camera.aspect < .8 ? .6 : .95); try_ = opened ? -.04 : -.12; op = opened ? 1 : 0; tzr = 0; }
      const a = kk(isSel ? 4.2 : 6, dt);
      o.pos.x += (tx - o.pos.x) * a; o.pos.y += (ty - o.pos.y) * a; o.pos.z += (tz - o.pos.z) * a; o.ry += (try_ - o.ry) * a; o.open += (op - o.open) * kk(3.4, dt);
      o.holder.position.copy(o.pos); o.holder.rotation.y = o.ry; o.holder.rotation.z += (tzr - o.holder.rotation.z) * a;
      o.hinge.rotation.y = -o.open * 2.75;
    });
    const px = reduce ? 0 : pointer.x * .18, py = reduce ? 0 : pointer.y * .05;
    camera.position.set(panX + px, camBase.y + .2 - py, camBase.d); camera.lookAt(panX + px * .3, camBase.y - .05, 0);
    applyLight(kk(4, dt), time);
  }
  function settle() { for (let i = 0; i < 3; i++) update(1); render(); }
  function render() { renderer.render(scene, camera); }

  fit(); new ResizeObserver(() => { fit(); if (manual) render(); }).observe(canvas);
  const stats = { init: Math.round(performance.now() - t0), frames: 0, ms: 0 };
  window.__shelf = { smooth: (v) => { smooth = v; }, select, openBook, deselect, setMode, books, update, render, settle, stats, setPan: (x) => { panTarget = panX = x; }, renderer, THREE };
  hint.textContent = 'Choose a book';
  if (q.get('book') !== null && BOOKS[+q.get('book')]) { select(+q.get('book')); if (q.has('open')) openBook(); }
  if (manual) { settle(); return; }
  let last = performance.now(), run = true;
  document.addEventListener('visibilitychange', () => { run = !document.hidden; last = performance.now(); if (run) requestAnimationFrame(loop); });
  function loop(now) {
    if (!run) return; const dt = Math.min(.05, (now - last) / 1000); last = now;
    const s = performance.now(); update(dt); render(); stats.ms += performance.now() - s; stats.frames++;
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);
}
