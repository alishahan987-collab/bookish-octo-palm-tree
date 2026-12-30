// Real-time honey jar: glass, honey, label, dipper and pouring stream, all procedural.
import * as THREE from 'three';

const NOISE = `
float strip(float x,float c,float w){return smoothstep(w,w*.35,abs(x-c));}
// Two tall softboxes and a window, reflected in the glass.
float studio(vec3 r){
  float a=atan(r.x,r.z);
  float s=strip(a,-1.15,.16)*smoothstep(-.75,-.2,r.y)*smoothstep(.95,.5,r.y)*.95;
  s+=strip(a,1.42,.07)*smoothstep(-.8,-.1,r.y)*smoothstep(.95,.5,r.y)*.6;
  s+=strip(a,-.78,.035)*smoothstep(-.6,0.,r.y)*smoothstep(.9,.4,r.y)*.35;
  return s;
}`;
const VERT = `
varying vec3 vN,vV,vP;
void main(){vP=position;vec4 m=modelViewMatrix*vec4(position,1.);vV=normalize(-m.xyz);vN=normalize(normalMatrix*normal);gl_Position=projectionMatrix*m;}`;

const STREAM_VERT = `
varying vec3 vN,vV,vP;uniform float uTop,uBottom,uTime,uFlow;
void main(){
  float t=.5-position.y;                       // 0 at the dipper, 1 at the surface
  float y=mix(uTop,uBottom,t);
  float r=mix(.125,.034,pow(t,.42))+.05*smoothstep(.94,1.,t);
  r*=1.+.05*sin(t*26.-uTime*5.);
  r*=uFlow;
  float w=.02*t*sin(uTime*1.7+t*5.);
  vec3 p=vec3(position.x*r+w,y,position.z*r+.6*w);
  vP=vec3(0.,1.,0.);
  vec4 m=modelViewMatrix*vec4(p,1.);vV=normalize(-m.xyz);
  vN=normalize(normalMatrix*vec3(position.x,.05,position.z));gl_Position=projectionMatrix*m;}`;

const HONEY_FRAG = `
varying vec3 vN,vV,vP;uniform vec3 uDeep,uMid,uGlow;uniform float uThin,uHeight;
${NOISE}
void main(){
  vec3 n=normalize(vN);float f=clamp(dot(n,normalize(vV)),0.,1.);
  // Light arrives from behind and to the right, and is bent across the body.
  float side=n.x*.5+.5;
  float back=pow(f,1.5)*.55+pow(side,2.4)*.62;
  float h=clamp(vP.y/uHeight,0.,1.);
  back*=mix(.72,1.12,h);
  back=mix(back,.55+.5*side,uThin);
  vec3 c=mix(uDeep,uMid,smoothstep(.05,.55,back));
  c=mix(c,uGlow,smoothstep(.5,1.15,back));
  vec3 r=reflect(-normalize(vV),n);
  c+=vec3(1.,.93,.78)*studio(r)*mix(.12,.75,uThin);
  c+=uGlow*pow(1.-f,4.)*.25;
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`;
const SURFACE_FRAG = `
varying vec3 vN,vV,vP;uniform vec3 uDeep,uMid,uGlow;uniform float uTime,uFlow;
void main(){
  float d=length(vP.xz);
  float ring=sin(d*34.-uTime*4.)*exp(-d*5.)*uFlow;
  float edge=smoothstep(.7,.93,d);
  vec3 c=mix(uMid,uGlow,.42+.3*vP.x+ring*.28);
  c=mix(c,uGlow*1.12,edge*.6);
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`;
const GLASS_FRAG = `
varying vec3 vN,vV,vP;uniform float uGain;
${NOISE}
void main(){
  vec3 n=normalize(vN);vec3 v=normalize(vV);if(dot(n,v)<0.)n=-n;
  float f=dot(n,v);float fr=pow(1.-f,3.2);
  float s=studio(reflect(-v,n));
  float a=clamp(fr*.62+s*.9,0.,1.)*uGain;
  vec3 c=mix(vec3(.80,.88,.78),vec3(1.,.985,.94),clamp(s*1.4,0.,1.));
  gl_FragColor=vec4(c,a);
  #include <colorspace_fragment>
}`;

const GOLD_FRAG = `
varying vec3 vN,vV,vP;
${NOISE}
void main(){
  vec3 n=normalize(vN),r=reflect(-normalize(vV),n);
  float x=n.x*.5+.5;
  float l=.34+.4*smoothstep(.0,.42,x)*smoothstep(.78,.36,x)+.2*smoothstep(.72,.95,x)+.45*max(n.y,0.)+studio(r)*.7;
  vec3 c=mix(vec3(.22,.12,.03),vec3(.80,.58,.25),smoothstep(.1,.75,l));
  c=mix(c,vec3(1.,.92,.70),smoothstep(.72,1.35,l));
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`;

