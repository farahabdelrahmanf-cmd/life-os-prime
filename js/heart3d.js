/* Anatomical heart, rendered on the GPU (WebGL, no libraries, no model files).
   The heart is a signed-distance field: ventricles, atria, auricles, aorta and its arch
   branches, pulmonary trunk and arteries, vena cavae, pulmonary veins. Coronary arteries
   are generated along the grooves where the chambers meet. beat() contracts the ventricles
   and fills the atria, like the real cycle. */

const VERT = `
attribute vec2 aPos;
void main() { gl_Position = vec4(aPos, 0.0, 1.0); }`;

const FRAG = `
precision highp float;
uniform vec2 uRes;
uniform float uTime;
uniform float uPulse;
uniform mat3 uRot;

float smin(float a, float b, float k) { float h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h * h * k * 0.25; }
float sdEllipsoid(vec3 p, vec3 r) { float k0 = length(p / r); float k1 = length(p / (r * r)); return k0 * (k0 - 1.0) / k1; }
float sdCapsule(vec3 p, vec3 a, vec3 b, float r) { vec3 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h) - r; }
float dot2(vec3 v) { return dot(v, v); }
float sdRoundCone(vec3 p, vec3 a, vec3 b, float r1, float r2) {
  vec3 ba = b - a; float l2 = dot(ba, ba); float rr = r1 - r2; float a2 = l2 - rr * rr; float il2 = 1.0 / l2;
  vec3 pa = p - a; float y = dot(pa, ba); float z = y - l2; float x2 = dot2(pa * l2 - ba * y); float y2 = y * y * l2; float z2 = z * z * l2;
  float k = sign(rr) * rr * rr * x2;
  if (sign(z) * a2 * z2 > k) return sqrt(x2 + z2) * il2 - r2;
  if (sign(y) * a2 * y2 < k) return sqrt(x2 + y2) * il2 - r1;
  return (sqrt(x2 * a2 * il2) + y * rr) * il2 - r1;
}

float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}

// ---- parts: filled by parts(), read by map() and shade() ----
float gVent, gRV, gLV, gRA, gLA, gAtria, gAorta, gBlue, gPV, gRidge, gFat;

void parts(vec3 p) {
  float c = uPulse;
  float vs = 1.0 - 0.17 * c;
  float lv = sdRoundCone(p, vec3(0.06, 0.28, -0.06), vec3(0.34 - 0.06 * c, -0.78 + 0.10 * c, 0.04), 0.64 * vs, 0.17);
  float rv = sdRoundCone(p, vec3(-0.27, 0.32, 0.20), vec3(-0.02, -0.34 + 0.04 * c, 0.27), 0.46 * vs, 0.18);
  gLV = lv; gRV = rv;
  gVent = smin(lv, rv, 0.13);

  float fill = 1.0 + 0.06 * c;
  float ra = sdEllipsoid(p - vec3(-0.52, 0.56, 0.02), vec3(0.27, 0.36, 0.30) * fill);
  float rau = sdEllipsoid(p - vec3(-0.30, 0.84, 0.30), vec3(0.17, 0.15, 0.12) * fill);
  float la = sdEllipsoid(p - vec3(0.40, 0.60, -0.28), vec3(0.34, 0.26, 0.26) * fill);
  float lau = sdEllipsoid(p - vec3(0.64, 0.64, 0.18), vec3(0.14, 0.11, 0.09) * fill);
  gRA = smin(ra, rau, 0.07); gLA = smin(la, lau, 0.05);
  gAtria = smin(gRA, gLA, 0.08);

  float ar = 0.145 + 0.014 * c;
  float ao = sdCapsule(p, vec3(0.02, 0.42, 0.04), vec3(0.05, 0.95, 0.02), ar);
  ao = smin(ao, sdCapsule(p, vec3(0.05, 0.95, 0.02), vec3(0.28, 1.26, -0.08), ar), 0.07);
  ao = smin(ao, sdCapsule(p, vec3(0.28, 1.26, -0.08), vec3(0.58, 1.18, -0.22), ar), 0.07);
  ao = smin(ao, sdCapsule(p, vec3(0.58, 1.18, -0.22), vec3(0.70, 0.78, -0.34), ar * 0.95), 0.07);
  ao = smin(ao, sdCapsule(p, vec3(0.17, 1.22, -0.05), vec3(0.14, 1.52, -0.06), 0.058), 0.05);
  ao = smin(ao, sdCapsule(p, vec3(0.31, 1.27, -0.10), vec3(0.34, 1.55, -0.12), 0.052), 0.05);
  ao = smin(ao, sdCapsule(p, vec3(0.45, 1.25, -0.17), vec3(0.56, 1.48, -0.19), 0.050), 0.05);
  gAorta = ao;

  float pt = sdCapsule(p, vec3(-0.01, 0.42, 0.28), vec3(0.12, 0.86, 0.20), 0.105);
  pt = smin(pt, sdCapsule(p, vec3(0.12, 0.86, 0.20), vec3(0.56, 0.96, -0.02), 0.075), 0.05);
  pt = smin(pt, sdCapsule(p, vec3(0.12, 0.86, 0.20), vec3(-0.30, 1.0, -0.12), 0.07), 0.05);
  float svc = sdCapsule(p, vec3(-0.55, 0.66, 0.0), vec3(-0.56, 1.30, -0.05), 0.10);
  float ivc = sdCapsule(p, vec3(-0.50, 0.28, -0.04), vec3(-0.54, -0.12, -0.26), 0.095);
  gBlue = smin(smin(pt, svc, 0.04), ivc, 0.04);

  float pv = sdCapsule(p, vec3(0.55, 0.58, -0.36), vec3(1.02, 0.74, -0.46), 0.058);
  pv = smin(pv, sdCapsule(p, vec3(0.60, 0.42, -0.36), vec3(1.02, 0.30, -0.48), 0.058), 0.03);
  gPV = pv;

  // coronary arteries: ridges along the grooves between chambers (generated, so they follow the surface)
  float g1 = abs(gLV - gRV);            // anterior interventricular groove
  float g2 = abs(gRA - gRV);            // right atrioventricular groove
  float g3 = abs(gLA - gLV);            // left atrioventricular (circumflex) groove
  float g = min(g1, min(g2 * 1.15, g3 * 1.15));
  gRidge = exp(-g * g / 0.00028);
  gFat = exp(-g * g / 0.0036);
}

float map(vec3 p) {
  parts(p);
  float body = smin(gVent, gAtria, 0.11);
  body = smin(body, gAorta, 0.07);
  body = smin(body, gBlue, 0.06);
  body = smin(body, gPV, 0.04);
  float near = smoothstep(0.10, 0.0, abs(body));
  float front = smoothstep(-0.25, 0.15, p.z);
  body -= 0.020 * gRidge * near * front;
  return body;
}

vec3 calcNormal(vec3 p) {
  vec2 e = vec2(1.0, -1.0) * 0.0018;
  return normalize(e.xyy * map(p + e.xyy) + e.yyx * map(p + e.yyx) + e.yxy * map(p + e.yxy) + e.xxx * map(p + e.xxx));
}

vec3 shade(vec3 p, vec3 rd, vec3 L) {
  float d = map(p);
  vec3 n = calcNormal(p);
  // tissue grain
  float gr = noise(p * 26.0) * 0.6 + noise(p * 60.0) * 0.4;
  n = normalize(n + 0.10 * (vec3(noise(p * 30.0 + 7.0), noise(p * 30.0 + 13.0), noise(p * 30.0 + 29.0)) - 0.5));
  float ridge = gRidge * smoothstep(0.10, 0.0, abs(d)) * smoothstep(-0.25, 0.15, p.z);

  float wAo = exp(-max(gAorta, 0.0) * 55.0);
  float wBl = exp(-max(gBlue, 0.0) * 55.0);
  float wPV = exp(-max(gPV, 0.0) * 55.0);
  float wAt = exp(-max(gAtria, 0.0) * 55.0);
  float wVe = exp(-max(gVent, 0.0) * 55.0);
  float wSum = wAo + wBl + wPV + wAt + wVe + 1e-4;
  vec3 col = (wAo * vec3(0.56, 0.13, 0.11) + wBl * vec3(0.07, 0.07, 0.27) + wPV * vec3(0.46, 0.07, 0.08)
            + wAt * vec3(0.27, 0.035, 0.055) + wVe * vec3(0.31, 0.019, 0.024)) / wSum;
  col *= 0.88 + 0.24 * gr;

  // fat: along grooves, around the base, a little on the atria
  float fat = gFat * 0.75 + smoothstep(0.30, 0.75, p.y) * 0.45 * (wVe / wSum) + 0.25 * wAt / wSum;
  fat *= smoothstep(0.35, 0.8, noise(p * 7.0) + 0.35 * gFat);
  fat *= 1.0 - clamp((wBl + wAo + wPV) / wSum * 1.4, 0.0, 1.0);
  col = mix(col, vec3(0.80, 0.50, 0.16), clamp(fat, 0.0, 0.8));
  // fine surface vessels (branches of the coronary arteries and veins)
  float v1 = noise(p * 8.5 + 3.0), v2 = noise(p * 17.0 + 11.0);
  float web = smoothstep(0.035, 0.0, abs(v1 - 0.5)) * 0.8 + smoothstep(0.025, 0.0, abs(v2 - 0.5)) * 0.5;
  web *= (wVe + 0.5 * wAt) / wSum * smoothstep(-0.2, 0.2, p.z);
  col = mix(col, vec3(0.40, 0.025, 0.05), clamp(web, 0.0, 0.75));
  // coronary vessels
  col = mix(col, vec3(0.42, 0.025, 0.03), ridge * 0.9);

  // lighting
  vec3 V = -rd;
  float ndl = dot(n, L);
  float wrap = clamp((ndl + 0.55) / 1.55, 0.0, 1.0);
  vec3 diffuse = col * (0.16 + 1.25 * wrap) + vec3(0.20, 0.008, 0.012) * pow(1.0 - clamp(ndl, 0.0, 1.0), 2.0) * 0.6;
  vec3 H = normalize(L + V);
  float fres = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 4.0);
  float wet = 1.0 - 0.55 * clamp(fat, 0.0, 1.0);
  float spec = pow(max(dot(n, H), 0.0), 110.0) * 1.1 * wet + pow(max(dot(n, H), 0.0), 14.0) * 0.14 * wet;
  vec3 L2 = normalize(vec3(0.7, 0.2, -0.5));
  float rim = pow(clamp(dot(n, normalize(L2 + V * 0.4)), 0.0, 1.0), 3.0) * 0.22;

  // ambient occlusion
  float ao = 0.0, sc = 1.0;
  for (int i = 0; i < 5; i++) { float h = 0.02 + 0.07 * float(i); ao += (h - map(p + n * h)) * sc; sc *= 0.72; }
  ao = clamp(1.0 - 2.4 * ao, 0.0, 1.0);

  vec3 c = diffuse * ao + vec3(1.0, 0.9, 0.85) * spec * (0.4 + 0.6 * ao) + vec3(0.9, 0.25, 0.3) * (fres * 0.35 + rim) * ao;
  return c;
}

void main() {
  vec2 uv = (2.0 * gl_FragCoord.xy - uRes) / min(uRes.x, uRes.y);
  vec3 ta = vec3(0.12, 0.26, 0.0);
  vec3 ro = ta + uRot * vec3(0.0, 0.18, 3.9);
  vec3 ww = normalize(ta - ro);
  vec3 uu = normalize(cross(ww, uRot * vec3(0.0, 1.0, 0.0)));
  vec3 vv = cross(uu, ww);
  vec3 rd = normalize(uv.x * uu + uv.y * vv + 2.6 * ww);
  vec3 L = normalize(uRot * vec3(-0.55, 0.75, 0.65));

  // beat: the whole organ swells slightly with the ventricular squeeze
  float t = 0.0;
  // bounding sphere
  float b = dot(ro, rd); float cc = dot(ro, ro) - 2.3 * 2.3; float disc = b * b - cc;
  vec4 outc = vec4(0.0);
  if (disc > 0.0) {
    t = max(-b - sqrt(disc), 0.0);
    float tmax = -b + sqrt(disc);
    bool hit = false;
    for (int i = 0; i < 90; i++) {
      vec3 p = ro + rd * t;
      float d = map(p);
      if (d < 0.0012) { hit = true; break; }
      t += d * 0.9;
      if (t > tmax) break;
    }
    if (hit) {
      vec3 p = ro + rd * t;
      vec3 c = shade(p, rd, L);
      c = pow(c, vec3(1.0 / 2.2));
      outc = vec4(c, 1.0);
    }
  }
  gl_FragColor = vec4(outc.rgb * outc.a, outc.a);
}`;

