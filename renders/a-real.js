// Fotorealistische render-pijplijn voor de tool-renders (ronde 6).
//
// - Progressieve accumulatie: per frame een licht verschoven zon (zachte schaduwen), een paar
//   schaduwende 'hemel-lichten' uit willekeurige richtingen (hemel- en grondlicht mét occlusie,
//   dus echte ambient occlusion), subpixel-jitter (anti-aliasing) en een dunne-lens-camera
//   (scherptediepte). Na N frames is dat een gemiddelde zoals bij path tracing.
// - Nabewerking als in een camera: belichting, filmische tooncurve, lichte bloei/sluier,
//   vignettering, tonvervorming, chromatische aberratie en sensorruis.
// - Materialen en aankleding: losse bakstenen met voegen, gelakt hout met kwaststreken,
//   verfblik, kwast, afplaktape, kleurwaaier, stucloper, rolmaat, verfbak met roller.
import * as THREE from 'three';
import * as C from './a-common.js';

export { THREE, C };
export const RW = C.RENDER_W, RH = C.RENDER_H;

// Geen diffuus licht uit de omgevingskaart (dat is licht zónder occlusie en maakt alles vlak);
// diffuus licht komt uit de bemonsterde hemel-lichten. Spiegelingen blijven uit de omgevingskaart.
THREE.ShaderChunk.lights_fragment_maps = THREE.ShaderChunk.lights_fragment_maps.replace(
  'iblIrradiance += getIBLIrradiance( geometryNormal );', '');

const params = new URLSearchParams(location.search);
export const AUTO = params.get('auto') === '1';
export const SAMPLES = +(params.get('n') || 0);

/* ------------------------------------------------------------------ */
/* Ruis en texturen                                                     */
/* ------------------------------------------------------------------ */

const smooth = (t) => t * t * (3 - 2 * t);

/** Tegelbare value-noise (Float32Array S*S, 0..1), cx x cy cellen. */
export function tileNoise(S, cx, cy, seed) {
  const R = C.rng(seed);
  const g = new Float32Array(cx * cy);
  for (let i = 0; i < g.length; i++) g[i] = R();
  const out = new Float32Array(S * S);
  for (let y = 0; y < S; y++) {
    const fy = y * cy / S, y0 = Math.floor(fy), ty = smooth(fy - y0), y1 = (y0 + 1) % cy;
    for (let x = 0; x < S; x++) {
      const fx = x * cx / S, x0 = Math.floor(fx), tx = smooth(fx - x0), x1 = (x0 + 1) % cx;
      const a = g[y0 * cx + x0], b = g[y0 * cx + x1], c = g[y1 * cx + x0], d = g[y1 * cx + x1];
      out[y * S + x] = (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty;
    }
  }
  return out;
}

export function fbmTile(S, cells, oct, seed, aniso = [1, 1], gain = 0.5) {
  const out = new Float32Array(S * S);
  let amp = 1, tot = 0;
  for (let o = 0; o < oct; o++) {
    const cx = Math.min(S, Math.max(1, Math.round(cells * aniso[0] * 2 ** o)));
    const cy = Math.min(S, Math.max(1, Math.round(cells * aniso[1] * 2 ** o)));
    const n = tileNoise(S, cx, cy, seed * 31 + o * 7);
    for (let i = 0; i < out.length; i++) out[i] += n[i] * amp;
    tot += amp; amp *= gain;
  }
  for (let i = 0; i < out.length; i++) out[i] /= tot;
  return out;
}

function arrToCanvas(S, fn) {
  const c = C.canvas(S, S), x = c.getContext('2d');
  const img = x.createImageData(S, S);
  for (let i = 0; i < S * S; i++) {
    const [r, g, b] = fn(i);
    img.data[i * 4] = Math.max(0, Math.min(255, r * 255));
    img.data[i * 4 + 1] = Math.max(0, Math.min(255, g * 255));
    img.data[i * 4 + 2] = Math.max(0, Math.min(255, b * 255));
    img.data[i * 4 + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  return c;
}

/** Hoogte-array -> normal-map-canvas (tegelbaar). */
export function heightToNormalArr(S, h, strength) {
  return arrToCanvas(S, (i) => {
    const x = i % S, y = (i / S) | 0;
    const H = (a, b) => h[((b + S) % S) * S + ((a + S) % S)];
    const dx = (H(x + 1, y) - H(x - 1, y)) * strength, dy = (H(x, y + 1) - H(x, y - 1)) * strength;
    const l = Math.hypot(dx, dy, 1);
    return [(-dx / l) * 0.5 + 0.5, (dy / l) * 0.5 + 0.5, (1 / l) * 0.5 + 0.5];
  });
}

const grayTex = (S, arr, color, rep) => C.tex(arrToCanvas(S, (i) => [arr[i], arr[i], arr[i]]), color, rep);

/**
 * UV's per instantie: lokale coördinaten (meters) x schaal, plus een willekeurige verschuiving
 * per instantie, zodat elke steen/tegel een eigen stukje textuur krijgt.
 */
export function instancedUV(mat, scale) {
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
      #ifdef USE_INSTANCING
        vec3 _ip = instanceMatrix[3].xyz;
      #else
        vec3 _ip = (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
      #endif
      vec2 _off = fract(sin(vec2(dot(_ip, vec3(12.9898, 78.233, 37.719)), dot(_ip, vec3(39.346, 11.135, 83.155)))) * 43758.5453);
      vec3 _an = abs(normal);
      vec2 _luv = _an.z > 0.5 ? position.xy : (_an.y > 0.5 ? position.xz : position.zy);
      vec2 _uv = _luv * ${scale.toFixed(4)} + _off;
      #ifdef USE_MAP
        vMapUv = _uv;
      #endif
      #ifdef USE_NORMALMAP
        vNormalMapUv = _uv;
      #endif
      #ifdef USE_ROUGHNESSMAP
        vRoughnessMapUv = _uv;
      #endif`);
  };
  mat.customProgramCacheKey = () => 'iuv' + scale;
  return mat;
}

/* ------------------------------------------------------------------ */
/* Geometrie                                                            */
/* ------------------------------------------------------------------ */

/** Doos met afgeschuinde/afgeronde randen (r) en optionele onregelmatigheid. */
export function roundedBox(w, h, d, r, opts = {}) {
  const { seed = 0, wobble = 0 } = opts;
  const g = new THREE.BoxGeometry(1, 1, 1, 3, 3, 3);
  const p = g.attributes.position;
  const half = [w / 2, h / 2, d / 2];
  const map = (v, hf) => {
    const s = Math.sign(v), a = Math.abs(v);
    return s * (a > 0.4 ? hf : hf - r); // 0.5 -> rand, 1/6 -> rand - r
  };
  const v = new THREE.Vector3(), inner = new THREE.Vector3();
  const R = C.rng(seed + 1);
  const ph = [R() * 10, R() * 10, R() * 10];
  for (let i = 0; i < p.count; i++) {
    v.set(map(p.getX(i), half[0]), map(p.getY(i), half[1]), map(p.getZ(i), half[2]));
    inner.set(
      Math.max(-half[0] + r, Math.min(half[0] - r, v.x)),
      Math.max(-half[1] + r, Math.min(half[1] - r, v.y)),
      Math.max(-half[2] + r, Math.min(half[2] - r, v.z)));
    const o = v.clone().sub(inner);
    if (o.lengthSq() > 1e-12) v.copy(inner).addScaledVector(o.normalize(), r);
    if (wobble) {
      const n = C.noise3(v.x * 9 + ph[0], v.y * 9 + ph[1], v.z * 9 + ph[2]) - 0.5;
      v.multiplyScalar(1 + n * wobble);
    }
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  return g;
}

export function mesh(geo, mat, x = 0, y = 0, z = 0, opts = {}) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = opts.cast !== false; m.receiveShadow = true;
  return m;
}

/** Afgeronde doos als mesh, met wereld-UV's (meters). */
export function rbox(w, h, d, mat, x, y, z, r = 0.003, opts = {}) {
  const g = roundedBox(w, h, d, Math.min(r, w / 2.1, h / 2.1, d / 2.1), opts);
  g.translate(x, y, z);
  C.worldUV(g);
  return mesh(g, mat, 0, 0, 0, opts);
}

/* ------------------------------------------------------------------ */
/* Materialen                                                           */
/* ------------------------------------------------------------------ */

let _cache = {};
const once = (k, f) => (_cache[k] ??= f());

// Kwaststreken + sinaasappelhuid in de lak. dir 'u' = streken horizontaal, 'v' = verticaal.
function strokeMaps(dir, strength = 1) {
  return once('stroke' + dir + strength, () => {
    const S = 512;
    const streak = fbmTile(S, 3, 5, dir === 'u' ? 11 : 12, dir === 'u' ? [1, 22] : [22, 1], 0.6);
    const peel = fbmTile(S, 40, 3, 13);
    const h = new Float32Array(S * S);
    for (let i = 0; i < h.length; i++) h[i] = streak[i] * 0.8 + peel[i] * 0.35;
    const rough = new Float32Array(S * S);
    for (let i = 0; i < h.length; i++) rough[i] = 0.75 + (streak[i] - 0.5) * 0.35;
    return {
      normalMap: C.tex(heightToNormalArr(S, h, 1.7 * strength), false, [0.22, 0.22]),
      roughnessMap: grayTex(S, rough, false, [0.22, 0.22]),
    };
  });
}

/**
 * Gelakt hout. opts: dir ('u'|'v'), roughness, wet (verse, natte laag), old (verweerd, krijtend
 * met haarscheurtjes).
 */
export function paint(hex, opts = {}) {
  const { dir = 'u', wet = false, old = false } = opts;
  const m = strokeMaps(dir, wet ? 1.3 : 1);
  const mat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color(hex),
    roughness: opts.roughness ?? (wet ? 0.16 : old ? 0.62 : 0.34),
    roughnessMap: m.roughnessMap,
    normalMap: m.normalMap,
    normalScale: new THREE.Vector2(wet ? 0.28 : 0.22, wet ? 0.28 : 0.22),
    clearcoat: wet ? 0.6 : 0, clearcoatRoughness: 0.08,
    envMapIntensity: old ? 0.5 : 1,
  });
  if (old) {
    const o = oldPaintMaps();
    mat.map = o.map; mat.normalMap = o.normalMap; mat.normalScale.set(0.6, 0.6);
  }
  return mat;
}

function oldPaintMaps() {
  return once('oldpaint', () => {
    const S = 1024;
    const mott = fbmTile(S, 6, 5, 21);
    const c = arrToCanvas(S, (i) => { const v = 0.9 + (mott[i] - 0.5) * 0.18; return [v, v, v * 0.98]; });
    const x = c.getContext('2d');
    const hc = C.canvas(S, S), hx = hc.getContext('2d');
    hx.fillStyle = '#808080'; hx.fillRect(0, 0, S, S);
    const R = C.rng(5);
    // haarscheurtjes (craquelé)
    for (let k = 0; k < 140; k++) {
      let px = R() * S, py = R() * S, a = R() * Math.PI * 2;
      x.strokeStyle = `rgba(70,60,45,${0.15 + R() * 0.25})`; hx.strokeStyle = 'rgba(0,0,0,0.8)';
      x.lineWidth = hx.lineWidth = 0.8 + R();
      x.beginPath(); hx.beginPath(); x.moveTo(px, py); hx.moveTo(px, py);
      for (let s = 0; s < 8; s++) { a += (R() - 0.5) * 1.2; px += Math.cos(a) * 9; py += Math.sin(a) * 9; x.lineTo(px, py); hx.lineTo(px, py); }
      x.stroke(); hx.stroke();
    }
    // vuil in de onderste rand
    const sh = hx.getImageData(0, 0, S, S).data;
    const h = new Float32Array(S * S);
    for (let i = 0; i < h.length; i++) h[i] = sh[i * 4] / 255 + (mott[i] - 0.5) * 0.3;
    return { map: C.tex(c, true, [0.3, 0.3]), normalMap: C.tex(heightToNormalArr(S, h, 2.5), false, [0.3, 0.3]) };
  });
}

/** Glas: helder, spiegelt de straat (omgevingskaart), het interieur schemert erdoor. */
export function glass() {
  return new THREE.MeshPhysicalMaterial({
    color: '#0d1114', metalness: 0, roughness: 0.02, ior: 1.52, specularIntensity: 1,
    envMapIntensity: 1.5, transparent: true, opacity: 0.62, depthWrite: false,
  });
}

/** Baksteen-detailtexturen (grijswaarden; de kleur komt per steen uit de instantiekleur). */
function brickDetail() {
  return once('brickdetail', () => {
    const S = 512;
    const R = C.rng(77);
    const mott = fbmTile(S, 4, 5, 31), fine = fbmTile(S, 64, 2, 32);
    const alb = new Float32Array(S * S), h = new Float32Array(S * S), ro = new Float32Array(S * S);
    for (let i = 0; i < alb.length; i++) {
      alb[i] = 0.84 + (mott[i] - 0.5) * 0.3 + (fine[i] - 0.5) * 0.08;
      h[i] = (fine[i] - 0.5) * 0.35 + (mott[i] - 0.5) * 0.9;
      ro[i] = 0.82 + (fine[i] - 0.5) * 0.2;
    }
    // zandkorrels, putjes en sintervlekjes
    for (let k = 0; k < 2200; k++) {
      const x = (R() * S) | 0, y = (R() * S) | 0, r = R() < 0.9 ? 0 : 1, dark = R() < 0.55;
      for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
        const i = ((y + dy + S) % S) * S + ((x + dx + S) % S);
        alb[i] *= dark ? 0.7 + R() * 0.2 : 1.08;
        h[i] -= dark ? 0.5 : -0.15;
      }
    }
    for (let i = 0; i < alb.length; i++) alb[i] = Math.min(1, alb[i]);
    return {
      map: grayTex(S, alb, true), normalMap: C.tex(heightToNormalArr(S, h, 1.6), false),
      roughnessMap: grayTex(S, ro, false),
    };
  });
}

