// West-facing camera. Map units increase east and south, elevation is in metres.
const $=id=>document.getElementById(id),canvas=$('shot'),ctx=canvas.getContext('2d'),
 W=canvas.width,H=canvas.height,N=W*H,im=ctx.createImageData(W,H),depthBuffer=new Float32Array(N),
 owner=new Uint8Array(N),masks=[null,...Array.from({length:3},()=>new Uint8Array(N))];
const [cx,cy]=paths[0][0],theta=.66,C=Math.cos(theta),S=Math.sin(theta),eye=1.35;
let focal,tag,clipped;
function world(x,y,z){
 const dx=(x-cx)/2.4,dy=(y-cy)/2.4;
 return [-dx*S-dy*C,z-eye,-dx*C+dy*S];
}
// Clip to the near plane, project and interpolate reciprocal depth at pixel centres.
function tri(a,b,c,rgb){
 if(Math.min(a[2],b[2],c[2])<.05){
  let v=[],p=c;
  for(const q of [a,b,c]){
   if((q[2]>=.05)!=(p[2]>=.05)){
    let t=(.05-p[2])/(q[2]-p[2]);v.push([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),.05]);
   }
   if(q[2]>=.05)v.push(q);p=q;
  }
  for(let j=2;j<v.length;j++)tri(v[0],v[j-1],v[j],rgb);
  return;
 }
 const [[x,y,d],[u,v,e],[m,n,f]]=[a,b,c].map(([X,Y,Z])=>[W/2+focal*X/Z,H/2-focal*Y/Z,1/Z]);
 if(tag && (Math.min(x,u,m)<0||Math.max(x,u,m)>W||Math.min(y,v,n)<0||Math.max(y,v,n)>H))clipped[tag]=true;
 let det=(v-n)*(x-m)+(m-u)*(y-n);if(!det)return;
 let x0=Math.max(0,Math.floor(Math.min(x,u,m))),x1=Math.min(W,Math.ceil(Math.max(x,u,m))),
 y0=Math.max(0,Math.floor(Math.min(y,v,n))),y1=Math.min(H,Math.ceil(Math.max(y,v,n)));
 for(let j=y0;j<y1;j++)for(let i=x0;i<x1;i++){
  let A=((v-n)*(i+.5-m)+(m-u)*(j+.5-n))/det;
  let B=((n-y)*(i+.5-m)+(x-m)*(j+.5-n))/det;
  if(A<0||B<0||A+B>1)continue;
  let k=j*W+i,z=A*d+B*e+(1-A-B)*f;
  if(tag)masks[tag][k]=1;
  if(z<=depthBuffer[k])continue;
  depthBuffer[k]=z;owner[k]=tag;
  im.data[k*4]=rgb>>16;im.data[k*4+1]=(rgb>>8)&255;im.data[k*4+2]=rgb&255;im.data[k*4+3]=255;
 }
}
function quad(a,b,c,d,col){tri(a,b,c,col);tri(c,d,a,col)}
function disc(x,y,z,r,h,col){
 let p=[x+r,y,z];
 for(let k=1;k<=48;k++){let t=k*Math.PI/24,q=[x+r*Math.cos(t),y+h*Math.sin(t),z];tri([x,y,z],p,q,col);p=q}
}
function box(x,y,z,w,h,d,color){
 let pts=[];for(let i=0;i<8;i++)pts.push(world(x+(i&1?w:-w),y+(i&2?h:-h),z+(i&4?d:0)));
 for(const [a,b,c,d] of [[0,1,5,4],[2,3,7,6],[1,3,7,5],[4,5,7,6],[0,2,6,4]])quad(pts[a],pts[b],pts[c],pts[d],color)
}
function pond(x,y){
 let yes=false,last=bank[bank.length-1];
 for(let [a,b] of bank){let [u,v]=last;if((y>b)!=(y>v)&&x<a+(y-b)*(u-a)/(v-b))yes=!yes;last=[a,b]}
 return yes;
}
function draw(){
 const lens=+$('lens').value,dist=+$('depth').value/100,rail=+$('rail').value,gap=+$('gap').value;
 focal=H/(2*Math.tan(lens*Math.PI/360));tag=0;
 clipped=[false,false,false,false];depthBuffer.fill(0);owner.fill(0);masks.slice(1).forEach(m=>m.fill(0));
 const sky=ctx.createLinearGradient(0,0,0,H);sky.addColorStop(0,'#a48d82');sky.addColorStop(.49,'#fce0a6');sky.addColorStop(.5,'#b9b4a2');sky.addColorStop(1,'#48626a');ctx.fillStyle=sky;ctx.fillRect(0,0,W,H);im.data.set(ctx.getImageData(0,0,W,H).data);
 // A vertical bank connects the water to a low shelf. Keep the cove open.
 for(let i=0;i<bank.length;i++){
  const p=bank[i],q=bank[(i+1)%bank.length];
  quad(world(...p,0),world(...q,0),world(...q,.36),world(...p,.36),0x80674a);
 }
 let seed=158;function rand(){seed=seed*16807%2147483647;return seed/2147483647}
 let removed=0;
 function tree(x,y,height){
  const [u,v,z]=world(x,y,.36);
  if(z<1)return;
  if(x>83&&Math.abs(Math.atan2(u,z)-.353)<gap*Math.PI/360){removed++;return}
  let col=z>125?0x8a826b:z>100?0x69694e:0x475543;
  box(x,y,.36,.45,.45,height*.45,0x493627);
  for(let j=0;j<3;j++){
   let r=height*(.21-j*.04),b=v+height*(.12+.21*j);
   tri([u-r,b,z],[u+r,b,z],[u,b+height*.48,z],col+0x040404*j)
  }
 }
 for(let i=0;i<480;){let x=rand()*960,y=rand()*528;if(pond(x,y)||Math.abs(x-(83-29*y/528))<9)continue;i++;tree(x,y,5+rand()*13)}
 box(67,286,.2,7,96,.92,0x6c573c);
 tag=3;
 for(let j=0;j<3;j++){
  let y=rail+(j-1)*21;box(83-29*y/528,y,1.15,3,9.7,2.6,j===0?0x2b2722:0x834830);
  box(83-29*y/528,y,3.75,3.4,10,.34,0x332d28);
  if(!j)box(83-29*y/528,y-6,4,1.4,1.4,1.2,0x35200f);
 }
 tag=0;
 for(let i=0;i<11;i++){let [x,y,z]=world(68,rail-26+i*3,5.65+Math.sqrt(i)*1.9);disc(x,y,z,.55+i*.17,.5+i*.14,0xe9d7ba)}
 tag=2;
 disc(1.5,-1.23,8,.34,.123,0x35312c);disc(1.26,-1.076,7.99,.095,.093,0x1d1816);
 disc(1.29,-1.16,7.98,.074,.02,0xfce0a6);tri([1.18,-1.06,8],[1.02,-1.09,8],[1.19,-1.10,8],0x241b13);
 tag=0;
 let x=-.123,y=-.012;
 quad([x-.00045,y,dist],[x+.00045,y,dist],[x+.00045,.24,dist],[x-.00045,.24,dist],0x503117);
 disc(x,y+.029,dist-.0001,.003,.004,0x865427);
 disc(x,y,dist+.001,.027,.027,0x573310);disc(x,y,dist+.0005,.0253,.0253,0xca9a6c);
 tag=1;disc(x,y,dist,.023,.023,0xead2aa);ctx.putImageData(im,0,0);
 let X=W/2+focal*x/dist,Y=H/2-focal*y/dist,R=focal*.023/dist;
 ctx.fillStyle='#291b11';ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold '+R*.18+'px Georgia';
 'XII I II III IV V VI VII VIII IX X XI'.split(' ').forEach((t,i)=>ctx.fillText(t,X+.81*R*Math.sin(i*Math.PI/6),Y-.81*R*Math.cos(i*Math.PI/6)));
 for(const [a,l] of [[-55,.51],[60,.69]]){ctx.save();ctx.translate(X,Y);ctx.rotate(a*Math.PI/180);ctx.fillRect(-R*.026,-R*l,R*.052,R*l);ctx.restore()}
 let visible=[0,0,0,0],total=[0,0,0,0];
 for(let j=0;j<N;j++){visible[owner[j]]++;for(let i=1;i<=3;i++)total[i]+=masks[i][j]}
 const pct=i=>total[i]?Math.round(100*visible[i]/total[i])+'%'+(clipped[i]?' (cropped)':''):'out of frame';
 $('deg').textContent=lens+'°';$('cm').textContent=Math.round(dist*100)+' cm';
 $('results').innerHTML='<b>'+Math.round(2*R*1080/H)+' px</b> dial diameter · Face '+pct(1)+' · Loon '+pct(2)+' · Train '+pct(3)+' · '+removed+' tree positions omitted';
}
document.querySelectorAll('select,input').forEach(n=>n.oninput=draw);
$('reset').onclick=()=>{for(let [id,val] of Object.entries({lens:36,depth:36,rail:285,gap:6}))$(id).value=val;draw()};draw();
