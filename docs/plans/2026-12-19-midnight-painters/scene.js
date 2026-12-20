// Flat site model. Ordinary depth testing also supplies the visibility counts.
const gl = get('scene').getContext('webgl',{antialias:false,preserveDrawingBuffer:true})
const rad = Math.PI/180, sub=(a,b)=>a.map((x,i)=>x-b[i])
const unit=v=>v.map(x=>x/Math.hypot(...v))
const ground=y=>Math.max(0,Math.min(L.village[3],y)-L.rise_start)*L.grade
function shader(type,source){
  const s=gl.createShader(type)
  gl.shaderSource(s,source);gl.compileShader(s)
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s))
  return s
}
const program=gl.createProgram()
gl.attachShader(program,shader(gl.VERTEX_SHADER,`
attribute vec3 p, rgb;
attribute float id;
uniform vec3 eye, right, forward;
uniform bool night;
varying vec3 tone;
varying float key;
void main(){
  if(id>239.5){
    gl_Position=vec4(p.xy,.9999,1.);
    key=id;
    tone=rgb;
    return;
  }
  vec3 v=p-eye;
  float d=dot(v,forward);
  gl_Position=vec4(dot(v,right)*0.97427858,dot(v,cross(right,forward))*1.73205081,1.007*d-2.007,d);
  tone=mix(rgb,vec3(.56,.66,.78),clamp((d-24.)*.004,0.,.29));
  // The yellow terrace throws a pool of light across the otherwise blue road.
  if(night){
    float light=1.-smoothstep(1.,5.,length((p.xy-vec2(-4.9,2.4))*vec2(.7,1.)));
    bool lit=abs(id-7.)<.1 || (id>0.5 && id<2.5) || (id<.5 && rgb.r>.97 && rgb.g>.8);
    vec3 blue=tone*vec3(.29,.41,.71)+vec3(.015,.035,.12);
    if(!lit) tone=mix(blue,tone*vec3(1.,.82,.53),light*.94);
  }
  key=id;
}`))
gl.attachShader(program,shader(gl.FRAGMENT_SHADER,`
precision mediump float;
varying vec3 tone;
varying float key;
uniform bool identify, night;
uniform vec2 canvasSize;
uniform float skyShift;
vec3 star(vec3 color,vec2 p,float radius){
  float d=length(p)/radius;
  color=mix(color,vec3(.4,.62,.78),.5*(1.-smoothstep(.15,1.,d)));
  return mix(color,vec3(1.,.87,.42),1.-smoothstep(.22,.26,d));
}
void main(){
  if(key>239.5 && night){
    vec2 p=gl_FragCoord.xy/canvasSize;
    vec3 c=mix(vec3(.25,.43,.69),vec3(.06,.14,.38),smoothstep(.3,1.,p.y));
    p.x=p.x*1.77778+skyShift;
    c=star(c,p-vec2(.33,.77),.087);
    c=star(c,p-vec2(.58,.89),.043);
    c=star(c,p-vec2(1.11,.76),.051);
    c=star(c,p-vec2(1.26,.91),.032);
    c=star(c,p-vec2(1.57,.84),.122);
    gl_FragColor=vec4(c,1.);
  } else gl_FragColor=vec4(identify?vec3(key/255.,0.,0.):tone,1.);
}`))
gl.linkProgram(program)
if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
gl.useProgram(program)
gl.enable(gl.DEPTH_TEST)
gl.disable(gl.DITHER)
const buffer=gl.createBuffer()
gl.bindBuffer(gl.ARRAY_BUFFER,buffer)
for(const [name,n,off] of [['p',3,0],['rgb',3,12],['id',1,24]]){
  const loc=gl.getAttribLocation(program,name)
  gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,n,gl.FLOAT,false,28,off)
}
let vertexCount=0,lines=0
const uniform=name=>gl.getUniformLocation(program,name)
function build(){
  const verts=[],edges=[]
  let id=0
  function face(ps,hex,shade=1){
    const col=[16,8,0].map(n=>((hex>>n)&255)*shade/255)
    function add(i){verts.push(...ps[i],...col,id)}
    for(let i=1;i+1<ps.length;i++){add(0);add(i);add(i+1)}
    for(let i=0;i<ps.length;i++)for(const j of [i,(i+1)%ps.length])
      edges.push(...ps[j],.7,.81,.84,id)
  }
  // Reserve two triangles for the night camera background.
  id=240
  face([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],0x142853)
  id=0
  const at=(x,y,z=0)=>[x,y,ground(y)+z]
  for(const [points,color] of plots())
    face(points.map(([x,y])=>at(x,y)),parseInt(color.slice(1),16),.81)
  for(const [w,path] of [...L.roads,...drives()]){
    for(let i=1;i<path.length;i++){
      const [x,y]=path[i-1],[a,b]=path[i], [u,v]=unit([a-x,b-y])
      const edge=(x,y,s)=>at(x+s*v*w/2,y-s*u*w/2,.055)
      face([edge(x,y,1),edge(x,y,-1),edge(a,b,-1),edge(a,b,1)],0xe3c88e)
    }
    for(const [x,y] of path) face(Array.from({length:14},(_,i)=>at(x+w*.5*Math.cos(i*Math.PI/7),y+w*.5*Math.sin(i*Math.PI/7),.06)),0xe3c88e)
  }
  const rect=(x,y,z,w,h,col)=>face([[x-w/2,y,z],[x+w/2,y,z],[x+w/2,y,z+h],[x-w/2,y,z+h]],col)
  const circle=(x,y,z,r,col)=>face(Array.from({length:36},(_,i)=>[x+r*Math.cos(i*10*rad),y,z+r*Math.sin(i*10*rad)]),col)
  function building([x,y,w,d,h,rot,k],i){
    const front=k==='clock'||k==='loft',e=h*(k==='clock'?.66:.68)
    const c=Math.cos(rot*rad),s=Math.sin(rot*rad)
    function local(u,v,z){return [x+u*c-v*s,y+u*s+v*c,ground(y)+z]}
    function p(a,b,z){return local(a*w,b*d,z)}
    const col=k==='cafe'?0xf4b631:k==='farm'?0xe9bd6c:[0xd1c9ac,0xe1ce98,0xb8bab0,0xe4d2ab][i%4]
    const corners=[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]]
    for(let j=0;j<4;j++){
      const a=corners[j],b=corners[(j+1)%4],gable=j%2===Number(!front)
      const peak=v=>p(front?0:v[0],front?v[1]:0,h)
      const wall=[p(...a,0),p(...b,0),p(...b,e)]
      if(gable)wall.push(peak(b))
      else face([p(...a,e),p(...b,e),peak(b),peak(a)],k==='farm'?0xb05b30:0x384f73,[1.14,.63,.72,1.2][j])
      face([...wall,p(...a,e)],col,[1,.65,.76,.84][j])
    }
    if(k==='farm'){
      const front=-d/2-4
      const box=(...args)=>block(local,...args)
      box(0,front+2,.018,w,4,.045,0xd8cb9b)
      box(0,front+2,.065,1.86,4,.015,0xf1e4bc)
      for(const side of [-1,1]){
        box(side*w/2,front+2,0,.3,4,.97,0xcac6ac)
        box(side*(w/4+.62),front,0,w/2-1.24,.32,.97,0xcac6ac)
        box(side*1.24,front,0,.5,.5,1.75,0x9ca5aa)
        box(side*1.24,front,1.75,.63,.63,.2,0xe8dfbd)
        for(const f of [.18,.37]){
          box(side*w*f,-d/2-.04,1.18,.86,.09,1.05,0xf9d96b)
          for(const dir of [-1,1])box(side*w*f+dir*.57,-d/2-.05,1.1,.27,.11,1.23,0x2e535b)
        }
      }
      box(0,-d/2-.08,0,1.44,.15,2.13,0x425261)
      box(-.32*w,.42,2.3,.62,.68,h-1.41,0xb58252)
    }else if(k!=='wing'&&k!=='cafe'){
      for(const u of [-.31,.31])face([p(u-.063,-.506,.79),p(u+.063,-.506,.79),p(u+.063,-.506,1.44),p(u-.063,-.506,1.44)],0xffdc68)
      face([p(-.07,-.506,0),p(.07,-.506,0),p(.07,-.506,1.58),p(-.07,-.506,1.58)],0x384261)
    }
  }
  // Oriented blocks keep shutters, yard walls and gateposts in the farmhouse frame.
  function block(p,x,y,z,w,d,h,col){
    const a=x-w/2,b=x+w/2,c=y-d/2,e=y+d/2
    const base=[[a,c],[b,c],[b,e],[a,e]]
    for(let k=0;k<4;k++){
      const u=base[k],v=base[(k+1)%4]
      face([p(...u,z),p(...v,z),p(...v,z+h),p(...u,z+h)],col,[1,.66,.74,.85][k])
    }
    face(base.map(v=>p(...v,z+h)),col,1.12)
  }
  const box=(...args)=>block((x,y,z)=>[x,y,z],...args)
  function terrace(){
    building(L.cafe,0)
    const [l,b,r,t]=L.terrace, x=(l+r)/2
    box(x,(b+t)/2,.01,r-l,t-b,.073,0xcd9151)
    for(const u of [-6.48,-5.5,-4.34,-3.36]){
      box(u,t-.05,2.39,.58,.1,.59,0x25425e)
      box(u,t-.11,2.34,.76,.21,.08,0xeac557)
      box(u,t-.07,.1,.88,.14,1.99,0x895427)
      box(u,t-.16,.62,.7,.06,1.32,0xffed86)
      box(u,t-.22,.6,.04,.07,1.38,0xb47932)
    }
    face([[l,b,2.16],[r,b,2.16],[r,t,2.36],[l,t,2.36]],0xffd12f)
    box(x,b,1.94,r-l,.09,.22,0xf8b928)
    for(const u of [l+.06,r-.06])box(u,b,.08,.09,.09,2.08,0xca8330)
    for(const lamp of [-6.27,-3.55]){
      box(lamp,2.28,1.83,.04,.04,.4,0x69412c)
      box(lamp,2.28,1.69,.22,.22,.29,0xfff6aa)
      box(lamp,2.28,1.95,.32,.32,.055,0x81522c)
    }
    for(const [u,v] of L.tables){
      box(u,v,.08,.13,.13,.68,0x604435)
      face(Array.from({length:20},(_,j)=>[u+.37*Math.cos(j*Math.PI/10),v+.37*Math.sin(j*Math.PI/10),.78]),0xffefba)
      box(u,v,.79,.1,.1,.19,0xffda51)
      for(const dir of [-1,1]){
        const a=u+dir*.51
        box(a,v,.45,.36,.38,.08,0x8f4b25)
        for(const q of [-.15,.15]){
          box(a+dir*.15,v+q,.08,.044,.044,.96,0x6d4324)
          box(a-dir*.15,v+q,.08,.044,.044,.39,0x6d4324)
        }
        box(a+dir*.15,v,.88,.065,.4,.11,0xb8752d)
      }
    }
  }
  id=7;terrace()
  L.houses.slice(0,count()).forEach((site,i)=>{id=site[6]==='farm'?8:0;building(site,i)})
  id=0
  building(L.clock,1);L.wings.forEach(building)
  const sp=L.spire, sx=L.clock[0], sy=sp.centre_y
  box(sx,sy,4,3.9,2.3,2.05,0xc2c5c3)
  box(sx,sy,6,sp.base,sp.base,sp.eave-6,0xc2c5c3)
  const ring=(w,z)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[sx+a*w/2,sy+b*w/2,z])
  const low=ring(sp.base,sp.eave), neck=ring(sp.neck,sp.bend)
  for(let i=0;i<4;i++){
    const j=(i+1)%4, shade=[1,.55,.73,1.14][i]
    face([low[i],low[j],neck[j],neck[i]],0x476594,shade)
    face([neck[i],neck[j],[sx,sy,sp.tip]],0x516e9a,shade)
  }
  for(const [x,y] of L.bays)rect(x,y,0,.9,1.84,0x354268)
  const [cx,cy,cz]=L.dial
  id=1;circle(cx,cy,cz,L.radius,0xffdf6a)
  const tip=(a,r)=>[cx+Math.sin(a)*r,cy-.04,cz+Math.cos(a)*r]
  for(let j=0;j<12;j++){
    const a=j*Math.PI/6
    face([tip(a-.025,1.25),tip(a+.025,1.25),tip(a+.025,1.42),tip(a-.025,1.42)],0x151e39)
  }
  for(const [a,r] of [[-56*rad,.86],[48*rad,1.21]])
    face([tip(a+Math.PI/2,.09),tip(a,r),tip(a-Math.PI/2,.09),tip(a+Math.PI,.14)],0x151e39)
  const [ox,oy,oz]=L.hatch
  id=2;rect(ox,oy,oz-.57,1.15,1.1,0x151e39);circle(ox,oy-.06,oz,.37,0xeeca49)
  for(const dx of [-.14,.14])circle(ox+dx,oy-.09,oz+.08,.071,0x151e39)
  L.marks.forEach(([x,y],i)=>{
    id=3+i
    box(x,y,.62,.52,.35,.79,[0x34476b,0x863727,0x172647,0x976720][i])
    for(const side of [-1,1])box(x+side*.13,y+side*.1,.04,.15,.16,.58,0x172647)
    box(x,y,1.41,.32,.31,.36,0xd5a36d)
    box(x,y,1.74,.6,.52,.09,0x172647)
    box(x+.25,y-.22,.66,.72,.07,.57,0x163384)
    circle(x+.25,y-.27,.96,.098,0xffdf6a)
  })
  id=0
  function mound([x,y,r,h],seed,tree){
    const n=12, ring=(f,z,lean)=>Array.from({length:n},(_,i)=>{
      const a=i*2*Math.PI/n, s=f*r*(.88+.08*Math.sin(3*a+seed))
      const u=x+s*Math.cos(a)+lean*r,v=y+.85*s*Math.sin(a)
      return [u,v,ground(v)+z*h]
    })
    const levels=tree?[[.39,0,0],[.36,.28,0],[1,.52,0],[.66,.83,.16],[.19,1,.23]]:
      [[1,0,0],[.93,.4,0],[.72,.73,-.12],[.39,.94,-.18],[.19,1,-.1]]
    const layers=levels.map(t=>ring(...t))
    const colors=tree?[0x4b5146,0x284744,0x3c6056,0x617c5d]:[0xc8922a,0xe2ae30,0xf5cd48,0xffde60]
    for(let j=1;j<layers.length;j++)for(let i=0;i<n;i++){
      const a=layers[j-1],b=layers[j],k=(i+1)%n
      face([a[i],a[k],b[k],b[i]],colors[j-1],.85-.21*Math.cos(i*Math.PI/6))
    }
    face(layers[layers.length-1],colors[3])
  }
  // F717 and F683: overlapping, tapering lobes with a bent tip and a dark foot.
  function cypress([x,y,r,h],seed){
    const bend=Math.sin(seed*8.3+.7)
    const colors=[0x122538,0x173637,0x264939,0x2d5544,0x17383a,0x1b4744,0x395942,0x274a3d]
    for(const [offset,height,width] of [[0,1,.67],[-.47,.61+.13*bend,.47],[.47,.77-.12*bend,.43]]){
      let prev
      for(const [q,f,wind] of [[0,.3,0],[.19,1,0],[.49,.83,-.1],[.72,.54,.13],[.89,.23,.04],[1,.01,.27]]){
        const ring=colors.map((_,i)=>{
          const a=i*Math.PI/4+q*.9
          const v=y+r*width*f*Math.sin(a)
          return [x+r*(offset+wind*bend+width*f*Math.cos(a)),v,ground(v)+h*q*height]
        })
        if(prev)for(let i=0;i<8;i++){
          const j=(i+1)%8
          face([prev[i],prev[j],ring[j],ring[i]],colors[(i+seed)%8],.78+.35*q)
        }
        prev=ring
      }
    }
  }
  id=9
  L.cypresses.slice(0,cypressCount()).forEach(cypress)
  id=0
  L.trees.forEach((t,i)=>mound(t,i,true))
  Object.entries(L.stacks).forEach(([key,group],layer)=>{
    if(on(key))group.forEach((t,i)=>{id=10+layer*20+i;mound(t,i,false)})
  })
  vertexCount=verts.length/7;lines=edges.length/7
  const data=new Float32Array(verts.length+edges.length)
  data.set(verts);data.set(edges,verts.length);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW)
}
function render(eye,target,identify=false){
  const f=unit(sub(target,eye)), r=unit([f[1],-f[0],0])
  gl.uniform3fv(uniform('eye'),eye);gl.uniform3fv(uniform('forward'),f);gl.uniform3fv(uniform('right'),r)
  gl.uniform1i(uniform('identify'),identify)
  const wire=!identify&&get('wire').checked
  const night=camera==='Café'||camera==='Cypresses'
  gl.uniform1i(uniform('night'),night&&!identify)
  gl.uniform2f(uniform('canvasSize'),gl.drawingBufferWidth,gl.drawingBufferHeight)
  gl.uniform1f(uniform('skyShift'),Number(get('slide').value)*.04)
  gl.clearColor(...(identify?[0,0,0]:wire?[.09,.12,.21]:night?[.065,.14,.375]:[.32,.46,.68]),1)
  gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
  if(wire)gl.drawArrays(gl.LINES,vertexCount+8,lines-8)
  else{
    const skip=night&&!identify?0:6
    gl.drawArrays(gl.TRIANGLES,skip,vertexCount-skip)
  }
}
