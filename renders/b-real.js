// Fotorealistische renderpijplijn voor de tool-renders (b-offerte, b-onderhoud, b-weer).
//
// In plaats van één rasterbeeld met nep-bokeh en een vlak hemellicht wordt elk beeld
// opgebouwd uit honderden losse frames die bij elkaar worden opgeteld (progressive
// accumulation). Per frame wordt willekeurig gevarieerd:
//   - de plek op de zonneschijf (of het raam): echte zachte, uitlopende schaduwen;
//   - een paar richtingen uit de hemel/omgeving, elk als lamp mét schaduwkaart: samen
//     convergeert dat naar hemelverlichting met echte occlusie (ambient occlusion,
//     donkere kieren, contactschaduw) plus licht dat van de grond terugkaatst;
//   - de positie op de lens (dunne-lensmodel met echte brandpuntsafstand en f-getal):
//     natuurkundig juiste scherptediepte;
//   - een subpixelverschuiving: anti-aliasing.
// Daarna volgt nabewerking zoals in een camera: belichting, witbalans, filmische
// tooncurve, lichte halo rond fel licht, vignettering, kleurschifting aan de randen,
// verscherping en sensorruis.
//
// Werkt met three.js r160 (zie b-server.py voor het lokaal serveren).
import * as THREE from 'three';

export const W = 1600, H = 1100;

// ------------------------------------------------------------------ shaderpatches
// 1. Speculair licht van de hemel-lampen uitzetten (dat zit al in de omgevingskaart);
//    alleen de zon (lamp 0) geeft een speculaire glans.
// 2. De zichtbaarheid van de hemel-lampen (cos-gewogen) bijhouden en daarmee de
//    reflecties uit de omgevingskaart dempen: speculaire occlusie.
// 3. Diffuus licht uit de omgevingskaart alleen als kleine 'tweede-bounce'-vulling.
let patched = false;
export function patchShaders(envDiffuse = 0.18) {
  if (patched) return; patched = true;
  const C = THREE.ShaderChunk;
  C.lights_physical_pars_fragment = 'float gSpec = 1.0; float gVisSum = 0.0; float gVisN = 0.0;\n' +
    C.lights_physical_pars_fragment
      .replace('clearcoatSpecularDirect += ccIrradiance', 'clearcoatSpecularDirect += gSpec * ccIrradiance')
      .replace('sheenSpecularDirect += irradiance', 'sheenSpecularDirect += gSpec * irradiance')
      .replace('reflectedLight.directSpecular += irradiance * BRDF_GGX', 'reflectedLight.directSpecular += gSpec * irradiance * BRDF_GGX');
  const dirOld = `directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;`;
  const dirNew = `{ float shv = ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		directLight.color *= shv;
		if ( UNROLLED_LOOP_INDEX > 0 ) { float wnl = saturate( dot( geometryNormal, directLight.direction ) ); gVisSum += shv * wnl; gVisN += wnl; } }`;
  if (!C.lights_fragment_begin.includes(dirOld)) throw new Error('shaderpatch: schaduwregel niet gevonden');
  C.lights_fragment_begin = C.lights_fragment_begin
    .replace(dirOld, dirNew)
    .replace('getDirectionalLightInfo( directionalLight, directLight );',
      'getDirectionalLightInfo( directionalLight, directLight );\n\t\tgSpec = ( UNROLLED_LOOP_INDEX == 0 ) ? 1.0 : 0.0;');
  C.lights_fragment_maps = C.lights_fragment_maps
    .replace('iblIrradiance += getIBLIrradiance( geometryNormal );',
      `iblIrradiance += ${envDiffuse.toFixed(4)} * getIBLIrradiance( geometryNormal ) * ( gVisN > 0.001 ? mix( 0.35, 1.0, gVisSum / gVisN ) : 0.6 );`)
    + `\n{ float specVis = gVisN > 0.001 ? clamp( gVisSum / gVisN, 0.0, 1.0 ) : 0.5; radiance *= mix( 0.15, 1.0, specVis ); clearcoatRadiance *= mix( 0.15, 1.0, specVis ); }\n`;
}

// ------------------------------------------------------------------ hulpjes
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const srgbToLin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }
// kleurtemperatuur (K) -> lineaire RGB, genormaliseerd op groen
export function kelvin(T) {
  T /= 100; let r, g, b;
  if (T <= 66) { r = 255; g = 99.47 * Math.log(T) - 161.12; b = T <= 19 ? 0 : 138.52 * Math.log(T - 10) - 305.04; }
  else { r = 329.7 * Math.pow(T - 60, -0.1332); g = 288.12 * Math.pow(T - 60, -0.0755); b = 255; }
  const c = [r, g, b].map(v => srgbToLin(clamp(v, 0, 255)));
  return c.map(v => v / c[1]);
}