export function brickMat() {
  const d = brickDetail();
  const m = new THREE.MeshStandardMaterial({ ...d, roughness: 1, envMapIntensity: 0.35, normalScale: new THREE.Vector2(0.7, 0.7) });
  return instancedUV(m, 1 / 0.25);
}

export function mortarMat(hex = '#a49d90') {
  return once('mortar' + hex, () => {
    const S = 512, R = C.rng(8);
    const n = fbmTile(S, 8, 5, 41), f = fbmTile(S, 128, 1, 42);
    const base = new THREE.Color(hex);
    const c = arrToCanvas(S, (i) => {
      const v = 0.92 + (n[i] - 0.5) * 0.25 + (f[i] - 0.5) * 0.3;
      return [base.r * v * 1.0, base.g * v, base.b * v];
    });
    // donkere en lichte zandkorrels
    const x = c.getContext('2d');
    for (let k = 0; k < 7000; k++) { x.fillStyle = R() < 0.5 ? `rgba(40,35,30,${R() * 0.4})` : `rgba(255,250,235,${R() * 0.35})`; x.fillRect(R() * S, R() * S, 1 + R() * 1.5, 1 + R() * 1.5); }
    const h = new Float32Array(S * S);
    for (let i = 0; i < h.length; i++) h[i] = f[i] * 0.8 + n[i] * 0.4;
    return new THREE.MeshStandardMaterial({ map: C.tex(c, true, [0.12, 0.12]), normalMap: C.tex(heightToNormalArr(S, h, 4), false, [0.12, 0.12]), roughness: 0.97, envMapIntensity: 0.25 });
  });
}

/** Grijze betontegel / stoeptegel (detail, kleur per instantie). */
export function concreteTileMat() {
  return once('ctile', () => {
    const S = 512, R = C.rng(9);
    const n = fbmTile(S, 5, 5, 51), f = fbmTile(S, 96, 2, 52);
    const alb = new Float32Array(S * S), h = new Float32Array(S * S);
    for (let i = 0; i < alb.length; i++) { alb[i] = 0.82 + (n[i] - 0.5) * 0.3 + (f[i] - 0.5) * 0.22; h[i] = f[i] * 0.6 + n[i] * 0.2; }
    for (let k = 0; k < 6000; k++) {
      const x = (R() * S) | 0, y = (R() * S) | 0, i = y * S + x, dark = R() < 0.6;
      alb[i] *= dark ? 0.55 : 1.15; h[i] += dark ? -0.6 : 0.3;
    }
    // groene aanslag/vuil-vlekken
    const ro = new Float32Array(S * S);
    for (let i = 0; i < ro.length; i++) { alb[i] = Math.min(1, alb[i]); ro[i] = 0.9 + (f[i] - 0.5) * 0.1; }
    const m = new THREE.MeshStandardMaterial({ map: grayTex(S, alb, true), normalMap: C.tex(heightToNormalArr(S, h, 2.5), false), roughnessMap: grayTex(S, ro, false), roughness: 1, envMapIntensity: 0.3 });
    return instancedUV(m, 1 / 0.3);
  });
}

/** Blauwe hardsteen (dorpel, stoep): donker, fijne fossielvlekjes, licht gezoet. */
export function bluestoneMat() {
  return once('bluestone', () => {
    const S = 1024, R = C.rng(10);
    const n = fbmTile(S, 6, 6, 61), f = fbmTile(S, 160, 2, 62);
    const c = arrToCanvas(S, (i) => { const v = 0.4 + (n[i] - 0.5) * 0.1 + (f[i] - 0.5) * 0.05; return [v * 0.95, v, v * 1.04]; });
    const x = c.getContext('2d');
    for (let k = 0; k < 1500; k++) { x.fillStyle = `rgba(200,205,210,${R() * 0.25})`; x.beginPath(); x.arc(R() * S, R() * S, 0.5 + R() * 2, 0, 7); x.fill(); }
    const h = new Float32Array(S * S);
    const fr = fbmTile(S, 2, 3, 63, [1, 90], 0.6);
    for (let i = 0; i < h.length; i++) h[i] = f[i] * 0.25 + n[i] * 0.3 + fr[i] * 0.5;
    return new THREE.MeshStandardMaterial({ map: C.tex(c, true, [0.5, 0.5]), normalMap: C.tex(heightToNormalArr(S, h, 1.6), false, [0.5, 0.5]), roughness: 0.62, envMapIntensity: 0.6 });
  });
}

/* ------------------------------------------------------------------ */
/* Metselwerk en bestrating met losse elementen                         */
/* ------------------------------------------------------------------ */

// Nederlandse rode waalformaat-stenen: kleurpalet (sRGB) met wat donkere, gesinterde koppen.
const BRICK_PALETTE = ['#7d3b2b', '#8a4431', '#6f3527', '#94503a', '#5f2e24', '#83402f', '#9b5a40', '#74382c', '#a3613f', '#6a3a30'];
const DARK_PALETTE = ['#3f2a26', '#4a302a', '#352421', '#523631', '#40302c'];

function variants(make, n) { return Array.from({ length: n }, (_, i) => make(i)); }

/**
 * Instanced elementen verdeeld over een paar vormvarianten.
 * items: [{ pos, rotY?, rotZ?, rotX?, scale?: [x,y,z], color }]
 */
