const c=$('map').getContext('2d'), gold='#efb33c', mint='#74dbc6', ivory='#eee6d7'
let count=6, mode=0, angle=0, wire=false
function stroke(points,color,width=2,fill='',closed=false){
 c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y))
 if(closed)c.closePath()
 if(fill){c.fillStyle=fill;c.fill()}
 c.strokeStyle=color;c.lineWidth=width;c.stroke()
}
function text(t,x,y,color=ivory,size=18){
 c.fillStyle=color;c.font='bold '+size+'px monospace';c.textAlign='center';c.fillText(t,x,y)
}
function plan(n){
 c.fillStyle='#151b20';c.fillRect(0,0,1600,820)
 // Isotropic scale keeps the distance bar true in both directions.
 const pt=([x,y])=>[800+5.9*x,550-5.9*y]
 function rect(p,w,h,col,r=1){
  const [x,y]=pt(p);c.fillStyle=col;c.beginPath();c.roundRect(x-w*2.95,y-h*2.95,w*5.9,h*5.9,r);c.fill()
 }
 function path(a,col,w){stroke(a.map(pt),col,w)}
 const [l,b,r,t]=L.footprint
 for(let x=l;x<=r;x+=10)path([[x,b],[x,t]],'#263039',1)
 for(let y=-40;y<=t;y+=10)path([[l,y],[r,y]],'#263039',1)
 path(L.spur,'#665335',35);path(L.spur,gold,2)
 path(L.road,'#665335',35);path(L.road,gold,2)
 c.setLineDash([9,7]);path(L.journey,mint,3);c.setLineDash([])
 path([...L.arrays,[63,58],[65,25],[0,25],[0,19]],'#7a98d9',3)
 for(const p of L.arrays){rect(p,10,2,'#839fdd');rect(p,2,4,ivory)}
 for(const p of L.cargo)rect(p,4,3,'#bd9466')
 for(const p of L.core){path([p,[0,9],[0,1]],'#989b98',11);rect(p,6.5,6.5,ivory,20)}
 L.houses.forEach((p,i)=>{
  rect(p,p[2],p[3],i<n?'#c0cbd1':'#394550',9)
  text(i+1,...[pt(p)[0],pt(p)[1]+6],i<n?'#101216':'#9aa9af',16)
 })
 rect(L.relay,4,4,ivory,12)
 rect([0,1],7,3,gold)
 L.bays.forEach((p,i)=>{path([p,L.marks[i]],gold,2);rect(p,2.7,2.7,gold);rect(L.marks[i],2,2,'#a67a35')})
 path([[-13,0],L.eye,[13,0]],mint,1);rect(L.eye,2,2,mint)
 for(const [x,y,msg,col] of [[0,83,'POWER RIDGE','#9ab8ff'],[-63,9,'FREIGHT'],[85,23,'RELAY'],[0,31,'CREW'],[0,-27,'HOLD',mint],[53,-35,'TRAVERSE',gold],[-83,-27,'← LANDING ZONE',gold],[-47,40,'WORKSHOPS'],[36,6,'LABS'],[-32,-7,'AIRLOCK  →',gold]]){
  text(msg,...pt([x,y]),col)
 }
 path([[-96,-40],[-76,-40]],ivory,4);text('20 m',...pt([-86,-38]))
 text(n+' / 12',100,88,gold,28);text('HOUSES',100,118)
}
const rad=Math.PI/180, sub=(a,b)=>a.map((x,i)=>x-b[i]), unit=a=>a.map(v=>v/Math.hypot(...a)), dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0)
let start=null
function play(){
 start=performance.now()
 angle=0
 draw()
 function frame(now){
  if(view!==4||angle!==0){start=null;return}
  const t=Math.max(0,(now-start)/1000)
  scene(0,t)
  if(t<24)requestAnimationFrame(frame)
  else start=null
 }
 requestAnimationFrame(frame)
}
function scene(i,t=0){
 const [eye,target]=[[L.eye,[0,0,3.6]],[L.journey[4],[0,15,4]],[[0,-70,85],[0,17,0]],[[0,-160,0],[0,0,0]]][i]
 const f=unit(sub(target,eye)),right=unit([f[1],-f[0],0]),up=[f[2]*right[1],-f[2]*right[0],Math.hypot(f[0],f[1])]
 const faces=[],scale=410/Math.tan(30*rad)
 function project(p){
  const v=sub(p,eye),z=dot(v,f),k=i===3?10:scale/z
  return [800+k*dot(v,right),(i===3?520:410)-k*dot(v,up),z]
 }
 function face(a,color){
  const p=a.map(project)
  if(p.every(v=>v[2]>1))faces.push([p.reduce((s,v)=>s+v[2],0)/p.length,p,color])
 }
 const grade=y=>Math.max(0,y-10)*.14
 function block([x,y],w,d,h,col=0,z=grade(y),sides=4,axis='z'){
  const tones=[['#776f65','#aca397','#e4ded2'],['#594429','#bd873d',gold],['#202c40','#374e71','#6279a1'],['#3a4043','#60686c','#91999c']][col]
  const ring=k=>Array.from({length:sides},(_,j)=>{
   const a=(j+.5)*2*Math.PI/sides,r=sides===4?Math.SQRT2/2:.5,u=r*Math.cos(a),v=r*Math.sin(a)
   return axis==='z'?[x+w*u,y+d*v,z+h*k]:[x+w*(k-.5),y+d*u,z+h*(v+.5)]
  })
  const a=ring(0),b=ring(1)
  face(a,tones[0]);face(b,tones[2])
  a.forEach((v,j)=>{const k=(j+1)%sides;face([v,a[k],b[k],b[j]],tones[Math.floor(1.49+1.45*Math.sin(j*2*Math.PI/sides))])})
 }
 c.fillStyle='#070809';c.fillRect(0,0,1600,820)
 if(i===3)stroke([[0,520],[1600,520]],'#83786b')
 else{
  for(let y=-45;y<90;y+=5)for(let x=-100;x<100;x+=5){
   const a=[[x,y],[x+5,y],[x+5,y+5],[x,y+5]].map(([u,v])=>project([u,v,grade(v)]))
   if(a.every(p=>p[2]>1))stroke(a,'#41403e',1,'#353432',true)
  }
 }
 L.houses.forEach(p=>block(p,p[2],p[3],p[4],0,grade(p[1]),12,'x'))
 L.core.forEach(p=>{block(p,4,4,3,3,grade(p[1]),14);block(p,6.5,6.5,7,0,3+grade(p[1]),16)})
 L.arrays.forEach(p=>{block(p,.5,.5,10,3);block(p,4,.5,8,2,grade(p[1])+2)})
 L.cargo.forEach(p=>block(p,4,3,2,1));block(L.relay,1,1,12)
 block([0,9],18,2,2.6,3,1);block([0,10],2,18,2.6,3,1)
 block([0,1.6],7,3,4,3);block([0,-.01],3,.18,3,0)
 for(const x of [-3,3])block([x,.4],.25,.5,8,1)
 block([0,.4],6,.45,.25,1,7.9)
 const clamp=x=>Math.max(0,Math.min(1,x))
 const ease=x=>.5-.5*Math.cos(Math.PI*clamp(x))
 const deployed=ease((t-5)/2)-ease((t-16)/2)
 L.marks.forEach(([x,y],j)=>{
  const travel=ease((t-(j===3?0:1+j*.5))/4)-ease((t-18-j*.5)/4)
  const p=[x,L.bays[j][1]+travel*(y-L.bays[j][1])]
  block(p,2.1,1.6,.8,3)
  for(const dx of [-.94,.94])for(const dy of [-.6,.6])block([x+dx,p[1]+dy],.32,.56,.56,2,0,8,'x')
  block(p,[.25,1.5,.5,1.8][j],1,[.85+deployed,.9,1.1,.6][j],1,.8)
  if(j===0)block(p,.7,.5,.36,0,1.65+deployed)
  if(j===1)block([x+.5*travel,p[1]-.85],.18,.15,.95,0,.78)
  if(j===2)block([x-.55*deployed,p[1]],.45+1.1*deployed,.45,.4,0,1.85)
  if(j===3)block(p,1.85,1.1,.18,0,1.4+.6*deployed)
 })
 block([0,-.2],1.5,.2,.74,2,4)
 const beat=(t-1)/1.4, nod=t>=1&&beat<11.5?Math.max(0,Math.cos((beat%1)*Math.PI*2))**4:0
 const reach=ease(t/.85)-ease((t-17)/1.3)
 if(reach>0){
  block([0,-.35-reach],.76,.6,.46,3,4.15-.2*nod)
  block([0,-.67-reach],.42,.3,.14,1,4.24-.26*nod)
 }
 const [x,y,z]=L.dial
 face(Array.from({length:48},(_,j)=>[x+L.radius*Math.cos(j*Math.PI/24),y,z+L.radius*Math.sin(j*Math.PI/24)]),'#11171a')
 faces.sort((a,b)=>b[0]-a[0]).forEach(([,p,col])=>stroke(p,wire?'#abc5c5':'#15191c',wire?.8:1,wire?'':col,true))
 if(i===0||i===3)stroke([[0,0,z+.95],L.dial,[0,0,z+1.39]].map(project),ivory,i?2:6)
}
function draw(){
 const bar=$('tools')
 if(view===3){
  bar.innerHTML=buttons(['Overhead','Growth','Elevation'],mode,'changeMode')+' <label>Houses <input type="range" min="0" max="12" value="'+count+'" oninput="count=+this.value;plan(count)" '+(mode?'disabled':'')+'></label>'
  if(!mode)plan(count)
  if(mode===1){c.clearRect(0,0,1600,820);[0,6,12].forEach((n,i)=>{c.save();c.translate(0,i*273);c.scale(.33,.33);c.translate(1624,0);plan(n);c.restore();text(n+' MODULES',210,140+i*273,gold,24)})}
  if(mode===2)scene(3)
 }else{
  bar.innerHTML=buttons(['Hold','Ridge','High oblique'],angle,'rotate')+' &nbsp; '+buttons(['Solid','Wireframe'],+wire,'styleMode')+' <button onclick="if(start===null)play()">▶ Noon rehearsal · 24 s</button>'
  scene(angle)
 }
}
function changeMode(i){mode=i;draw()}
function rotate(i){angle=i;draw()}
function styleMode(i){wire=!!i;draw()}
const on=['On','Off'],options=[
 [['Camera motion',['Journey','Still']],['Time of day',['Local','Dawn','Day','Dusk','Night']],['Houses',Array.from({length:13},(_,i)=>i),6],['Window lights',on],['Sound',on,1],['Parade',on],['Numerals',['Marks','Arabic','Roman']],['Rover traffic',on],['Work lamps',on],['Seasonal events',on]],
 [['Cargo handling',on],['Excavation',on],['EVA crew',on],['Relay tracking',on],['Airlock cycle',on],['Bay gestures',on]],
 [['Show framerate',on],['Mipmapping',on]],[]]