// Omgeving als functie f(dx,dy,dz) -> lineaire [r,g,b]; daaruit een PMREM voor
// reflecties. Dezelfde functie levert de hemel-lampen, dus alles is consistent.
export function envFromFn(renderer, fn, w = 1024, h = 512) {
  const data = new Float32Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const phi = ((x + 0.5) / w) * Math.PI * 2 - Math.PI, th = (0.5 - (y + 0.5) / h) * Math.PI;
    const d = [Math.cos(th) * Math.sin(phi), Math.sin(th), Math.cos(th) * Math.cos(phi)];
    const c = fn(d[0], d[1], d[2]);
    const k = ((h - 1 - y) * w + x) * 4; data[k] = c[0]; data[k + 1] = c[1]; data[k + 2] = c[2]; data[k + 3] = 1;
  }
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat, THREE.FloatType);
  t.mapping = THREE.EquirectangularReflectionMapping; t.magFilter = t.minFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  const pm = new THREE.PMREMGenerator(renderer);
  return pm.fromEquirectangular(t).texture;
}

export function makeRenderer() {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.domElement.style.width = '100%'; renderer.domElement.style.height = 'auto';
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = true;
  document.body.appendChild(renderer.domElement);
  return renderer;
}

// ------------------------------------------------------------------ accumulator
export class Accumulator {
  /**
   * sun:   { dir:[x,y,z] naar de zon, angle: halve hoek in rad (zon ≈ 0.0047, raam groter),
   *          color:[r,g,b] lineair, intensity, mapSize }
   * envFn: functie richting -> lineaire radiantie (hemel + grond), voor hemel-lampen
   * bounds:{ center:[x,y,z], radius } (schaduwcamera's)
   * lens:  { fStop, focus (m), sensorH (m, standaard 24,75 mm = full frame 16:11) }
   */
  constructor({ renderer, scene, camera, sun, envFn, envScale = 1, skyPerFrame = 3, skyMapSize = 2048, bounds, lens, skyBias = -0.0004, skyNormalBias = 0.004, view }) {
    Object.assign(this, { renderer, scene, camera, envFn, envScale, skyPerFrame, bounds, lens });
    // view: { fullW, fullH, x, y } voor een verschoven beeldvlak (shift-lens)
    this.view = Object.assign({ fullW: W, fullH: H, x: 0, y: 0 }, view || {});
    this.base = { pos: camera.position.clone(), quat: camera.quaternion.clone() };
    const c = new THREE.Vector3(...bounds.center), R = bounds.radius;
    this.center = c;
    const mkLight = (mapSize, bias, nbias) => {
      const l = new THREE.DirectionalLight(0xffffff, 0);
      l.castShadow = true; l.shadow.mapSize.set(mapSize, mapSize);
      const sc = l.shadow.camera; sc.left = -R; sc.right = R; sc.top = R; sc.bottom = -R; sc.near = 0.01 * R; sc.far = 6 * R;
      l.shadow.bias = bias; l.shadow.normalBias = nbias;
      l.target.position.copy(c); scene.add(l, l.target);
      return l;
    };
    // zon eerst: index 0 in de shader (enige met speculaire glans)
    this.sun = sun;
    this.sunLight = mkLight(sun.mapSize || 4096, sun.bias ?? -0.0002, sun.normalBias ?? 0.0015);
    this.sky = [];
    for (let i = 0; i < skyPerFrame; i++) this.sky.push(mkLight(skyMapSize, skyBias, skyNormalBias));
    this.rtFrame = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: true });
    this.rtAcc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
    this.quadScene = new THREE.Scene();
    this.quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quadMat = new THREE.ShaderMaterial({
      uniforms: { tex: { value: this.rtFrame.texture } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: 'uniform sampler2D tex; varying vec2 vUv; void main(){ vec4 c = texture2D(tex, vUv); gl_FragColor = vec4(max(c.rgb, 0.0), 1.0); }',
      blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true,
    });
    this.quadScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.quadMat));
    this.n = 0;
    // brandpuntsafstand uit beeldhoek en sensorhoogte
    const sensorH = lens.sensorH || 0.02475;
    this.focal = (sensorH / 2) / Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
    this.apR = lens.fStop ? this.focal / (2 * lens.fStop) : 0;
    this.rot = [Math.random(), Math.random(), Math.random(), Math.random(), Math.random(), Math.random()];
  }

  frame() {
    const k = this.n + 1, { camera, renderer, center, bounds } = this, R = bounds.radius;
    const fr = (x, j) => (x + this.rot[j]) % 1;
    // zon: punt op de schijf
    {
      const s = this.sun, d = new THREE.Vector3(...s.dir).normalize();
      const t1 = new THREE.Vector3().crossVectors(d, Math.abs(d.y) < 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0)).normalize();
      const t2 = new THREE.Vector3().crossVectors(d, t1);
      const r = Math.sqrt(fr(halton(k, 11), 0)) * Math.tan(s.angle || 0), th = 2 * Math.PI * fr(halton(k, 13), 1);
      d.addScaledVector(t1, r * Math.cos(th)).addScaledVector(t2, r * Math.sin(th)).normalize();
      this.sunLight.position.copy(center).addScaledVector(d, 3 * R);
      this.sunLight.color.setRGB(...s.color);
      this.sunLight.intensity = s.intensity;
    }
    // hemel: gestratificeerde uniforme bolrichtingen; E = 4π L / n
    const n = this.sky.length;
    for (let i = 0; i < n; i++) {
      const u = fr((halton(k, 2) + i / n) % 1, 2), v = fr(halton(k, 3), 3);
      const z = 1 - 2 * u, rr = Math.sqrt(Math.max(0, 1 - z * z)), ph = 2 * Math.PI * v + i * 2.399;
      const dir = [rr * Math.cos(ph), z, rr * Math.sin(ph)];
      const L = this.envFn(dir[0], dir[1], dir[2]);
      const m = Math.max(L[0], L[1], L[2], 1e-6);
      const l = this.sky[i];
      l.position.copy(center).addScaledVector(new THREE.Vector3(...dir), 3 * R);
      l.color.setRGB(L[0] / m, L[1] / m, L[2] / m);
      l.intensity = 4 * Math.PI * m * this.envScale / n;
    }
    // camera: subpixel + dunne lens
    const jx = halton(k, 5) - 0.5, jy = halton(k, 7) - 0.5;
    let lx = 0, ly = 0;
    if (this.apR > 0) {
      const r = Math.sqrt(fr(halton(k, 17), 4)) * this.apR, th = 2 * Math.PI * fr(halton(k, 19), 5);
      // vijfhoekig-achtig diafragma is niet nodig; rond is prima
      lx = r * Math.cos(th); ly = r * Math.sin(th);
    }
    const right = new THREE.Vector3(1, 0, 0).applyQuaternion(this.base.quat);
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(this.base.quat);
    camera.position.copy(this.base.pos).addScaledVector(right, lx).addScaledVector(up, ly);
    camera.quaternion.copy(this.base.quat);
    const F = this.lens.focus;
    const V = this.view;
    const pxPerM = (V.fullH / 2) / (F * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2));
    camera.setViewOffset(V.fullW, V.fullH, V.x + jx - lx * pxPerM, V.y + jy + ly * pxPerM, W, H);
    camera.updateMatrixWorld();

    renderer.setRenderTarget(this.rtFrame);
    renderer.setClearColor(0x000000, 1);
    renderer.clear();
    renderer.render(this.scene, camera);
    renderer.setRenderTarget(this.rtAcc);
    if (this.n === 0) { renderer.setClearColor(0x000000, 1); renderer.clear(); }
    const ac = renderer.autoClear; renderer.autoClear = false;
    renderer.render(this.quadScene, this.quadCam);
    renderer.autoClear = ac;
    renderer.setRenderTarget(null);
    this.n++;
  }

  async run(N, onProgress) {
    const t0 = performance.now();
    for (let i = 0; i < N; i++) {
      this.frame();
      if (i % 8 === 7) {
        // even ademhalen zodat de browser niet vastloopt
        await new Promise(r => setTimeout(r, 0));
        if (onProgress) onProgress(i + 1, (performance.now() - t0) / 1000);
      }
    }
    const px = new Float32Array(W * H * 4);
    this.renderer.readRenderTargetPixels(this.rtAcc, 0, 0, W, H, px);
    // omdraaien (WebGL leest van onder naar boven) en delen door N
    const out = new Float32Array(W * H * 3);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const s = ((H - 1 - y) * W + x) * 4, d = (y * W + x) * 3;
      out[d] = px[s] / this.n; out[d + 1] = px[s + 1] / this.n; out[d + 2] = px[s + 2] / this.n;
    }
    return out;
  }
}

