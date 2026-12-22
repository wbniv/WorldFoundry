// Offline design prototype. Uses World Foundry asset data, independent of the runtime.
(async function () {
  const byId = id => document.getElementById(id);
  const canvas = byId('tankView');
  const gl = canvas.getContext('webgl2', {antialias:true, alpha:false, preserveDrawingBuffer:true});
  if (!gl || !window.DecompressionStream) throw Error('WebGL 2 and stream decompression required');
  async function unpack(encoded) {
    const bytes = Uint8Array.from(atob(encoded), c=>c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
    return new Response(stream).arrayBuffer();
  }

  const vertex = `#version 300 es
    layout(location=0) in vec3 position;
    layout(location=1) in vec2 tex;
    layout(location=2) in float tag;
    layout(location=3) in vec3 normal;
    uniform vec3 camera, target, offset;
    uniform float yaw, strength;
    uniform bool shadowPass;
    out vec3 pos, smoothN, vertexT, local;
    out vec2 uv;
    flat out int mat;
    const vec3 K=vec3(.016,.009,.004);
    vec3 rotate(vec3 v){
      float c=cos(yaw),s=sin(yaw);
      return vec3(c*v.x-s*v.y,s*v.x+c*v.y,v.z);
    }
    void main(){
      mat=int(tag); uv=tex; local=position;
      pos=rotate(position)*(mat>=5?3.4:1.)+offset;
      smoothN=rotate(normal);
      vec3 v=pos-camera, f=normalize(target-camera);
      vec3 r=normalize(cross(f,vec3(0,0,1))), u=cross(r,f);
      float d=dot(f,v);
      vertexT=exp(-K*length(v)*strength);
      gl_Position=vec4(1.42*dot(r,v),2.52444*dot(u,v),1.002*d-.2002,d);
      if(shadowPass) gl_Position=vec4((pos.xy+pos.z*vec2(.46,.32))/vec2(8,5),.85-pos.z*.31,1);
    }`;
  const fragment = `#version 300 es
    precision highp float;
    in vec3 pos, smoothN, vertexT, local;
    in vec2 uv;
    flat in int mat;
    uniform vec3 camera;
    uniform float time,split,strength,webPower,cell;
    uniform int quality, shading, rampOrder;
    uniform bool shadowPass,webOn;
    uniform sampler2D atlas,depthMap;
    out vec4 colour;
    float visibility(){
      vec2 q=(pos.xy+pos.z*vec2(.46,.32))/vec2(16,10)+.5;
      if(any(greaterThan(abs(q-.5),vec2(.498)))) return 1.;
      float z=.925-pos.z*.155-.006, light=0.;
      for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        light+=step(z,texture(depthMap,q+vec2(i,j)/1536.).r);
      return .38+.62*light/9.;
    }
    float web(vec2 p){
      p*=6.2831853/cell;
      float v=sin(p.x+time)+sin(p.y*1.31-time*.83)+
              sin((p.x+p.y)*.71+time*1.13)+sin((p.x-p.y)*.87-time*.61);
      return pow(max(0.,1.-abs(v)*.5),6.);
    }
    void main(){
      if(shadowPass){ colour=vec4(0);return; }
      vec3 N=normalize(cross(dFdx(pos),dFdy(pos)));
      vec3 smoothDir=normalize(smoothN);
      if(shading!=0 && mat>=4) N=dot(smoothDir,N)<0.?-smoothDir:smoothDir;
      vec3 a=texture(atlas,uv).bgr;
      if(mat==1) {
        vec2 q=pos.xy*vec2(2,3);
        float grain=fract(sin(dot(floor(pos.xy*170.),vec2(12.9898,78.233)))*43758.5453);
        a=vec3(.89,.80,.64)*(.92+.09*grain+.025*sin(4.*q.y+sin(q.x)));
      }
      if(mat==5){
        a=mix(vec3(.99,.87,.36),vec3(1.,.70,.045),smoothstep(-.13,.13,local.z));
        vec2 q=local.xz;
        vec2 spot=(q-vec2(-.14,-.08))/.097;
        vec2 center=round(spot);
        if(center.x>=0. && center.x<=2. && center.y>=0. && center.y<=2. &&
           !(center.x==2. && center.y==2.) && abs(local.y)>.08)
          a=mix(vec3(.07,.09,.13),a,smoothstep(.17,.195,distance(center,spot)));
        if(abs(local.y)>.07){
          vec2 eye=q-vec2(.15,.072);
          float d=length(eye);
          if(d<.035) a=vec3(.22,.14,.04);
          if(d<.032) a=vec3(.90,.92,.77);
          if(length(eye-vec2(.006,0))<.023) a=vec3(.05,.11,.15);
          if(length(eye-vec2(.002,.009))<.006) a=vec3(1.);
        }
      }
      if(mat==6) a=local.x>.283&&abs(local.z+.025)<.005?vec3(.1,.08,.05):vec3(1.,.65,.17);
      if(mat==7) a=vec3(.99,.78,.24)*(.93+.06*cos(23.*atan(local.z,local.x+.22)));
      vec3 sun=normalize(vec3(-.46,-.32,1.));
      float lit=max(0.,dot(N,sun)), vis=visibility();
      bool trial=gl_FragCoord.x>=split;
      int mode=trial?quality:0;
      float w=0.;
      if(mode>=2 && webOn && mat!=2)
        w=web(pos.xy)*webPower*max(N.z,0.)*vis;
      float direct=lit*vis;
      if(shading==2 && mat>=4){
        float x=direct+(rampOrder==0?w:0.);
        direct=x<.24?.04:x<.65?.48:1.;
        if(rampOrder==0)w=0.;
      }
      vec3 irradiance=vec3(.18,.26,.32)*(.73+.27*N.z)+
        vec3(.87,.82,.72)*direct+vec3(w);
      vec3 L=a*a*irradiance;
      if(mat==1) {
        float ao=0.;
        for(int i=-1;i<=1;i++){
          vec2 delta=pos.xy-vec2(float(i)*3.4,1.15);
          ao+=exp(-dot(delta,delta)*.72);
        }
        L*=1.-.57*ao;
        L*=mix(vec3(1.,.98,.95),vec3(.36,.67,.79),smoothstep(.15,3.2,pos.y));
      }
      if(mat==2) L=mix(vec3(.004,.042,.080),vec3(.045,.41,.46),smoothstep(.5,5.,pos.z));
      vec3 T=vec3(1.);
      if(mode==1 || mode==2) T=vertexT;
      if(mode==3) T=exp(-vec3(.016,.009,.004)*length(camera-pos)*strength);
      vec3 fog=vec3(16.,43.,64.)/255.;
      colour=vec4(sqrt(max(vec3(0),mix(fog*fog,L,T))),1.);
    }`;
  const program=gl.createProgram();
  for (const [kind,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]) {
    const shader=gl.createShader(kind);
    gl.shaderSource(shader,src); gl.compileShader(shader);
    if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program,shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const loc = name=>gl.getUniformLocation(program,name);
  const setI = (name,value)=>gl.uniform1i(loc(name),Number(value));
  const setF = (name,value)=>gl.uniform1f(loc(name),Number(value));
  const setV = (name,value)=>gl.uniform3fv(loc(name),value);
  const meshes={};
  for (const [name,src] of Object.entries(tank.models)){
    const input=new Int16Array(await unpack(src)), data=new Float32Array(input.length/6*9);
    const map=new Map();
    function key(i){return [input[i],input[i+1],input[i+2],input[i+5]].join(',');}
    for(let i=0;i<input.length;i+=18){
      const a=[],b=[];
      for(let k=0;k<3;k++){a.push(input[i+6+k]-input[i+k]);b.push(input[i+12+k]-input[i+k]);}
      const n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
      const len=Math.hypot(...n)||1;
      for(let j=i;j<i+18;j+=6){
        const id=key(j), avg=map.get(id)||[0,0,0];
        for(let k=0;k<3;k++) avg[k]+=n[k]/len;
        map.set(id,avg);
      }
    }
    for(let i=0;i<input.length;i+=6){
      const n=map.get(key(i)), d=Math.hypot(...n)||1;
      data.set([input[i]/1600,input[i+1]/1600,input[i+2]/1600,input[i+3]/30000,
        input[i+4]/30000,input[i+5],n[0]/d,n[1]/d,n[2]/d],i/6*9);
    }
    const vao=gl.createVertexArray();
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
    [3,2,1,3].forEach((size,i)=>{
      gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i,size,gl.FLOAT,false,36,[0,12,20,24][i]);
    });
    meshes[name]={vao,count:data.length/9};
  }
  const texture=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,texture);
  // Atlas source is a top-origin, 24-bit BGR TGA. UV coordinates follow its generator.
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,512,512,0,gl.RGB,gl.UNSIGNED_BYTE,new Uint8Array(await unpack(tank.atlas),18));
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  setI('atlas',0); setI('depthMap',1);
  gl.activeTexture(gl.TEXTURE1);
  const depth=gl.createTexture(), fbo=gl.createFramebuffer();
  gl.bindTexture(gl.TEXTURE_2D,depth);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,1536,1536,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
  for(const filter of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])
    gl.texParameteri(gl.TEXTURE_2D,filter,gl.NEAREST);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fbo);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
  gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Shadow target unavailable');
  gl.enable(gl.DEPTH_TEST);
  const views={
    reef:[[0,-5.35,3.85],[0,-.4,1.32]],
    sand:[[-.35,-3.65,3.3],[0,-.92,.82]],
    wide:[[0,-8.5,5.1],[0,0,1.18]]
  };
  let seconds=2.35, then=0, playing=false,dirty=true;
  function drawScene(shadow){
    gl.bindFramebuffer(gl.FRAMEBUFFER,shadow?fbo:null);
    gl.bindTexture(gl.TEXTURE_2D,shadow?null:depth);
    gl.viewport(0,0,shadow?1536:canvas.width,shadow?1536:canvas.height);
    setI('shadowPass',shadow);gl.clearColor(.02,.18,.24,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const objects=tank.objects.slice();
    if(byId('view').value!=='sand') objects.push(['fish',.22,-.88,1.85]);
    for(const [name,x,y,z] of objects){
      const mesh=meshes[name];
      setV('offset',[x,y,z]);setF('yaw',name==='fish'?byId('turn').value*.0174533:0);
      gl.bindVertexArray(mesh.vao);gl.drawArrays(gl.TRIANGLES,0,mesh.count);
    }
  }
  function paint(){
    const [cam,target]=views[byId('view').value];
    setV('camera',cam);setV('target',target);
    setF('time',seconds);setF('strength',byId('density').value/100);
    setF('webPower',byId('power').value/100);setF('cell',byId('scale').value);
    setI('webOn',byId('web').checked);setI('rampOrder',byId('order').value);
    setI('quality',byId('quality').value);setI('shading',byId('surface').value);
    setF('split',byId('wipe').value*canvas.width/100);
    if(dirty){drawScene(true);dirty=false;}
    drawScene(false);
  }
  function update(){
    const quality=Number(byId('quality').value),cel=byId('surface').value==='2';
    byId('order').disabled=!cel||quality<2||!byId('web').checked;
    byId('web').disabled=quality<2;
    byId('power').disabled=byId('scale').disabled=quality<2||!byId('web').checked;
    byId('density').disabled=!quality;
    byId('turn').disabled=byId('view').value==='sand';
    for(const k of ['density','power','scale','turn'])
      byId(k+'Out').textContent=byId(k).value+({scale:' u',turn:'°'}[k]||'%');
    byId('divider').style.left=byId('wipe').value+'%';
    byId('trialName').textContent=byId('quality').selectedOptions[0].textContent;
    byId('status').textContent=['No distance effect or projected light','Vertex absorption only',
      'Vertex absorption','Pixel absorption'][quality]+(quality>1 && byId('web').checked?' + projected caustics':'');
    paint();
  }
  function step(now){
    if(!playing)return;
    if(then)seconds+=Math.min(.1,(now-then)/1000);
    then=now; paint();requestAnimationFrame(step);
  }
  byId('play').onclick=()=>{
    playing=!playing;then=0;byId('play').textContent=playing?'Pause light':'Animate light';
    if(playing)requestAnimationFrame(step);
  };
  byId('tankForm').oninput=e=>{
    if(['turn','view'].includes(e.target.id))dirty=true;
    update();
  };
  byId('authored').onclick=()=>{
    byId('density').value=100; byId('power').value=22; byId('scale').value=5;
    byId('quality').value=2; byId('web').checked=true; update();
  };
  byId('resetView').onclick=()=>{
    byId('tankForm').reset(); dirty=true; seconds=2.35;
    if(playing)byId('play').click();
    update();
  };
  update();canvas.dataset.ready='yes';
})().catch(error=>{
  document.getElementById('status').textContent='Preview unavailable. Open this page in Chrome with WebGL 2. The archived captures are below.';
  document.getElementById('still').hidden=false;
  document.getElementById('tankView').hidden=true;
  console.error(error);
});
