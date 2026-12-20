function get(id){return document.getElementById(id)}
const count=()=>Number(get('houses').value)
const press=(b,v)=>b.setAttribute('aria-pressed',String(v))
const on=id=>get(id).getAttribute('aria-pressed')==='true'
let camera='Show'
let country=true
const cypressCount=()=>Number(get('cypresses').value)
const drives=()=>L.drives.slice(0,L.houses.slice(0,count()).filter(site=>site[6]==='farm').length)
for(const [key,cfg] of Object.entries(L.settings)){
  const slider=get(key.toLowerCase())
  slider.min=cfg.min;slider.max=cfg.max
}
const references={
  Show:[799,'View of Auvers-sur-Oise','Watch how a broken stripe of roofs separates the curling foreground from the open green hillside.'],
  Café:[467,'Terrace of a Café at Night','The long yellow wedge is the awning. Follow the three round tables into the blue street and look back at the clock.'],
  Farm:[565,'Farmhouse in Provence','The white road narrows between two gateposts. Behind them, the warm roof and the wheat stacks share the horizon.'],
  Cypresses:[683,'Country Road in Provence by Night','The nearest tree stands alone on the bend. The distant pairs turn the eye towards the ridge.'],
  Ridge:[717,'Wheat Field with Cypresses','The tall and short spires form uneven groups against low fields.'],
  Lane:[464,'The Yellow House','The open street gives the painters room to cross in front of the yellow café and pale clock house.'],
  Aerial:[412,'The Harvest','Look for alternating bands of stubble, hedges and distant farms.']
}
const cameraNotes={
  Show:'The café opens onto the painters’ lane, left of the clock. The only stacks in view are beyond the village.',
  Café:'Under the yellow awning, three tables face the procession. Look along the terrace towards the clock house.',
  Farm:'The western farmhouse sits beyond a gated courtyard. Follow the pale drive between the wheat fields.',
  Cypresses:'From the southern road, change the cypress count to see the silhouettes gather at the bends.',
  Lane:'A painter’s view along the lane. The four dark doorways flank the clock house.',
  Ridge:'Look back from the upper wheat field across the gardens to the village.',
  Aerial:'The rear fields rise behind the village. Follow the pale path uphill between the two groups of stacks.'
}
for(const name of Object.keys(L.views)){
  const b=document.createElement('button');b.id='cam'+name;b.textContent=name
  b.onclick=()=>{
    camera=name;country=!['Lane','Café','Show'].includes(name)
    get('slide').disabled=['Lane','Café'].includes(name)
    get('slide').value=0;update()
  }
  get('cameras').insertBefore(b,get('cameras').lastElementChild)
}
for(const [key,piles] of Object.entries(L.stacks)){
  const b=document.createElement('button');b.id=key
  const dist=piles.map(p=>Math.hypot(p[0],p[1]-L.views.Show[0][1]))
  b.innerHTML='<b>'+key+' · '+piles.length+'</b><span>'+Math.min(...dist).toFixed(1)+'–'+Math.max(...dist).toFixed(1)+' m</span>'
  b.onclick=()=>{press(b,!on(key));update(true)}
  get('layers').append(b)
}
function view(){
  const [eye,aim]=L.views[camera], [x,y]=unit(sub(aim,eye).slice(0,2))
  const shift=Number(get('slide').value)
  return [[eye[0]+y*shift,eye[1]-x*shift,eye[2]],aim]
}
// Each nonzero ID is a separately tested mesh. No colour substitutions in the visible view.
function visible(eye,target){
  render(eye,target,true)
  const {drawingBufferWidth:w,drawingBufferHeight:h}=gl
  const pixels=new Uint8Array(w*h*4),bins=new Uint32Array(256)
  gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
  for(let i=0;i<pixels.length;i+=4)bins[pixels[i]]++
  return bins
}
function update(rebuild=false){
  if(rebuild)build()
  const [eye,aim]=view()
  for(const k of Object.keys(L.views))press(get('cam'+k),camera===k)
  press(get('town'),!country);press(get('country'),country)
  const [x,y,u,v]=country?L.bounds:L.village
  get('distance').textContent=(u-x)+' × '+(v-y)+' m'
  const [id,title,note]=references[camera]
  if(get('painting').dataset.work!==String(id)){
    get('painting').dataset.work=id
    get('painting').src=paintings[id];get('painting').alt=title
    get('work').textContent=title+' · F'+id;get('comparison').textContent=note
  }
  get('caption').textContent=camera==='Farm'&&count()<3?'Increase Houses to 3 or more to reveal the western farmhouse.':cameraNotes[camera]
  get('trees').textContent=cypressCount()+' / '+L.cypresses.length
  get('summary').textContent=(count()-drives().length)+' town houses · '+drives().length+' farmhouses · Café and clock house always present'
  get('count').textContent=count()+' / '+L.houses.length
  get('pos').textContent=(+get('slide').value).toFixed(2)+' m'
  const enabled=Object.entries(L.stacks).filter(([k])=>on(k)).reduce((n,[k,v])=>n+v.length,0)
  get('total').textContent=enabled+' stacks'
  drawPlan(eye,aim)
  if(camera==='Show'){
    const pixels=visible(eye,aim)
    const ridge=L.stacks.Ridge.filter((p,i)=>pixels[50+i]>=20).length
    get('readout').textContent=(on('Ridge')?ridge+' ridge stacks visible. ':'Ridge hidden. ')+'Ground distance from the front camera.'
  } else get('readout').textContent='Ground distance from the front camera.'
  render(eye,aim)
}
get('town').onclick=()=>{country=false;update()}
get('country').onclick=()=>{country=true;update()}
get('defaults').onclick=()=>{
  for(const [k,cfg] of Object.entries(L.settings))get(k.toLowerCase()).value=cfg.default
  update(true)
}
function reset(){
  country=true;get('cypresses').value=L.cypresses.length;get('source').open=false
  camera='Show';get('slide').disabled=false;get('slide').value=0;get('houses').value=L.houses.length
  for(const key of Object.keys(L.stacks))press(get(key),true)
  get('wire').checked=get('numbers').checked=false;get('route').checked=true
  update(true)
}
get('cypresses').oninput=get('houses').oninput=()=>update(true)
for(const k of ['wire','route','numbers','slide'])get(k).oninput=()=>update()
get('reset').onclick=reset
get('expand').onclick=()=>{
  const big=get('view').classList.toggle('big')
  get('expand').textContent=big?'Back to plan':'Enlarge ↗'
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&get('view').classList.contains('big'))get('expand').click()
})
reset()

// Deep links keep the same layout, settings and comparison controls.
const initialView=Object.keys(L.views).find(k=>k.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()===location.hash.slice(1))
if(initialView)get('cam'+initialView).click()