function instanced(geos, mat, items) {
  const g = new THREE.Group();
  const groups = geos.map(() => []);
  items.forEach((it, i) => groups[(it.v ?? i) % geos.length].push(it));
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), col = new THREE.Color();
  groups.forEach((list, k) => {
    if (!list.length) return;
    const im = new THREE.InstancedMesh(geos[k], mat, list.length);
    list.forEach((it, i) => {
      e.set(it.rotX ?? 0, it.rotY ?? 0, it.rotZ ?? 0);
      q.setFromEuler(e);
      s.set(...(it.scale ?? [1, 1, 1]));
      m4.compose(it.pos, q, s);
      im.setMatrixAt(i, m4);
      im.setColorAt(i, col.set(it.color));
    });
    im.castShadow = true; im.receiveShadow = true;
    g.add(im);
  });
  return g;
}

/**
 * Gevel van losse stenen in halfsteensverband, met verdiepte voegen, rollagen boven de openingen
 * en een donkere plint. Oorsprong: gevelvlak z=0, wereld-x. holes: [x, y, w, h] relatief aan x0.
 */
export function brickWall({ x0, w, h, holes = [], wallT = 0.3, seed = 1, plinth = 0.5, palette = BRICK_PALETTE, mortar = '#a49d90', yStart = 0 }) {
  const g = new THREE.Group();
  const R = C.rng(seed);
  const bw = 0.21, bh = 0.05, bd = 0.1, px = 0.222, py = 0.0625;
  const geos = variants((i) => roundedBox(bw, bh, bd, 0.005, { seed: seed * 10 + i, wobble: 0.02 }), 6);
  const sold = variants((i) => roundedBox(bh, bw, bd, 0.004, { seed: seed * 20 + i, wobble: 0.012 }), 4);
  const items = [], sitems = [];
  const pick = (y) => {
    const dark = y < plinth;
    const pal = dark ? DARK_PALETTE : palette;
    const c = new THREE.Color(pal[(R() * pal.length) | 0]);
    c.offsetHSL((R() - 0.5) * 0.012, (R() - 0.5) * 0.06, (R() - 0.5) * 0.05);
    if (!dark && R() < 0.06) c.lerp(new THREE.Color('#3a2522'), 0.45); // gesinterde steen
    return c;
  };
  // rollaag-zones boven de openingen
  const soldZones = holes.map(([hx, hy, hw, hh]) => [hx - 0.06, hx + hw + 0.06, hy + hh, hy + hh + 0.222]);
  const blocked = (a, b, yc) => {
    for (const [hx, hy, hw, hh] of holes) if (yc > hy - 0.01 && yc < hy + hh + 0.01 && b > hx && a < hx + hw) return [hx, hx + hw];
    for (const [za, zb, ya, yb] of soldZones) if (yc > ya && yc < yb && b > za && a < zb) return [za, zb];
    return null;
  };
  const rows = Math.ceil((h - yStart) / py);
  for (let r = 0; r < rows; r++) {
    const yc = yStart + r * py + py / 2;
    if (yc + bh / 2 > h) break;
    const off = (r % 2) * px / 2;
    const gx0 = x0, gx1 = x0 + w;
    for (let k = Math.floor((gx0 - off) / px) - 1; k * px + off < gx1; k++) {
      let a = k * px + off + 0.006, b = a + bw;
      a = Math.max(a, gx0); b = Math.min(b, gx1);
      if (b - a < 0.02) continue;
      // openingen en rollagen uitsparen (lokaal t.o.v. x0)
      let la = a - x0, lb = b - x0;
      const bl = blocked(la, lb, yc);
      if (bl) {
        // stuk links of rechts van de opening laten staan
        const left = [la, Math.min(lb, bl[0] - 0.006)], right = [Math.max(la, bl[1] + 0.006), lb];
        for (const [p, q] of [left, right]) if (q - p > 0.02 && !blocked(p, q, yc)) {
          items.push({ pos: new THREE.Vector3(x0 + (p + q) / 2 + (R() - 0.5) * 0.002, yc + (R() - 0.5) * 0.002, -bd / 2 + (R() - 0.5) * 0.003), rotZ: (R() - 0.5) * 0.008, rotY: (R() - 0.5) * 0.01, scale: [(q - p) / bw, 1, 1], color: pick(yc), v: (R() * 6) | 0 });
        }
        continue;
      }
      items.push({ pos: new THREE.Vector3(x0 + (la + lb) / 2 + (R() - 0.5) * 0.002, yc + (R() - 0.5) * 0.002, -bd / 2 + (R() - 0.5) * 0.003), rotZ: (R() - 0.5) * 0.008, rotY: (R() - 0.5) * 0.01, scale: [(lb - la) / bw, 1, 1], color: pick(yc), v: (R() * 6) | 0 });
    }
  }
  // rollagen: staande stenen, kop naar voren
  for (const [za, zb, ya] of soldZones) {
    const n = Math.round((zb - za) / 0.0625);
    const step = (zb - za) / n;
    for (let i = 0; i < n; i++) {
      sitems.push({ pos: new THREE.Vector3(x0 + za + step * (i + 0.5), ya + 0.006 + bw / 2, -bd / 2 + 0.004), color: pick(1), v: (R() * 4) | 0 });
    }
  }
  const mat = brickMat();
  g.add(instanced(geos, mat, items));
  if (sitems.length) g.add(instanced(sold, mat, sitems));
  // voegwerk: wand iets achter het steenvlak, met gaten voor de openingen
  const shape = new THREE.Shape();
  shape.moveTo(0, 0); shape.lineTo(w, 0); shape.lineTo(w, h); shape.lineTo(0, h); shape.lineTo(0, 0);
  for (const [hx, hy, hw, hh] of holes) {
    const p = new THREE.Path();
    p.moveTo(hx, hy); p.lineTo(hx, hy + hh); p.lineTo(hx + hw, hy + hh); p.lineTo(hx + hw, hy); p.lineTo(hx, hy);
    shape.holes.push(p);
  }
  const mg = new THREE.ExtrudeGeometry(shape, { depth: wallT - 0.007, bevelEnabled: false });
  mg.translate(x0, 0, -wallT);
  C.worldUV(mg);
  g.add(mesh(mg, mortarMat(mortar)));
  // neggekanten (dagkanten) van de openingen: stenen-textuur op de zijvlakken
  if (holes.length) {
    const neg = once('negbrick' + seed, () => C.brickMaterial({ hue: 10, sat: 38, light: 29, varL: 8, mortar: mortar, seed: 50 + seed }));
    const nd = 0.1;
    for (const [hx, hy, hw, hh] of holes) {
      g.add(C.box(0.01, hh, nd, neg, x0 + hx + 0.005, hy + hh / 2, -nd / 2));
      g.add(C.box(0.01, hh, nd, neg, x0 + hx + hw - 0.005, hy + hh / 2, -nd / 2));
      g.add(C.box(hw, 0.01, nd, neg, x0 + hx + hw / 2, hy + hh - 0.005, -nd / 2));
    }
  }
  return g;
}

/** Bestrating van losse tegels (instanced) met zandvoegen eronder. */
export function tilePaving({ x0, x1, z0, z1, tile = 0.3, y = 0.0, seed = 3, base = [0.56, 0.54, 0.5], joint = 0.004 }) {
  const g = new THREE.Group();
  const R = C.rng(seed);
  const geos = variants((i) => roundedBox(tile - joint, 0.045, tile - joint, 0.004, { seed: 300 + i, wobble: 0.004 }), 4);
  const items = [];
  for (let x = x0; x < x1 - 0.01; x += tile) for (let z = z0; z < z1 - 0.01; z += tile) {
    const v = (R() - 0.5) * 0.12;
    const c = new THREE.Color().setRGB(base[0] + v, base[1] + v, base[2] + v * 0.9, THREE.SRGBColorSpace);
    items.push({
      pos: new THREE.Vector3(x + tile / 2, y - 0.0225 + (R() - 0.5) * 0.004, z + tile / 2),
      rotX: (R() - 0.5) * 0.008, rotZ: (R() - 0.5) * 0.008, rotY: (R() - 0.5) * 0.006, color: c, v: (R() * 4) | 0,
    });
  }
  const tiles = instanced(geos, concreteTileMat(), items);
  tiles.traverse((o) => { o.castShadow = false; });
  g.add(tiles);
  // zand/vuil in de voegen
  const sand = mortarMat('#7f7666');
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, y - 0.012, (z0 + z1) / 2), sand);
  C.worldUV(pl.geometry);
  pl.receiveShadow = true;
  g.add(pl);
  return g;
}

/* ------------------------------------------------------------------ */
/* Lucht en omgeving                                                    */
/* ------------------------------------------------------------------ */

// Hemel-radiantie (lineair) in een richting; dezelfde functie voor de zichtbare lucht,
// de omgevingskaart en de bemonsterde hemel-lichten.
export function skyRadiance(d, sunDir, out = new THREE.Color()) {
  const h = Math.max(d.y, 0);
  const zen = new THREE.Color(0.055, 0.105, 0.24), hor = new THREE.Color(0.26, 0.29, 0.32);
  const t = Math.pow(1 - h, 3.2);
  out.copy(zen).lerp(hor, t);
  const cs = Math.max(0, d.dot(sunDir));
  out.addScalar(0).add(new THREE.Color(0.35, 0.3, 0.22).multiplyScalar(Math.pow(cs, 12) * 0.9));
  return out;
}

