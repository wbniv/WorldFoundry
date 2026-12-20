// Four-minute blocking rehearsal. The final interval is the noon show.
const at=(x,y)=>[800+5.9*x,550-5.9*y]
const tau=2*Math.PI, smooth=x=>(1-Math.cos(Math.PI*Math.min(1,Math.max(x,0))))/2
const cycle=(t,d)=>(1-Math.cos(t*tau/d))/2
function follow(path,f){
 const lengths=path.slice(1).map(([x,y],i)=>Math.hypot(x-path[i][0],y-path[i][1]))
 let left=f*lengths.reduce((a,b)=>a+b,0)
 for(let i=0;i<lengths.length;i++){
  const [x,y]=path[i],dx=path[i+1][0]-x,dy=path[i+1][1]-y
  if(left<=lengths[i]||i===lengths.length-1)return [x+dx*left/lengths[i],y+dy*left/lengths[i],Math.atan2(-dy,dx)]
  left-=lengths[i]
 }
}
function icon(x,y,a,col,kind){
 c.save();c.translate(...at(x,y));c.rotate(a)
 c.fillStyle=col;c.strokeStyle='#101112';c.lineWidth=2
 if(kind==='crew'){
  c.beginPath();c.arc(0,0,7,0,tau);c.fill();c.stroke()
  c.fillStyle='#373129';c.fillRect(0,-4,5,8)
 }else if(kind==='eye'){
  stroke([[11,0],[-8,-8],[-8,8]],'#151b20',2,col,true)
 }else{
  for(const dx of [-14,-3,8])for(const dy of [-12,6]){c.fillRect(dx,dy,7,6);c.strokeRect(dx,dy,7,6)}
  c.fillRect(-16,-8,32,16);c.strokeRect(-16,-8,32,16)
  c.fillStyle='#273340';c.fillRect(5,-6,7,12)
 }
 c.restore()
}
function motion(t){
 plan(12)
 const show=t-216
 const a=follow(L.road,smooth((t-5)/185))
 icon(...a,'#ff885e','truck')
 // A separate work cut keeps excavation clear of the haul road.
 const ex=-92+19*cycle(t,96)
 icon(ex,-16,0,'#ffcb63','drums')
 for(const side of [-1,1]){
  const [x,y]=at(ex+side*3.6,-16)
  c.fillStyle='#e0a840';c.fillRect(x-5,y-12,10,24)
  c.fillStyle='#372f23';c.fillRect(x-5,y-12+((t*8*side%21)+21)%21,10,3)
 }
 const swing=cycle(t,38), boom=at(-70+9*swing,-9+4*Math.sin(Math.PI*swing))
 stroke([at(-70,-7),at(-67,-5),boom],gold,6)
 c.fillStyle=ivory;c.fillRect(boom[0]-6,boom[1]-6,12,12)
 for(const [i,d] of [67,83].entries()){
  const sign=i?1:-1, progress=cycle(t+i*10,d)
  const x=sign*(14+33*progress),y=4+.18*Math.sin(t*5+i)
  icon(x,y,progress>.5?Math.PI:0,ivory,'crew')
 }
 const turn=cycle(t,59)*1.5-.75
 stroke([at(...L.relay),at(85+5*Math.cos(turn),18+5*Math.sin(turn))],ivory,4)
 const focus=follow(L.journey,smooth(t/210))
 icon(...focus,mint,'eye')
 if(show>=0){
  L.marks.forEach(([x,y],i)=>{
   const f=smooth((show-(i===3?0:1+i*.5))/4)-smooth((show-18-i*.5)/4)
   const [u,v]=at(x,L.bays[i][1]+(y-L.bays[i][1])*f)
   c.fillStyle='#fff5d0';c.fillRect(u-7,v-7,14,14)
  })
 }
 c.fillStyle='#151b20';c.fillRect(0,0,196,820)
 const stamp=n=>String(Math.floor(n)).padStart(2,'0')
 text(stamp(t/60)+':'+stamp(t%60),98,95,ivory,38)
 text(t<210?'JOURNEY':t<216?'HOLD':'NOON SHOW',98,132,gold)
 const labels=[['CAMERA',mint],['HAULER','#ff885e'],['EXCAVATOR',gold],['CRANE',gold],['EVA PAIR',ivory],['RELAY',ivory]]
 labels.forEach(([name,col],i)=>text(name,98,248+i*43,col))
 text(t<5?'DISPATCH':t<190?'IN TRANSIT':'DOCKED',1496,635,'#ff885e')
 text('CARGO',1496,605,ivory)
}
let seconds=35, playing=!matchMedia('(prefers-reduced-motion: reduce)').matches, previous=performance.now()
function refresh(){
 $('seek').value=seconds
 $('pause').textContent=playing?'Pause':'Play'
 motion(seconds)
}
function animate(now){
 if(playing)seconds=(seconds+(now-previous)*Number($('speed').value)/1000)%240
 previous=now
 if(playing)refresh()
 requestAnimationFrame(animate)
}
function seek(t){seconds=+t;refresh()}
refresh();requestAnimationFrame(animate)
