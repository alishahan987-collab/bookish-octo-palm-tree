// Honey effects: the pour that opens the page and the menu, and the 3D drop in the story.
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, lim = x => Math.min(1, Math.max(0, x)), ease = x => x*x*(3-2*x);

/* Pour: a running edge made of rounded drips. k goes 0 to 1 as it covers the screen from the top. */
const DRIPS = [[.04,.075,.12],[.2,.06,.3],[.37,.085,.09],[.55,.065,.38],[.73,.08,.14],[.91,.065,.27]];
const edge = (k, w, h, lag=0) => {
  const y = (k*1.55 - .42 - lag)*h, wide = Math.min(1, 620/w), pts = [];
  for (let i=0; i<=160; i++) { const x = i/160*w, u = (x/w-.5)/wide; let d = 0;
    for (const [c,s,l] of DRIPS) { const near = ((u-c+.5)%1+1.5)%1-.5; d = Math.max(d, 0) + l*Math.exp(-((Math.abs(near)/s)**2.6)); }
    pts.push(x.toFixed(1)+' '+(y + d*Math.min(h,900)*(.35+.65*k)).toFixed(1)); }
  return pts.join('L');
};
const run = (ms, draw, done) => { let t0; const f = t => { t0 ??= t; const k = Math.min(1,(t-t0)/ms); draw(k); k<1 ? requestAnimationFrame(f) : done?.(); }; requestAnimationFrame(f); };

{ // Opening
  const el = document.getElementById('pour'); let seen; try { seen = sessionStorage.poured; sessionStorage.poured = 1; } catch {}
  if (seen || still || scrollY>40 || location.hash) el.remove();
  else { const w = innerWidth, h = innerHeight, [dark,rim] = el.querySelectorAll('path'); el.querySelector('svg').setAttribute('viewBox',`0 0 ${w} ${h}`); el.style.background = 'none';
    const draw = k => { const e = edge(.16+.84*k**1.5, w, h); dark.setAttribute('d',`M${e}L${w} ${h*2}L0 ${h*2}Z`); rim.setAttribute('d',`M${e}`); };
    draw(0); run(1700, draw, () => el.remove()); }
}
{ // Menu
  const m = document.getElementById('menu'), pane = m.querySelector('.pane');
  document.getElementById('open').addEventListener('click', () => { if (still) return; const w = innerWidth, h = innerHeight;
    const put = (el,k,lag) => el.style.clipPath = `path("M0 -9L${edge(k,w,h,lag)}L${w} -9Z")`;
    put(m,0,0); put(pane,0,.05); run(850, k => { const e = 1-(1-k)**2; put(m,e,0); put(pane,e,.05); }, () => m.style.clipPath = pane.style.clipPath = ''); });
}