const SKY_GLSL = `
  uniform vec3 sunDir; uniform float cloudAmt; uniform float sunBoost;
  float h21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
    return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
  float fbm2(vec2 p){ float a=0.5, r=0.0; for(int i=0;i<6;i++){ r+=a*vn(p); p*=2.03; a*=0.5; } return r; }
  vec3 skyCol(vec3 d){
    float h = max(d.y, 0.0);
    vec3 c = mix(vec3(0.055,0.105,0.24), vec3(0.26,0.29,0.32), pow(1.0-h, 3.2));
    float cs = max(0.0, dot(d, sunDir));
    c += vec3(0.35,0.3,0.22) * pow(cs, 12.0) * 0.9 + vec3(1.0,0.9,0.75) * pow(cs, 2000.0) * sunBoost;
    // stapelwolken: vlak op 'hoogte', perspectief naar de horizon
    if (d.y > 0.0 && cloudAmt > 0.0) {
      vec2 uv = d.xz / (d.y + 0.08) * 1.2;
      float n = fbm2(uv * 1.3 + 3.1);
      float cov = smoothstep(0.62 - cloudAmt * 0.25, 0.85, n);
      float lit = 0.75 + 0.5 * fbm2(uv * 2.6 + 9.0);
      vec3 cc = vec3(0.42, 0.42, 0.43) * lit + vec3(0.25,0.22,0.18) * pow(cs, 4.0);
      c = mix(c, cc, cov * smoothstep(0.0, 0.06, d.y));
    }
    c = mix(c, vec3(0.2, 0.21, 0.2), smoothstep(0.0, -0.05, d.y));
    return c;
  }`;

export function skyMaterial(sunDir, opts = {}) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false,
    uniforms: { sunDir: { value: sunDir.clone() }, cloudAmt: { value: opts.clouds ?? 0.5 }, sunBoost: { value: opts.sunBoost ?? 0 } },
    vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: SKY_GLSL + `varying vec3 vW; void main(){ vec3 d = normalize(vW - cameraPosition); gl_FragColor = vec4(skyCol(d), 1.0); }`,
  });
}

/**
 * Omgevingskaart voor spiegelingen: lucht met wolken, en 'de overkant van de straat'
 * (huizen, bomen, geparkeerde auto's) als grove vormen. opts.facing: richting waarin de
 * gevel kijkt (daar staat de overkant).
 */
export function environment(renderer, scene, sunDir, opts = {}) {
  const env = new THREE.Scene();
  const sky = new THREE.Mesh(new THREE.SphereGeometry(100, 64, 32), skyMaterial(sunDir, { sunBoost: 30, clouds: opts.clouds ?? 0.5 }));
  env.add(sky);
  const R = C.rng(opts.seed ?? 42);
  const lit = (hex, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k) });
  const road = new THREE.Mesh(new THREE.CircleGeometry(95, 48).rotateX(-Math.PI / 2), lit('#3a3936', 0.5));
  road.position.y = -1.6;
  env.add(road);
  const facing = opts.facing ?? new THREE.Vector3(0, 0, 1);
  const base = Math.atan2(facing.x, facing.z);
  for (let i = 0; i < 40; i++) {
    const a = base + (R() - 0.5) * Math.PI * 1.9;
    const r = 18 + R() * 10;
    const tree = R() < 0.45;
    let m;
    if (tree) {
      m = new THREE.Mesh(new THREE.SphereGeometry(3 + R() * 3, 12, 8), lit(R() < 0.5 ? '#2c3a22' : '#3b4a2a', 0.55));
      m.position.set(Math.sin(a) * r, 5 + R() * 3, Math.cos(a) * r);
    } else {
      const hh = 6 + R() * 4;
      m = new THREE.Mesh(new THREE.BoxGeometry(6 + R() * 6, hh, 6), lit(R() < 0.7 ? '#6e3f30' : '#8a7a68', 0.42));
      m.position.set(Math.sin(a) * r, hh / 2 - 1.6, Math.cos(a) * r);
      m.lookAt(0, m.position.y, 0);
      // ramen
      for (let k = 0; k < 4; k++) {
        const wdw = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.4), lit('#141a1e'));
        wdw.position.set(-2.2 + k * 1.5, (k % 2 ? 1.5 : -1.2), 3.01);
        m.add(wdw);
      }
    }
    env.add(m);
  }
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(env, 0.01).texture;
}

/* ------------------------------------------------------------------ */
/* Camera met dunne lens                                                */
/* ------------------------------------------------------------------ */

export class Lens {
  /**
   * focal: brandpuntsafstand in mm (full frame, 36 mm breed); fstop; focus (m); shiftY: lens-shift
   * als fractie van de beeldhoogte; level: kijkrichting horizontaal houden (architectuur).
   */
  constructor({ pos, target, focal = 35, fstop = 8, focus = null, shiftY = 0, roll = 0, level = false }) {
    this.cam = new THREE.PerspectiveCamera(30, RW / RH, 0.03, 600);
    this.pos = new THREE.Vector3(...pos); this.target = new THREE.Vector3(...target);
    this.focal = focal; this.fstop = fstop; this.shiftY = shiftY; this.roll = roll; this.level = level;
    this.focus = focus ?? this.pos.distanceTo(this.target);
    this.base = new THREE.Object3D();
    this.base.position.copy(this.pos);
    if (level) this.base.lookAt(this.target.x, this.pos.y, this.target.z); else this.base.lookAt(this.target);
    // Object3D.lookAt kijkt met +z; camera kijkt met -z
    this.base.rotateY(Math.PI);
    this.base.rotateZ(roll);
    this.base.updateMatrixWorld();
    const halfW = 18 / focal; // tan(hfov/2)
    this.tanX = halfW; this.tanY = halfW / (RW / RH);
    this.cam.fov = 2 * Math.atan(this.tanY) * 180 / Math.PI;
    this.set(0, 0, 0, 0);
  }

  /** jx, jy: subpixel-jitter in pixels; ax, ay: plek op de lensopening (-1..1). */
  set(jx, jy, ax, ay) {
    const n = this.cam.near, f = this.cam.far;
    const ar = (this.focal / 1000) / (2 * this.fstop); // straal van de opening in meters
    const ox = ax * ar, oy = ay * ar;
    const right = new THREE.Vector3().setFromMatrixColumn(this.base.matrixWorld, 0);
    const up = new THREE.Vector3().setFromMatrixColumn(this.base.matrixWorld, 1);
    this.cam.position.copy(this.pos).addScaledVector(right, ox).addScaledVector(up, oy);
    this.cam.quaternion.copy(this.base.quaternion);
    this.cam.updateMatrixWorld(true);
    let top = n * this.tanY, rgt = n * this.tanX;
    const sy = this.shiftY * 2 * top;
    const px = 2 * rgt / RW, py = 2 * top / RH;
    const dx = jx * px - ox * n / this.focus, dy = jy * py - oy * n / this.focus + sy;
    this.cam.projectionMatrix.makePerspective(-rgt + dx, rgt + dx, top + dy, -top + dy, n, f);
    this.cam.projectionMatrixInverse.copy(this.cam.projectionMatrix).invert();
  }
}

/* ------------------------------------------------------------------ */
/* Licht + accumulatie + nabewerking                                    */
/* ------------------------------------------------------------------ */

const quadGeo = new THREE.PlaneGeometry(2, 2);
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
function pass(frag, uniforms) {
  const mat = new THREE.ShaderMaterial({
    uniforms, depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: frag,
  });
  const s = new THREE.Scene();
  s.add(new THREE.Mesh(quadGeo, mat));
  return { mat, scene: s, u: mat.uniforms };
}

// Halton-reeks voor gestratificeerde samples
function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }

