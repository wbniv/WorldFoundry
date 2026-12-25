// The three rings and their sketch shader, shared by lighting.html and light.html (mockup.py inlines it).
const gl=document.getElementById('c').getContext('webgl2',{antialias:true,preserveDrawingBuffer:true});
if(!gl) document.querySelector('.note').textContent='This sketch needs WebGL 2.';
const VS=`#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 t; layout(location=3) in vec2 uv;
uniform mat3 R; uniform mat4 VP; out vec3 P,N,T; out vec2 U;
void main(){P=R*p;N=R*n;T=R*t;U=uv;gl_Position=VP*vec4(P,1.);}`;
const FS=`#version 300 es
precision highp float; const float HALFW=${HALF.toFixed(4)}; in vec3 P,N,T; in vec2 U; out vec4 o;
uniform sampler2D baked,flat_,mat_; uniform float cut; uniform vec3 fwd,eye,amb,lampD[3],lampC[3]; uniform float tex,hi,re,rf,steel;
// The engine lighting plan's lamps, for lamp 0 only: near = its distance (0 = a sun), cone = cosine of its half angle, strip = half its length.
uniform float near,cone,strip,shade,rad[3]; uniform mat3 RI[3];
vec3 toLamp(int i,float s,out float fall){ fall=1.; if(i>0||near<=0.) return lampD[i];
  vec3 at=lampD[0]*near+normalize(cross(lampD[0],vec3(0,.2,1)))*s, l=at-P; float d2=dot(l,l);
  fall=min(2.2,.72*near*near/d2); if(cone>0.) fall*=smoothstep(cone,mix(cone,1.,.35),dot(normalize(-l),-normalize(at))); return normalize(l); }
// Does a ring stand between this point and the lamp? Each is a flat washer, so one plane crossing per ring decides.
float clear(vec3 l){ float open=1.; for(int j=0;j<3;j++){ vec3 a=P*RI[j], d=l*RI[j]; if(abs(d.z)<1e-3) continue;
  float s=-a.z/d.z; if(s<.12||(near>0.&&s>near)) continue; float r=length(a.xy+d.xy*s), soft=.02+.02*s;
  open*=1.-smoothstep(HALFW+soft,HALFW-soft,abs(r-rad[j])); } return open; }
// Pure light, no room: each lamp is a soft pool where it stands, over a faint all-round glow.
vec3 glow(vec3 d,float r){
  vec3 c=amb*mix(.10,.34,smoothstep(-.7,.9,d.z));
  for(int i=0;i<3;i++) c+=lampC[i]*1.3*smoothstep(.70-.35*r,.99,dot(d,lampD[i]));
  return c;}
void main(){
  vec4 b=texture(baked,U),f=texture(flat_,U); if(f.a<.5) discard; if(cut>0.&&dot(P-eye,fwd)>cut) discard;   // cut: only what is nearer than this
  vec3 m=texture(mat_,U).rgb, n=normalize(N), t=normalize(T), v=normalize(eye-P);
  if(dot(n,v)<0.) n=-n; vec3 bi=normalize(cross(n,t));
  vec3 a=mix(b.rgb,f.rgb,tex);
  if(tex>.5&&re>0.){ vec2 s=1./vec2(textureSize(mat_,0));
    float dx=texture(mat_,U+vec2(s.x,0)).r-texture(mat_,U-vec2(s.x,0)).r, dy=texture(mat_,U+vec2(0,s.y)).r-texture(mat_,U-vec2(0,s.y)).r;
    float side=dot(bi,normalize(P-n*dot(P,n)))>0.?1.:-1.;
    n=normalize(n-re*3.6*(t*dx*.9+bi*side*dy)); }
  vec3 L[3],C[3]; for(int i=0;i<3;i++){ float fall; L[i]=toLamp(i,0.,fall); C[i]=lampC[i]*fall; if(shade>.5&&dot(lampC[i],vec3(1))>0.) C[i]*=clear(L[i]); }
  vec3 lit=amb; for(int i=0;i<3;i++) lit+=C[i]*max(0.,dot(n,L[i]));
  vec3 c=a*lit; float ruby=m.g;
  vec3 spec=mix(mix(vec3(1.,.80,.48),vec3(.92,.94,.97),steel),vec3(1.,.7,.75),ruby);
  if(hi>.5) for(int i=0;i<3;i++){
    if(dot(n,L[i])<=0.) continue; float best=0.;
    for(int q=(i==0&&strip>0.?-6:0);q<=(i==0&&strip>0.?6:0);q++){ float fall,k=0.;   // a strip: the brightest of thirteen places along it
    vec3 h=normalize(toLamp(i,strip*float(q)/6.,fall)+v); float nh=max(0.,dot(n,h));
    if(hi<1.5) k=.62*pow(nh,ruby>.5?120.:24.);
    else if(hi<2.5||ruby>.5){ float al=ruby>.5?.12:.36, a2=al*al, q=nh*nh*(a2-1.)+1.; k=.62*a2*a2/(q*q); }
    else { float th=dot(t,h), across=dot(bi,h);   // grooves run round the ring
      k=exp(-(across*across/.32+th*th/.012)/max(.05,nh*nh)); k*=.75+.5*fract(sin(floor(U.y*64.)*12.9898)*43758.5); }
    best=max(best,k); } c+=spec*C[i]*best; }
  if(tex>.5&&rf>0.){ float fr=mix(.55,1.,pow(1.-max(0.,dot(n,v)),5.));
    c=mix(c,c*.55+glow(reflect(-v,n),ruby>.5?.1:.45)*spec*fr*1.2,rf*(ruby>.5?.35:.8)); }
  o=vec4(min(c,vec3(1.)),1.);}`;
