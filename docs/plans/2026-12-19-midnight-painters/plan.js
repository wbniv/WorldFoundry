// Uneven strips of stubble and pasture drawn from the composition of F412.
function plots(){
  const rows=[-58,-37,-23,-14,0,14,25,38,57,73,86,98]
  const cols=[-72,-51,-26,-5,18,43,72]
  const colors=['#aeb680','#cdb768','#8c9d69','#bec489','#d2b977','#769273','#afae68']
  const point=(i,j)=>[cols[i]+(i&&i<cols.length-1?4*Math.sin(i+2*j):0),rows[j]]
  const result=[]
  for(let i=0;i<cols.length-1;i++)for(let j=0;j<rows.length-1;j++){
    result.push([[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)],colors[(3*i+j*2+i*j)%colors.length]])
  }
  return result
}
// World coordinates, with positive Y pointing up the plan.
function drawPlan(eye,target) {
  const c=get('map').getContext('2d'), ink='#162c48', tau=2*Math.PI
  const [x0,y0,x1,y1]=country?L.bounds:L.village
  const factor=country?3:1, scale=28/factor
  c.setTransform(scale,0,0,-scale,768,800+scale*(y0+y1)/2)
  const path=(ps,fill,stroke,width=.06)=>{
    c.beginPath(); ps.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y))
    if(fill){c.closePath();c.fillStyle=fill;c.fill()}
    if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.stroke()}
  }
  function oval(x,y,w,h,col){
    c.beginPath();c.ellipse(x,y,w,h,0,0,tau);c.fillStyle=col;c.fill()
  }
  function label(x,y,txt,sz=1,col=ink,bg=''){
    c.save();c.translate(x,y);c.scale(1/scale,-1/scale)
    sz/=factor
    c.font='600 '+(sz*28)+'px system-ui';c.textAlign='center';c.textBaseline='middle'
    const r=c.measureText(txt).width/2+(country?5:12)
    if(bg){c.fillStyle=bg;c.fillRect(-r,-sz*19,r*2,sz*38)}
    c.fillStyle=col;c.fillText(txt,0,0);c.restore()
  }
  c.lineJoin='round';c.lineCap='round'
  c.fillStyle='#e8e6d6';c.fillRect(x0-15,y0-15,x1-x0+30,y1-y0+30)
  c.save(); c.beginPath(); c.rect(x0,y0,x1-x0,y1-y0);c.clip()
  c.fillStyle='#acb48a';c.fillRect(x0,y0,x1-x0,y1-y0)
  if(country){
    for(const [points,col] of plots())path(points,col,'#f2e5b580',.36)
  }
  const patch=(ps,col)=>path(ps,col,'#f5edc060',.1)
  patch([[-24,38],[-24,27],[-12,24],[3,31],[5,38]],'#859974')
  patch([[-24,24],[-12,24],[4,30],[3,22],[-24,16]],'#9daa79')
  patch([[4,38],[23,38],[24,31],[5,28]],'#879e80')
  patch([[4,28],[24,31],[24,20],[2,22]],'#c6b76f')
  patch([[-24,17],[-8,19],[3,16],[14,17],[24,14],[24,5],[-24,4]],'#98a780')
  patch([[-24,-14],[-24,-2],[-13,-1],[-6,-1],[2,-4],[-1,-14]],'#d4ba6d')
  patch([[-1,-14],[2,-4],[9,0],[24,-6],[24,-14]],'#c8ac58')
  for(let i=0;i<45;i++){
    const x=-27+i*1.15
    path([[x,-14],[x+2.4,-9],[x+3,-5]],null,'#e5d29388',.09)
  }
  for(let z=1;z<9;z++){
    const y=L.rise_start+z/L.grade
    path([[-24,y],[24,y]],null,'#405d5380',.05)
    if(!country&&z%2===0)label(-22.5,Math.min(37.4,y+.5),'+'+z,.7,'#304b3e')
  }
  for(const [w,p] of [...L.roads,...drives()])path(p,null,'#f8edce',w)
  for(const [x,y,r] of L.trees){
    oval(x+.28,y-.29,r*1.04,r,'#475d5799')
    oval(x,y,r,r,'#365751');oval(x-.14,y+.14,r*.75,r*.74,'#537867')
    oval(x-.23,y+.27,r*.42,r*.42,'#789263')
  }
  L.cypresses.slice(0,cypressCount()).forEach(([x,y,r,h],i)=>{
    path([[x-r,y],[x+r,y],[x+h*.43,y-h*.42]],'#253e565c')
    oval(x,y,r*1.13,r*1.13,'#14344a');oval(x-.14,y+.14,r*.72,r*.8,'#386350')
    if(get('numbers').checked)label(x,y,'C'+(i+1),country?1.8:.65,'white','#113843c9')
  })
  const [l,b,r,t]=L.terrace
  c.fillStyle='#af7950';c.fillRect(l,b,r-l,t-b)
  c.fillStyle='#ffda56';c.fillRect(l,b+.65,r-l,t-b-.65)
  for(const [x,y] of L.tables)oval(x,y,.36,.36,'#fcf6db')
  let farmNumber=0
  for(const [i,[x,y,w,d,h,deg,k]] of [...L.houses.slice(0,count()),L.clock,L.cafe,...L.wings].entries()){
    c.save();c.translate(x,y);c.rotate(deg*Math.PI/180)
    c.fillStyle='#2d37564d';c.fillRect(.45-w/2,-d/2-.48,w,d)
    const gable=k==='clock'||k==='loft'
    if(gable)c.rotate(Math.PI/2)
    const a=(gable?d:w)/2,b=(gable?w:d)/2
    if(k==='farm'){
      const front=-d/2-4
      c.fillStyle='#d8cb9b';c.fillRect(-a,front,w,4)
      for(const sign of [-1,1])path([[sign*1.25,front],[sign*a,front],[sign*a,-b]],null,'#f5eacc',.5)
    }
    c.fillStyle=k==='farm'?'#a35332':'#253b5e';c.fillRect(-a,-b,2*a,b)
    c.fillStyle=k==='farm'?'#de9350':'#586f8e';c.fillRect(-a,0,2*a,b)
    c.strokeStyle=ink;c.lineWidth=.09;c.strokeRect(-a,-b,2*a,2*b)
    path([[-a,0],[a,0]],null,'#a3b3bc',.1)
    c.restore()
    if(k==='farm')label(x,y+4.45,'F'+(++farmNumber),2.75,'#fff8dc','#803c27ec')
    else if(k==='cafe')label(x,y,'CAFÉ',country?2.4:1.14,ink,'#ffe379')
    else if(k==='clock')label(x,y,'CLOCK',country?2.25:.86,'#ffe89a',ink)
    else if(!country&&get('numbers').checked && k!=='wing')label(x,y,i+1,.86,'white')
  }
  for(const [key,group] of Object.entries(L.stacks))if(on(key))group.forEach(([x,y,r],i)=>{
    oval(x+r*.22,y-r*.24,r,r*.85,'#3a496b88')
    for(const [f,col] of [[1,'#865b25'],[.94,'#e7ac32'],[.71,'#ffe178'],[.41,'#dc9f20']]){
      const ps=Array.from({length:24},(_,j)=>{
        const a=tau*j/24, s=f*r*(.91+.08*Math.sin(a*3+i))
        return [x+s*Math.cos(a)-.15*r*(1-f),y+.85*s*Math.sin(a)+.27*r*(1-f)]
      })
      path(ps,col)
    }
    if(get('numbers').checked)label(x,y,key[0]+(i+1),country?1.96:.82,ink,'#ffdf72')
  })
  if(get('route').checked){
    c.setLineDash([.48*factor,.4*factor]);path(L.route,null,'#fffae6',.29*factor);path(L.route,null,'#8f4134',.16*factor);c.setLineDash([])
    for(const i of [2,5,8,12,16,19,22]){
      const [x,y]=L.route[i], [u,v]=L.route[i+1]
      c.save();c.translate(x,y);c.rotate(Math.atan2(v-y,u-x));c.scale(factor,factor)
      path([[.78,0],[-.5,.45],[-.5,-.45]],'#8f4134');c.restore()
    }
  }
  if(camera!=='Aerial'){
    const [x,y]=eye, a=Math.atan2(target[1]-y,target[0]-x)
    const f=Math.atan(Math.tan(Math.PI/6)*16/9)
    const arms=[a-f,a+f].map(t=>[x+22*Math.cos(t),y+22*Math.sin(t)])
    path([arms[0],eye,arms[1]],'#ffffff20',ink,.085)
    c.save();c.translate(x,y);c.rotate(a);c.scale(factor,factor)
    path([[1.15,0],[-.75,.7],[-.75,-.7]],ink,'white',.1);c.restore()
  }
  for(const [i,[x,y]] of L.marks.entries()){
    const [u,v]=L.bays[i];path([[u,v],[x,y]],null,'#7b3c37',.1)
    oval(u,v,.31,.31,'#813728')
    path([[x,y+.58],[x+.49,y],[x,y-.58],[x-.49,y]],ink,'white',.07)
  }
  c.restore()
  c.strokeStyle='#6c7967';c.lineWidth=.07;c.strokeRect(x0,y0,x1-x0,y1-y0)
  if(country){
    c.setLineDash([1,.9]);c.strokeStyle=ink;c.lineWidth=.26
    const [l,b,r,t]=L.village;c.strokeRect(l,b,r-l,t-b);c.setLineDash([])
    label(-27,89,'UPPER FIELDS',2.5,ink,'#fff9e4e0')
    label(47,-48,'SOUTH ROAD',2.45,ink,'#fff9e4e0')
    label(-1,36,'RIDGE ↑',2.1,ink,'#fff9e4df')
    path([[-72,-61],[-72,-62.4],[-42,-62.4],[-42,-61]],null,ink,.45)
    label(-35,-62.2,'30 m',2.6)
    label(0,102,'+Y   ↑   NORTH',2.5)
    label(36,-62.3,'DASHED BOX   /   VILLAGE',2.28)
    return
  }
  if(!get('numbers').checked){
    const tag=(x,y,t)=>label(x,y,t,.87,ink,'#fff9e4ec')
    tag(-6,35.45,'TO THE RIDGE ↑')
    tag(5,18,'GARDENS')
    tag(-.8,1.05,'PARADE')
  }
  path([[-24,-15],[-24,-15.48],[-14,-15.48],[-14,-15]],null,ink,.15)
  label(-11.8,-15.4,'10 m',.87)
  label(18,-15.35,'FRONT   /   −Y',.8)
  label(0,39.25,'+Y    ↑    UPHILL',.83)
  for(let y=-10;y<=35;y+=5)label(-25.46,y,y,.74)
  for(let x=-20;x<=20;x+=5)if(Math.abs(x)>5)label(x,39.22,x,.74)
}