// ------------------------------------------------------------------ camera-nabewerking
function boxBlur(src, w, h, r, ch = 3) {
  const tmp = new Float32Array(src.length), out = new Float32Array(src.length);
  for (let y = 0; y < h; y++) for (let c = 0; c < ch; c++) {
    let acc = 0; const row = y * w;
    for (let x = -r; x <= r; x++) acc += src[(row + clamp(x, 0, w - 1)) * ch + c];
    for (let x = 0; x < w; x++) {
      tmp[(row + x) * ch + c] = acc / (2 * r + 1);
      acc += src[(row + Math.min(w - 1, x + r + 1)) * ch + c] - src[(row + Math.max(0, x - r)) * ch + c];
    }
  }
  for (let x = 0; x < w; x++) for (let c = 0; c < ch; c++) {
    let acc = 0;
    for (let y = -r; y <= r; y++) acc += tmp[(clamp(y, 0, h - 1) * w + x) * ch + c];
    for (let y = 0; y < h; y++) {
      out[(y * w + x) * ch + c] = acc / (2 * r + 1);
      acc += tmp[(Math.min(h - 1, y + r + 1) * w + x) * ch + c] - tmp[(Math.max(0, y - r) * w + x) * ch + c];
    }
  }
  return out;
}
const blur3 = (a, w, h, r, ch = 3) => boxBlur(boxBlur(boxBlur(a, w, h, r, ch), w, h, r, ch), w, h, r, ch);