function compile(gl, type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.warn('heart shader:', gl.getShaderInfoLog(s)); return null; }
  return s;
}

const rotY = a => [Math.cos(a), 0, -Math.sin(a), 0, 1, 0, Math.sin(a), 0, Math.cos(a)];
const rotX = a => [1, 0, 0, 0, Math.cos(a), Math.sin(a), 0, -Math.sin(a), Math.cos(a)];
const mul = (a, b) => { const o = new Array(9); for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[c * 3 + r] = a[r] * b[c * 3] + a[3 + r] * b[c * 3 + 1] + a[6 + r] * b[c * 3 + 2]; return o; };
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** Returns { beat(), setStill(bool), destroy() } or null when WebGL isn't available. */
export function initHeart(canvas, opts = {}) {
  const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return null;
  const vs = compile(gl, gl.VERTEX_SHADER, VERT), fs = compile(gl, gl.FRAGMENT_SHADER, FRAG);
  if (!vs || !fs) return null;
  const prog = gl.createProgram();
  gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'aPos');
  gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(prog, n);
  const uRes = U('uRes'), uTime = U('uTime'), uPulse = U('uPulse'), uRot = U('uRot');

  let still = !!opts.still, beatT0 = -10, dragYaw = 0, dragPitch = 0, dragging = false, lastX = 0, lastY = 0;
  let visible = true, raf = 0, last = 0;
  const scale = opts.scale || 0.8, frameMs = opts.frameMs || 33;

  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2) * scale;
    const w = Math.max(1, Math.round(canvas.clientWidth * dpr)), h = Math.max(1, Math.round(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h);
  };

  const pulseAt = t => {
    const dt = t - beatT0;
    const lub = smooth(0, 0.07, dt) * (1 - smooth(0.07, 0.30, dt));
    const dub = 0.45 * smooth(0.30, 0.36, dt) * (1 - smooth(0.36, 0.52, dt));
    return Math.max(lub, dub);
  };

  const frame = ms => {
    raf = 0;
    if (!visible || document.hidden) return;
    if (ms - last < frameMs) { raf = requestAnimationFrame(frame); return; }
    last = ms;
    const t = ms / 1000;
    resize();
    if (!dragging) { dragYaw *= 0.95; dragPitch *= 0.95; }
    const sway = still ? 0 : 0.30 * Math.sin(t * 0.45);
    const yaw = -0.42 + sway + dragYaw, pitch = 0.06 + 0.04 * Math.sin(t * 0.31) * (still ? 0 : 1) + dragPitch;
    gl.uniform2f(uRes, canvas.width, canvas.height);
    gl.uniform1f(uTime, t);
    gl.uniform1f(uPulse, still ? 0 : (opts.fixedPulse ?? pulseAt(t)));
    gl.uniformMatrix3fv(uRot, false, new Float32Array(mul(rotY(yaw), rotX(-pitch))));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    raf = requestAnimationFrame(frame);
  };
  const kick = () => { if (!raf && visible && !document.hidden) raf = requestAnimationFrame(frame); };

  const io = 'IntersectionObserver' in window ? new IntersectionObserver(e => { visible = e[0].isIntersecting; kick(); }) : null;
  if (io) io.observe(canvas);
  const onVis = () => kick();
  document.addEventListener('visibilitychange', onVis);

  const down = e => { dragging = true; lastX = e.clientX; lastY = e.clientY; canvas.setPointerCapture(e.pointerId); };
  const move = e => { if (!dragging) return; dragYaw += (e.clientX - lastX) * 0.012; dragPitch = Math.max(-0.5, Math.min(0.5, dragPitch - (e.clientY - lastY) * 0.006)); lastX = e.clientX; lastY = e.clientY; };
  const up = () => { dragging = false; };
  canvas.addEventListener('pointerdown', down); canvas.addEventListener('pointermove', move);
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);

  kick();
  return {
    beat() { beatT0 = performance.now() / 1000; },
    setStill(v) { still = !!v; },
    destroy() { cancelAnimationFrame(raf); document.removeEventListener('visibilitychange', onVis); if (io) io.disconnect(); },
  };
}