{ // Story: photographs circle a honey drop, then the drop floods the screen
  const sec = document.getElementById('story'), view = sec.querySelector('.stage'), cv = sec.querySelector('canvas'), ring = [...sec.querySelectorAll('.ring figure')];
  let p = 0, near = false, raf = 0, spin = 0, spinTo = 0, held = null, mx = 0, my = 0, px = 0, py = 0, live = 0, scale = 1, slow = 0, last = 0, gl, U = {};
  const pos = () => lim((scrollY-sec.offsetTop+72)/Math.max(1,sec.offsetHeight-innerHeight+72));
  const FS = `precision highp float;uniform vec2 R,M;uniform float T,F,L,C;
  float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
  float cone(vec3 p,float r1,float r2,float h){vec2 q=vec2(length(p.xz),p.y);float b=(r1-r2)/h,a=sqrt(1.-b*b),k=dot(q,vec2(-b,a));return k<0.?length(q)-r1:k>a*h?length(q-vec2(0,h))-r2:dot(q,vec2(a,b))-r1;}
  float map(vec3 p){p.x+=.035*sin(p.y*2.2+T*1.1);float w=.016*sin(p.x*5.+T*1.4)*sin(p.y*4.-T)*sin(p.z*5.+T*.8);
    float d=cone(p,.56,.035,1.45);d=sm(d,length(vec2(length(p.xz),p.y-clamp(p.y,1.4,6.)))-.03,.16);
    d=sm(d,length(p-vec3(.72*cos(T*.5),-.22+.16*sin(T*.7),.72*sin(T*.5)))-.13,.34);
    return sm(d,length(p-vec3(M,.35))-.2*L,.42)+w;}
  vec3 nor(vec3 p){vec2 e=vec2(.004,-.004);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
  float box(vec3 r,vec3 d,vec2 s){vec3 u=normalize(cross(vec3(0,1,0),d)),v=cross(d,u);float z=dot(r,d);if(z<.05)return 0.;vec2 q=abs(vec2(dot(r,u),dot(r,v))/z)-s;return 1.-smoothstep(-.05,.07,max(q.x,q.y));}
  void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.y,R.x*1.45)*2.;u.y-=C;vec2 v=u;u*=1.8;
    vec3 o=vec3(0,0,4.2),r=normalize(vec3(u*.5,-2.1));vec4 c=vec4(0);
    float t=2.4,d=1.,g=9.;if(abs(u.x)<1.5){for(int i=0;i<64;i++){d=map(o+r*t);g=min(g,d/t);if(d<.002||t>5.8)break;t+=d*.92;}}else t=9.;
    float px=1.8/min(R.y,R.x*1.45);
    if(t<5.8){vec3 p=o+r*t,n=nor(p),q=refract(r,n,.69);float s=.06;for(int i=0;i<12;i++){float e=-map(p+q*s);if(e<.002)break;s+=max(e,.03);}
      vec3 b=normalize(q+nor(p+q*s)*-.25);
      float back=.1+1.25*pow(max(dot(b,normalize(vec3(.1,.5,-1.))),0.),3.)+.5*smoothstep(.1,-.9,p.y)*max(-b.z,0.);
      vec3 k=vec3(1.5,1.25,.8)*exp(-vec3(.22,1.25,4.6)*s*1.35)*back+vec3(.42,.15,.008)*(.35+.65*back);
      vec3 f=reflect(r,n);float fr=.035+.965*pow(1.-max(dot(n,-r),0.),5.);
      k+=box(f,normalize(vec3(-.8,.62,.55)),vec2(.13,.34))*vec3(.95,.86,.68)+box(f,normalize(vec3(.95,.05,.2)),vec2(.05,.4))*vec3(.6,.42,.16);
      k+=fr*vec3(1.,.62,.12)*(.35+.4*f.y);
      c=vec4(k/(k+.32)*1.27,1.);c.rgb=min(c.rgb,1.);}
    else if(g<px*1.2){float a=1.-g/(px*1.2);c=vec4(vec3(.62,.3,.03)*a,a);}
    if(F>0.){float e=length(v*vec2(1.,.94))-F*F*3.6-.1*F+.07*(1.-F)*(sin(v.x*3.1+T*.5+1.)+sin(v.y*2.7-T*.4)+.7*sin((v.x-v.y)*4.3));
      float w=3./min(R.y,R.x*1.45),i=1.-smoothstep(-w,w,e),b=smoothstep(-.16,0.,e);
      vec3 h=mix(vec3(1.,.788,.122),vec3(.9,.5,.01),b*b*.9);h+=vec3(.25,.3,.35)*exp(-(e+.1)*(e+.1)*1600.)*smoothstep(.1,.9,dot(normalize(v),normalize(vec2(-.5,.8))));
      c=mix(c,vec4(min(h,1.),1.),i);}
    gl_FragColor=c;}`;
  const boot = () => {
    gl = cv.getContext('webgl', { alpha:true, premultipliedAlpha:true, antialias:false, powerPreference:'low-power' }); if (!gl) return;
    const pr = gl.createProgram(); for (const [ty,src] of [[gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'],[gl.FRAGMENT_SHADER,FS]]) { const s = gl.createShader(ty); gl.shaderSource(s,src); gl.compileShader(s); gl.attachShader(pr,s); }
    gl.bindAttribLocation(pr,0,'a'); gl.linkProgram(pr); if (!gl.getProgramParameter(pr,gl.LINK_STATUS)) { console.error(gl.getProgramInfoLog(pr)); gl = null; return; } gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
    for (const k of 'RMTFLC') U[k] = gl.getUniformLocation(pr,k);
  };
  const size = () => { if (!gl) return; const w = view.clientWidth, h = view.clientHeight, d = Math.min(devicePixelRatio, 2, Math.sqrt(720000/(w*h)))*scale; cv.width = Math.round(w*d); cv.height = Math.round(h*d); gl.viewport(0,0,cv.width,cv.height); };
  const frame = t => {
    raf = 0; const dt = t-last; last = t; p += (pos()-p)*(still?1:.16); spin += (spinTo-spin)*.1; px += (mx-px)*.08; py += (my-py)*.08; live += ((mx||my?1:0)-live)*.06;
    // slow phones get a lighter picture instead of a jerky one
    if (dt<400 && dt>30 && ++slow>14 && scale>.45) { scale *= .75; slow = 0; size(); }
    const W = view.clientWidth, H = view.clientHeight, phone = W<861, rad = Math.min(W*(phone?.36:.31),460), flood = ease(lim((p-.72)/.26)), a0 = p*4.6+spin;
    ring.forEach((f,i) => { const a = a0+i/ring.length*Math.PI*2, z = Math.cos(a), g = lim((p+.12)/.16)*(1-lim((p-.66)/.1));
      f.style.transform = `translate(-50%,-50%) translate3d(${Math.sin(a)*rad}px,${(z*.165+(i%2-.5)*.05)*H}px,0) perspective(900px) rotateY(${Math.sin(a)*-26}deg) scale(${.76+.24*z})`; f.style.zIndex = z>0?3:1; f.style.opacity = g; f.style.filter = `brightness(${(.72+.28*z).toFixed(2)})`; });
    view.style.setProperty('--a', 1-lim((p-.68)/.1)); view.style.setProperty('--b', lim((p-.88)/.08));
    if (gl) { const m = Math.min(H,W*1.45); gl.uniform2f(U.R,cv.width,cv.height); gl.uniform2f(U.M,px*W/m*1.0,-py*H/m*1.0-.24*H/m); gl.uniform1f(U.T,still?2:t/1000%3600); gl.uniform1f(U.F,flood); gl.uniform1f(U.L,live); gl.uniform1f(U.C,.24*H/m); gl.drawArrays(gl.TRIANGLES,0,3); }
    if (near && !still) raf = requestAnimationFrame(frame);
  };
  const go = () => raf ||= requestAnimationFrame(frame);
  new IntersectionObserver(([e]) => { near = e.isIntersecting; if (near) { if (gl===undefined) { boot(); size(); } go(); } }, { rootMargin:'25%' }).observe(sec);
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); gl = null; });
  addEventListener('resize', () => { size(); go(); }); if (still) addEventListener('scroll', go, { passive:true });
  view.addEventListener('pointerdown', e => { held = [e.clientX,spinTo]; view.setPointerCapture(e.pointerId); });
  view.addEventListener('pointermove', e => { const r = view.getBoundingClientRect(); mx = ((e.clientX-r.left)/r.width-.5)*2; my = ((e.clientY-r.top)/r.height-.5)*2; if (held) spinTo = held[1]+(e.clientX-held[0])/r.width*4; });
  for (const n of ['pointerup','pointercancel','pointerleave']) view.addEventListener(n, () => { held = null; mx = my = 0; });
}