// filmische curve (ACES-benadering van Hill), werkt in lineair licht
function acesFit(v) {
  const a = v * (v + 0.0245786) - 0.000090537, b = v * (0.983729 * v + 0.4329510) + 0.238081;
  return a / b;
}
const M_IN = [[0.59719, 0.35458, 0.04823], [0.07600, 0.90834, 0.01566], [0.02840, 0.13383, 0.83777]];
const M_OUT = [[1.60475, -0.53108, -0.07367], [-0.10208, 1.10813, -0.00605], [-0.00327, -0.07276, 1.07602]];
const mul = (M, r, g, b) => [M[0][0] * r + M[0][1] * g + M[0][2] * b, M[1][0] * r + M[1][1] * g + M[1][2] * b, M[2][0] * r + M[2][1] * g + M[2][2] * b];
const oetf = (v) => v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055;

/**
 * Van lineaire HDR-pixels naar een 'camerabeeld' op een canvas.
 * opts: exposure (vermenigvuldiger) of autoKey (doel-logaritmisch gemiddelde),
 *       wb [r,g,b], bloom, vignette, ca (kleurschifting), grain, sharpen,
 *       contrast (S-curve na tonemapping), saturation, lift
 */
export function develop(lin, opts = {}) {
  const o = Object.assign({ autoKey: 0.2, exposure: 0, wb: [1, 1, 1], bloom: 0.035, bloomThreshold: 1.2, vignette: 0.28, ca: 0.0009,
    grain: 0.016, sharpen: 0.35, contrast: 0.06, saturation: 1.0, lift: 0.0, seed: 7 }, opts);
  const N = W * H;
  // belichting
  let exp = o.exposure;
  if (!exp) {
    let s = 0, c = 0;
    for (let i = 0; i < N; i += 7) { const L = 0.2126 * lin[i * 3] + 0.7152 * lin[i * 3 + 1] + 0.0722 * lin[i * 3 + 2]; s += Math.log(1e-4 + L); c++; }
    exp = o.autoKey / Math.exp(s / c);
  }
  const img = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) for (let c = 0; c < 3; c++) img[i * 3 + c] = lin[i * 3 + c] * exp * o.wb[c];
  // halo/bloom rond fel licht (lens en sensor zijn nooit perfect)
  if (o.bloom > 0) {
    const w2 = W >> 2, h2 = H >> 2, small = new Float32Array(w2 * h2 * 3);
    for (let y = 0; y < h2; y++) for (let x = 0; x < w2; x++) for (let c = 0; c < 3; c++) {
      let s = 0; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) s += img[((y * 4 + j) * W + x * 4 + i) * 3 + c];
      small[(y * w2 + x) * 3 + c] = Math.max(0, s / 16 - o.bloomThreshold * 0.5);
    }
    const b1 = blur3(small, w2, h2, 3), b2 = blur3(small, w2, h2, 12);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const fx = clamp(x / 4 - 0.5, 0, w2 - 1.001), fy = clamp(y / 4 - 0.5, 0, h2 - 1.001);
      const x0 = Math.floor(fx), y0 = Math.floor(fy), ax = fx - x0, ay = fy - y0;
      for (let c = 0; c < 3; c++) {
        const s = (arr) => { const g = (xx, yy) => arr[(yy * w2 + xx) * 3 + c];
          return (g(x0, y0) * (1 - ax) + g(x0 + 1, y0) * ax) * (1 - ay) + (g(x0, y0 + 1) * (1 - ax) + g(x0 + 1, y0 + 1) * ax) * ay; };
        img[(y * W + x) * 3 + c] += o.bloom * (s(b1) * 0.6 + s(b2) * 0.4);
      }
    }
  }
  // kleurschifting (lateraal) + vignettering
  const out = new Float32Array(N * 3);
  const cx = W / 2, cy = H / 2, rmax = Math.hypot(cx, cy);
  const sample = (x, y, c) => {
    x = clamp(x, 0, W - 1.001); y = clamp(y, 0, H - 1.001);
    const x0 = Math.floor(x), y0 = Math.floor(y), ax = x - x0, ay = y - y0;
    const g = (xx, yy) => img[(yy * W + xx) * 3 + c];
    return (g(x0, y0) * (1 - ax) + g(x0 + 1, y0) * ax) * (1 - ay) + (g(x0, y0 + 1) * (1 - ax) + g(x0 + 1, y0 + 1) * ax) * ay;
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const dx = x - cx, dy = y - cy, r = Math.hypot(dx, dy) / rmax;
    const vig = 1 - o.vignette * Math.pow(r, 2.2);
    const i = (y * W + x) * 3;
    out[i] = sample(cx + dx * (1 + o.ca), cy + dy * (1 + o.ca), 0) * vig;
    out[i + 1] = img[i + 1] * vig;
    out[i + 2] = sample(cx + dx * (1 - o.ca), cy + dy * (1 - o.ca), 2) * vig;
  }
  // tooncurve -> display
  const disp = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    let [r, g, b] = mul(M_IN, out[i * 3], out[i * 3 + 1], out[i * 3 + 2]);
    r = acesFit(r); g = acesFit(g); b = acesFit(b);
    [r, g, b] = mul(M_OUT, r, g, b);
    const l = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    r = l + (r - l) * o.saturation; g = l + (g - l) * o.saturation; b = l + (b - l) * o.saturation;
    const rgb = [r, g, b].map(v => {
      v = oetf(clamp(v, 0, 1));
      v = v + o.contrast * (v - 0.5) * (1 - Math.abs(2 * v - 1)) * 2; // zachte S
      return o.lift + v * (1 - o.lift);
    });
    disp[i * 3] = rgb[0]; disp[i * 3 + 1] = rgb[1]; disp[i * 3 + 2] = rgb[2];
  }
  // verscherping (unsharp mask, zoals de beeldverwerking van een camera)
  let fin = disp;
  if (o.sharpen > 0) {
    const bl = boxBlur(disp, W, H, 1);
    fin = new Float32Array(N * 3);
    for (let i = 0; i < N * 3; i++) fin[i] = disp[i] + o.sharpen * (disp[i] - bl[i]);
  }
  // sensorruis: luminantie + wat chroma, iets 'klonterig' (niet per pixel wit)
  let s = o.seed * 9301 + 49297;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const gn = new Float32Array(N), gc = new Float32Array(N * 2);
  for (let i = 0; i < N; i++) { gn[i] = (rnd() + rnd() + rnd() - 1.5); gc[i * 2] = rnd() - 0.5; gc[i * 2 + 1] = rnd() - 0.5; }
  const gnb = boxBlur(gn, W, H, 1, 1);
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'); const id = g.createImageData(W, H);
  for (let i = 0; i < N; i++) {
    const L = 0.3 * fin[i * 3] + 0.59 * fin[i * 3 + 1] + 0.11 * fin[i * 3 + 2];
    const amp = o.grain * (0.6 + 1.4 * Math.sqrt(clamp(L)) * (1 - 0.5 * L));
    const n = (gn[i] * 0.55 + gnb[i] * 1.6) * amp;
    const cr = gc[i * 2] * amp * 0.5, cb = gc[i * 2 + 1] * amp * 0.5;
    id.data[i * 4] = clamp(fin[i * 3] + n + cr) * 255 + rnd() - 0.5;
    id.data[i * 4 + 1] = clamp(fin[i * 3 + 1] + n) * 255 + rnd() - 0.5;
    id.data[i * 4 + 2] = clamp(fin[i * 3 + 2] + n + cb) * 255 + rnd() - 0.5;
    id.data[i * 4 + 3] = 255;
  }
  g.putImageData(id, 0, 0);
  return c;
}