export class Studio {
  /**
   * opts: sunDir, sun (verlichtingssterkte), sunRadius (graden), focusBox {center, radius} voor
   * de schaduwcamera's, skyLights (per frame), ground (albedo van de omgeving voor teruggekaatst
   * licht), exposure, clouds.
   */
  constructor(opts = {}) {
    // debug/afstellen via de URL: ?sun=..&skyGain=..&exposure=..
    for (const k of ['sun', 'skyGain', 'exposure', 'sunRadius']) if (params.has(k)) opts[k] = +params.get(k);
    this.o = opts;
    const r = this.renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    r.setPixelRatio(1);
    r.setSize(RW, RH, false);
    r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFShadowMap;
    document.body.appendChild(r.domElement);
    this.scene = new THREE.Scene();
    this.overlay = new THREE.Scene();
    this.sunDir = new THREE.Vector3(...(opts.sunDir ?? [-0.6, 0.6, 0.5])).normalize();

    const fb = opts.focusBox ?? { center: [0, 1, 0], radius: 6 };
    this.center = new THREE.Vector3(...fb.center);
    const mkLight = (size, rad, bias, nb) => {
      const l = new THREE.DirectionalLight(0xffffff, 1);
      l.castShadow = true;
      l.shadow.mapSize.set(size, size);
      Object.assign(l.shadow.camera, { left: -rad, right: rad, top: rad, bottom: -rad, near: 0.5, far: rad * 4 + 60 });
      l.shadow.bias = bias; l.shadow.normalBias = nb;
      l.target.position.copy(this.center);
      this.scene.add(l, l.target);
      return l;
    };
    const rad = fb.radius;
    this.sun = mkLight(opts.sunMap ?? 4096, rad, -0.0002, opts.normalBias ?? rad * 0.0012);
    this.sun.color.set(opts.sunColor ?? '#fff0dc');
    this.skyN = opts.skyLights ?? 2;
    this.sky = Array.from({ length: this.skyN }, () => mkLight(opts.skyMap ?? 2048, rad * (opts.skyRadiusMul ?? 1.15), -0.0004, rad * 0.0025));

    // zichtbare lucht
    if (opts.skyDome !== false) {
      const dome = new THREE.Mesh(new THREE.SphereGeometry(450, 64, 32), skyMaterial(this.sunDir, { clouds: opts.clouds ?? 0.45 }));
      dome.castShadow = false; dome.receiveShadow = false;
      this.scene.add(dome);
    }
    environment(r, this.scene, this.sunDir, { facing: opts.facing, clouds: opts.clouds });

    const T = (type) => new THREE.WebGLRenderTarget(RW, RH, { type, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
    const gl = r.getContext();
    const floatLinear = !!gl.getExtension('OES_texture_float_linear') && !!gl.getExtension('EXT_color_buffer_float');
    const accType = floatLinear ? THREE.FloatType : THREE.HalfFloatType;
    this.frameRT = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, depthBuffer: true });
    this.acc = [T(accType), T(accType)];
    this.blend = pass(`uniform sampler2D cur, prev; uniform float w; varying vec2 vUv;
      void main(){ vec3 c = texture2D(cur, vUv).rgb; vec3 p = texture2D(prev, vUv).rgb; gl_FragColor = vec4(mix(p, c, w), 1.0); }`,
    { cur: { value: null }, prev: { value: null }, w: { value: 1 } });
    // bloei / sluier op kwart-resolutie
    const q = (w, h) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
    this.bl = [q(RW / 4, RH / 4), q(RW / 4, RH / 4), q(RW / 16, RH / 16), q(RW / 16, RH / 16)];
    this.blur = pass(`uniform sampler2D src; uniform vec2 dir; varying vec2 vUv;
      void main(){ vec3 c = vec3(0.0); float ws = 0.0;
        for (int i = -6; i <= 6; i++) { float w = exp(-float(i*i) / 18.0); c += texture2D(src, vUv + dir * float(i)).rgb * w; ws += w; }
        gl_FragColor = vec4(c / ws, 1.0); }`, { src: { value: null }, dir: { value: new THREE.Vector2() } });
    this.post = pass(`uniform sampler2D tex, b1, b2; uniform float exposure, aspect, seed, grain, vig, ca, dist, bloom, sat, wb;
      varying vec2 vUv;
      float h(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
      vec2 D(vec2 uv, float k){ vec2 c = (uv - 0.5) * vec2(aspect, 1.0); float r2 = dot(c, c); c *= 1.0 + k * r2; return c / vec2(aspect, 1.0) + 0.5; }
      vec3 aces(vec3 x){ x *= 0.6; return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }
      vec3 srgb(vec3 c){ return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
      void main(){
        vec2 g = D(vUv, dist);
        vec3 col = vec3(texture2D(tex, D(vUv, dist + ca)).r, texture2D(tex, g).g, texture2D(tex, D(vUv, dist - ca)).b);
        vec3 bl = texture2D(b1, g).rgb * 0.6 + texture2D(b2, g).rgb * 0.4;
        col = mix(col, bl, bloom);
        vec2 c = (vUv - 0.5) * vec2(aspect, 1.0); float r = length(c) / length(vec2(aspect, 1.0) * 0.5);
        col *= mix(1.0, pow(cos(r * 0.78), 4.0), vig);
        col *= exposure * vec3(1.0 + wb * 0.04, 1.0, 1.0 - wb * 0.05);
        col = aces(col);
        float l = dot(col, vec3(0.2126, 0.7152, 0.0722));
        col = mix(vec3(l), col, sat);
        col = srgb(col);
        // sensorruis: iets meer in de schaduwen, een klein beetje kleur
        float n = (h(gl_FragCoord.xy + seed) + h(gl_FragCoord.xy * 1.37 + seed + 17.0) - 1.0);
        vec3 nc = vec3(h(gl_FragCoord.xy + 3.1), h(gl_FragCoord.xy + 7.7), h(gl_FragCoord.xy + 11.3)) - 0.5;
        float amp = grain * (0.55 + 0.6 * (1.0 - l));
        col += amp * (n + nc * 0.35);
        gl_FragColor = vec4(col, 1.0);
      }`, {
      tex: { value: null }, b1: { value: null }, b2: { value: null },
      exposure: { value: opts.exposure ?? 1.0 }, aspect: { value: RW / RH }, seed: { value: 3.7 },
      grain: { value: opts.grain ?? 0.03 }, vig: { value: opts.vignette ?? 0.55 }, ca: { value: opts.ca ?? 0.0012 },
      dist: { value: opts.distortion ?? 0.012 }, bloom: { value: opts.bloom ?? 0.05 }, sat: { value: opts.saturation ?? 0.92 },
      wb: { value: opts.warmth ?? 0.4 },
    });
    this.skyDirs = [];
  }

  // gestratificeerde richtingen over de hele bol (onder de horizon = teruggekaatst grondlicht)
  _dir(i) {
    const u = halton(i + 1, 2), v = halton(i + 1, 3);
    const z = 1 - 2 * u, rr = Math.sqrt(Math.max(0, 1 - z * z)), ph = 2 * Math.PI * v;
    return new THREE.Vector3(rr * Math.cos(ph), z, rr * Math.sin(ph));
  }

  _frame(i) {
    const o = this.o;
    // zon: willekeurig punt op de zonneschijf
    const sr = (o.sunRadius ?? 0.6) * Math.PI / 180;
    const a = halton(i + 1, 5) * Math.PI * 2, rr = Math.sqrt(halton(i + 1, 7)) * sr;
    const t1 = new THREE.Vector3().crossVectors(this.sunDir, new THREE.Vector3(0, 1, 0)).normalize();
    const t2 = new THREE.Vector3().crossVectors(t1, this.sunDir);
    const sd = this.sunDir.clone().addScaledVector(t1, Math.cos(a) * rr).addScaledVector(t2, Math.sin(a) * rr).normalize();
    this.sun.position.copy(this.center).addScaledVector(sd, 40);
    this.sun.intensity = o.sun ?? 3.2;
    // hemel en grond: Monte Carlo over de bol, intensiteit = 4π·L / aantal
    const groundL = new THREE.Color(...(o.ground ?? [0.2, 0.19, 0.17])).multiplyScalar(((o.sun ?? 3.2) * Math.max(0.05, this.sunDir.y) + 0.55) / Math.PI);
    for (let k = 0; k < this.skyN; k++) {
      const d = this._dir(i * this.skyN + k);
      const L = d.y > 0 ? skyRadiance(d, this.sunDir) : groundL.clone();
      const l = this.sky[k];
      l.position.copy(this.center).addScaledVector(d, 40);
      l.color.copy(L);
      l.intensity = 4 * Math.PI / this.skyN * (o.skyGain ?? 1);
    }
  }

  async render(lens, N, onProgress) {
    const r = this.renderer;
    const jit = (i) => [halton(i + 1, 11) - 0.5, halton(i + 1, 13) - 0.5];
    const t0 = performance.now();
    for (let i = 0; i < N; i++) {
      this._frame(i);
      const [jx, jy] = jit(i);
      // gelijkmatig verdeeld punt op de ronde lensopening
      const la = halton(i + 1, 17) * Math.PI * 2, lr = Math.sqrt(halton(i + 1, 19));
      lens.set(jx, jy, Math.cos(la) * lr, Math.sin(la) * lr);
      r.setRenderTarget(this.frameRT);
      r.render(this.scene, lens.cam);
      const src = this.acc[i % 2], dst = this.acc[(i + 1) % 2];
      this.blend.u.cur.value = this.frameRT.texture;
      this.blend.u.prev.value = src.texture;
      this.blend.u.w.value = 1 / (i + 1);
      r.setRenderTarget(dst);
      r.render(this.blend.scene, quadCam);
      if (i % 4 === 3 || i === N - 1) {
        r.getContext().finish();
        onProgress?.(i + 1, N, (performance.now() - t0) / 1000);
        await new Promise((res) => setTimeout(res, 0));
      }
    }
    this.result = this.acc[N % 2];
    this.present(lens);
  }

  present(lens) {
    const r = this.renderer;
    // bloei: kwart-resolutie, dan 1/16
    const blurTo = (src, dst, dx, dy) => { this.blur.u.src.value = src.texture; this.blur.u.dir.value.set(dx, dy); r.setRenderTarget(dst); r.render(this.blur.scene, quadCam); };
    blurTo(this.result, this.bl[0], 1 / (RW / 4), 0);
    blurTo(this.bl[0], this.bl[1], 0, 1 / (RH / 4));
    blurTo(this.bl[1], this.bl[2], 4 / (RW / 16), 0);
    blurTo(this.bl[2], this.bl[3], 0, 4 / (RH / 16));
    this.post.u.tex.value = this.result.texture;
    this.post.u.b1.value = this.bl[1].texture;
    this.post.u.b2.value = this.bl[3].texture;
    r.setRenderTarget(null);
    r.render(this.post.scene, quadCam);
    // overlay (maatlijnen/labels) scherp, zonder lens-jitter
    if (this.overlay.children.length) {
      lens.set(0, 0, 0, 0);
      r.autoClear = false;
      r.outputColorSpace = THREE.SRGBColorSpace;
      r.render(this.overlay, lens.cam);
      r.autoClear = true;
    }
  }
}

/** Standaard afloop: renderen, voortgang in de titel, bij ?auto=1 exporteren. */
export async function run(studio, lens, base, defN = 192) {
  const N = SAMPLES || defN;
  C.installExport(studio.renderer, base);
  window.lens = lens; window.studio = studio;
  await studio.render(lens, N, (i, n, s) => { document.title = `${base} ${i}/${n} ${s.toFixed(0)}s`; });
  window.ready = true;
  document.title = `${base} KLAAR`;
  if (AUTO) {
    const out = await window.exportAll();
    document.title = `${base} OPGESLAGEN ${JSON.stringify(out)}`;
  }
}

