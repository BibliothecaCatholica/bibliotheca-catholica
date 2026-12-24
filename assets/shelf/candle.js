// The candle (v5): antique hammered brass chamberstick, hand-dipped beeswax taper with melted cup,
// sculpted 3D drips, subsurface honey glow, curved charred wick with glowing ember, multi-layer
// GLSL flame, layered atmospheric bloom, and realistic slow-flickering warm candlelight.
//
// Drop-in replaceable interface used by shelf.js:
//   createCandle({ THREE, mk, key, reduce }) -> { group, update }
//     THREE   the three.js module
//     mk      mk(w, h) -> [canvas, 2d context]; makes small drawing surfaces
//     key     the THREE.PointLight the candle drives (position, intensity, color)
//     reduce  true when the reader asked for reduced motion: the flame stays still
//   group     THREE.Group with its origin at the base of the holder; shelf.js sets group.position and group.visible
//   update({ time, reading, aspect })
//             called once per frame while the group is visible.
export function createCandle({ THREE, mk, key, reduce }) {
  const candle = new THREE.Group();
  const rig = new THREE.Group();
  candle.add(rig);

  // Deterministic pseudo-random helper so every render looks identical
  const makeRng = (seed = 4219) => {
    let s = seed >>> 0;
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0;
      return s / 4294967296;
    };
  };
  const rng = makeRng(1582);

  // ---- procedural antique hammered brass PBR textures (albedo, roughness, bump)
  const brassMaps = (() => {
    const W = 256, H = 256;
    const [ac, ax] = mk(W, H);
    const [rc, rx] = mk(W, H);
    const [bc, bx] = mk(W, H);

    // Warm antique brass base
    ax.fillStyle = "#9d7632";
    ax.fillRect(0, 0, W, H);
    rx.fillStyle = "#787878";
    rx.fillRect(0, 0, W, H);
    bx.fillStyle = "#808080";
    bx.fillRect(0, 0, W, H);

    // Fine lathe turning rings
    for (let y = 0; y < H; y++) {
      const band = Math.sin(y * 0.42) * 0.5 + Math.sin(y * 1.15) * 0.35 + (rng() - 0.5) * 0.5;
      const dark = band < 0;
      ax.fillStyle = dark
        ? `rgba(42, 26, 10, ${Math.min(0.24, Math.abs(band) * 0.14)})`
        : `rgba(222, 184, 102, ${Math.min(0.2, band * 0.12)})`;
      ax.fillRect(0, y, W, 1);

      const rv = Math.round(108 - band * 26);
      rx.fillStyle = `rgb(${rv},${rv},${rv})`;
      rx.fillRect(0, y, W, 1);

      const bv = Math.round(128 + band * 22);
      bx.fillStyle = `rgb(${bv},${bv},${bv})`;
      bx.fillRect(0, y, W, 1);
    }

    // Subtle hand-hammered dimples
    for (let i = 0; i < 240; i++) {
      const cx = rng() * W, cy = rng() * H;
      const rad = 4 + rng() * 11;
      const ga = ax.createRadialGradient(cx, cy, 0.5, cx, cy, rad);
      ga.addColorStop(0, rng() > 0.45 ? "rgba(225,190,115,0.09)" : "rgba(38,24,9,0.12)");
      ga.addColorStop(1, "rgba(0,0,0,0)");
      ax.fillStyle = ga;
      ax.beginPath();
      ax.arc(cx, cy, rad, 0, Math.PI * 2);
      ax.fill();

      const gb = bx.createRadialGradient(cx, cy, 0.5, cx, cy, rad);
      gb.addColorStop(0, "rgba(90,90,90,0.35)");
      gb.addColorStop(0.7, "rgba(155,155,155,0.18)");
      gb.addColorStop(1, "rgba(128,128,128,0)");
      bx.fillStyle = gb;
      bx.beginPath();
      bx.arc(cx, cy, rad, 0, Math.PI * 2);
      bx.fill();
    }

    // Aged patina darkening near bottom & crevices
    const pat = ax.createLinearGradient(0, 0, 0, H);
    pat.addColorStop(0.0, "rgba(32, 20, 8, 0.48)");
    pat.addColorStop(0.22, "rgba(60, 38, 12, 0.14)");
    pat.addColorStop(0.55, "rgba(230, 194, 118, 0.12)");
    pat.addColorStop(0.82, "rgba(48, 30, 10, 0.22)");
    pat.addColorStop(1.0, "rgba(24, 15, 6, 0.52)");
    ax.fillStyle = pat;
    ax.fillRect(0, 0, W, H);

    const rp = rx.createLinearGradient(0, 0, 0, H);
    rp.addColorStop(0.0, "rgba(205,205,205,0.45)");
    rp.addColorStop(0.5, "rgba(70,70,70,0.22)");
    rp.addColorStop(1.0, "rgba(215,215,215,0.5)");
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
    color: 0xd9b366,
    map: brassMaps.map,
    roughnessMap: brassMaps.roughnessMap,
    bumpMap: brassMaps.bumpMap,
    bumpScale: 0.008,
    roughness: 0.72,
    metalness: 0.92,
  });

  // Darkened crevice brass for inner socket / base trim
  const darkBrassMat = new THREE.MeshStandardMaterial({
    color: 0x5c3e18,
    map: brassMaps.map,
    roughnessMap: brassMaps.roughnessMap,
    bumpMap: brassMaps.bumpMap,
    bumpScale: 0.006,
    roughness: 0.62,
    metalness: 0.88,
  });

  // ---- Antique Chamberstick geometry (dished saucer, stepped foot, knop, fluted bobeche)
  const holderPts = [
    [0.0, 0.0],
    [0.14, 0.0],
    [0.175, 0.004],
    [0.195, 0.015],
    [0.205, 0.03],
    [0.21, 0.044],
    [0.202, 0.049],
    [0.193, 0.043],
    [0.175, 0.024],
    [0.135, 0.016],
    [0.095, 0.022],
    [0.068, 0.042],
    [0.056, 0.06],
    [0.045, 0.085],
    [0.058, 0.105], // turned knop
    [0.044, 0.125],
    [0.036, 0.152],
    [0.042, 0.178],
    [0.068, 0.196], // drip pan / bobeche underside
    [0.086, 0.212],
    [0.088, 0.222],
    [0.078, 0.226],
    [0.064, 0.218],
    [0.054, 0.242], // socket rim
    [0.046, 0.246],
    [0.041, 0.212],
    [0.0, 0.21],
  ].map(([r, y]) => new THREE.Vector2(r, y));
  const holder = new THREE.Mesh(new THREE.LatheGeometry(holderPts, 48), brassMat);
  holder.castShadow = false;
  holder.receiveShadow = true;
  rig.add(holder);

  // Scrolled thumb-ring handle
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.072, 0.01, 14, 36), brassMat);
  ring.position.set(-0.212, 0.092, 0.0);
  ring.rotation.z = 0.22;
  rig.add(ring);

  // Small attachment bracket & thumb-rest tab
  const bracketCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-0.145, 0.032, 0),
    new THREE.Vector3(-0.185, 0.034, 0),
    new THREE.Vector3(-0.215, 0.045, 0),
  ]);
  rig.add(new THREE.Mesh(new THREE.TubeGeometry(bracketCurve, 12, 0.011, 10, false), darkBrassMat));

  const thumbTab = new THREE.Mesh(new THREE.SphereGeometry(0.018, 12, 10), brassMat);
  thumbTab.scale.set(1.3, 0.42, 0.9);
  thumbTab.position.set(-0.222, 0.168, 0);
  thumbTab.rotation.z = 0.42;
  rig.add(thumbTab);

  // Small wax puddle sitting in the bobeche
  const saucerPool = new THREE.Mesh(
    new THREE.CylinderGeometry(0.068, 0.072, 0.006, 32),
    new THREE.MeshStandardMaterial({ color: 0xdec896, roughness: 0.22, metalness: 0.0 })
  );
  saucerPool.position.y = 0.218;
  rig.add(saucerPool);

  // ---- Hand-dipped beeswax textures
  const waxMaps = (() => {
    const W = 256, H = 256;
    const [ac, ax] = mk(W, H);
    const [bc, bx] = mk(W, H);

    // Rich vertical beeswax gradient (warmer translucent honey near top, aged ivory lower down)
    const g = ax.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0.0, "#f9e8be");
    g.addColorStop(0.14, "#f0cf90");
    g.addColorStop(0.32, "#e5d0a2");
    g.addColorStop(0.65, "#dbc597");
    g.addColorStop(1.0, "#c8ad7c");
    ax.fillStyle = g;
    ax.fillRect(0, 0, W, H);

    bx.fillStyle = "#808080";
    bx.fillRect(0, 0, W, H);

    // Vertical hand-dipped mottling and faint melt streaks
    for (let i = 0; i < 180; i++) {
      const x0 = rng() * W, y0 = rng() * H;
      const rw = 2 + rng() * 9, rh = 18 + rng() * 68;
      const warm = rng() > 0.45;
      ax.fillStyle = warm
        ? `rgba(255, 240, 198, ${0.04 + rng() * 0.07})`
        : `rgba(138, 98, 44, ${0.04 + rng() * 0.08})`;
      ax.fillRect(x0, y0, rw, rh);

      const bval = warm ? 148 : 108;
      bx.fillStyle = `rgba(${bval},${bval},${bval},0.16)`;
      bx.fillRect(x0, y0, rw, rh);
    }

    // Subtle organic horizontal dip bands
    for (let y = 0; y < H; y += 3) {
      const a = 0.03 + rng() * 0.04;
      ax.fillStyle = rng() > 0.5 ? `rgba(255,244,210,${a})` : `rgba(120,86,38,${a})`;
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

  // Organic tapered beeswax body with concave melted cup at top
  const WAX_BASE = 0.218;
  const WAX_TOP = 0.658;
  const WAX_H = WAX_TOP - WAX_BASE;
  const waxGeo = (() => {
    const pts = [
      [0.043, 0.0],
      [0.045, 0.05],
      [0.0445, 0.14],
      [0.0435, 0.24],
      [0.0422, 0.34],
      [0.0412, 0.405],
      [0.0425, 0.425], // slight softened lip near melt zone
      [0.0405, 0.44],
      [0.033, 0.436],  // undulating rim
      [0.022, 0.422],  // concave melted cup
      [0.01, 0.415],
      [0.0, 0.414],
    ].map(([r, y]) => new THREE.Vector2(r, y));
    const g = new THREE.LatheGeometry(pts, 40);
    // Slight organic non-symmetry on the rim and shaft
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const ang = Math.atan2(z, x);
      const r = Math.hypot(x, z);
      const hFrac = Math.min(Math.max(y / WAX_H, 0), 1);
      if (hFrac > 0.88 && r > 0.015) {
        y += (Math.sin(ang * 2.0 + 0.7) * 0.0065 + Math.cos(ang * 3.0 - 0.5) * 0.0035) * ((hFrac - 0.88) / 0.12);
      }
      const wobble = 1.0 + Math.sin(ang * 3.0 + y * 14.0) * 0.014;
      x *= wobble;
      z *= wobble;
      pos.setXYZ(i, x, y, z);
    }
    g.computeVertexNormals();
    return g;
  })();

  const waxMat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    map: waxMaps.map,
    bumpMap: waxMaps.bumpMap,
    bumpScale: 0.0035,
    roughness: 0.48,
    metalness: 0.0,
    emissive: 0x3b1e06,
    emissiveIntensity: 0.18,
  });
  const wax = new THREE.Mesh(waxGeo, waxMat);
  wax.position.y = WAX_BASE;
  rig.add(wax);

  // Translucent subsurface honey-amber glow overlay on the upper taper
  const sssUniforms = {
    uFlame: { value: 1.0 },
  };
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
        float topGlow = pow(smoothstep(0.36, 1.0, vH), 2.15);
        float rimGlow = pow(1.0 - max(dot(normalize(vNormalW), normalize(vViewDir)), 0.0), 1.6);
        float midSoft = topGlow * (0.68 + 0.55 * rimGlow);
        vec3 amber = mix(vec3(0.75, 0.28, 0.04), vec3(1.45, 0.88, 0.28), smoothstep(0.68, 1.0, vH));
        gl_FragColor = vec4(amber * midSoft * (0.68 + 0.34 * uFlame), midSoft * 0.72);
      }
    `,
  });
  const waxSSS = new THREE.Mesh(waxGeo, sssMat);
  waxSSS.scale.set(1.008, 1.001, 1.008);
  waxSSS.position.y = WAX_BASE;
  rig.add(waxSSS);

  // Glossy molten wax pool inside the concave cup
  const poolMat = new THREE.MeshStandardMaterial({
    color: 0xe6a746,
    roughness: 0.09,
    metalness: 0.0,
    emissive: 0xd47d1e,
    emissiveIntensity: 0.75,
  });
  const pool = new THREE.Mesh(new THREE.CircleGeometry(0.032, 28), poolMat);
  pool.rotation.x = -Math.PI / 2;
  pool.position.y = WAX_BASE + 0.422;
  rig.add(pool);

  // ---- Sculpted 3D wax drips trickling down from the melted rim
  const dripMat = new THREE.MeshStandardMaterial({
    color: 0xf0d6a0,
    roughness: 0.26,
    metalness: 0.0,
    emissive: 0x7c4512,
    emissiveIntensity: 0.42,
  });
  const dripSpecs = [
    { ang: -0.35, len: 0.145, r: 0.0068 },
    { ang: 0.58, len: 0.088, r: 0.0056 },
    { ang: 1.55, len: 0.175, r: 0.0062 },
    { ang: 2.38, len: 0.072, r: 0.005 },
    { ang: -1.42, len: 0.118, r: 0.006 },
    { ang: -2.25, len: 0.062, r: 0.0046 },
  ];
  dripSpecs.forEach((d) => {
    const startY = WAX_TOP - 0.01 + Math.sin(d.ang * 2.0 + 0.7) * 0.004;
    const rad = 0.0418;
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(Math.cos(d.ang) * (rad - 0.006), startY + 0.002, Math.sin(d.ang) * (rad - 0.006)),
      new THREE.Vector3(Math.cos(d.ang) * (rad + 0.0018), startY - d.len * 0.25, Math.sin(d.ang) * (rad + 0.0018)),
      new THREE.Vector3(Math.cos(d.ang + 0.04) * (rad + 0.0024), startY - d.len * 0.65, Math.sin(d.ang + 0.04) * (rad + 0.0024)),
      new THREE.Vector3(Math.cos(d.ang + 0.02) * (rad + 0.0022), startY - d.len, Math.sin(d.ang + 0.02) * (rad + 0.0022)),
    ]);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 14, d.r * 0.72, 8, false), dripMat);
    rig.add(tube);
    // Teardrop bead at end of drip
    const bead = new THREE.Mesh(new THREE.SphereGeometry(d.r * 1.1, 10, 10), dripMat);
    bead.scale.set(0.95, 1.32, 0.95);
    bead.position.set(
      Math.cos(d.ang + 0.02) * (rad + 0.002),
      startY - d.len,
      Math.sin(d.ang + 0.02) * (rad + 0.002)
    );
    rig.add(bead);
  });

  // ---- Curved braided charred wick + tiny glowing ember tip
  const wickBaseY = WAX_BASE + 0.419;
  const wickCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.0, wickBaseY, 0.0),
    new THREE.Vector3(0.0018, wickBaseY + 0.018, 0.0),
    new THREE.Vector3(0.0055, wickBaseY + 0.036, 0.001),
    new THREE.Vector3(0.0095, wickBaseY + 0.049, 0.0015),
  ]);
  const wick = new THREE.Mesh(
    new THREE.TubeGeometry(wickCurve, 12, 0.003, 8, false),
    new THREE.MeshStandardMaterial({ color: 0x110b08, roughness: 0.95 })
  );
  rig.add(wick);

  const emberMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(2.4, 0.72, 0.14),
    toneMapped: false,
  });
  const ember = new THREE.Mesh(new THREE.SphereGeometry(0.0046, 10, 10), emberMat);
  ember.position.set(0.0095, wickBaseY + 0.049, 0.0015);
  rig.add(ember);

  // ---- Physically-inspired volumetric GLSL flame
  const flameH = 0.158;
  const flameGeo = (() => {
    const pts = [];
    const steps = 24;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const belly = Math.pow(Math.sin(Math.PI * Math.pow(t, 0.56)), 0.88);
      const r = belly * 0.0335 * (1.0 - 0.18 * t);
      pts.push(new THREE.Vector2(Math.max(r, 0.0), t * flameH));
    }
    return new THREE.LatheGeometry(pts, 28);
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
        float bend = vH * vH;
        p.x += uSway * bend * 0.095 + sin(uTime * 3.1 - vH * 4.8) * bend * 0.009;
        p.z += cos(uTime * 2.4 - vH * 4.2) * bend * 0.006;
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
        float edge = pow(ndotv, 1.15);
        float core = pow(ndotv, 2.8) * smoothstep(0.08, 0.34, vH) * (1.0 - smoothstep(0.55, 0.94, vH));

        vec3 blueBase = vec3(0.28, 0.56, 2.35);
        vec3 deepOrange = vec3(2.05, 0.42, 0.05);
        vec3 warmGold = vec3(2.75, 1.38, 0.22);
        vec3 creamCore = vec3(3.3, 2.85, 1.85);

        vec3 col = mix(blueBase, deepOrange, smoothstep(0.03, 0.23, vH));
        col = mix(col, warmGold, smoothstep(0.18, 0.52, vH) * (0.45 + 0.55 * ndotv));
        col = mix(col, creamCore, core * 1.15);

        float tipFade = 1.0 - smoothstep(0.68, 1.0, vH);
        float baseFade = smoothstep(0.0, 0.06, vH);
        float alpha = edge * tipFade * baseFade * 0.96;

        float pulse = 0.95 + 0.08 * sin(uTime * 5.2 + vH * 7.0);
        gl_FragColor = vec4(col * uFlicker * pulse, alpha);
      }
    `,
  });
  const flame = new THREE.Mesh(flameGeo, flameMat);
  flame.position.set(0.004, wickBaseY + 0.022, 0.0);
  rig.add(flame);

  // Subtle incandescent inner wick core for extra depth
  const coreMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(3.4, 2.9, 1.8),
    transparent: true,
    opacity: 0.92,
    depthWrite: false,
    toneMapped: false,
  });
  const innerCore = new THREE.Mesh(flameGeo, coreMat);
  innerCore.scale.set(0.34, 0.42, 0.34);
  innerCore.position.set(0.005, wickBaseY + 0.036, 0.0);
  rig.add(innerCore);

  // ---- Three layered additive glow sprites (tight corona, mid amber bloom, wide atmospheric haze)
  const makeGlowSprite = (stops, scale) => {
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
    sp.position.set(0.004, wickBaseY + 0.095, 0.0);
    rig.add(sp);
    return sp;
  };

  const glowCorona = makeGlowSprite([
    [0.0, "rgba(255, 240, 185, 0.72)"],
    [0.24, "rgba(255, 175, 72, 0.34)"],
    [0.6, "rgba(255, 110, 22, 0.06)"],
    [1.0, "rgba(255, 80, 10, 0.0)"],
  ], 0.5);

  const glowMid = makeGlowSprite([
    [0.0, "rgba(255, 186, 84, 0.36)"],
    [0.32, "rgba(255, 128, 34, 0.14)"],
    [0.72, "rgba(185, 68, 12, 0.03)"],
    [1.0, "rgba(120, 38, 6, 0.0)"],
  ], 1.4);

  const glowWide = makeGlowSprite([
    [0.0, "rgba(255, 145, 52, 0.22)"],
    [0.4, "rgba(195, 85, 20, 0.08)"],
    [0.8, "rgba(110, 36, 8, 0.015)"],
    [1.0, "rgba(60, 18, 4, 0.0)"],
  ], 3.15);

  // ---- Local warm bounce light so the antique brass saucer & bobeche gleam authentically
  const localLight = new THREE.PointLight(0xffa648, 0.62, 0.88, 2);
  localLight.position.set(0.0, wickBaseY + 0.08, 0.06);
  localLight.castShadow = false;
  rig.add(localLight);

  // Pre-allocated colors for zero-GC blackbody color-temperature shift
  const colCool = new THREE.Color(0xff8628);
  const colWarm = new THREE.Color(0xffb45c);
  const colRead = new THREE.Color(0xffbe74);

  function update({ time, reading, aspect }) {
    const portrait = aspect < 0.8;

    // Responsive placement: on portrait phones, bring the candle cleanly into the lower-right foreground
    // on the dark oak table below the center book (never off-screen or half-behind the book).
    if (portrait && !reading) {
      rig.position.set(-0.18, 0.0, 0.55);
      rig.scale.setScalar(0.84);
    } else {
      rig.position.set(0.0, 0.05, 0.0);
      rig.scale.setScalar(1.0);
    }

    // Slow, organic multi-harmonic flicker with occasional gentle draft dips (never a strobe)
    const t = time;
    const slow = 0.5 + 0.5 * Math.sin(t * 1.45 + 1.2 * Math.sin(t * 0.53));
    const breath = Math.sin(t * 2.15 + Math.sin(t * 0.82) * 1.8);
    const gust = Math.pow(Math.max(0.0, Math.sin(t * 0.31 + 1.9 * Math.sin(t * 0.19))), 7.0);
    const micro = Math.sin(t * 7.8) * 0.011 + Math.sin(t * 11.3) * 0.006;

    const fl = reduce ? 1.0 : 1.0 + 0.04 * breath + 0.03 * (slow - 0.5) * 2.0 - 0.11 * gust + micro * (1.0 - gust);
    const sway = reduce ? 0.0 : Math.sin(t * 0.95 + Math.sin(t * 0.42)) * 0.28 + gust * 0.45;
    const k = portrait ? 0.52 : 1.0;

    // Update flame shader & inner core
    flameUniforms.uTime.value = reduce ? 0.0 : t;
    flameUniforms.uSway.value = sway;
    flameUniforms.uFlicker.value = fl;
    flame.scale.set(1.0 - gust * 0.12, 1.0 + 0.42 * (fl - 1.0), 1.0 - gust * 0.12);

    innerCore.scale.set(0.33 * (1.0 + 0.15 * (fl - 1.0)), 0.42 * (1.0 + 0.25 * (fl - 1.0)), 0.33);
    innerCore.position.x = 0.005 + sway * 0.012;

    // Subtle subsurface & molten pool breathing
    sssUniforms.uFlame.value = fl;
    poolMat.emissiveIntensity = 0.7 + 0.22 * (fl - 1.0) + 0.08;
    emberMat.color.setRGB(2.4 * fl, 0.72 * fl, 0.14 * fl);

    // Layered atmospheric glow sprites
    glowCorona.material.opacity = 0.92 * fl;
    glowMid.material.opacity = 0.88 * fl;
    glowWide.material.opacity = 0.78 * fl;
    glowCorona.position.x = 0.004 + sway * 0.025;
    glowMid.position.x = 0.004 + sway * 0.025;
    glowWide.position.x = 0.004 + sway * 0.018;

    // Local chamberstick brass bounce light
    localLight.intensity = 0.62 * fl;
    localLight.position.x = sway * 0.03;

    // Drive main shelf key light with subtle blackbody color shift & flame-tip drift
    const tempT = Math.min(Math.max((fl - 0.88) / 0.22, 0.0), 1.0);
    if (reading) {
      key.color.copy(colRead);
      key.position.set(2.0 + sway * 0.18, 2.55, 1.2);
      key.intensity = 18.5 * (0.97 + 0.03 * fl);
    } else {
      key.color.copy(colCool).lerp(colWarm, tempT);
      key.position.set(
        candle.position.x + rig.position.x + sway * 0.08,
        (wickBaseY + 0.11) * rig.scale.y + rig.position.y,
        candle.position.z + rig.position.z
      );
      key.intensity = 16.5 * k * fl;
    }
  }

  return { group: candle, update };
}