// ------------------------------------------------------------------ opslaan en sturen
async function post(path, obj) {
  const r = await fetch(path, { method: 'POST', body: JSON.stringify(obj) });
  return r.text();
}
export const log = (msg) => { console.log(msg); return post('/log', { msg: String(msg) }).catch(() => {}); };

function encode(c, maxBytes) {
  let q = 0.9, url;
  for (;;) {
    url = c.toDataURL('image/webp', q);
    if (url.length * 0.75 <= maxBytes || q <= 0.5) break;
    q -= 0.04;
  }
  return { url, q: Math.round(q * 100) / 100 };
}
export async function saveAll(srcCanvas, base) {
  const out = [];
  let prev = srcCanvas;
  // budgetten gelijk aan de oude bestanden (ongeveer), zodat de pagina niet zwaarder wordt
  for (const [w, h, max] of [[1600, 1100, 240000], [800, 550, 80000], [400, 275, 25000]]) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    g.drawImage(prev, 0, 0, w, h);
    const { url, q } = encode(c, max);
    const res = await post('/save', { name: `${base}-${w}.webp`, data: url });
    out.push(`${base}-${w}.webp q=${q} ${res}`);
    prev = c;
  }
  return out.join('\n');
}

// Standaard afloop: ?n=<frames>&auto=1 rendert, ontwikkelt en slaat op.
// Export voor Blender Cycles (?export=1): alle meshes met hun procedurele texturen
// als GLB, plus camera/lens/zon als JSON. Lampen en de shader-hemel blijven achter;
// die bouwt b-blender.py zelf op.
export async function exportForBlender(acc, name) {
  const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const objs = acc.scene.children.filter(o => !o.isLight && !o.userData.noExport && !(o.isDirectionalLight) && o.type !== 'Object3D');
  const cam = acc.camera;
  const meta = {
    name,
    camera: { position: acc.base.pos.toArray(), quaternion: acc.base.quat.toArray(), fov: cam.fov,
      view: acc.view, W, H, focus: acc.lens.focus, fStop: acc.lens.fStop || 0, sensorH: acc.lens.sensorH || 0.02475 },
    sun: { dir: acc.sun.dir, angle: acc.sun.angle, color: acc.sun.color, intensity: acc.sun.intensity },
    hedge: window.HAAG || null,
  };
  // glTF kent geen oneindige verzwakkingsafstand (wordt null en breekt de import)
  acc.scene.traverse(o => { if (o.material && o.material.transmission > 0) { o.material.attenuationDistance = 1000; o.material.thickness = 0; } });
  const glb = await new GLTFExporter().parseAsync(objs, { binary: true, maxTextureSize: 4096 });
  const b64 = await new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(new Blob([glb])); });
  const res = await post('/export', { name, glb: b64, meta });
  await log(`${name}: export ${res}`);
}