const lathe = (pts, seg = 96) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg);
const smooth = (pts, n = 90) => new THREE.SplineCurve(pts.map(p => new THREE.Vector2(p[0], p[1]))).getPoints(n).map(p => [Math.max(p.x, 0), p.y]);

function labelTexture() {
  const c = document.createElement('canvas'); c.width = 1536; c.height = 900;
  const g = c.getContext('2d');
  g.fillStyle = '#f4ecda'; g.fillRect(0, 0, 1536, 900);
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(120,90,40,${Math.random() * .035})`; g.fillRect(Math.random() * 1536, Math.random() * 900, 2, 1 + Math.random() * 3); }
  g.strokeStyle = '#b08d4a'; g.lineWidth = 6; g.strokeRect(34, 34, 1468, 832);
  g.lineWidth = 2; g.strokeRect(50, 50, 1436, 800);
  g.fillStyle = '#17352a'; g.textAlign = 'center';
  const serif = '"Libre Caslon Display",Georgia,serif';
  // A single comb cell with a drop: the maker's mark.
  g.save(); g.translate(768, 205); g.strokeStyle = '#a67c34'; g.lineWidth = 7; g.beginPath();
  for (let i = 0; i < 6; i++) { const a = Math.PI / 6 + i * Math.PI / 3; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * 82, Math.sin(a) * 82); }
  g.closePath(); g.stroke(); g.fillStyle = '#b97716'; g.beginPath(); g.moveTo(0, -46); g.bezierCurveTo(10, -14, 34, 4, 30, 28); g.arc(0, 26, 30, 0, Math.PI); g.bezierCurveTo(-34, 4, -10, -14, 0, -46); g.fill(); g.restore();
  g.font = `188px ${serif}`; g.fillText('AL-MUMTAZ', 768, 492, 1330);
  g.font = `92px ${serif}`; g.letterSpacing = '38px'; g.fillText('HONEY', 787, 618); g.letterSpacing = '0px';
  g.fillStyle = '#a67c34'; g.fillRect(618, 668, 300, 3);
  g.fillStyle = '#4a3420'; g.font = `50px ${serif}`; g.fillText('From Our Hives to Your Home', 768, 762);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function woodTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#a9713f'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 130; i++) { g.strokeStyle = `rgba(${60 + Math.random() * 40},${30 + Math.random() * 20},12,${.06 + Math.random() * .2})`; g.lineWidth = .5 + Math.random() * 2.4; const x = Math.random() * 256; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 10, 80, x - 10, 170, x + 4, 256); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

export const TONES = {
  amber: ['#5a1e02', '#c46a08', '#ffbe3d'],
  light: ['#8a4a05', '#e3a126', '#ffe08a'],
  dark: ['#240a02', '#7a3008', '#d9791c'],
};

export async function createJar(canvas, { tone = 'amber', pour = true, lid = false, still = false } = {}) {
  await Promise.race([document.fonts.load('100px "Libre Caslon Display"'), new Promise(r => setTimeout(r, 2500))]);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: still });
  renderer.setPixelRatio(still ? 2 : Math.min(devicePixelRatio, innerWidth < 760 ? 1.75 : 2));
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(26, 1, .1, 60);
  scene.add(new THREE.HemisphereLight('#fffaf0', '#5d6a55', 1.7));
  const key = new THREE.DirectionalLight('#fff1d8', 2.1); key.position.set(-4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight('#ffc56b', 2.6); rim.position.set(5, 3, -3); scene.add(rim);

  const [d, m, g] = TONES[tone].map(c => new THREE.Color(c));
  const col = { uDeep: { value: d }, uMid: { value: m }, uGlow: { value: g } };
  const time = { value: 0 }, flow = { value: pour ? 1 : 0 };
  const jar = new THREE.Group(); scene.add(jar);

  // Glass, one continuous profile from base to rim.
  const body = [[0, 0], [.84, 0], [.95, .025], [.995, .1], [1, .3], [1, .9], [1, 1.62], [.985, 1.8], [.9, 1.97], [.8, 2.07], [.785, 2.14], [.785, 2.34], [.83, 2.37], [.84, 2.41], [.8, 2.45], [.74, 2.43]];
  const glass = new THREE.Mesh(lathe(body.slice(0, 1).concat(smooth(body.slice(1), 120))), new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: GLASS_FRAG, uniforms: { uGain: { value: 1 } }, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
  glass.renderOrder = 5; jar.add(glass);

  // Honey: the profile is rebuilt when the level moves, so it follows the shoulder of the jar.
  const inner = y => y < .16 ? .78 + .15 * Math.sqrt(y / .16) : y < 1.66 ? .935 : THREE.MathUtils.lerp(.935, .72, Math.min((y - 1.66) / .45, 1));
  const honeyMat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: HONEY_FRAG, uniforms: { ...col, uThin: { value: 0 }, uHeight: { value: 2 } } });
  const honey = new THREE.Mesh(new THREE.BufferGeometry(), honeyMat); jar.add(honey);
  const surface = new THREE.Mesh(new THREE.CircleGeometry(1, 72).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: SURFACE_FRAG, uniforms: { ...col, uTime: time, uFlow: flow } })); jar.add(surface);
  let level = -1;
  const setLevel = y => {
    if (Math.abs(y - level) < .004) return; level = y;
    const pts = [[0, .06]]; for (let i = 0; i <= 26; i++) { const yy = .06 + (y - .06) * i / 26; pts.push([inner(yy - .06), yy]); }
    honey.geometry.dispose(); honey.geometry = lathe(pts, 72);
    const r = inner(y - .06); surface.position.y = y; surface.scale.set(r, 1, r);
  };
  setLevel(lid ? 2.07 : 1.7);

  // A few suspended bubbles.
  const bub = new THREE.InstancedMesh(new THREE.SphereGeometry(.013, 8, 8), new THREE.MeshBasicMaterial({ color: g, transparent: true, opacity: .75 }), 26), mx = new THREE.Matrix4();
  for (let i = 0; i < 26; i++) { const a = i * 2.4, s = .5 + (i * 37 % 10) / 9; mx.makeScale(s, s, s); mx.setPosition(Math.cos(a) * .94, .25 + (i * 53 % 100) / 100 * 1.15, Math.sin(a) * .94); bub.setMatrixAt(i, mx); } jar.add(bub);

  const arc = 2.25;
  const label = new THREE.Mesh(new THREE.CylinderGeometry(1.008, 1.008, 1.2, 64, 1, true, -arc / 2, arc), new THREE.MeshStandardMaterial({ map: labelTexture(), roughness: .82 }));
  label.position.y = .92; jar.add(label);

  if (lid) {
    const gold = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: GOLD_FRAG });
    const L = new THREE.Mesh(lathe([[.86, 2.06], [.875, 2.08], [.875, 2.36], [.87, 2.375], [.855, 2.39], [.84, 2.392], [0, 2.392]]), gold); jar.add(L);
    const band = new THREE.Mesh(lathe([[.88, 2.11], [.886, 2.13], [.88, 2.15]]), gold); jar.add(band);
  }

  let stream, mound, dipper, pollen;
  if (pour) {
    // Dipper
    const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: .55 });
    dipper = new THREE.Group();
    const p = [[0, -.42]]; for (let i = 0; i < 6; i++) { const y = -.36 + i * .135, r = .2 + .16 * Math.sin((i + .7) / 6.4 * Math.PI); p.push([r * .62, y - .035], [r * .95, y - .025], [r, y + .02], [r * .95, y + .062], [r * .62, y + .072]); }
    p.push([.11, .5], [.085, .62], [.075, 1.6], [.085, 2.9], [.11, 3.1], [.09, 3.25], [0, 3.28]);
    dipper.add(new THREE.Mesh(lathe(p, 48), wood));
    const coat = [[0, -.5]]; for (let i = 0; i <= 40; i++) { const t = i / 40; coat.push([(.2 + .185 * Math.sin((t * .86 + .1) * Math.PI)) * (1 + .025 * Math.sin(t * 34)) * Math.min(1, t * 6 + .25), -.5 + t * .74]); }
    dipper.add(new THREE.Mesh(lathe(coat, 48), new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: HONEY_FRAG, uniforms: { ...col, uThin: { value: .75 }, uHeight: { value: 1 } } })));
    dipper.position.set(0, 3.42, 0); dipper.rotation.z = -.62; scene.add(dipper);
    stream = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 20, 70, true), new THREE.ShaderMaterial({ vertexShader: STREAM_VERT, fragmentShader: HONEY_FRAG, uniforms: { ...col, uThin: { value: 1 }, uHeight: { value: 1 }, uTop: { value: 3.12 }, uBottom: { value: 1.7 }, uTime: time, uFlow: flow } }));
    stream.frustumCulled = false; stream.position.x = -.24; scene.add(stream);
    mound = new THREE.Mesh(new THREE.SphereGeometry(.13, 32, 16), new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: HONEY_FRAG, uniforms: { ...col, uThin: { value: 1 }, uHeight: { value: 1 } } })); mound.position.x = -.24; scene.add(mound);
    // Pollen in the sunlight
    const n = 70, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) { pos[i * 3] = (Math.random() - .5) * 6; pos[i * 3 + 1] = Math.random() * 4.6; pos[i * 3 + 2] = (Math.random() - .5) * 4; }
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    pollen = new THREE.Points(pg, new THREE.PointsMaterial({ color: '#f3cf83', size: .022, transparent: true, opacity: .55, depthWrite: false })); scene.add(pollen);
    // Plinth
    const stone = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.7, .34, 120).translate(0, -.17, 0), new THREE.MeshStandardMaterial({ color: '#2c5a46', roughness: .7 }));
    scene.add(stone);
    const sc = document.createElement('canvas'); sc.width = sc.height = 256; const sg = sc.getContext('2d'); let gr = sg.createRadialGradient(128, 128, 60, 128, 128, 126); gr.addColorStop(0, 'rgba(4,14,9,.85)'); gr.addColorStop(1, 'rgba(4,14,9,0)'); sg.fillStyle = gr; sg.fillRect(0, 0, 256, 256);
    // Amber light thrown through the honey
    sg.globalCompositeOperation = 'lighter'; gr = sg.createRadialGradient(214, 150, 4, 206, 150, 46); gr.addColorStop(0, 'rgba(255,170,50,.85)'); gr.addColorStop(1, 'rgba(255,150,30,0)'); sg.fillStyle = gr; sg.fillRect(0, 0, 256, 256);
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false })); sh.rotation.x = -Math.PI / 2; sh.position.y = .006; scene.add(sh);
  }

  const midY = pour ? 1.98 : 1.24, spanY = pour ? 5.1 : 2.75, spanX = pour ? 4.1 : 2.3;
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h;
    const t = Math.tan(camera.fov * Math.PI / 360); camera.userData.z = Math.max(spanY / 2 / t, spanX / 2 / t / camera.aspect) + 1; camera.updateProjectionMatrix();
  }
  let spin = 0, vel = 0, mxp = 0, myp = 0, sx = 0, sy = 0, scroll = 0, start = null, T = 0;
  const FILL = 11, LOW = .5, HIGH = 1.76;
  function draw() {
    if (pour) {
      const e = start === null ? FILL : (T - start), k = Math.min(e / FILL, 1);
      setLevel(LOW + (HIGH - LOW) * k);
      flow.value = 1; stream.material.uniforms.uBottom.value = level - .01; mound.position.y = level; const b = 1 + .1 * Math.sin(T * 3.1); mound.scale.set(b, .42, b);
      const thin = k < 1 ? 1 : THREE.MathUtils.lerp(1, .55, Math.min((e - FILL) / 3, 1)); flow.value = start === null ? 1 : thin; mound.scale.multiplyScalar(thin);
    }
    jar.rotation.y = spin + Math.sin(T * .35) * .16 + sx * .22 + scroll * 1.5;
    const z = camera.userData.z || 14; camera.position.set(sx * .7, midY + .75 + sy * .4 + scroll * 1.6, z - scroll * 2); camera.lookAt(0, midY, 0);
    if (dipper) dipper.rotation.z = -.62 + Math.sin(T * .8) * .02;
    if (pollen) pollen.rotation.y = T * .02;
    renderer.render(scene, camera);
  }
  resize(); if (still) { spin = 0; draw(); return { draw, renderer }; }

  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let on = true, last = performance.now(), raf = 0;
  const loop = now => { const dt = Math.min((now - last) / 1000, .05); last = now; T += dt; time.value = T; if (!drag) { spin += vel * dt; vel *= Math.exp(-dt * 2.2); } const k = 1 - Math.exp(-dt * 3); sx += (mxp - sx) * k; sy += (myp - sy) * k; draw(); raf = on && !document.hidden ? requestAnimationFrame(loop) : 0; };
  const wake = () => { if (!raf && on && !document.hidden && !calm) { last = performance.now(); raf = requestAnimationFrame(loop); } };
  let drag = false, px = 0, pt = 0;
  canvas.addEventListener('pointerdown', e => { drag = true; px = e.clientX; pt = e.timeStamp; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', e => { if (!drag) return; const dx = (e.clientX - px) * .011, dt = Math.max(e.timeStamp - pt, 8) / 1000; spin += dx; vel = Math.max(-7, Math.min(7, dx / dt)); px = e.clientX; pt = e.timeStamp; if (calm) draw(); });
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => drag = false);
  canvas.addEventListener('keydown', e => { const s = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (s) { e.preventDefault(); if (calm) { spin += s * .35; draw(); } else vel = s * 2.4; } });
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mxp = e.clientX / innerWidth * 2 - 1; myp = -(e.clientY / innerHeight * 2 - 1); } }, { passive: true });
  addEventListener('scroll', () => { scroll = Math.min(Math.max(scrollY / innerHeight, 0), 1); }, { passive: true });
  new IntersectionObserver(([e]) => { on = e.isIntersecting; wake(); }).observe(canvas);
  document.addEventListener('visibilitychange', wake);
  new ResizeObserver(() => { resize(); draw(); }).observe(canvas);
  if (calm) draw(); else { start = 0; wake(); }
  return { pourAgain() { start = T; if (calm) { start = null; draw(); } } };
}
