// The candle (v6): Baroque ecclesiastical fluted brass baluster candlestick with S-scroll handle,
// warm hand-poured beeswax taper with asymmetrical melted cup & translucent organic drips, curved
// braided wick with glowing ember, slender lyrical teardrop GLSL flame, balanced Caravaggio bloom,
// and realistic slow-flickering warm candlelight.
//
// Drop-in replaceable interface used by shelf.js:
//   createCandle({ THREE, mk, key, reduce }) -> { group, update }
export function createCandle({ THREE, mk, key, reduce }) {
  const candle = new THREE.Group();
  const rig = new THREE.Group();
  candle.add(rig);

  // Deterministic pseudo-random helper so every render looks identical
  const makeRng = (seed = 1604) => {
    let s = seed >>> 0;
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0;
      return s / 4294967296;
    };
  };
  const rng = makeRng(1604);

  // ---- Burnished Ecclesiastical Gold-Bronze PBR textures (warm, zero green cast)
  const brassMaps = (() => {
    const W = 256, H = 256;
    const [ac, ax] = mk(W, H);
    const [rc, rx] = mk(W, H);
    const [bc, bx] = mk(W, H);

    ax.fillStyle = "#b88232";
    ax.fillRect(0, 0, W, H);
    rx.fillStyle = "#6e6e6e";
    rx.fillRect(0, 0, W, H);
    bx.fillStyle = "#808080";
    bx.fillRect(0, 0, W, H);

    // Fine lathe turning sheen & micro-scratches
    for (let y = 0; y < H; y++) {
      const band = Math.sin(y * 0.38) * 0.45 + Math.sin(y * 1.12) * 0.3 + (rng() - 0.5) * 0.45;
      ax.fillStyle = band < 0
        ? `rgba(42, 22, 6, ${Math.min(0.24, Math.abs(band) * 0.14)})`
        : `rgba(242, 198, 108, ${Math.min(0.24, band * 0.14)})`;
      ax.fillRect(0, y, W, 1);

      const rv = Math.round(102 - band * 26);
      rx.fillStyle = `rgb(${rv},${rv},${rv})`;
      rx.fillRect(0, y, W, 1);

      const bv = Math.round(128 + band * 20);
      bx.fillStyle = `rgb(${bv},${bv},${bv})`;
      bx.fillRect(0, y, W, 1);
    }

    // Subtle hand-hammered artisanal warmth
    for (let i = 0; i < 220; i++) {
      const cx = rng() * W, cy = rng() * H;
      const rad = 3.5 + rng() * 9.5;
      const ga = ax.createRadialGradient(cx, cy, 0.5, cx, cy, rad);
      ga.addColorStop(0, rng() > 0.42 ? "rgba(246,204,118,0.10)" : "rgba(42,20,6,0.12)");
      ga.addColorStop(1, "rgba(0,0,0,0)");
      ax.fillStyle = ga;
      ax.beginPath();
      ax.arc(cx, cy, rad, 0, Math.PI * 2);
      ax.fill();

      const gb = bx.createRadialGradient(cx, cy, 0.5, cx, cy, rad);
      gb.addColorStop(0, "rgba(96,96,96,0.3)");
      gb.addColorStop(0.7, "rgba(154,154,154,0.16)");
      gb.addColorStop(1, "rgba(128,128,128,0)");
      bx.fillStyle = gb;
      bx.beginPath();
      bx.arc(cx, cy, rad, 0, Math.PI * 2);
      bx.fill();
    }

    // Espresso-bronze patina in lower base and crevices, bright burnished gold on swells
    const pat = ax.createLinearGradient(0, 0, 0, H);
    pat.addColorStop(0.0, "rgba(38, 18, 6, 0.50)");
    pat.addColorStop(0.18, "rgba(86, 44, 12, 0.14)");
    pat.addColorStop(0.48, "rgba(248, 208, 118, 0.16)");
    pat.addColorStop(0.78, "rgba(64, 32, 10, 0.22)");
    pat.addColorStop(1.0, "rgba(32, 15, 5, 0.52)");
    ax.fillStyle = pat;
    ax.fillRect(0, 0, W, H);

    const rp = rx.createLinearGradient(0, 0, 0, H);
    rp.addColorStop(0.0, "rgba(195,195,195,0.42)");
    rp.addColorStop(0.5, "rgba(62,62,62,0.22)");
    rp.addColorStop(1.0, "rgba(205,205,205,0.45)");
    rx.fillStyle = rp;
    rx.fillRect(0, 0, W, H);

    const setup = (canvas, srgb) => {
      const t = new THREE.CanvasTexture(canvas);
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      return t;
    };
    return {
      map: setup(ac, true),
      roughnessMap: setup(rc, false),
      bumpMap: setup(bc, false),
    };
  })();

  const brassMat = new THREE.MeshStandardMaterial({
    color: 0xe6b960,
    map: brassMaps.map,
    roughnessMap: brassMaps.roughnessMap,
    bumpMap: brassMaps.bumpMap,
    bumpScale: 0.007,
    roughness: 0.58,
    metalness: 0.94,
    emissive: 0x261204,
    emissiveIntensity: 0.14,
  });

  const trimBrassMat = new THREE.MeshStandardMaterial({
    color: 0xf2ca74,
    map: brassMaps.map,
    roughnessMap: brassMaps.roughnessMap,
    roughness: 0.42,
    metalness: 0.96,
    emissive: 0x2c1605,
    emissiveIntensity: 0.12,
  });

  // ---- Ornate Baroque Baluster Candlestick with 16-flute radial gadrooning
  const holderPts = [
    [0.0, 0.0],
    [0.145, 0.0],
    [0.185, 0.004],
    [0.205, 0.014],
    [0.214, 0.028], // rolled foot lip
    [0.212, 0.039],
    [0.198, 0.045],
    [0.172, 0.034], // domed fluted foot
    [0.132, 0.046],
    [0.095, 0.058],
    [0.068, 0.066], // foot collar neck
    [0.056, 0.078],
    [0.046, 0.092],
    [0.064, 0.118], // vase baluster knop (fluted)
    [0.068, 0.136],
    [0.054, 0.156],
    [0.042, 0.17],  // upper neck
    [0.048, 0.184],
    [0.076, 0.204], // flared bobeche cup
    [0.096, 0.222],
    [0.098, 0.232], // beaded rolled rim
    [0.088, 0.236],
    [0.072, 0.226],
    [0.058, 0.244], // inner socket collar
    [0.051, 0.248],
    [0.046, 0.218],
    [0.0, 0.214],
  ].map(([r, y]) => new THREE.Vector2(r, y));

  const holderGeo = new THREE.LatheGeometry(holderPts, 80);
  // Modulate radii with crisp 16-flute gadrooning on foot dome, baluster knop, and bobeche flare
  {
    const pos = holderGeo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const r = Math.hypot(x, z);
      if (r < 0.02) continue;
      const ang = Math.atan2(z, x);
      const flute = Math.cos(ang * 16.0);
      let amp = 0.0;
      // Domed foot gadrooning
      if (y > 0.028 && y < 0.064 && r > 0.085) {
        amp = 0.0055 * Math.sin(((y - 0.028) / 0.036) * Math.PI);
      }
      // Central vase baluster fluting
      else if (y > 0.10 && y < 0.156) {
        amp = 0.0042 * Math.sin(((y - 0.10) / 0.056) * Math.PI);
      }
      // Flared bobeche underside fluting
      else if (y > 0.194 && y < 0.23 && r > 0.062) {
        amp = 0.0048 * Math.sin(((y - 0.194) / 0.036) * Math.PI);
      }
      if (amp !== 0.0) {
        const s = (r + flute * amp) / r;
        pos.setX(i, x * s);
        pos.setZ(i, z * s);
      }
    }
    holderGeo.computeVertexNormals();
  }
  const holder = new THREE.Mesh(holderGeo, brassMat);
  holder.castShadow = false;
  holder.receiveShadow = true;
  rig.add(holder);

  // Crisp turned collar rings above/below baluster knop & beaded bobeche lip
  const addCollar = (y, r, tubeR) => {
    const t = new THREE.Mesh(new THREE.TorusGeometry(r, tubeR, 12, 48), trimBrassMat);
    t.rotation.x = Math.PI / 2;
    t.position.y = y;
    rig.add(t);
  };
  addCollar(0.068, 0.066, 0.0055);
  addCollar(0.092, 0.048, 0.0045);
  addCollar(0.168, 0.044, 0.0045);
  addCollar(0.184, 0.052, 0.004);
  addCollar(0.228, 0.097, 0.0048);

  // Graceful Baroque S-scroll thumb handle with curled finial & leaf rest
  const scrollCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-0.145, 0.038, 0),
    new THREE.Vector3(-0.192, 0.034, 0),
    new THREE.Vector3(-0.236, 0.062, 0),
    new THREE.Vector3(-0.244, 0.114, 0),
    new THREE.Vector3(-0.214, 0.158, 0),
    new THREE.Vector3(-0.172, 0.164, 0),
    new THREE.Vector3(-0.162, 0.146, 0),
  ]);
  const handle = new THREE.Mesh(new THREE.TubeGeometry(scrollCurve, 32, 0.009, 12, false), brassMat);
  rig.add(handle);

  // Curled finial bead & sculpted thumb-rest leaf
  const finial = new THREE.Mesh(new THREE.SphereGeometry(0.0125, 12, 12), trimBrassMat);
  finial.position.set(-0.162, 0.146, 0);
  rig.add(finial);

  const thumbLeaf = new THREE.Mesh(new THREE.SphereGeometry(0.019, 12, 10), trimBrassMat);
  thumbLeaf.scale.set(1.45, 0.36, 0.85);
  thumbLeaf.position.set(-0.218, 0.166, 0);
  thumbLeaf.rotation.z = 0.45;
  rig.add(thumbLeaf);

  // Warm pooled beeswax inside the bobeche cup
  const saucerPool = new THREE.Mesh(
    new THREE.CylinderGeometry(0.072, 0.078, 0.007, 36),
    new THREE.MeshStandardMaterial({
      color: 0xf4dca4,
      roughness: 0.2,
      metalness: 0.0,
      emissive: 0x6b350b,
      emissiveIntensity: 0.22,
    })
  );
  saucerPool.position.y = 0.226;
  rig.add(saucerPool);

  // ---- Rich Hand-Poured Ecclesiastical Beeswax (warm cream-honey, zero olive tint)
  const waxMaps = (() => {
    const W = 256, H = 256;
    const [ac, ax] = mk(W, H);
    const [bc, bx] = mk(W, H);

    // CanvasTexture maps y=0 at top, y=H at bottom -> warm golden crown to creamy honey base
    const g = ax.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0.0, "#fff4e2");
    g.addColorStop(0.18, "#fae4c4");
    g.addColorStop(0.45, "#f3d8b8");
    g.addColorStop(0.75, "#e8c8a6");
    g.addColorStop(1.0, "#dbb490");
    ax.fillStyle = g;
    ax.fillRect(0, 0, W, H);

    bx.fillStyle = "#808080";
    bx.fillRect(0, 0, W, H);

    // Gentle hand-dipped mottling and translucent wax streaks
    for (let i = 0; i < 160; i++) {
      const x0 = rng() * W, y0 = rng() * H;
      const rw = 2 + rng() * 10, rh = 20 + rng() * 72;
      const light = rng() > 0.42;
      ax.fillStyle = light
        ? `rgba(255, 246, 214, ${0.05 + rng() * 0.07})`
        : `rgba(176, 118, 46, ${0.04 + rng() * 0.07})`;
      ax.fillRect(x0, y0, rw, rh);

      const bv = light ? 148 : 110;
      bx.fillStyle = `rgba(${bv},${bv},${bv},0.14)`;
      bx.fillRect(x0, y0, rw, rh);
    }

    // Soft organic horizontal dip rings
    for (let y = 0; y < H; y += 3) {
      const a = 0.025 + rng() * 0.035;
      ax.fillStyle = rng() > 0.5 ? `rgba(255,248,224,${a})` : `rgba(162,108,42,${a})`;
      ax.fillRect(0, y, W, 2);
    }

    const setup = (canvas, srgb) => {
      const t = new THREE.CanvasTexture(canvas);
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      t.wrapS = THREE.RepeatWrapping;
      t.wrapT = THREE.ClampToEdgeWrapping;
      return t;
    };
    return { map: setup(ac, true), bumpMap: setup(bc, false) };
  })();

  const WAX_BASE = 0.222;
  const WAX_TOP = 0.672;
  const WAX_H = WAX_TOP - WAX_BASE;
  const waxGeo = (() => {
    const pts = [
      [0.048, 0.0],
      [0.049, 0.055],
      [0.0482, 0.16],
      [0.047, 0.27],
      [0.0458, 0.365],
      [0.0448, 0.415],
      [0.0462, 0.434], // softly pooled lip near flame
      [0.0435, 0.45],  // rounded melted crown
      [0.035, 0.443],  // deep concave melted cup
      [0.022, 0.427],
      [0.009, 0.42],
      [0.0, 0.419],
    ].map(([r, y]) => new THREE.Vector2(r, y));
    const g = new THREE.LatheGeometry(pts, 48);
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const ang = Math.atan2(z, x);
      const r = Math.hypot(x, z);
      const hFrac = Math.min(Math.max(y / WAX_H, 0), 1);
      // Asymmetrical gently melted saddle rim (higher on back-left, lower toward viewer-right)
      if (hFrac > 0.85 && r > 0.015) {
        const melt = (hFrac - 0.85) / 0.15;
        y += (Math.sin(ang + 1.1) * 0.01 + Math.cos(ang * 2.0 - 0.4) * 0.0045) * melt;
      }
      const wobble = 1.0 + Math.sin(ang * 3.0 + y * 11.0) * 0.012;
      x *= wobble;
      z *= wobble;
      pos.setXYZ(i, x, y, z);
    }
    g.computeVertexNormals();
    return g;
  })();

  const waxMat = new THREE.MeshStandardMaterial({
    color: 0xfff5e8,
    map: waxMaps.map,
    bumpMap: waxMaps.bumpMap,
    bumpScale: 0.003,
    roughness: 0.44,
    metalness: 0.0,
    envMapIntensity: 0.0,
    emissive: 0x7a3814, // warm ivory-terracotta base eliminates olive shift in shadow
    emissiveIntensity: 0.36,
  });
  const wax = new THREE.Mesh(waxGeo, waxMat);
  wax.position.y = WAX_BASE;
  rig.add(wax);

  // Rich translucent subsurface honey-amber glow overlay on top ~44% of the taper
  const sssUniforms = { uFlame: { value: 1.0 } };
  const sssMat = new THREE.ShaderMaterial({
    uniforms: sssUniforms,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    toneMapped: false,
    vertexShader: `
      varying vec3 vNormalW;
      varying vec3 vViewDir;
      varying float vH;
      void main() {
        vH = clamp(position.y / ${WAX_H.toFixed(4)}, 0.0, 1.0);
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vNormalW = normalize(mat3(modelMatrix) * normal);
        vViewDir = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform float uFlame;
      varying vec3 vNormalW;
      varying vec3 vViewDir;
      varying float vH;
      void main() {
        float topGlow = pow(smoothstep(0.32, 1.0, vH), 1.9);
        float rimGlow = pow(1.0 - max(dot(normalize(vNormalW), normalize(vViewDir)), 0.0), 1.5);
        float sss = topGlow * (0.72 + 0.5 * rimGlow);
        vec3 amber = mix(vec3(0.86, 0.36, 0.05), vec3(1.55, 0.96, 0.34), smoothstep(0.62, 1.0, vH));
        gl_FragColor = vec4(amber * sss * (0.64 + 0.36 * uFlame), sss * 0.78);
      }
    `,
  });
  const waxSSS = new THREE.Mesh(waxGeo, sssMat);
  waxSSS.scale.set(1.007, 1.001, 1.007);
  waxSSS.position.y = WAX_BASE;
  rig.add(waxSSS);

  // Glossy liquid beeswax pool inside the melted cup
  const poolMat = new THREE.MeshStandardMaterial({
    color: 0xf4bb54,
    roughness: 0.07,
    metalness: 0.0,
    emissive: 0xd97f1c,
    emissiveIntensity: 0.85,
  });
  const pool = new THREE.Mesh(new THREE.CircleGeometry(0.036, 32), poolMat);
  pool.rotation.x = -Math.PI / 2;
  pool.position.y = WAX_BASE + 0.425;
  rig.add(pool);

  // ---- Delicate, organic tapered wax drips (varying widths + warm translucent honey sheen)
  const makeDripMat = (glow) => new THREE.MeshStandardMaterial({
    color: 0xf7e0ab,
    roughness: 0.24,
    metalness: 0.0,
    emissive: 0x9c5314,
    emissiveIntensity: glow,
  });
  const dripSpecs = [
    { ang: -0.28, len: 0.165, r: 0.0062, glow: 0.55 },
    { ang: 0.46, len: 0.078, r: 0.0052, glow: 0.62 },
    { ang: 1.48, len: 0.195, r: 0.0058, glow: 0.48 },
    { ang: 2.35, len: 0.068, r: 0.0044, glow: 0.58 },
    { ang: -1.35, len: 0.125, r: 0.0054, glow: 0.52 },
    { ang: -2.18, len: 0.056, r: 0.0042, glow: 0.6 },
  ];
  dripSpecs.forEach((d) => {
    const dm = makeDripMat(d.glow);
    const rad = 0.0452;
    const saddleY = Math.sin(d.ang + 1.1) * 0.0085 + Math.cos(d.ang * 2.0 - 0.4) * 0.0038;
    const startY = WAX_TOP - 0.009 + saddleY;
    // Soft shoulder swell where the drip spills over the rim
    const shoulder = new THREE.Mesh(new THREE.SphereGeometry(d.r * 1.45, 10, 10), dm);
    shoulder.scale.set(1.15, 0.72, 1.0);
    shoulder.position.set(Math.cos(d.ang) * (rad - 0.001), startY, Math.sin(d.ang) * (rad - 0.001));
    rig.add(shoulder);

    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(Math.cos(d.ang) * (rad - 0.003), startY - 0.002, Math.sin(d.ang) * (rad - 0.003)),
      new THREE.Vector3(Math.cos(d.ang) * (rad + 0.0016), startY - d.len * 0.28, Math.sin(d.ang) * (rad + 0.0016)),
      new THREE.Vector3(Math.cos(d.ang + 0.05) * (rad + 0.002), startY - d.len * 0.68, Math.sin(d.ang + 0.05) * (rad + 0.002)),
      new THREE.Vector3(Math.cos(d.ang + 0.025) * (rad + 0.0018), startY - d.len, Math.sin(d.ang + 0.025) * (rad + 0.0018)),
    ]);
    rig.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 16, d.r * 0.62, 8, false), dm));

    // Rounded translucent teardrop bead at tip
    const bead = new THREE.Mesh(new THREE.SphereGeometry(d.r * 1.08, 12, 12), dm);
    bead.scale.set(0.9, 1.42, 0.9);
    bead.position.set(
      Math.cos(d.ang + 0.025) * (rad + 0.0018),
      startY - d.len,
      Math.sin(d.ang + 0.025) * (rad + 0.0018)
    );
    rig.add(bead);
  });

  // ---- Curved braided charred wick + pinpoint glowing ember tip
  const wickBaseY = WAX_BASE + 0.422;
  const wickCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.0, wickBaseY, 0.0),
    new THREE.Vector3(0.0016, wickBaseY + 0.019, 0.0),
    new THREE.Vector3(0.0052, wickBaseY + 0.039, 0.001),
    new THREE.Vector3(0.0092, wickBaseY + 0.052, 0.0015),
  ]);
  rig.add(
    new THREE.Mesh(
      new THREE.TubeGeometry(wickCurve, 12, 0.0028, 8, false),
      new THREE.MeshStandardMaterial({ color: 0x100906, roughness: 0.95 })
    )
  );

  const emberMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(2.6, 0.78, 0.16),
    toneMapped: false,
  });
  const ember = new THREE.Mesh(new THREE.SphereGeometry(0.0042, 10, 10), emberMat);
  ember.position.set(0.0092, wickBaseY + 0.052, 0.0015);
  rig.add(ember);

  // ---- Slender, lyrical teardrop GLSL flame (subtle deep-cobalt base, warm ivory-gold core)
  const flameH = 0.186;
  const flameGeo = (() => {
    const pts = [];
    const steps = 28;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const belly = Math.pow(Math.sin(Math.PI * Math.pow(t, 0.5)), 0.96);
      const r = belly * 0.0315 * (1.0 - 0.24 * t);
      pts.push(new THREE.Vector2(Math.max(r, 0.0), t * flameH));
    }
    return new THREE.LatheGeometry(pts, 32);
  })();

  const flameUniforms = {
    uTime: { value: 0.0 },
    uSway: { value: 0.0 },
    uFlicker: { value: 1.0 },
  };
  const flameMat = new THREE.ShaderMaterial({
    uniforms: flameUniforms,
    transparent: true,
    depthWrite: false,
    toneMapped: false,
    vertexShader: `
      uniform float uTime;
      uniform float uSway;
      varying float vH;
      varying vec3 vNormalW;
      varying vec3 vViewDir;
      void main() {
        vH = clamp(position.y / ${flameH.toFixed(4)}, 0.0, 1.0);
        vec3 p = position;
        float bend = pow(vH, 1.85);
        p.x += uSway * bend * 0.105 + sin(uTime * 2.9 - vH * 4.6) * bend * 0.009;
        p.z += cos(uTime * 2.2 - vH * 4.0) * bend * 0.006;
        vec4 wp = modelMatrix * vec4(p, 1.0);
        vNormalW = normalize(mat3(modelMatrix) * normal);
        vViewDir = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform float uFlicker;
      varying float vH;
      varying vec3 vNormalW;
      varying vec3 vViewDir;
      void main() {
        float ndotv = clamp(dot(normalize(vNormalW), normalize(vViewDir)), 0.0, 1.0);
        float edge = pow(ndotv, 1.18);
        float core = pow(ndotv, 2.7) * smoothstep(0.08, 0.30, vH) * (1.0 - smoothstep(0.56, 0.92, vH));

        // Muted authentic deep-cobalt base crescent (never neon violet)
        vec3 blueBase = vec3(0.14, 0.30, 1.18);
        vec3 deepAmber = vec3(1.88, 0.44, 0.05);
        vec3 warmGold = vec3(2.65, 1.48, 0.28);
        vec3 creamCore = vec3(3.15, 2.72, 1.72);

        vec3 col = mix(blueBase, deepAmber, smoothstep(0.02, 0.18, vH));
        col = mix(col, warmGold, smoothstep(0.14, 0.48, vH) * (0.48 + 0.52 * ndotv));
        col = mix(col, creamCore, core * 1.18);

        float tipFade = 1.0 - smoothstep(0.66, 1.0, vH);
        float baseFade = smoothstep(0.0, 0.05, vH);
        float alpha = edge * tipFade * baseFade * 0.96;

        float pulse = 0.96 + 0.06 * sin(uTime * 4.8 + vH * 6.5);
        gl_FragColor = vec4(col * uFlicker * pulse, alpha);
      }
    `,
  });
  const flame = new THREE.Mesh(flameGeo, flameMat);
  flame.position.set(0.004, wickBaseY + 0.022, 0.0);
  rig.add(flame);

  // Luminous ivory-gold inner teardrop core
  const coreMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(3.25, 2.8, 1.75),
    transparent: true,
    opacity: 0.9,
    depthWrite: false,
    toneMapped: false,
  });
  const innerCore = new THREE.Mesh(flameGeo, coreMat);
  innerCore.scale.set(0.32, 0.4, 0.32);
  innerCore.position.set(0.005, wickBaseY + 0.038, 0.0);
  rig.add(innerCore);

  // ---- Balanced 3-layer atmospheric bloom
  const makeGlowSprite = (stops, scale, yOff = 0.105) => {
    const [c, x] = mk(128, 128);
    const g = x.createRadialGradient(64, 64, 1, 64, 64, 64);
    stops.forEach(([pos, col]) => g.addColorStop(pos, col));
    x.fillStyle = g;
    x.fillRect(0, 0, 128, 128);
    const sp = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: new THREE.CanvasTexture(c),
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        transparent: true,
        toneMapped: false,
      })
    );
    sp.scale.set(scale, scale, 1);
    sp.position.set(0.004, wickBaseY + yOff, 0.0);
    rig.add(sp);
    return sp;
  };

  const glowCorona = makeGlowSprite([
    [0.0, "rgba(255, 238, 182, 0.68)"],
    [0.24, "rgba(255, 172, 68, 0.32)"],
    [0.58, "rgba(255, 108, 22, 0.06)"],
    [1.0, "rgba(255, 80, 10, 0.0)"],
  ], 0.52);

  const glowMid = makeGlowSprite([
    [0.0, "rgba(255, 184, 82, 0.34)"],
    [0.32, "rgba(255, 124, 32, 0.13)"],
    [0.72, "rgba(182, 66, 12, 0.03)"],
    [1.0, "rgba(120, 38, 6, 0.0)"],
  ], 1.42);

  const glowWide = makeGlowSprite([
    [0.0, "rgba(255, 146, 52, 0.20)"],
    [0.4, "rgba(195, 82, 18, 0.075)"],
    [0.8, "rgba(110, 36, 8, 0.015)"],
    [1.0, "rgba(60, 18, 4, 0.0)"],
  ], 3.1);

  // ---- Local warm bounce light so the fluted brass baluster & gadrooned foot gleam
  const localLight = new THREE.PointLight(0xffac4e, 0.72, 0.95, 2);
  localLight.position.set(0.0, wickBaseY + 0.09, 0.08);
  localLight.castShadow = false;
  rig.add(localLight);

  const colCool = new THREE.Color(0xff8628);
  const colWarm = new THREE.Color(0xffb65e);
  const colRead = new THREE.Color(0xffbe74);

  function update({ time, reading, aspect }) {
    const portrait = aspect < 0.8;

    if (portrait && !reading) {
      rig.position.set(-0.18, 0.0, 0.55);
      rig.scale.setScalar(0.82);
    } else {
      rig.position.set(0.0, 0.08, 0.0);
      rig.scale.setScalar(1.0);
    }

    const t = time;
    const slow = 0.5 + 0.5 * Math.sin(t * 1.4 + 1.15 * Math.sin(t * 0.5));
    const breath = Math.sin(t * 2.05 + Math.sin(t * 0.78) * 1.7);
    const gust = Math.pow(Math.max(0.0, Math.sin(t * 0.29 + 1.9 * Math.sin(t * 0.18))), 7.0);
    const micro = Math.sin(t * 7.6) * 0.01 + Math.sin(t * 11.1) * 0.005;

    const fl = reduce ? 1.0 : 1.0 + 0.038 * breath + 0.028 * (slow - 0.5) * 2.0 - 0.11 * gust + micro * (1.0 - gust);
    const sway = reduce ? 0.0 : Math.sin(t * 0.92 + Math.sin(t * 0.4)) * 0.26 + gust * 0.42;
    const k = portrait ? 0.52 : 1.0;

    flameUniforms.uTime.value = reduce ? 0.0 : t;
    flameUniforms.uSway.value = sway;
    flameUniforms.uFlicker.value = fl;
    flame.scale.set(1.0 - gust * 0.12, 1.0 + 0.42 * (fl - 1.0), 1.0 - gust * 0.12);

    innerCore.scale.set(0.32 * (1.0 + 0.14 * (fl - 1.0)), 0.4 * (1.0 + 0.22 * (fl - 1.0)), 0.32);
    innerCore.position.x = 0.005 + sway * 0.012;

    sssUniforms.uFlame.value = fl;
    poolMat.emissiveIntensity = 0.78 + 0.2 * (fl - 1.0);
    emberMat.color.setRGB(2.6 * fl, 0.78 * fl, 0.16 * fl);

    glowCorona.material.opacity = 0.9 * fl;
    glowMid.material.opacity = 0.86 * fl;
    glowWide.material.opacity = 0.78 * fl;
    glowCorona.position.x = 0.004 + sway * 0.025;
    glowMid.position.x = 0.004 + sway * 0.025;
    glowWide.position.x = 0.004 + sway * 0.018;

    localLight.intensity = 0.72 * fl;
    localLight.position.x = sway * 0.03;

    const tempT = Math.min(Math.max((fl - 0.88) / 0.22, 0.0), 1.0);
    if (reading) {
      key.color.copy(colRead);
      key.position.set(2.0 + sway * 0.18, 2.55, 1.2);
      key.intensity = 18.5 * (0.97 + 0.03 * fl);
    } else {
      key.color.copy(colCool).lerp(colWarm, tempT);
      key.position.set(
        candle.position.x + rig.position.x + sway * 0.08,
        (wickBaseY + 0.12) * rig.scale.y + rig.position.y,
        candle.position.z + rig.position.z
      );
      key.intensity = 16.5 * k * fl;
    }
  }

  return { group: candle, update };
}