/* ------------------------------------------------------------------ */
/* Aankleding                                                           */
/* ------------------------------------------------------------------ */

const steel = () => new THREE.MeshStandardMaterial({ color: '#c9ccce', metalness: 1, roughness: 0.28 });

function canvasTex(w, h, draw, color = true) {
  const c = C.canvas(w, h);
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 16;
  t.wrapS = THREE.RepeatWrapping;
  return t;
}

/** Druppelsporen over een canvas tekenen (vanaf boven naar beneden). */
function drips(x, w, h, color, R, n, maxLen) {
  x.fillStyle = color; x.strokeStyle = color;
  for (let i = 0; i < n; i++) {
    const px = R() * w, len = maxLen * (0.25 + R() * 0.75), wd = 16 + R() * 26;
    x.beginPath();
    x.moveTo(px - wd / 2, 0);
    x.bezierCurveTo(px - wd * 0.35, len * 0.4, px - wd * 0.3, len * 0.8, px - wd * 0.45, len);
    x.arc(px, len, wd * 0.48, Math.PI, 0, true);
    x.bezierCurveTo(px + wd * 0.3, len * 0.8, px + wd * 0.35, len * 0.4, px + wd / 2, 0);
    x.fill();
  }
}

/**
 * Verfblik 2,5 liter (Ø 17 cm, 19 cm hoog): blank blik met een neutraal etiket (geen merk),
 * verfdruppels langs de rand. opts.open: deksel eraf met verf zichtbaar.
 */
export function paintCan(opts = {}) {
  const { hex = '#27352a', open = true, seed = 1, label = '#f2efe8', band = null, dripN = 5, fill = 0.82 } = opts;
  const R = C.rng(seed);
  const g = new THREE.Group();
  const r = 0.0865, h = 0.19;
  const paintCss = '#' + new THREE.Color(hex).getHexString();
  const bandCss = band ?? paintCss;
  // etiket + blik, met druppels
  const W = 2048, H = 512;
  let dripMask;
  const map = canvasTex(W, H, (x) => {
    x.fillStyle = '#b9bcbd'; x.fillRect(0, 0, W, H);
    // etiket
    const ly0 = H * 0.13, ly1 = H * 0.9;
    x.fillStyle = label; x.fillRect(0, ly0, W * 0.975, ly1 - ly0);
    x.fillStyle = bandCss; x.fillRect(0, ly0 + (ly1 - ly0) * 0.52, W * 0.975, (ly1 - ly0) * 0.3);
    x.fillStyle = 'rgba(30,30,30,0.85)';
    // nep-tekstregels (onleesbaar, geen merknaam)
    for (let k = 0; k < 3; k++) x.fillRect(W * 0.08, ly0 + 40 + k * 26, W * (0.18 - k * 0.04), 12);
    x.fillStyle = 'rgba(30,30,30,0.5)';
    for (let k = 0; k < 6; k++) x.fillRect(W * 0.5, ly0 + 40 + k * 18, W * 0.14, 6);
    x.fillStyle = 'rgba(255,255,255,0.85)';
    x.fillRect(W * 0.08, ly0 + (ly1 - ly0) * 0.6, W * 0.1, 16);
    // naad
    x.fillStyle = 'rgba(0,0,0,0.25)'; x.fillRect(W * 0.975, 0, 6, H);
    // vuil en krasjes
    for (let k = 0; k < 400; k++) { x.fillStyle = `rgba(60,55,50,${R() * 0.12})`; x.fillRect(R() * W, R() * H, 1 + R() * 3, 1 + R() * 3); }
    drips(x, W, H, paintCss, R, dripN, H * 0.55);
  });
  const roughMap = canvasTex(W, H, (x) => {
    x.fillStyle = '#5a5a5a'; x.fillRect(0, 0, W, H);
    x.fillStyle = '#c8c8c8'; x.fillRect(0, H * 0.13, W * 0.975, H * 0.77);
    drips(x, W, H, '#202020', C.rng(seed), dripN, H * 0.55);
  }, false);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 96, 1, true), new THREE.MeshStandardMaterial({ map, roughnessMap: roughMap, roughness: 1, metalness: 0.15, envMapIntensity: 0.9 }));
  body.position.y = h / 2;
  body.castShadow = body.receiveShadow = true;
  g.add(body);
  const tin = steel();
  for (const [y, rr] of [[0.004, 0.0045], [h - 0.002, 0.0045], [h * 0.06, 0.002], [h * 0.95, 0.002]]) {
    const t = new THREE.Mesh(new THREE.TorusGeometry(r, rr, 10, 96), tin);
    t.rotation.x = Math.PI / 2; t.position.y = y; t.castShadow = t.receiveShadow = true;
    g.add(t);
  }
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(r, 64).rotateX(Math.PI / 2), tin);
  bottom.position.y = 0.001; g.add(bottom);
  const paintMat = new THREE.MeshPhysicalMaterial({ color: hex, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.2 });
  if (open) {
    // binnenwand met verfresten, verfoppervlak met een kleine kuil/ribbels
    const inner = new THREE.Mesh(new THREE.CylinderGeometry(r - 0.002, r - 0.002, h * (1 - fill), 96, 1, true), new THREE.MeshStandardMaterial({
      side: THREE.BackSide, metalness: 0.4, roughness: 0.35,
      map: canvasTex(1024, 256, (x, w, hh) => { x.fillStyle = '#9c9fa0'; x.fillRect(0, 0, w, hh); x.save(); x.scale(1, -1); x.translate(0, -hh); drips(x, w, hh, paintCss, C.rng(seed + 9), 30, hh * 1.1); x.restore(); x.fillStyle = paintCss; x.fillRect(0, hh * 0.82, w, hh * 0.18); }),
    }));
    inner.position.y = h - h * (1 - fill) / 2;
    g.add(inner);
    const sg = new THREE.CircleGeometry(r - 0.002, 96, 0);
    const sp = sg.attributes.position;
    for (let i = 0; i < sp.count; i++) {
      const x = sp.getX(i), y = sp.getY(i), d = Math.hypot(x, y);
      sp.setZ(i, Math.sin(d * 120 + Math.atan2(y, x) * 2) * 0.0006 + (d > r - 0.008 ? (d - (r - 0.008)) * 0.25 : 0));
    }
    sg.computeVertexNormals();
    sg.rotateX(-Math.PI / 2);
    const surf = new THREE.Mesh(sg, paintMat);
    surf.position.y = h * fill; surf.receiveShadow = true;
    g.add(surf);
    // verf op de bovenrand
    const lip = new THREE.Mesh(new THREE.TorusGeometry(r - 0.0025, 0.0035, 8, 96, Math.PI * (0.6 + R() * 0.6)), paintMat);
    lip.rotation.x = Math.PI / 2; lip.rotation.z = R() * 6; lip.position.y = h - 0.001;
    g.add(lip);
  } else {
    const lid = new THREE.Mesh(new THREE.CylinderGeometry(r - 0.004, r - 0.004, 0.004, 64), tin);
    lid.position.y = h - 0.003; lid.castShadow = lid.receiveShadow = true;
    g.add(lid);
    const groove = new THREE.Mesh(new THREE.TorusGeometry(r - 0.012, 0.0025, 8, 64), tin);
    groove.rotation.x = Math.PI / 2; groove.position.y = h - 0.002; g.add(groove);
  }
  // hengsel (ligt neergeklapt)
  const curve = new THREE.CatmullRomCurve3([-1, -0.6, 0, 0.6, 1].map((t) => {
    const a = t * Math.PI / 2;
    return new THREE.Vector3(Math.sin(a) * (r + 0.004), h * 0.86 - (1 - Math.cos(a)) * 0.0, Math.cos(a) * (r + 0.004) * 1.0);
  }));
  const hg = new THREE.TubeGeometry(curve, 48, 0.0018, 8);
  const handle = new THREE.Mesh(hg, tin); handle.castShadow = true; handle.rotation.y = R() * Math.PI;
  g.add(handle);
  g.userData = { r, h, paintMat };
  return g;
}

/** Deksel van een verfblik met natte verf aan de binnenkant. */
export function canLid(hex) {
  const g = new THREE.Group();
  const r = 0.0825;
  const tin = steel();
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.003, 64), tin);
  disc.castShadow = disc.receiveShadow = true; g.add(disc);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r - 0.006, 0.003, 8, 64), tin);
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.002; g.add(rim);
  const pg = new THREE.CircleGeometry(r - 0.012, 64).rotateX(-Math.PI / 2);
  const pm = new THREE.MeshPhysicalMaterial({ color: hex, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05 });
  const p = new THREE.Mesh(pg, pm); p.position.y = 0.0022; g.add(p);
  return g;
}

/**
 * Platte kwast (b = breedte haren): gelakte beuken steel, gekrompen blikken bus,
 * haren met verf in de punt.
 */