function sheet(i){
 $('sheets').innerHTML='<h2>Level Settings</h2>'+buttons(['Village','Movement','Global','About'],i,'sheet')
 $('fields').innerHTML=i===3?'<h2>Shackleton Shift</h2><p>Version 1.0.0</p><button onclick="this.firstChild.requestFullscreen()"><img src="shift.png" alt="Open full artwork"></button>':'<h2>Shackleton Shift</h2>'
 options[i].forEach(row=>{
  const b=document.createElement('button')
  function update(d){row[2]=((row[2]||0)+d+row[1].length)%row[1].length;b.innerHTML='<span>◀ &nbsp; '+row[1][row[2]]+' &nbsp; ▶</span>'+row[0]+(row[0]==='Houses'?' &nbsp; <meter max="12" value="'+row[2]+'"></meter>':'')}
  b.onclick=e=>update(e.offsetX<b.offsetWidth/2?-1:1)
  b.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key))update(e.key==='ArrowRight'?1:-1)}
  update(0);$('fields').append(b)
 })
 $('fields').querySelector('button').focus({preventScroll:true})
}

function nightStudy(){
 // The held view uses the same projection as scene(0).
 const [x,y,z]=L.eye, pitch=Math.atan2(3.6-z,-y)
 function at([a,b,h]){
  const dy=b-y,dz=h-z,k=410/Math.tan(30*rad)/(dy*Math.cos(pitch)+dz*Math.sin(pitch))
  return [800+(a-x)*k,410-(dz*Math.cos(pitch)-dy*Math.sin(pitch))*k,k]
 }
 c.fillStyle='rgba(6,9,16,.77)';c.fillRect(0,0,1600,820)
 for(const p of [...L.marks.map(([a,b])=>[a,b,.62]),[-3,0,3],[3,0,3],[-9,6,5],[9,6,5]]){
  const [u,v,k]=at(p),g=c.createRadialGradient(u,v,1,u,v,1.7*k)
  g.addColorStop(0,'#ffd998a0');g.addColorStop(1,'#efb33c00')
  c.fillStyle=g;c.fillRect(u-2*k,v-2*k,4*k,4*k)
  c.fillStyle=ivory;c.fillRect(u-k*.21,v-k*.06,k*.42,k*.12)
 }
 const [u,v,k]=at(L.dial)
 for(let i=0;i<12;i++){
  c.save();c.translate(u,v);c.rotate(i*Math.PI/6)
  c.fillStyle=ivory;c.fillRect(-2,-k*1.55,4,k*.24);c.restore()
 }
 stroke([[u,v],[u,v-1.23*k]],ivory,7)
}