export async function runScene({ acc, name, develop: devOpts, frames = 512 }) {
  const qs = new URLSearchParams(location.search);
  if (qs.get('export') === '1') {
    await exportForBlender(acc, name);
    // achtergrondplaat: alleen de wolkenlucht, met exact dezelfde camera (voor b-blender.py)
    const dome = acc.scene.children.find(o => o.userData.noExport && o.material && o.material.isShaderMaterial);
    if (dome) {
      acc.scene.children.forEach(o => { if (o !== dome) o.visible = false; });
      acc.lens.fStop = 0; acc.apR = 0;
      const lin = await acc.run(32);
      const c = develop(lin, { exposure: 1.0, autoKey: 0, bloom: 0, vignette: 0, ca: 0, grain: 0, sharpen: 0, contrast: 0, saturation: 1.0 });
      const res = await post('/plate', { name, data: c.toDataURL('image/png') });
      await log(`${name}: plaat ${res}`);
    }
    await log(`${name}: KLAAR`); window.__done = true; return;
  }
  const N = parseInt(qs.get('n') || frames, 10);
  await log(`${name}: start ${N} frames`);
  const lin = await acc.run(N, (i, s) => { if (i % 64 === 0) log(`${name}: ${i}/${N} (${s.toFixed(0)} s)`); });
  const canvas = develop(lin, devOpts);
  document.body.innerHTML = ''; canvas.style.width = '100%'; document.body.appendChild(canvas);
  window.__canvas = canvas;
  if (qs.get('auto') === '1') {
    const res = await saveAll(canvas, qs.get('out') || name);
    await log(`${name}: opgeslagen\n${res}`);
  }
  await log(`${name}: KLAAR`);
  window.__done = true;
}

// ------------------------------------------------------------------ buitenhemel
// Analytische daghemel (zonder zonneschijf: die is de zonnelamp) met optionele
// wolkendeken, een grond met albedo en een band huizen aan de overkant voor
// reflecties in glas. Waarden lineair; zon-irradiantie ≈ sunE.
export function outdoorEnvFn({ sunDir, sunE = 6, zenith = [0.18, 0.32, 0.7], horizon = [0.75, 0.82, 0.92], cloud = 0.35, cloudBright = 1.0,
  groundAlbedo = [0.22, 0.2, 0.18], street = true, seed = 4, fbmFn, noiseFn } = {}) {
  const s = new THREE.Vector3(...sunDir).normalize();
  const skyIrr = Math.PI * (0.6 * zenith[1] + 0.4 * horizon[1]) * (1 + cloud);
  const gL = groundAlbedo.map(a => a * (sunE * Math.max(0, s.y) * (1 - 0.6 * cloud) + skyIrr) / Math.PI);
  return (x, y, z) => {
    if (y < -0.02) return gL.slice();
    const yy = Math.max(0, y);
    const t = Math.pow(1 - yy, 3);
    let c = [0, 1, 2].map(k => zenith[k] + (horizon[k] - zenith[k]) * t);
    // zonnegloed (Mie): helder rond de zon
    const cs = clamp(x * s.x + y * s.y + z * s.z, -1, 1);
    const glow = 0.9 * Math.pow(Math.max(0, cs), 24) + 0.25 * Math.pow(Math.max(0, cs), 4);
    c = c.map((v, k) => v + glow * [1.0, 0.92, 0.75][k]);
    if (cloud > 0 && fbmFn) {
      const u = Math.atan2(x, z), v = yy;
      const n = fbmFn(u * 3.5, v * 9 + u * 0.3, seed, 5);
      const cov = smooth(1 - cloud - 0.15, 1 - cloud + 0.25, n) * smooth(0.0, 0.08, yy);
      const lit = 0.75 + 0.25 * Math.max(0, cs) + 0.15 * (n - 0.5);
      const cc = [0.95, 0.96, 0.98].map(v2 => v2 * cloudBright * lit * (0.9 + 0.3 * t));
      c = c.map((v2, k) => v2 + (cc[k] - v2) * cov);
    }
    if (street && y < 0.14) {
      const az = Math.atan2(x, z);
      const roof = 0.06 + 0.06 * Math.abs(Math.sin(az * 3.0)) + 0.025 * Math.sign(Math.sin(az * 7));
      if (y < roof) {
        const f = (az * 10 % 1 + 1) % 1, bx = Math.floor(az * 10);
        const win = Math.abs(f - 0.5) < 0.22 && y > 0.012 && y < roof - 0.02;
        const lit = 0.4 + 0.6 * Math.max(0, -(x * s.x + z * s.z)); // gevels die naar de zon kijken zijn lichter
        let fc = [0.20, 0.085, 0.05].map(v2 => v2 * (0.8 + 0.4 * ((bx * 7919) % 13) / 13) * lit * sunE / 6);
        if (y > roof - 0.02) fc = [0.04, 0.04, 0.045];
        if (win) fc = Math.abs(f - 0.5) > 0.19 ? [0.7, 0.7, 0.68].map(v2 => v2 * lit * sunE / 6) : [0.05, 0.06, 0.07];
        c = fc;
      }
    }
    return c;
  };
}