export function brush(opts = {}) {
  const { width = 0.05, hex = '#27352a', dip = 0.45, seed = 3 } = opts;
  const g = new THREE.Group();
  const R = C.rng(seed);
  // haren (in +y vanaf de bus)
  const bl = 0.058, bt = 0.014;
  const bg = new THREE.BoxGeometry(width, bl, bt, 24, 24, 4);
  const p = bg.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i) / bl + 0.5; // 0 bij bus, 1 punt
    const taper = 1 - y * 0.55;
    p.setZ(i, p.getZ(i) * taper);
    p.setX(i, p.getX(i) * (1 + y * 0.04) + (C.noise3(p.getX(i) * 300, y * 4, 1) - 0.5) * 0.002 * y);
    p.setY(i, p.getY(i) - Math.pow(Math.abs(p.getX(i) / width * 2), 3) * 0.003 * y);
  }
  bg.computeVertexNormals();
  bg.translate(0, bl / 2, 0);
  const paintCss = '#' + new THREE.Color(hex).getHexString();
  const bmap = canvasTex(256, 512, (x, w, h) => {
    x.fillStyle = '#d8c7a4'; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { const v = 150 + R() * 90; x.strokeStyle = `rgba(${v},${v * 0.9},${v * 0.72},0.6)`; x.lineWidth = 0.6 + R(); const px = R() * w; x.beginPath(); x.moveTo(px, 0); x.lineTo(px + (R() - 0.5) * 4, h); x.stroke(); }
    // verf in de punt (bovenkant van de textuur is de punt: v=1)
    const gr = x.createLinearGradient(0, 0, 0, h * dip * 1.25);
    gr.addColorStop(0, paintCss); gr.addColorStop(0.75, paintCss); gr.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gr; x.fillRect(0, 0, w, h * dip * 1.25);
    for (let i = 0; i < 60; i++) { x.fillStyle = paintCss; x.fillRect(R() * w, h * dip * (0.9 + R() * 0.5), 1 + R() * 2, 4 + R() * 30); }
  });
  bmap.wrapS = THREE.ClampToEdgeWrapping;
  const bristles = mesh(bg, new THREE.MeshPhysicalMaterial({ map: bmap, roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.2, envMapIntensity: 0.8 }));
  g.add(bristles);
  // bus
  const fg = roundedBox(width + 0.006, 0.032, bt + 0.006, 0.003);
  fg.translate(0, -0.016 + 0.002, 0);
  const ferrule = mesh(fg, new THREE.MeshStandardMaterial({ color: '#b9bcc0', metalness: 1, roughness: 0.33 }));
  g.add(ferrule);
  for (const y of [-0.006, -0.01]) {
    const cr = mesh(roundedBox(width + 0.0072, 0.0018, bt + 0.0072, 0.0008), ferrule.material); cr.position.y = y; g.add(cr);
  }
  // steel (draaiprofiel)
  const prof = [[0.0, 0], [0.012, 0], [0.0115, -0.02], [0.0075, -0.05], [0.0072, -0.09], [0.0095, -0.13], [0.009, -0.15], [0.004, -0.158], [0.0, -0.159]].map(([x, y]) => new THREE.Vector2(x, y));
  const hgeo = new THREE.LatheGeometry(prof, 48);
  hgeo.scale(width / 0.05 * 1.25, 1, 0.75);
  hgeo.translate(0, -0.03, 0);
  const wood = new THREE.MeshPhysicalMaterial({
    color: '#b27a48', roughness: 0.32, clearcoat: 0.7, clearcoatRoughness: 0.15,
    map: canvasTex(512, 64, (x, w, h) => { x.fillStyle = '#c99263'; x.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { x.strokeStyle = `rgba(110,60,25,${0.1 + R() * 0.25})`; x.lineWidth = 0.6 + R() * 1.5; const yy = R() * h; x.beginPath(); x.moveTo(0, yy); for (let s = 0; s <= w; s += 32) x.lineTo(s, yy + Math.sin(s * 0.02 + i) * 3); x.stroke(); } }),
  });
  wood.map.rotation = Math.PI / 2;
  const handle = mesh(hgeo, wood);
  g.add(handle);
  const hole = mesh(new THREE.CylinderGeometry(0.0028, 0.0028, 0.03, 16).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#1d140d', roughness: 1 }));
  hole.position.y = -0.17; g.add(hole);
  return g;
}

/** Rol schilderstape (crêpepapier op een kartonnen kern). */
export function tapeRoll(opts = {}) {
  const { ro = 0.047, ri = 0.037, w = 0.048, hex = '#e6d9a8' } = opts;
  const g = new THREE.Group();
  const prof = [[ri, -w / 2], [ro - 0.001, -w / 2], [ro, -w / 2 + 0.001], [ro, w / 2 - 0.001], [ro - 0.001, w / 2], [ri, w / 2]].map(([x, y]) => new THREE.Vector2(x, y));
  const geo = new THREE.LatheGeometry(prof, 96);
  const crepe = crepeMaps();
  const mat = new THREE.MeshStandardMaterial({ color: hex, roughness: 0.82, normalMap: crepe.normalMap, normalScale: new THREE.Vector2(0.5, 0.5), envMapIntensity: 0.4 });
  g.add(mesh(geo, mat));
  // zijkanten: windingen
  const side = new THREE.RingGeometry(ri, ro, 96, 1);
  const sm = new THREE.MeshStandardMaterial({ color: new THREE.Color(hex).multiplyScalar(0.92), roughness: 0.9, map: canvasTex(256, 256, (x, W, H) => { x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); for (let r = 0; r < 128; r += 1.2) { x.strokeStyle = `rgba(120,100,60,${Math.random() * 0.15})`; x.beginPath(); x.arc(128, 128, r, 0, 7); x.stroke(); } }) });
  for (const s of [-1, 1]) { const m = mesh(side, sm); m.rotation.x = s * Math.PI / 2; m.position.y = s * w / 2; g.add(m); }
  const core = new THREE.LatheGeometry([[ri - 0.004, -w / 2], [ri, -w / 2], [ri, w / 2], [ri - 0.004, w / 2], [ri - 0.004, -w / 2]].map(([x, y]) => new THREE.Vector2(x, y)), 64);
  g.add(mesh(core, new THREE.MeshStandardMaterial({ color: '#9b8160', roughness: 0.95 })));
  return g;
}

function crepeMaps() {
  return once('crepe', () => {
    const S = 256;
    const n = fbmTile(S, 2, 4, 71, [1, 40], 0.55);
    return { normalMap: C.tex(heightToNormalArr(S, n, 4), false, [0.05, 0.05]) };
  });
}

/** Strook afplaktape (lengte langs x), plakt plat op een vlak met normaal +z. */
export function tapeStrip(len, w = 0.025, hex = '#e6d9a8') {
  const geo = new THREE.BoxGeometry(len, w, 0.0003, Math.max(2, Math.round(len * 60)), 3, 1);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + (C.noise3(p.getX(i) * 40, p.getY(i) * 40, 2) - 0.5) * 0.0004);
  geo.computeVertexNormals();
  C.worldUV(geo);
  const crepe = crepeMaps();
  const mat = new THREE.MeshStandardMaterial({ color: hex, roughness: 0.8, normalMap: crepe.normalMap, normalScale: new THREE.Vector2(0.6, 0.6), envMapIntensity: 0.4 });
  const m = mesh(geo, mat);
  return m;
}

/**
 * Kleurwaaier: strookjes met vijf vlakken van licht naar donker, scharnier onderaan.
 * families: lijst van 5 hex-kleuren per strook (licht -> donker).
 */
export function fanDeck(families, opts = {}) {
  const { spread = 1.75, sw = 0.052, sl = 0.27 } = opts;
  const g = new THREE.Group();
  const n = families.length;
  const shape = new THREE.Shape();
  const rr = 0.004;
  shape.moveTo(-sw / 2 + rr, -0.02); shape.lineTo(sw / 2 - rr, -0.02); shape.quadraticCurveTo(sw / 2, -0.02, sw / 2, -0.02 + rr);
  shape.lineTo(sw / 2, sl - 0.02 - rr); shape.quadraticCurveTo(sw / 2, sl - 0.02, sw / 2 - rr, sl - 0.02);
  shape.lineTo(-sw / 2 + rr, sl - 0.02); shape.quadraticCurveTo(-sw / 2, sl - 0.02, -sw / 2, sl - 0.02 - rr);
  shape.lineTo(-sw / 2, -0.02 + rr); shape.quadraticCurveTo(-sw / 2, -0.02, -sw / 2 + rr, -0.02);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.0007, bevelEnabled: false, curveSegments: 4 });
  // UV's: vooraanzicht in 0..1
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + sw / 2) / sw, (p.getY(i) + 0.02) / sl);
  const R = C.rng(5);
  families.forEach((fam, i) => {
    const t = canvasTex(160, 820, (x, w, h) => {
      x.fillStyle = '#f8f6f0'; x.fillRect(0, 0, w, h);
      const ch = 128, gap = 14, top = 18;
      fam.slice().reverse().forEach((col, k) => {
        x.fillStyle = col; x.fillRect(12, top + k * (ch + gap), w - 24, ch);
        x.fillStyle = 'rgba(40,40,40,0.55)'; x.fillRect(16, top + k * (ch + gap) + ch + 3, 34 + R() * 20, 4);
      });
      // gat voor het scharnier
      x.fillStyle = '#ddd'; x.beginPath(); x.arc(w / 2, h - 30, 9, 0, 7); x.fill();
      for (let k = 0; k < 300; k++) { x.fillStyle = `rgba(0,0,0,${R() * 0.04})`; x.fillRect(R() * w, R() * h, 2, 2); }
    });
    t.wrapS = THREE.ClampToEdgeWrapping; t.flipY = true;
    const front = new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.42, clearcoat: 0.25, clearcoatRoughness: 0.3, envMapIntensity: 0.6 });
    const edge = new THREE.MeshStandardMaterial({ color: '#f1efe8', roughness: 0.85 });
    const m = new THREE.Mesh(geo, [front, edge]);
    const a = (i / (n - 1) - 0.5) * spread;
    m.rotation.z = -a;
    m.position.z = i * 0.00075;
    m.castShadow = true; m.receiveShadow = true;
    g.add(m);
  });
  const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.0055, 0.0055, n * 0.00075 + 0.004, 24), steel());
  screw.rotation.x = Math.PI / 2; screw.position.z = n * 0.00037;
  g.add(screw);
  return g;
}

