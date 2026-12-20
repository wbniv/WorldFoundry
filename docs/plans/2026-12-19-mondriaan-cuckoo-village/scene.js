// Self-contained CPU projection for the review pages. Depth is reciprocal distance.
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d')
const W=1440,H=810, f=H*Math.sqrt(3)/2
const [sky,air,sea,white,stone,sand,gold,ink,red,wood,blue,brown]=palette
const grey=view.startsWith('grey'), wire=view.startsWith('wire')
const night=view==='night',dusk=view==='dusk',show=grey||wire||view==='show'
const sub=(a,b)=>a.map((x,i)=>x-b[i])
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const cross=([a,b,c],[d,e,g])=>[b*g-c*e,c*d-a*g,a*e-b*d]
const unit=a=>a.map(x=>x/Math.hypot(...a))
const oblique=view.endsWith('high'), key=view==='grey-west'?1:0
const origin=oblique?[21,-31,26]:L.eyes[key], target=oblique?[0,0,1]:L.aims[key]
let yaw=0
let houses=grey||wire||view==='front'?L.houses.length:L.default_houses
function changeCount(n){
 houses=Math.max(0,Math.min(L.houses.length,n))
 render()
}
window.onkeydown=e=>{
 if(e.key==='+'||e.key==='=')changeCount(houses+1)
 if(e.key==='-')changeCount(houses-1)
 if(e.key==='0')changeCount(0)
 if(e.key.toLowerCase()==='m')changeCount(L.houses.length)
 if(e.key.toLowerCase()==='d')changeCount(L.default_houses)
}
function render(){
 document.querySelector('small').textContent='Houses '+houses+' / '+L.houses.length+'    ·    − / +    ·    D default    ·    M max'+(view==='front'?'':'    ·    Drag to orbit')
 const delta=sub(origin,target), r=Math.hypot(delta[0],delta[1])
 const a=yaw+Math.atan2(delta[1],delta[0])
 const eye=[target[0]+r*Math.cos(a),target[1]+r*Math.sin(a),origin[2]]
 const F=unit(sub(target,eye)),R=unit(cross(F,[0,0,1])),U=cross(R,F)
 function project(v){
  const d=sub(v,eye), z=dot(d,F)
  if(view==='front')return [720+v[0]*30,580-v[2]*30,1/(30+v[1])]
  return [720+f*dot(d,R)/z,405-f*dot(d,U)/z,1/z]
 }
 const pixels=ctx.createImageData(W,H), data=new Uint32Array(pixels.data.buffer)
 const depth=new Float32Array(W*H)
 function rgb(c,k=1){
  const [r,g,b]=c.slice(1).match(/../g).map(x=>Math.min(255,Math.round(parseInt(x,16)*k)))
  return (255<<24)|(b<<16)|(g<<8)|r
 }
 data.fill(rgb(wire?ink:grey?stone:night?blue:dusk?sand:sky,night?.47:1))
 function triangle([x,y,z],[u,v,w],[p,q,s],color){
  const area=(v-q)*(x-p)+(p-u)*(y-q)
  if(Math.abs(area)<.001)return
  const endX=Math.min(W-1,Math.max(x,u,p)),endY=Math.min(H-1,Math.max(y,v,q))
  for(let j=Math.max(0,Math.ceil(Math.min(y,v,q)));j<=endY;j++)
   for(let i=Math.max(0,Math.ceil(Math.min(x,u,p)));i<=endX;i++){
    const m=((v-q)*(i-p)+(p-u)*(j-q))/area,n=((q-y)*(i-p)+(x-p)*(j-q))/area
    if(m<-.00001||n<-.00001||m+n>1.00001)continue
    const h=m*z+n*w+(1-m-n)*s,ix=j*W+i
    if(h>depth[ix]){data[ix]=color;depth[ix]=h}
   }
 }
 const edges=[]
 function box(x,y,z,b,d,h,c,lit=false,angle=0){
  const points=[]
  for(let i=0;i<8;i++){
   const X=(i&1?1:-1)*b/2,Z=(i&4?1:-1)*h/2
   points.push(project([x+X*Math.cos(angle)+Z*Math.sin(angle),y+(i&2?1:-1)*d/2,z+Z*Math.cos(angle)-X*Math.sin(angle)]))
  }
  for(const [i,j,k,l,light] of [[0,1,5,4,.98],[2,3,7,6,.69],[0,2,6,4,.83],[1,3,7,5,.68],[4,5,7,6,1.08],[0,1,3,2,.54]]){
   const face=[i,j,k,l].map(t=>points[t])
   if(face.some(v=>v[2]<=0||v[2]>1))continue
   if(wire){edges.push(face);continue}
   const col=rgb(grey?(c===ink?brown:c===white?white:c===sea?sand:stone):c,light*(lit||grey?1:night?.39:dusk?.78:1))
   triangle(face[0],face[1],face[2],col)
   triangle(face[2],face[3],face[0],col)
  }
 }
 // Tile the review water only for near-plane clipping in this software renderer.
 if(!wire)for(let x=-60;x<60;x+=4)for(let y=-40;y<80;y+=4)box(x,y,-.35,4,4,.1,sea)
 box(0,3,.02,46,12,.58,stone)
 for(const side of [-1,1]){
  box(side*15,-7.5,.01,15,8.99,.61,stone)
  for(let i=0;i<10;i++){
   const x=side*(3.5+(i%3)*1.35), y=-5-i*1.15
   box(x,y,.07,.09,.11,.8,ink)
   box(x,y,.18,1.2,.1,.08,ink)
   box(x+.4,y-.45,-.27,1.3,.19,.02,white,true)
  }
 }
 L.houses.slice(0,houses).forEach(([x,y,w,d,h],i)=>{
  box(x,y,h/2+.32,w,d,h,white)
  box(x,y,h+.39,w+.1,d+.1,.14,ink)
  box(x-.65,y-d/2-.04,1.15,.74,.08,1.63,[blue,ink,red,ink,ink][i%5])
  box(x+.58,y-d/2-.05,1.66,.88,.09,.69,ink)
  box(x+.58,y-d/2-.11,1.66,.73,.05,.55,night||dusk?gold:air,true)
  // The houses present side windows to the pier as well as doors to the streets.
  const inner=x-Math.sign(x)*(w/2+.04)
  box(inner,y,1.53,.08,1.32,.7,ink)
  box(inner-Math.sign(x)*.07,y,1.53,.06,1.1,.52,night||dusk?gold:air,true)
  if(i%3!==2)box(x-.44,y,h+.78,1.45,1.5,.67,i%5?stone:gold)
  if(show&&i<4)box(x+.83,y,h+.74,.66,.66,.52,red)
 })
 box(0,1.9,4.65,4,3.8,8.8,white)
 box(-2.5,1.65,3.48,1,3.1,6.4,blue)
 box(3.35,1.75,2.88,2.7,3.4,5.2,red)
 box(0,1.3,9.79,1.68,1.8,1.5,gold,true)
 box(0,1.3,10.59,2.02,2.15,.14,ink)
 for(const x of [-.81,0,.81])box(x,.34,9.79,.07,.11,1.5,ink)
 const [dx,dy,dz]=L.dial
 box(dx,dy,dz,3.14,.29,3.14,ink,true)
 box(dx,dy-.17,dz,3,.06,3,"#eeeeee",true)
 for(let t=0;t<12;t++){
  const ang=t*Math.PI/6
  box(1.29*Math.sin(ang),-.39,dz+1.29*Math.cos(ang),.065,.05,.21,ink,true,ang)
 }
 for(const [t,len,w,y] of [[show?10:10+8/60,.77,.14,-.47],[show?0:1.6,1.09,.09,-.56]]){
  const ang=t*Math.PI/6
  box(len/2*Math.sin(ang),y,dz+len/2*Math.cos(ang),w,.06,len,ink,true,ang)
 }
 box(0,-.085,7.94,1.65,.16,1.58,ink)
 if(show){
  box(-.84,-.54,7.94,.09,1.06,1.58,blue)
  box(0,-.78,7.8,1,.52,.5,white,true)
  box(.27,-.78,8.12,.53,.52,.48,ink)
  box(.84,-.78,8.08,.66,.22,.13,red,true)
 }else box(0,-.22,7.94,1.52,.1,1.45,blue)
 box(0,-1.94,.38,12.4,4.18,.14,ink)
 for(let i=0;i<14;i++)box(0,-4.55-i,.33,1.78,.99,.19,i===1?red:i===3?blue:gold,true)
 for(let i=0;i<5;i++)box(i*3-6,-.58,1.91,.14,1.18,2.92,ink)
 box(0,-.58,3.44,12.2,1.18,.14,white)
 L.marks.forEach(([x,y],i)=>{
  box(x,-.09,1.91,2.86,.13,2.91,i===2||i===0?white:ink,true)
  if(!show)y=-.88
  box(x,y,1.45,.6,.39,.83,[red,blue,white,gold][i],true)
  box(x,y,2.14,.46,.43,.48,sand,true)
  box(x,y,2.42,.57,.47,.12,i%2?white:ink,true)
  for(const side of [-1,1]){
   box(x+.19*side,y,.77,.18,.26,.64,wood,true)
   box(x+.46*side,y,1.68,.16,.22,.75,sand,true,-side*.32)
  }
  if(i===0)box(x-.58,y-.33,2.21,.38,.16,1.28,red,true)
  if(i===1)box(x,y-.33,1.55,1.91,.16,.36,gold,true)
  if(i===2)box(x-.63,y-.33,2.28,.77,.16,.77,blue,true)
  if(i===3)for(const s of [-1,1])box(x+.69*s,y-.3,2.35,.18,.15,1,white,true,s*.3)
 })
 ctx.putImageData(pixels,0,0)
 if(wire){
  ctx.strokeStyle=air;ctx.lineWidth=.65;ctx.beginPath()
  for(const face of edges){ctx.moveTo(...face[3]);for(const p of face)ctx.lineTo(...p)}
  ctx.stroke()
 }
}
render()
canvas.onpointerdown=e=>canvas.setPointerCapture(e.pointerId)
canvas.onpointermove=e=>{if(e.buttons){yaw+=e.movementX*.006;render()}}