// ------------------------------------------------------------------ wolkenlucht
// Hemelkoepel met volumetrische stapelwolken (cumulus) tussen ~0,9 en 2,4 km hoogte.
// Per pixel wordt door de wolkenlaag gemarcheerd: de voetafdruk komt uit 2D-fbm,
// de hoogte van de wolk volgt die voetafdruk (platte onderkant, bolle top) en 3D-ruis
// rafelt de randen. Per stap wordt richting de zon gemeten hoeveel wolk ertussen zit
// (zelfschaduw), zodat onderkanten grijs worden en toppen wit. Verre wolken lossen op
// in de nevel van de horizon. Elke frame een andere startverschuiving (geen banding).
export function skyDome({ sunDir, zenith = [0.18, 0.32, 0.7], horizon = [0.75, 0.82, 0.92], coverage = 0.5, cloudBright = 1.15,
  offset = [0, 0], scale = 1, radius = 350, sunL = 1.35 } = {}) {
  const s = new THREE.Vector3(...sunDir).normalize();
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {
      sunDir: { value: s }, zen: { value: new THREE.Vector3(...zenith) }, hor: { value: new THREE.Vector3(...horizon) },
      cov: { value: coverage }, bright: { value: cloudBright }, off: { value: new THREE.Vector2(...offset) }, sc: { value: scale },
      seed: { value: 0 }, sunL: { value: sunL },
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize((modelMatrix * vec4(position, 0.0)).xyz); gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform vec3 sunDir, zen, hor; uniform float cov, bright, sc, seed, sunL; uniform vec2 off; varying vec3 vDir;
      float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float h31(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(mix(h21(i), h21(i + vec2(1, 0)), u.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), u.x), u.y); }
      float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); vec3 u = f * f * (3.0 - 2.0 * f);
        float a = mix(mix(h31(i), h31(i + vec3(1,0,0)), u.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), u.x), u.y);
        float b = mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), u.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), u.x), u.y);
        return mix(a, b, u.z); }
      float fbm2(vec2 p){ float s = 0.0, a = 0.5; mat2 r = mat2(0.8, -0.6, 0.6, 0.8); for (int i = 0; i < 5; i++){ s += a * vn(p); p = r * p * 2.03 + 11.7; a *= 0.5; } return s; }
      float fbm3(vec3 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 3; i++){ s += a * vn3(p); p = p * 2.11 + 7.3; a *= 0.5; } return s; }
      const float B0 = 0.9, B1 = 2.4;
      float foot(vec2 xz){ vec2 q = xz * 0.55 * sc + off; return smoothstep(1.0 - cov, 1.0 - cov + 0.3, fbm2(q)); }
      float density(vec3 p){
        float f = foot(p.xz);
        if (f <= 0.0) return 0.0;
        float h = (p.y - B0) / (B1 - B0);
        float top = 0.15 + 0.85 * f;                         // hogere top waar de voetafdruk sterker is
        float prof = smoothstep(0.0, 0.04, h) * smoothstep(top, top * 0.55, h);
        float d = prof * f;
        d -= 0.55 * fbm3(p * 3.2) * (0.35 + h);              // rafelige, bolle randen
        return clamp(d * 3.0, 0.0, 1.0);
      }
      void main(){
        vec3 d = normalize(vDir);
        float y = max(d.y, 0.0);
        float t = pow(1.0 - y, 3.0);
        vec3 sky = mix(zen, hor, t);
        float cs = max(dot(d, sunDir), 0.0);
        sky += (0.9 * pow(cs, 24.0) + 0.25 * pow(cs, 4.0)) * vec3(1.0, 0.92, 0.75);
        vec3 col = sky;
        if (d.y > 0.015) {
          float t0 = B0 / d.y, t1 = min(B1 / d.y, t0 + 14.0);
          const int N = 56;
          float dt = (t1 - t0) / float(N);
          float T = 1.0; vec3 L = vec3(0.0);
          float j = fract(h21(gl_FragCoord.xy + seed * 17.0) + seed);
          vec3 amb = mix(vec3(0.42, 0.46, 0.55), vec3(0.62, 0.66, 0.74), 0.5) * bright;
          float phase = 0.75 + 1.4 * pow(cs, 6.0);
          for (int i = 0; i < N; i++) {
            float tt = t0 + (float(i) + j) * dt;
            vec3 p = d * tt;
            float den = density(p);
            if (den > 0.002) {
              float sh = 0.0;
              for (int k = 1; k <= 5; k++) sh += density(p + sunDir * (0.09 * float(k) * float(k) * 0.5));
              float Ts = exp(-sh * 1.6);
              float h = (p.y - B0) / (B1 - B0);
              vec3 Lp = sunL * bright * Ts * phase * vec3(1.0, 0.97, 0.92) + amb * (0.55 + 0.6 * h);
              float a = 1.0 - exp(-den * 22.0 * dt);
              L += T * a * Lp; T *= 1.0 - a;
              if (T < 0.02) break;
            }
          }
          float haze = smoothstep(3.0, 26.0, t0);
          vec3 cl = L + sky * T;
          col = mix(cl, sky, haze * 0.8);
        }
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(radius, 64, 32), mat);
  m.castShadow = m.receiveShadow = false; m.frustumCulled = false; m.userData.noExport = true;
  m.onBeforeRender = () => { mat.uniforms.seed.value = Math.random(); };
  return m;
}