/** Stucloper / afdekkleed van katoen met verfspatten, met plooien. */
export function dropCloth(w, d, opts = {}) {
  const { seed = 4, hex = '#d8d0bf', folds = 1, spots = ['#27352a', '#ece2cb', '#f4f1ea'] } = opts;
  const R = C.rng(seed);
  const geo = new THREE.PlaneGeometry(w, d, Math.round(w * 90), Math.round(d * 90));
  geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position;
  const ph = [R() * 10, R() * 10];
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    let y = (C.fbm(x * 2.2 + ph[0], z * 2.2 + ph[1], 1, 4) - 0.5) * 0.09 * folds;
    y += Math.pow(Math.max(0, Math.sin(x * 6 + z * 2.5 + ph[0] + C.fbm(x * 3, z * 3, 2, 3) * 4) - 0.55), 1.5) * 0.06 * folds;
    // rand iets omhoog/omgeslagen
    const ex = Math.min(x + w / 2, w / 2 - x), ez = Math.min(z + d / 2, d / 2 - z);
    y += Math.max(0, 0.06 - Math.min(ex, ez)) * 0.25;
    p.setY(i, Math.max(0.002, y + 0.012));
  }
  geo.computeVertexNormals();
  C.worldUV(geo);
  const S = 1024;
  const weave = canvasTex(S, S, (x) => {
    x.fillStyle = hex; x.fillRect(0, 0, S, S);
    for (let i = 0; i < S; i += 3) { x.fillStyle = `rgba(0,0,0,${0.03 + R() * 0.04})`; x.fillRect(0, i, S, 1); x.fillRect(i, 0, 1, S); }
    const n = fbmTile(256, 4, 4, seed);
    for (let k = 0; k < 900; k++) { x.fillStyle = `rgba(120,100,70,${R() * 0.05})`; x.beginPath(); x.arc(R() * S, R() * S, 4 + R() * 30, 0, 7); x.fill(); }
    for (let k = 0; k < 70; k++) {
      x.fillStyle = spots[(R() * spots.length) | 0];
      x.globalAlpha = 0.6 + R() * 0.4;
      const cx = R() * S, cy = R() * S, rr = 1.5 + R() * 9;
      x.beginPath(); x.arc(cx, cy, rr, 0, 7); x.fill();
      for (let s = 0; s < 5; s++) { x.beginPath(); x.arc(cx + (R() - 0.5) * rr * 5, cy + (R() - 0.5) * rr * 5, rr * R() * 0.4, 0, 7); x.fill(); }
    }
    x.globalAlpha = 1;
    void n;
  });
  weave.wrapT = THREE.RepeatWrapping; weave.repeat.set(1 / 1.2, 1 / 1.2);
  const nrm = once('weaveN', () => { const S2 = 256; const a = new Float32Array(S2 * S2); for (let y = 0; y < S2; y++) for (let x = 0; x < S2; x++) a[y * S2 + x] = (Math.sin(x * Math.PI / 2) * Math.sin(y * Math.PI / 2)) * 0.5 + 0.5; return C.tex(heightToNormalArr(S2, a, 1.5), false, [0.04, 0.04]); });
  const mat = new THREE.MeshStandardMaterial({ map: weave, normalMap: nrm, roughness: 0.95, envMapIntensity: 0.25, side: THREE.DoubleSide });
  const m = mesh(geo, mat);
  return m;
}

/** Rolmaat (3 m): geel huis met zwarte rubberen rand en een uitgetrokken lint. */
export function tapeMeasure(len = 0.6, opts = {}) {
  const g = new THREE.Group();
  const housing = new THREE.MeshPhysicalMaterial({ color: '#e8b31a', roughness: 0.35, clearcoat: 0.4 });
  const rubber = new THREE.MeshStandardMaterial({ color: '#1e1e1e', roughness: 0.75 });
  const body = mesh(roundedBox(0.072, 0.07, 0.038, 0.012), housing); body.position.set(0, 0.035, 0); g.add(body);
  const grip = mesh(roundedBox(0.074, 0.05, 0.03, 0.01), rubber); grip.position.set(-0.004, 0.032, 0); g.add(grip);
  // lint: licht hol profiel
  const bw = 0.025;
  const geo = new THREE.PlaneGeometry(len, bw, Math.round(len * 100), 6);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, -Math.pow(p.getY(i) / (bw / 2), 2) * 0.0012);
  geo.rotateX(-Math.PI / 2);
  geo.computeVertexNormals();
  const t = canvasTex(4096, 128, (x, W, H) => {
    x.fillStyle = '#f2c516'; x.fillRect(0, 0, W, H);
    const pxm = W / len; // pixels per meter
    x.fillStyle = '#151515';
    for (let mm = 0; mm <= len * 1000; mm++) {
      const X = W - mm / 1000 * pxm; // nulpunt aan het eind (haak)
      const L = mm % 100 === 0 ? 0.55 : mm % 10 === 0 ? 0.36 : mm % 5 === 0 ? 0.24 : 0.14;
      x.fillRect(X - 0.8, 0, 1.6, H * L);
      if (mm % 10 === 0 && mm > 0) { x.font = 'bold 30px Helvetica, Arial'; x.textAlign = 'center'; x.fillStyle = mm % 100 === 0 ? '#c4161c' : '#151515'; x.fillText(String(mm / 10), X, H * 0.86); x.fillStyle = '#151515'; }
    }
  });
  t.wrapS = THREE.ClampToEdgeWrapping;
  const blade = mesh(geo, new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.3, clearcoat: 0.6, side: THREE.DoubleSide }));
  blade.position.set(0.036 + len / 2, 0.004, 0); g.add(blade);
  const hook = mesh(roundedBox(0.003, 0.012, bw + 0.002, 0.0008), steel()); hook.position.set(0.036 + len, 0.009, 0); g.add(hook);
  return g;
}

/** Verfbak met een roller die erop rust. */
export function rollerTray(hex = '#ece2cb', opts = {}) {
  const g = new THREE.Group();
  const plast = new THREE.MeshStandardMaterial({ color: opts.trayHex ?? '#2a2b2d', roughness: 0.55 });
  // bak: bodem loopt schuin op
  const L = 0.36, W = 0.26, H = 0.06, t = 0.003;
  const floor = new THREE.Shape();
  floor.moveTo(0, 0); floor.lineTo(L, H * 0.8); floor.lineTo(L, H * 0.8 + t); floor.lineTo(0, t); floor.lineTo(0, 0);
  const fg = new THREE.ExtrudeGeometry(floor, { depth: W, bevelEnabled: false }); fg.translate(-L / 2, 0, -W / 2);
  g.add(mesh(fg, plast));
  for (const s of [-1, 1]) g.add(rbox(L, H, t, plast, 0, H / 2, s * W / 2, 0.001));
  g.add(rbox(t, H, W, plast, -L / 2, H / 2, 0, 0.001));
  g.add(rbox(L + 0.02, 0.006, 0.012, plast, 0, H, W / 2 + 0.004, 0.002));
  g.add(rbox(L + 0.02, 0.006, 0.012, plast, 0, H, -W / 2 - 0.004, 0.002));
  // verfplas onderin
  const pm = new THREE.MeshPhysicalMaterial({ color: hex, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05 });
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(L * 0.42, W - 0.01).rotateX(-Math.PI / 2), pm);
  pool.position.set(-L * 0.28, 0.012, 0); g.add(pool);
  const smear = new THREE.Mesh(new THREE.PlaneGeometry(L * 0.5, W * 0.7).rotateX(-Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: hex, roughness: 0.3, transparent: true, opacity: 0.7, depthWrite: false }));
  smear.rotation.z = Math.atan2(H * 0.8, L); smear.position.set(L * 0.15, H * 0.4 + 0.006, 0); g.add(smear);
  // roller: hoes met pluis en verf
  const fur = canvasTex(512, 256, (x, w, h) => { x.fillStyle = hex; x.fillRect(0, 0, w, h); for (let i = 0; i < 6000; i++) { const v = Math.random(); x.fillStyle = v < 0.5 ? 'rgba(0,0,0,0.08)' : 'rgba(255,255,255,0.08)'; x.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1); } });
  const roll = mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.18, 48).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ map: fur, roughness: 0.9 }));
  roll.position.set(L * 0.18, H * 0.55 + 0.028, 0); g.add(roll);
  const wire = steel();
  const pts = [[L * 0.18, H * 0.55 + 0.028, 0.095], [L * 0.18, H * 0.55 + 0.028, 0.12], [L * 0.3, H * 0.55 + 0.09, 0.12], [L * 0.45, H * 0.55 + 0.12, 0.06], [L * 0.6, H * 0.55 + 0.16, 0.06]].map((a) => new THREE.Vector3(...a));
  g.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.0035, 8), wire));
  const grip = mesh(new THREE.CylinderGeometry(0.014, 0.012, 0.13, 24), plast);
  grip.position.set(L * 0.6 + 0.05, H * 0.55 + 0.19, 0.06); grip.rotation.z = -Math.atan2(0.06, 0.1) - Math.PI / 2 + 0.6; g.add(grip);
  return g;
}

/* ------------------------------------------------------------------ */
/* Maatlijn-overlay (UI-laag, scherp boven de foto)                     */
/* ------------------------------------------------------------------ */

export function dimensionOverlay(studio, a, b, text, tick, labelOffset, scale = 0.5) {
  const d = C.dimension(a, b, text, tick, labelOffset, scale);
  studio.overlay.add(d);
  return d;
}