const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))document.querySelector('.note').textContent=gl.getShaderInfoLog(x);return x;};
const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);gl.useProgram(pr);
const u=n=>gl.getUniformLocation(pr,n);
function ring(r){const S=48,v=[],q=(a,b,c,d)=>v.push(...a,...b,...c,...a,...c,...d);
 for(let i=0;i<S;i++){const A=i/S*2*Math.PI,B=(i+1)/S*2*Math.PI,u0=i/6%1,u1=u0+1/6;
  const P=(a,R,z,n,U,V)=>[R*Math.cos(a),R*Math.sin(a),z,...n(a),-Math.sin(a),Math.cos(a),0,U,V], I=r-HALF,O=r+HALF;
  for(const s of [1,-1]){const n=()=>[0,0,s];q(P(A,I,s*THICK,n,u0,.98),P(B,I,s*THICK,n,u1,.98),P(B,O,s*THICK,n,u1,.02),P(A,O,s*THICK,n,u0,.02));}
  for(const [R,s,V] of [[O,1,.05],[I,-1,.95]]){const n=a=>[s*Math.cos(a),s*Math.sin(a),0];q(P(A,R,-THICK,n,.3,V),P(B,R,-THICK,n,.31,V),P(B,R,THICK,n,.31,V),P(A,R,THICK,n,.3,V));}}
 const b=gl.createBuffer(),va=gl.createVertexArray();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);
 [[0,3,0],[1,3,12],[2,3,24],[3,2,36]].forEach(([l,n,o])=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,44,o);});return [va,v.length/11];}
let left=9; const load=s=>{const t=gl.createTexture(),i=new Image();i.onload=()=>{gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,i);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);if(!--left)start();};i.src=s;return t;};
const rings=RINGS.map(([r,n],i)=>({g:ring(r),t:MAPS[n].map(load),steel:n==='bandmid'?1:0}));
const mul=(a,b)=>{const o=[];for(let c=0;c<3;c++)for(let r=0;r<3;r++)o.push(a[r]*b[c*3]+a[3+r]*b[c*3+1]+a[6+r]*b[c*3+2]);return o;};
const RX=a=>[1,0,0,0,Math.cos(a),Math.sin(a),0,-Math.sin(a),Math.cos(a)],RY=a=>[Math.cos(a),0,-Math.sin(a),0,1,0,Math.sin(a),0,Math.cos(a)];
const eye=[0,-9.2,2.6],nz=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},dt=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const f=nz(eye.map(x=>-x)),rt=nz(cr(f,[0,0,1])),up=cr(rt,f),k=1/Math.tan(.375),as=gl.canvas.width/gl.canvas.height,n=1,fa=40;
const V=[rt[0],up[0],-f[0],0,rt[1],up[1],-f[1],0,rt[2],up[2],-f[2],0,-dt(rt,eye),-dt(up,eye),dt(f,eye),1],PJ=[k/as,0,0,0,0,k,0,0,0,0,-(fa+n)/(fa-n),-1,0,0,-2*fa*n/(fa-n),0];
const VP=[];for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let j=0;j<4;j++)s+=PJ[j*4+r]*V[c*4+j];VP.push(s);}
// look: {bg, amb, lamps:[[direction, colour] up to 3], tex, hi, re, rf}
function drawRings(t,look){gl.viewport(0,0,gl.canvas.width,gl.canvas.height);gl.clearColor(...(look.cut?[0,0,0,0]:[...look.bg,1]));gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);
 gl.uniformMatrix4fv(u('VP'),false,VP);gl.uniform3fv(u('eye'),eye);gl.uniform3fv(u('fwd'),f);gl.uniform1f(u('cut'),look.cut||0);gl.uniform3fv(u('amb'),look.amb);
 const D=[],C=[];for(let i=0;i<3;i++){const l=look.lamps[i]||[[0,0,1],[0,0,0]];D.push(...nz(l[0]));C.push(...l[1]);}
 gl.uniform3fv(u('lampD'),D);gl.uniform3fv(u('lampC'),C);for(const k of ['tex','hi','re','rf','near','cone','strip','shade'])gl.uniform1f(u(k),look[k]||0);
 let R=mul(RX(1.15),RY(.25));const w=[RX(t*.30),mul(RX(1.0),RY(t*.42)),mul(RY(.9),RX(t*.55))];
 const Rs=w.map(x=>R=mul(R,x));gl.uniformMatrix3fv(u('RI'),false,Rs.flat());gl.uniform1fv(u('rad'),RINGS.map(x=>x[0]));
 rings.forEach((g,i)=>{gl.uniformMatrix3fv(u('R'),false,Rs[i]);gl.uniform1f(u('steel'),g.steel);['baked','flat_','mat_'].forEach((s,j)=>{gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,g.t[j]);gl.uniform1i(u(s),j);});gl.bindVertexArray(g.g[0]);gl.drawArrays(gl.TRIANGLES,0,g.g[1]);});}
