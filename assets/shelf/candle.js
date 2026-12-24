// The candle: a brass holder, ivory wax, a warm flame, a soft glow, and the one point light it throws.
// Written to be replaceable: shelf.js only uses the interface below, so another candle can drop in.
//
//   createCandle({ THREE, mk, key, reduce }) -> { group, update }
//     THREE   the three.js module
//     mk      mk(w, h) -> [canvas, 2d context]; makes small drawing surfaces
//     key     the THREE.PointLight the candle drives (position, intensity)
//     reduce  true when the reader asked for reduced motion: the flame then stays still
//   group     THREE.Group with its origin at the base of the holder; shelf.js sets group.position and group.visible
//   update({ time, reading, aspect })
//             called once per frame while the group is visible: time in seconds, reading = the open book is showing,
//             aspect = canvas width / height (phones are below .8). It moves the flame and sets key.position and key.intensity.
export function createCandle({ THREE, mk, key, reduce }) {
  const candle = new THREE.Group();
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


  function update({ time, reading, aspect }) {
      const t = time; const slow = .5 + .5 * Math.sin(t * 1.7 + 1.3 * Math.sin(t * .63)); const gust = Math.max(0, Math.sin(t * .37 + 2.1 * Math.sin(t * .21))) ** 6;
      const fl = reduce ? 1 : 1 + .045 * Math.sin(t * 2.3 + Math.sin(t * .9) * 2) + .035 * (slow - .5) * 2 - .09 * gust + .012 * Math.sin(t * 13.1) * (1 - gust);
      const k = aspect < .8 ? .4 : 1; const sway = reduce ? 0 : Math.sin(t * 1.1 + Math.sin(t * .5)) * .035 + gust * .03;
      flame.scale.set(1 - .05 * (fl - 1) * 6 - gust * .15, 1 + .5 * (fl - 1), 1 - .05 * (fl - 1) * 6); flame.rotation.z = sway * 3; core.scale.setScalar(.55 * (1 + .25 * (fl - 1))); core.rotation.z = sway * 3; glow.material.opacity = .85 * fl;
      if (reading) { key.position.set(2 + sway * 2, 2.6, 1.2); key.intensity = 20 * fl; } else { key.position.set(candle.position.x + sway, .78, candle.position.z); key.intensity = 15 * k * fl; }
    
  }
  return { group: candle, update };
}
