function blockout(T,layout){
const vec=(x,y,z)=>new T.Vector3(x,z,-y),tmp=new T.Object3D();
const cube=new T.BoxGeometry(),ball=new T.SphereGeometry(1,10,6),rough=new T.DodecahedronGeometry(1),pole=new T.CylinderGeometry(1,1,1,14),cone=new T.ConeGeometry(1,1,14),oct=new T.CylinderGeometry(1,1,1,8),disc=new T.CylinderGeometry(1,1,1,56);
const twig=new T.ConeGeometry(1,1,5);
const rock=new T.IcosahedronGeometry(1), canopy=new T.OctahedronGeometry(1);
// Truncate the buried half so the turf never hangs into the entrance ladder.
const turf=rock.clone(),vertices=turf.getAttribute('position');
for(let i=0;i<vertices.count;i++)vertices.setY(i,Math.max(-.002,vertices.getY(i)));
let joint='Root',layer='core',clockInk=false; const batches=new Map();
function item(shape,pos,scale,c,q){
 tmp.position.copy(pos);tmp.scale.set(...scale);tmp.quaternion.copy(q||new T.Quaternion());tmp.updateMatrix();
 const k=shape.uuid+layer;
 if(!batches.has(k))batches.set(k,{shape,layer,parts:[]});
 batches.get(k).parts.push([tmp.matrix.clone(),new T.Color(c),joint,clockInk]);
}
const box=(x,y,z,w,d,h,c)=>item(cube,vec(x,y,z),[w,h,d],c);
const oval=(x,y,z,w,d,h,c,g=ball)=>item(g,vec(x,y,z),[w,h,d],c);
function rod(a,b,r,c,g=pole){
 const p=vec(...a),v=vec(...b).sub(p),length=v.length();
 item(g,p.addScaledVector(v,.5),[r,length,r],c,new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),v.normalize()));
}
const bark=0x704832,wood=0xa97142,dark=0x39261e,green=0x365542,gold=0xffbb49,cream=0xffe3af;
const snow=0xf1ede4,shade=0xb5c8d4,ice=0xc0e2ef;
let seed=2212;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const [x0,y0,x1,y1]=layout.footprint;
// A separate strip of foreground soil can drop away to expose the section.
// It meets the bank at the front of the entrance, outside the public clock lane.
const {site,front}=layout.burrow, [hx,hy]=layout.houses[site-1];
const left=hx-7,right=hx+18,near=front-13;
function ground(l,b,r,t){
 const saved=layer;
 layer=saved==='foreground'?'snowFront':'winter';
 box((l+r)/2,(b+t)/2,-.45,r-l,t-b,.88,0xd5dce1);
 layer=saved==='foreground'?'foreground':'summer';
 box((l+r)/2,(b+t)/2,-.45,r-l,t-b,.88,0x899565);
 layer=saved;
}
ground(x0,front,x1,y1);
ground(x0,y0,x1,near);
ground(x0,near,left,front);
ground(right,near,x1,front);
layer='foreground';
ground(left,near,right,front);
layer='summer';
oval(0,-1,.008,13,7,.022,0xc99356);
layer='core';
box(0,3.5,1.49,20,7,3,bark);
box(0,-.03,1.52,19.8,.1,2.86,0xcb9057);
box(0,-1.46,.06,20,3,.12,wood);
for(let x of [-9.85,-4,0,4,9.85])box(x,-.42,1.6,.22,.82,3.1,dark);
box(0,-.39,2.87,20,.8,.3,wood);
for(const s of [-1,1]){
 oval(s*10.6,3.7,0,3.3,3.4,3.5,0x647041,rough);
 rod([0,4,8],[s*6,2,4],2.15,bark);
 rod([s*6,2,4],[s*11,1,2],1.2,bark);
 rod([s*11,1,2],[s*14,-2,.12],.8,bark,cone);
 layer='winter';
 for(let i=0;i<11;i++)oval(s*(3+i*.91),.84,7.04-i*.405,1.46,.97,.58,snow,rock);
 layer='summer';
 for(let i=0;i<10;i++)oval(s*(3+i*.92),.5+rand(),6.7-i*.41,1.4,.68,.64,0x687439,rough);
 layer='core';
}
oval(0,3,4,7,3,3.55,bark,rough);
rod([0,9,3],[0,9,16],9,bark);
for(const sign of [-1,1]){
 rod([sign*5.6,3,13.6],[sign*7.7,1.9,4.82],2.26,bark);
 rod([sign*7.7,1.9,4.82],[sign*11.48,1.8,.33],2.16,bark,cone);
}
layer='woods';
rod([0,9,16],[0,9,213],9,bark);
for(let i=0;i<8;i++){
 const x=36*Math.sin(i*2.4),y=7+36*Math.cos(i*2.4),z=141+i*11;
 rod([0,7,z-48],[x,y,z],4.2,bark,cone);
 layer='leaves';
 oval(x,y,z,38,39,32,0x506c3f,rough);
 layer='woods';
}
layer='core';
// Twisting seams on the buttresses follow the roots down around the movement.
for(const s of [-1,1]){
 for(let j=0;j<6;j++){
  const a=[s*(4.9+j*.39),1.04+Math.abs(2-j)*.095,13+j*.21];
  const b=[s*(6.13+j*.48),.38+Math.abs(2-j)*.13,8+j*.32];
  const c=[s*(7.7+j*.43),.29+Math.abs(2-j)*.13,4.2+j*.24];
  rod(a,b,.11,j%2?0x895139:0x523623,twig);
  rod(b,c,.16,j%2?0x643f2a:0x915f40,twig);
 }
}
for(let j=0;j<40;j++){
 const x=-10+j*.5;
 box(x+.24,-2.08,.117,.487,1.78,.014,j%3?0xb67848:0xa36940);
}
const [cx,cy,cz]=layout.dial,r=layout.radius;
// +Z at noon. Each hand is a separate mesh pivoted at the dial centre.
const hand=cube.clone().translate(0,.5,0);
function clock(name,x,y,z,r){
 clockInk=true;
 const saved=layer;
 const at=(v)=>[x,y+v*r,z];
 const grand=name==='Village';
 rod(at(.13),at(-.035),r*1.16,dark,grand?disc:oct);
 if(grand)rod(at(-.036),at(-.039),r*1.105,0xc58749,disc);
 rod(at(-.04),at(-.096),r*1.089,green,grand?disc:oct);
 layer=grand?'TreeFace':'MantelFace';
 rod(at(-.1),at(-.13),r,cream,disc);
 layer=saved;
 if(grand){
  for(let i=0;i<60;i++){
   const t=i*Math.PI/30;
   const tick=(k,offset)=>[x+r*k*Math.sin(t),y-r*offset,z+r*k*Math.cos(t)];
   if(i%5)rod(tick(.875,.138),tick(.916,.138),.031,bark,oct);
   else oval(...tick(1.043,.101),.126,.079,.126,0xd79d4a,rough);
  }
 }
 for(let i=0;i<12;i++){
  const t=i*Math.PI/6;
  const mark=k=>[x+r*k*Math.sin(t),y-.157*r,z+r*k*Math.cos(t)];
  rod(mark(i%3 ? .82:.73),mark(.92),r*(i%3 ? .024:.034),dark,oct);
 }
 for(const [suffix,length,width,depth] of [['Hour',.55,.092,.206],['Minute',.84,.06,.265]]){
  layer=name+suffix;
  item(hand,vec(...at(-depth)),[width*r,length*r,.04*r],0x281b16);
 }
 layer=saved;
 oval(...at(-.289),.081*r,.046*r,.081*r,bark);
 clockInk=false;
}
clock('Village',cx,cy+.13*r,cz,r);
// A recess in the left buttress remains outside the new dial.
rod([-6.56,1,5.37],[-6.56,-.48,5.37],1.05,wood);
rod([-6.56,-.49,5.37],[-6.56,-.55,5.37],.88,0x301e14);
// Clock bird IDs match BeechSettings. Keep all parts of a species on its layer.
const feather=new T.SphereGeometry(1,8,5),bill=new T.ConeGeometry(1,1,7);
function clockBird(id){
 const saved=layer;
 layer='ClockBird'+id;
 const robin=id===0,baltimore=id===1,ink=0x191c23;
 const chest=robin?0xe66b21:baltimore?0xff8215:0xffd52b;
 const crown=robin?0x89654c:baltimore?ink:chest;
 const plume=(x,y,z,w,d,h,c)=>oval(-6.56+x,-.92+y,5.32+z,w,d,h,c,feather);
 // A round robin with an orange face, or a long-backed oriole with dark wings.
 const reach=robin?.48:.63, head=robin?.16:.30;
 joint='Tail';
 plume(-reach,.10,robin?-.19:-.24,robin?.23:.38,.09,.083,robin?bark:ink);
 joint='Root';
 plume(-.04,0,-.09,reach,.33,robin?.48:.38,robin?0x977454:chest);
 plume(.08,-.165,-.23,.34,.19,robin?.31:.20,robin?0xe6d6b3:chest);
 plume(.16,-.215,.015,.30,.17,robin?.32:.23,chest);
 joint='Neck';
 plume(head,-.04,.30,robin?.32:.285,.28,robin?.31:.26,crown);
 if(robin)plume(.25,-.22,.245,.225,.14,.226,chest);
 if(baltimore)plume(.30,-.22,.18,.239,.15,.215,ink);
 if(id===2)plume(.472,-.21,.315,.161,.090,.056,ink);
 plume(head+.073,-.32,.344,.068,.05,.068,robin?ink:0x090c13);
 plume(head+.09,-.366,.367,.022,.015,.022,0xfff7de);
 joint='Beak';
 rod([-6.56+head+.227,-1,5.61],[-6.56+head+(robin?.48:.605),-1.05,5.60],.085,
     id===2?0xd36047:robin?0x49352c:0x88939b,bill);
 joint='Root';
 plume(-.29,-.24,-.055,robin?.235:.38,.145,robin?.18:.21,robin?0x77503b:ink);
 if(!robin){
  plume(-.40,-.37,-.107,.165,.028,.037,baltimore?0xfff4df:chest);
  if(baltimore)plume(-.32,-.38,-.012,.163,.025,.036,0xfff4df);
 }
 layer=saved;
}
for(let species=0;species<3;species++)clockBird(species);
function worker(x,y,z,i,seated=false){
 const base=layer,parade=base==='core';
 const role=parade?'Worker'+i:base;
 layer=role;
 const woman=i===1||i===3||i===4;
 const coat=[0x344d69,0x316768,0x885134,0x68485d,0x356454][i];
 // Move the hips and upper body together. The seated keeper extends both legs.
 const floor=z;
 if(seated)z-=.43;
 for(const s of [-1,1]){
  if(parade)joint=s<0?'HipL':'HipR';
  const foot=y-(seated ? .56 : .06);
  oval(x+s*.18,foot,floor+.15,.17,.24,.15,dark);
  rod([x+s*.18,foot,floor+.15],[x+s*.18,y,z+.6],.105,dark);
  if(parade)joint=s<0?'ArmL':'ArmR';
  rod([x+s*.27,y,z+.95],[x+s*.43,y-.17,z+.67],.112,coat);
  oval(x+s*.43,y-.2,z+.61,.103,.113,.119,0xefad79);
 }
 joint='Root';
 oval(x,y,z+.78,.38,.29,.49,coat);
 box(x,y-.27,z+.6,.65,.08,.1,dark);
 oval(x,y,z+1.2,.305,.29,.3,0xe8ab77);
 if(woman){
  const hair=i===1?0xebbb5e:i===3?0xc9c1ad:0x8f4523;
  rod([x,y,z+.25],[x,y,z+1.13],.47,coat,cone);
  oval(x,y-.26,z+.51,.285,.114,.265,cream);
  oval(x,y+.087,z+1.19,.335,.263,.298,hair);
  for(const sign of [-1,1]){
   for(let j=0;j<5;j++)oval(x+sign*(.26+j*.013),y-.11-j*.05,z+1.32-j*.127,
    .088,.086,.116,hair,rough);
   oval(x+sign*.32,y-.34,z+.773,.09,.07,.053,0xb23018);
  }
 }else oval(x,y-.2,z+1.03,.26,.19,.31,i===2?0x9e4d25:0xe8dcca);
 oval(x,y-.31,z+1.19,.102,.11,.095,0xdb8655);
 for(const s of [-1,1])oval(x+s*.115,y-.27,z+1.27,.033,.036,.04,0x231a16);
 if(parade)layer='Hat'+i;
 rod([x,y,z+1.38],[x-.14,y,z+2.39],.36,i===4?0x33493f:0xb82211,cone);
 layer=parade?'Tool'+i:base;
 const a=x+.49,b=y-.32;
 if(i===0&&!seated){rod([a,b,z+.25],[a,b,z+1.51],.045,wood);oval(a,b,z+1.59,.17,.08,.24,wood)}
 if(i===1){rod([a,b,z+.54],[a,b,z+1],.2,cream);for(let h of [.52,1])rod([a,b,z+h],[a,b,z+h+.06],.25,bark)}
 if(i===2){rod([a,b,z+.6],[a,b,z+1.15],.06,bark);box(a,b,z+1.16,.53,.22,.29,wood)}
 if(i===3){
  const saved=layer;
  layer=parade?'Lantern':'TrailLantern';
  box(a,b,z+.61,.25,.21,.35,0xffc651);
  for(let h of [.4,.83])box(a,b,z+h,.4,.34,.07,dark);
  for(let dx of [-.164,.164])for(let dy of [-.13,.13])
   box(a+dx,b+dy,z+.61,.044,.04,.4,dark);
  layer=saved;
 }
 layer=base;
}
layout.marks.forEach(([x,y],i)=>{
 box(x,-.12,1.28,2.2,.12,2.46,green);worker(x,y,.125,i);
 const t=x-1.32;
 box(t,-.38,1.14,.72,.5,1.85,bark);
 for(let h of [.6,1.15,1.7]){box(t,-.69,h,.9,.58,.08,wood);oval(t,-.62,h+.17,.17,.13,.17,h===.6?cream:0x547d93)}
});
// One small, sheltered entrance per household. The cap bends at the lintel.
for(const [i,[x,y,w,d,h,angle,kind]] of layout.houses.entries()){
 layer='home'+i;
 const rad=angle*Math.PI/180,c=Math.cos(rad),s=Math.sin(rad);
 const q=new T.Quaternion().setFromAxisAngle(vec(0,0,1),rad);
 function part(g,u,v,z,W,D,H,col){item(g,vec(x+u*c-v*s,y+u*s+v*c,z),[W,H,D],col,q)}
 part(turf,0,.12,0,w/1.702,d/1.702,h/.851,kind==='hearth'?0x596540:kind==='loft'?0x718150:0x64773c);
 part(cube,0,-.99,1.025,2.18,.65,2.05,bark);
 part(cube,-.34,-1.36,.995,1.2,.11,1.9,green);
 part(ball,.054,-1.46,.83,.083,.073,.076,0xe1a149);
 part(cube,.65,-1.35,1.28,.48,.1,.48,gold);
 // Recessed crossbars and two dark hinges give the little windows a readable scale.
 part(cube,.65,-1.412,1.28,.035,.037,.52,dark);
 part(cube,.65,-1.415,1.28,.52,.04,.035,dark);
 for(const z of [.38,1.52])part(cube,-.8,-1.43,z,.26,.042,.075,0x443128);
 part(cube,.65,-1.4,.99,.68,.21,.072,wood);
 part(cube,0,-1.1,2.08,2.42,.9,.14,dark);
 part(cube,-.31,-1.5,.029,1.34,.54,.098,wood);
 part(pole,.77,.14,1.94,.17,.17,1.02,bark);
 layer='cap'+i;
 part(turf,0,.12,.05,w/1.66,d/1.66,h/.83,snow);
 part(rock,0,-1.12,2.18,1.52,.62,.21,snow);
 layer='ice'+i;
 for(const u of [-1.08,.86,1.06])
  rod([x+u*c+1.55*s,y+u*s-1.55*c,2.16],[x+u*c+1.55*s,y+u*s-1.55*c,1.81-.17*u],.07,ice,cone);
}
// One physical doorway at the surface, with the occupied rooms underneath.
// Local x runs along the section. +Y runs into the bank. Z=0 is the plank floor.
function household(){
 layer='burrow';
 const floor=-4.35, earth=0x513728, honey=0xe6a95f, plaster=0xffd78e, soot=0x30221f;
 const at=(u,v,z)=>[hx+u,hy+v,floor+z];
 const block=(x,y,z,...p)=>box(...at(x,y,z),...p);
 const round=(x,y,z,...p)=>oval(...at(x,y,z),...p);
 const beam=(a,b,...p)=>rod(at(...a),at(...b),...p);

 // Exposed bank and the grain of the soil, with roots crossing the lintel.
 block(5.5,.27,-3.65,27,4.16,6.85,earth);
 for(const x of [-4.28,15.2])block(x,.27,1.61,6.25,4.16,3.68,earth);
 block(5.5,.27,3.32,13.3,4.16,.25,bark);
 block(5.5,-1.842,3.9,27,.018,.87,0x61432e);
 for(let i=0;i<14;i++){
  const x=-3+1.23*i;
  const end=[x+.49,-1.94,3.36-.17*Math.sin(i*5)];
  beam([x,-1.94,4.22],end,.045+i%3*.013,dark,oct);
  beam([x+.27,-1.94,3.78],[x+.05,-1.96,3.47],.029,wood,cone);
 }
 for(const [x,z,dx,dz,r] of [
  [11.9,4.1,9.5,3.8,.21],[9.5,3.8,8.6,3.34,.12],[9.5,3.8,7.1,3.98,.084],
  [-1,4.16,1.83,3.65,.16],[1.83,3.65,2.85,3.27,.083],[-1,4.16,-1.73,2.8,.12],
  [12.45,3.87,12.55,1.7,.17],[12.55,1.7,13.2,.9,.084],[12.55,1.7,12.7,-.55,.056]
 ])beam([x,-1.98,z],[dx,-1.98,dz],r,dark,oct);

 // Timber shell, plank floor, recessed sleeping nook.
 block(5.45,2.07,1.59,13.25,.24,3.26,plaster);
 block(10.39,1.93,1.45,3.15,.14,2.92,0xb67248);
 block(5.45,.15,-.12,13.25,3.99,.24,wood);
 for(let i=0;i<12;i++)
  block(-.62+i*1.1,.15,.016,1.085,3.98,.03,i%2?honey:0xd89c5b);
 for(const x of [-1.1,2.65,8.81,11.98]){
  block(x,-1.65,1.63,.17,.22,3.25,bark);
  block(x,1.87,1.63,.17,.17,3.25,wood);
 }
 block(5.43,-1.64,3.18,13.35,.25,.15,wood);
 block(5.43,1.86,3.03,13.35,.24,.23,bark);
 for(const x of [-1.06,11.98])
  block(x,.15,1.58,.19,3.74,3.18,wood);

 // The entrance ladder terminates in a mudroom with two pairs of boots.
 for(const y of [-1.35,-.34])
  beam([-.6,y,4.28],[.47,y,.06],.073,bark,oct);
 for(let i=1;i<=11;i++)
  block(.47-i*.088,-.84,i*.35,.38,1.16,.088,wood);
 block(1.62,.68,.44,1.59,.88,.12,bark);
 for(const x of [1,2.2])block(x,.68,.24,.13,.62,.42,bark);
 for(let i=0;i<4;i++){
  const x=.98+i*.39;
  const c=i<2?0x844633:0x305057;
  round(x,.13,.18,.16,.26,.13,c);
  block(x,.25,.29,.26,.26,.29,c);
 }
 block(1.26,1.75,1.74,2.35,.16,.15,wood);
 for(const x of [.64,1.84]){
  beam([x,1.57,1.75],[x,1.34,1.75],.056,dark);
  round(x,1.34,1.51,.32,.12,.31,green,rough);
 }

 // Hearth and mantel. The miniature dial and both hands share the main clock's time.
 block(7.33,1.17,1.51,2.38,1.34,3.03,0xc78658);
 block(7.33,.46,.69,1.61,.15,1.22,soot);
 block(7.33,.26,1.33,2.63,.56,.15,wood);
 block(7.33,.15,.104,2.23,.79,.15,bark);
 for(const x of [6.36,8.3])block(x,.38,.72,.29,.24,1.07,cream);
 for(let i=-1;i<=1;i++){
  const x=7.33+i*.31;
  layer='Flame'+(i+1);
  beam([x,.28,.21],[x+.074,.28,.94-Math.abs(i)*.23],.22,0xea5820,cone);
  beam([x,.18,.23],[x-.04,.18,.69-Math.abs(i)*.17],.136,gold,cone);
 }
 layer='burrow';
 block(7.33,.177,1.439,1.59,.51,.082,green);
 clock('Hearth',...at(7.33,.183,2.14),.60);

 // Two place settings, a runner, shelves of preserves and a low stool.
 for(const z of [1.52,2.24]){
  block(4.25,1.57,z,2.4,.69,.11,bark);
  for(let i=0;i<4;i++){
   const x=3.43+i*.52;
   round(x,1.47,z+.26,.202,.21,.24,[green,0x9a3828,cream,0x668a92][i],rough);
   block(x,1.47,z+.471,.24,.23,.06,wood);
  }
 }
 round(4.7,-.36,.051,1.79,1.19,.033,0xa73e25);
 block(4.51,.1,.86,1.85,1.05,.135,bark);
 block(4.51,.1,.95,.57,1.095,.04,0x9b3621);
 for(const x of [3.9,5.11]){
  for(const y of [-.24,.43])block(x,y,.47,.116,.12,.79,wood);
  round(x,.24,.988,.21,.21,.058,cream);
  beam([x+.13,-.15,.93],[x+.13,-.15,1.153],.09,green);
 }
 block(3.11,.12,.46,.46,.5,.08,wood);
 block(3.11,.12,.23,.19,.19,.4,bark);
 worker(...at(5.85,-.62,.065),4);
 worker(...at(3.68,-.97,.064),2);

 // Two adult berths, each 21 by 12 cm. The pillows are at the back.
 for(const x of [9.67,11.1]){
  block(x,.45,.38,1.25,2.2,.67,bark);
  block(x,.45,.75,1.2,2.1,.18,cream);
  block(x,.04,.87,1.22,1.34,.17,x<10?0x317572:0x963623);
  block(x,-.37,.968,1.23,.14,.033,honey);
  round(x,1.13,.94,.46,.31,.155,0xffedc5);
  for(const sign of [-1,1])
   block(x+sign*.57,-.62,.53,.11,.115,1.0,wood);
 }
 block(10.39,-.92,2.72,3.18,.18,.2,bark);
 for(const s of [-1,1])for(let i=0;i<3;i++)
  round(10.39+s*(1.44-i*.118),-.95,1.98+i*.15,.131,.113,.84-i*.13,green);
 // A cellar suggested by the hatch frame and descending ladder.
 block(8.4,-1.26,.086,1.35,1.08,.1,dark);
 block(8.4,-1.84,-.85,1.56,.09,1.75,soot);
 for(const x of [7.94,8.86])block(x,-1.96,-.78,.079,.082,1.82,wood);
 for(let i=0;i<5;i++)block(8.4,-1.98,-.26-i*.33,1.02,.081,.073,honey);
}
household();