// ------------------------------------------------------------------ verwering
// Procedurele vervuiling in wereldcoördinaten, in de shader: verticale regenstrepen,
// een donkerdere spatzone vlak boven de grond met een groenige zweem (algen) en
// grote vlekken. Voor gevels (vlak in x/y of z/y) en bestrating (x/z).
export function weather(mat, { streak = 0.22, splash = 0.25, mottle = 0.12, groundY = 0, scale = 1, floor = false } = {}) {
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = 'varying vec3 vWPosG;\n' + sh.vertexShader.replace('#include <project_vertex>',
      '#include <project_vertex>\n vWPosG = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = `varying vec3 vWPosG;
      float hG(vec2 p){ p = fract(p * vec2(233.34, 851.73)); p += dot(p, p + 23.45); return fract(p.x * p.y); }
      float nG(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(mix(hG(i), hG(i + vec2(1, 0)), u.x), mix(hG(i + vec2(0, 1)), hG(i + vec2(1, 1)), u.x), u.y); }
      float fG(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a * nG(p); p = p * 2.07 + 5.3; a *= 0.5; } return s; }
      ` + sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      {
        vec3 w = vWPosG * ${scale.toFixed(3)};
        float g = 1.0;
        ${floor ? `
        g *= 1.0 - ${mottle.toFixed(3)} * 2.0 * (fG(w.xz * 0.7) - 0.5);
        g *= 1.0 - ${streak.toFixed(3)} * smoothstep(0.55, 0.85, fG(w.xz * 3.0 + 9.0));
        ` : `
        float hz = w.x + w.z;
        float st = fG(vec2(hz * 5.0, w.y * 0.25)) * 0.7 + fG(vec2(hz * 19.0, w.y * 0.6)) * 0.3;
        g *= 1.0 - ${streak.toFixed(3)} * smoothstep(0.42, 0.75, st);
        float sp = smoothstep(0.7, 0.0, w.y - ${groundY.toFixed(3)}) * (0.75 + 0.5 * fG(vec2(hz * 3.0, w.y * 4.0)));
        g *= 1.0 - ${splash.toFixed(3)} * sp;
        float lum = dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(lum) * vec3(0.92, 1.0, 0.86), ${splash.toFixed(3)} * sp * 0.8);
        g *= 1.0 - ${mottle.toFixed(3)} * 2.0 * (fG(vec2(hz, w.y) * 0.6) - 0.5);
        `}
        diffuseColor.rgb *= g;
      }`);
  };
  mat.customProgramCacheKey = () => `weather-${streak}-${splash}-${mottle}-${groundY}-${scale}-${floor}`;
  return mat;
}