// Reserve the outer stops and camera approaches from random trunks and stones.
// A far tree line breaks the horizon behind the outer settlements.
for(const side of [-1,1]){
 for(let i=0;i<58;i++){
  const x=-297+i*10.4,y=side*(192+5*Math.sin(i*13)),h=37+13*Math.cos(i*5);
  layer='woods';
  rod([x,y,-.3],[x+2*Math.cos(i),y,h],1.1+i%4*.37,0x635346,twig);
  layer='leaves';
  oval(x,y,h,10,9,13,0x74805b,rough);
  layer='twigs';
  rod([x,y,h*.32],[x+8,y,h*.75],.81,0x635346,twig);
  rod([x,y,h*.5],[x-7,y,h*.89],.64,0x635346,twig);
 }
}
const lanes=Object.values(layout.trips).map((path,i)=>path.map(([t,x,y,z])=>
 t===100?[t,...layout.cameras[i][0]]:[t,x,y,z]));
function reserved(x,y,r){
 // Clear the travel lanes, including the descent into each landmark.
 for(const path of lanes){
  for(let i=1;i<path.length;i++){
   const [,u,v]=path[i-1],dx=path[i][1]-u,dy=path[i][2]-v;
   const t=Math.max(0,Math.min(1,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)));
   if(Math.hypot(x-u-t*dx,y-v-t*dy)<r+6)return true;
  }
 }
 if(x>=left-r&&x<=right+r&&y>=near-r&&y<=front+4+r)return true;
 return layout.districts.some(([cx,cy],i)=>i%2 && Math.abs(x-cx)<12+r &&
   y>cy-31-r && y<cy-12+r);
}
layer='woods';
for(let i=0;i<180;i++){
 const x=rand()*570-285,y=rand()*376-188,h=55+rand()*160,r=1+rand()*3;
 if(reserved(x,y,r)||Math.hypot(x,y)<43||layout.houses.some(a=>Math.hypot(a[0]-x,a[1]-y)<10))continue;
 rod([x,y,0],[x,y,h],r,bark);
 layer='twigs';
 for(const d of [-1,1]){
  const start=h*(.17+.29*Math.abs(Math.sin(x+d))),span=8+r*2;
  const joint=[x+span*d*.54,y+3*d,start+12];
  rod([x,y,start],[x+span*d,y+6*d,start+22],r*.6,bark,twig);
  rod(joint,[joint[0]+d*9,y-5,start+16],r*.32,bark,twig);
  rod(joint,[joint[0]-d*2,y+5,start+26],r*.25,bark,twig);
  rod([x,y,start+r*.45],[joint[0],joint[1],joint[2]+r*.29],r*.19,snow,twig);
 }
 layer='leaves';
 for(let j=0;j<4;j++)oval(x+rand()*18-9,y+rand()*18-9,h-10+rand()*19,13,15,21,j%2?0x59704b:0x687739,canopy);
 layer="woods";
}
layer='summer';
for(let i=0;i<840;i++){
 const x=rand()*590-295,y=rand()*390-195;
 if(reserved(x,y,4)||Math.abs(x)<16&&Math.abs(y)<18||layout.houses.some(h=>Math.hypot(h[0]-x,h[1]-y)<5))continue;
 const w=1+rand()*3,d=1+rand()*3,h=.3+rand()*2;
 oval(x,y,0,w,d,h,rand()>.5?0x637645:0x9ba35a,rock);
 for(let k=0;k<3;k++){
  layer='drift'+k;
  oval(x,y,0,w*(.8+k*.2),d*(.8+k*.2),h*(.3+k*.42),snow,rock);
 }
 layer='summer';
}
for(const [x,y] of layout.districts)oval(x,y,.01,22,18,.024,0xb6a873);
// First-pass scale landmarks beside the far settlements.
layer='landmarks';
for(let i=0;i<4;i++){
 const [x,y0]=layout.districts[2*i+1],y=y0-16;
 if(i===0){
  // Large resting hare, 7 units from haunch to muzzle. The keeper sits on the near side.
  oval(x-.58,y,1.81,2.94,1.53,1.81,0x76513c);
  oval(x+1.55,y,2.56,1.15,1.08,1.47,bark);
  oval(x+2.02,y,3.49,1.19,1.02,1.04,wood);
  oval(x+2.84,y,3.22,.64,.73,.52,0xc39667);
  oval(x+3.43,y,3.31,.09,.22,.13,dark);
  for(const sign of [-1,1]){
   layer=sign<0?'HareEar':'landmarks';
   const earX=x+1.9+sign*.43;
   oval(earX,y+sign*.29,4.87,.4,.32,1.45,bark);
   oval(earX,y+sign*.29-.14,4.93,.27,.21,1.21,0xb77654);
   layer='landmarks';
   oval(x+2.39,y+sign*.94,3.65,.175,.13,.185,0x231a16);
   oval(x+2.44,y+sign*1.06,3.71,.05,.04,.05,cream);
   oval(x-2.22,y+sign*.94,1.1,1.24,.79,1.1,wood);
   oval(x+1.89,y+sign*.68,.38,1.11,.5,.38,wood);
  }
  worker(x+.22,y-1.7,.04,0,true);
 }else if(i===1){
  // A broken branch and a low chopping stump at the edge of the yard.
  rod([x-2,y,0],[x-2,y,1.35],1.12,bark);
  rod([x-2,y,1.35],[x-2,y,1.4],1.01,wood);
  for(let j=0;j<4;j++)rod([x-4+j*.67,y+1,.27],[x-4+j*.67,y+4,.27],.27,wood,oct);
  rod([x-8,y+33,3.5],[x-127,y+35,3.5],3.5,bark);
  rod([x-7.9,y+33,3.5],[x-7.8,y+33,3.5],3,wood);
  rod([x-31,y+34,4],[x-23,y+46,14],1.64,bark,cone);
  worker(x,y,.04,2);
 }else if(i===2){
  layer='winter';
  for(let j=0;j<9;j++){
   const tip=[x-6+Math.sin(j*7)*4,y+Math.cos(j*7)*3,3+j*.34];
   rod([x-6,y,0],tip,.13,bark,cone);
   oval(...tip,.21,.22,.24,0xb63337,rock);
  }
  layer='summer';
  for(let j=0;j<6;j++){
   const a=j*1.047,r=4+j*.45;
   rod([x-6,y,0],[x-6+Math.cos(a)*r,y+Math.sin(a)*r,12-j*.6],.45,0x4c7034,cone);
   for(let k=1;k<7;k++)oval(x-6+Math.cos(a)*r*k/6,y+Math.sin(a)*r*k/6,(12-j*.6)*k/6,1.37,1,.32,0x719442,rough)
  }
  layer='landmarks';worker(x,y,0,1);
 }else{
  // Tall lace-up boots. Keep a human-size sole and give the shaft a deep cuff.
  for(const a of [x-1.6,x+.6]){
   oval(a,y,.58,.72,1.78,.58,bark);
   oval(a,y,.16,.78,1.79,.16,dark);
   rod([a,y+.67,.4],[a,y+.67,4.4],.77,bark);
   rod([a,y+.67,4.16],[a,y+.67,4.5],.88,wood);
   rod([a,y+.67,4.5],[a,y+.67,4.53],.72,dark);
   for(let j=0;j<6;j++){
    const h=1+j*.48;
    for(const sign of [-1,1]){
     oval(a+sign*.41,y-.03,h,.105,.08,.105,gold);
     rod([a+sign*.41,y-.09,h],[a-sign*.41,y-.11,h+.46],.04,cream,oct);
    }
   }
  }
  rod([x+.6,y-.12,1],[x+.64,y-1.9,.12],.036,cream,oct);
  layer='Mouse';
  oval(x+.23,y-2,.17,.26,.15,.17,0x817062);
  oval(x+.39,y-2,.24,.13,.14,.14,0x8c7965);
  for(const sign of [-1,1])oval(x+.33,y-2+sign*.105,.34,.067,.033,.09,0xb68465);
  rod([x+.1,y-2,.14],[x-.53,y-2.1,.04],.029,0xb68465,oct);
  layer='landmarks';
  worker(x+2.07,y-.28,.04,3);
 }
}
// Snow on the upper arc, clear of the minute hand and the bird.
layer='winter';
for(let i=-12;i<=12;i++){
 const a=i*.064;
 oval(cx+1.15*r*Math.sin(a),cy-.23,cz+1.15*r*Math.cos(a),.64,.58,.27+.11*Math.cos(i),snow,rock);
}
for(let k=0;k<3;k++){
 layer='drift'+k;
 for(const side of [-1,1]){
  oval(side*10,-1.7,0,3+k,2+k*.6,.55+k*.6,snow,rock);
  layer='bank'+k;
  oval(hx+side*2.4,hy-1,0,1.46,.69,.26+.34*k,snow,rock);
  layer='drift'+k;
 }
}
const [ax,ay]=layout.districts[1];
for(let j=0;j<16;j++){
 layer='prints';
 oval(ax+3+j*.42,ay-17.2+(j%2)*.29,.045,.18,.09,.019,0x8796a4,rock);
 layer='frontPrints';
 oval(hx-.63+(j%2)*.16,front-.24-j*.27,.002,.061,.1,.019,0x8796a4,rock);
}
layer='cap0';
for(let i=0;i<17;i++)oval(hx-3+i*1.06,front+.4,.018,.95,.56,.12+.046*Math.cos(i),snow,rock);
layer='breath';
for(let j=0;j<4;j++)oval(ax+3.64+.15*j,ay-16,3.33+j*.095,.09+j*.022,.12,.09,shade,rock);
// Repeated vertical cells let each band descend one cell before wrapping.
for(let k=0;k<3;k++){
 for(const [x,y,z] of [layout.eye,layout.burrow.door[0],...layout.cameras.map(c=>c[0])]){
  const close=x===layout.burrow.door[0][0];
  layer=(close?'doorFlakes':'flakes')+k;
  for(let i=0;i<(close?9:48);i++){
   const dx=(rand()-.5)*(close?6:26),dy=(close?1:4)+rand()*(close?2:14);
   if(x===0&&Math.abs(dx)<6.7)continue;
   const base=rand()*6,size=(.021+rand()*.031)*(close?.36:1);
   for(let j=0;j<(close?2:5);j++)oval(x+dx,y+dy,base+j*6,size,size,size,snow,canopy);
  }
 }
}
return batches;
}
