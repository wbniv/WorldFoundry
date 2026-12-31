// Card-size concept sheets. All examples use the shared release swatch palette.
import {writeFileSync} from 'node:fs';
const I='#f2ede6',G='#ffd598',M='#83edc4',B='#8edcff',R='#ff765c',P='#c7afff',D='#77909d',K='#10202a',N='none';
const colors=['#173f50','#343359','#4c3021','#133f3d','#101e31','#3a3153','#211b20','#225556','#191929','#173e50'];
let svg,group,number;
const push=s=>svg.push(s);
const times=(n,fn)=>Array.from({length:n},(_,i)=>fn(i));
const box=(x,y,w,h,f=K,s=N,r=12,b=4)=>push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${s}" stroke-width="${b}"/>`);
const dot=(x,y,r,c,s=N,b=4)=>push(`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${s}" stroke-width="${b}"/>`);
const txt=(x,y,t,c=I,z=32)=>push(`<text x="${x}" y="${y}" font-size="${z}" fill="${c}">${t}</text>`);
const path=(d,c=I,w=5,f=N,dash='none')=>push(`<path d="${d}" stroke="${c}" stroke-width="${w}" fill="${f}" stroke-dasharray="${dash}"/>`);
const line=(x,y,u,v,c=I,w=5,dash)=>path(`M${x} ${y}L${u} ${v}`,c,w,N,dash);
function at(x,y,s,fn,rot=0){push(`<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})">`);fn();push('</g>')}
function arrow(x,y,u,v,c=G){line(x,y,u,v,c,6);at(u,v,1,()=>path('M-18 -11L0 0 -18 11',c,6),Math.atan2(v-y,u-x)*180/Math.PI)}
function tag(x,y,t,c=I,w=170){box(x-w/2,y-31,w,62,K,c,14,3);txt(x,y+11,t,c,30)}
function card(name,fn){
  const id=group+'-'+String(++number).padStart(2,'0');
  svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="780" height="400" viewBox="0 0 780 400" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-weight="bold" stroke-linejoin="round" stroke-linecap="round"><title>${name}</title>`];
  box(0,0,780,400,colors[(number-1)%colors.length],N,0);
  fn();push('</svg>');
  writeFileSync(new URL(id+'.svg',import.meta.url),svg.join('\n')+'\n');
}
function grid(x,y,w,h,n,m,c=D){
  times(n+1,i=>line(x+i*w/n,y,x+i*w/n,y+h,c,2));
  times(m+1,i=>line(x,y+i*h/m,x+w,y+i*h/m,c,2));
}
function aim(x,y,r,c=G){
  for(const dx of [-1,1])for(const dy of [-1,1])path(`M${x+dx*r} ${y+dy*r*.55}V${y+dy*r}H${x+dx*r*.55}`,c,6);
}
function sun(x,y,s){
  at(x,y,s,()=>{
    box(-160,-90,320,180,'#1c526d',N,2);dot(83,-38,29,G);
    path('M-160 90V35L-54 -58 22 15 67 -11 160 49V90Z',N,0,M);
    path('M-160 90V69L-7 -13 160 80V90Z',N,0,K);
  });
}
function robot(x,y,s=1,c=R){
  at(x,y,s,()=>{
    line(0,-65,0,-100,G,8);dot(0,-101,10,B);
    for(const side of [-1,1]){box(side*28-19,55,38,29,K,D,7);box(side*59-12,1,24,45,G)}
    box(-48,-8,96,73,c,K,16);box(-65,-78,130,79,c,K,18);
    box(-53,-62,106,48,K,N,10);for(const side of [-1,1])box(side*24-7,-52,14,28,B,N,7);
  });
}
function glass(x,y,r){line(x+r*.7,y+r*.7,x+r*1.35,y+r*1.35,G,19);dot(x,y,r,K,G,9)}
function tick(x,y,c=M){path(`M${x-22} ${y}l14 14 32 -34`,c,9)}
function tile(x,y,s=1){
  at(x,y,s,()=>{sun(0,0,.65);grid(-104,-58.5,208,117,8,5,K);box(-104,-58.5,208,117,N,I,2,3)});
}
const res='800 × 450';
group='resolution';number=0;
card('Pixel sunset',()=>{
  times(20,j=>times(39,i=>{
    const d=Math.hypot(i-29,j-6), hill=12+Math.sin(i*.35)*2;
    let c=j<5?'#343359':j<9?'#51454e':'#c28347';
    if(d<4)c=G;if(j>=hill)c='#22625e';if(j>14+Math.cos(i*.45)*2)c=K;
    box(i*20,j*20,20,20,c,N,0);
  }));
  txt(209,187,'AUTO',I,87);txt(210,341,res,M,57);
});
card('Focus on the scene',()=>{
  sun(390,200,1.78);aim(390,200,130,I);
  tag(390,200,'AUTO',G,171);tag(390,338,res,M,230);
});
card('Resolution dial',()=>{
  dot(390,226,145,K,D,6);
  times(19,i=>at(390,226,1,()=>line(0,-135,0,i%3?-121:-108,i===9?G:D,6),i*15-135));
  path('M390 109L376 145H404Z',G,2,G);
  txt(390,227,'AUTO',G,57);txt(390,283,res,I,33);
  for(const i of [-1,1])times(3,j=>box(390+i*230-18,251-j*44,36,29,j===1?G:D,N,5));
});
card('Scene dimensions',()=>{
  sun(355,221,1.46);
  path('M122 66V44H589V66M615 90H638V353H615',I,4);
  tag(355,51,'800',B,104);tag(660,222,'450',B,102);
  tag(355,297,'AUTO',G);
});
card('A pixel under glass',()=>{
  sun(282,190,1.28);aim(386,141,43);
  path('M429 98L518 70M429 185L516 244',G,3);
  glass(570,150,105);
  times(5,j=>times(5,i=>box(499+i*29,79+j*29,27,27,Math.hypot(i-1,j-2)<2.1?G:B,N,3)));
  tag(301,339,'Auto · '+res,M,353);
});
card('Auto switch',()=>{
  box(212,66,356,159,K,M,81,7);dot(485,145,62,M);tick(485,144,K);
  txt(330,163,'Auto',I,48);txt(390,324,res,M,68);
});
card('Signal badge',()=>{
  box(97,65,586,270,K,G,37,8);
  txt(386,222,'AUTO',G,126);
  line(149,247,631,247,G,3);txt(390,308,res,I,48);
});
card('Framing guides',()=>{
  grid(64,47,652,306,16,9,'#338576');
  path('M65 118V47H146M634 47H716V118M716 283V353H634M146 353H65V283',I,8);
  robot(246,208,1.26);tag(510,151,'AUTO',M,169);
  txt(508,264,res,I,49);
});
card('Pixel type',()=>{
  const map=['01110 10001 11111 01110','10001 10001 00100 10001','11111 10001 00100 10001','10001 10001 00100 10001','10001 01110 00100 01110'];
  map.forEach((row,j)=>[...row].forEach((v,i)=>{if(v==='1')box(70+i*28,76+j*28,24,24,[B,M,G,R][Math.floor(i/6)],N,4)}));
  txt(390,326,res,I,61);
});
card('Scene to screen',()=>{
  sun(200,176,.79);grid(74,105,252,142,12,7,K);
  arrow(348,176,417,176,G);
  sun(582,176,.87);box(436,90,292,172,N,I,9);path('M582 263V279M528 279H636',I);
  txt(200,312,res,M,36);txt(582,332,'TV output',I,30);
});
function scene(x,y,s=1){
  at(x,y,s,()=>{sun(0,0,1);robot(5,9,.69);box(-160,-90,320,180,N,I,6,4)});
}
function plot(x,y,w,h,values,c){
  path('M'+values.map((v,i)=>[x+w*i/(values.length-1),y+h*(1-v)].join(' ')).join('L'),c,6);
}
function target(x,y,r,c=G){
  dot(x,y,r,N,c,4);for(const v of [-1,1]){
    line(x+v*r*.68,y,x+v*r*1.22,y,c,4);line(x,y+v*r*.68,x,y+v*r*1.22,c,4);
  }
}
group='debug';number=0;
card('Actor under the lens',()=>{
  scene(318,195,1.62);glass(510,172,127);robot(510,187,1.12);tag(202,338,'Ember',G,188);
});
card('Live position',()=>{
  robot(192,212,1.48);aim(192,210,147,M);
  line(288,208,409,208,M,4,'8 8');dot(290,208,9,M);
  box(418,65,300,277,K,M);txt(568,121,'Position',M,36);
  ['X     1.25','Y     0.00','Z     2.50'].forEach((v,i)=>txt(568,180+i*52,v,I,33));
});
card('Watch a moving actor',()=>{
  path('M62 292H716M62 116V292',D,4);
  const pts=[0,.12,.29,.53,.82,.95,.95,.82,.49,.17,.02,.26,.58];
  plot(66,125,646,160,pts,M);line(389,64,389,321,G,3,'9 8');dot(389,133,13,G);
  robot(389,83,.48);txt(107,83,'Y',I,30);txt(629,344,'Frames',I,29);
});
card('Inspect a paused frame',()=>{
  scene(390,173,1.53);aim(398,186,103,G);box(168,53,82,48,K,N);
  for(const x of [191,213])box(x,62,12,29,G,N,2);
  line(135,352,644,352,D,6);line(135,352,395,352,M,6);dot(395,352,13,G);
});
card('Follow the selection',()=>{
  box(45,59,257,282,K,B);txt(170,116,'Scene',B);
  for(const [i,t] of ['Camera','Ember','Light'].entries()){
    if(i===1)box(63,192,221,56,M);
    txt(173,172+i*58,t,i===1?K:I,27);
  }
  arrow(295,220,395,220,M);robot(556,220,1.36);aim(556,213,141,M);
});
card('Debug bridge',()=>{
  scene(540,174,1.16);path('M540 280V316M461 316H619',I,7);
  box(52,138,228,155,K,B);path('M32 297H300L275 320H57Z',B,3,B);
  txt(166,193,'Watch',B);txt(166,256,'X = 12',I,34);
  path('M244 103V66H337L326 55M337 66L326 77',G,5);
  path('M326 300V353H205L216 342M205 353L216 364',M,5);
});
card('Two views of one actor',()=>{
  scene(204,183,.98);aim(210,190,77,M);
  grid(427,86,295,195,10,7,D);target(575,182,46,M);dot(575,182,10,M);
  txt(204,342,'Game',I);txt(574,342,'Top view',M);
});
card('Watch a mailbox',()=>{
  tag(192,102,'Mailbox 7',B,238);tag(192,237,'0  →  1',I,192);
  arrow(302,236,442,236,M);box(484,62,200,269,K,I,4);
  path('M484 62L598 102V361L484 331Z',G,5,'#4c3021');dot(570,221,10,G);
  path('M622 198l14 16 28 -40',M,7);
});
card('Frame by frame',()=>{
  for(const [i,v] of [0,1,2].entries()){
    const x=154+236*i;
    box(x-106,59,212,245,K,i===1?G:D);robot(x,218-(i===1?65:0),.75);
    txt(x,352,'0'+(41+i),i===1?G:I);
  }
});
card('Locate in the world',()=>{
  grid(55,51,670,298,14,7,'#225556');
  path('M101 295L213 211 355 240 452 133 643 119',M,6,N,'13 11');
  for(const [x,y] of [[101,295],[213,211],[355,240],[452,133]])dot(x,y,9,G);
  aim(641,120,69,G);robot(641,126,.58);tag(193,103,'Ember',I);
});
// VTR-style transport for the debug bridge's resume, pause and step commands.
function transport(x,y,active=1,s=1){
  at(x,y,s,()=>times(3,i=>{
    const u=(i-1)*114,c=i===active?K:I;
    box(u-50,-36,100,72,i===active?M:K,i===active?M:D,13,3);
    if(i===1){
      for(const dx of [-15,5])box(u+dx,-17,10,34,c,N,2);
    }else{
      const left=u-(i?21:12);
      path('M'+left+' -18l28 18 -28 18Z',c,3,c);
      if(i===2)line(u+17,-18,u+17,18,c,7);
    }
  }));
}
card('Watch the jump',()=>{
  grid(52,70,676,226,12,4,K);
  path('M55 294Q355 -94 655 294',M,7);
  line(355,105,355,294,G,4,'6 9');
  dot(355,100,11,G);robot(355,62,.41);
  tag(546,82,'Z = 2.50',G,188);
  transport(390,343,1,.93);
});
card('Three live variables',()=>{
  const values=[[0,.15,.28,.41,.51,.66,.82,.99],[.46,.72,.8,.66,.39,.23,.28,.45],[0,.32,.63,.87,1,.87,.63,.32]];
  times(3,i=>{
    const y=83+117*i,c=[B,M,G][i];
    box(45,y-47,690,94,K);
    txt(121,y+12,'XYZ'[i],c,44);
    plot(208,y-25,292,50,values[i],c);
    dot(500,y+25-50*values[i][7],8,c);
    txt(628,y+13,['4.00','1.25','0.80'][i],I,39);
  });
});
card('Step across the grid',()=>{
  grid(62,58,656,210,8,3,K);
  for(const [i,x] of [144,308,472].entries()){
    at(x,174,1,()=>{push('<g opacity="'+[.2,.45,1][i]+'">');robot(0,0,.84);push('</g>')});
  }
  arrow(546,170,636,170,M);
  tag(180,335,'X = 5.00',I,215);
  transport(537,335,2);
});
card('Position probe',()=>{
  grid(55,43,670,307,12,6,K);
  path('M55 350L487 350V125H55',G,4,N,'9 10');
  path('M100 297C261 300 313 125 487 125',M,7);
  target(487,125,55);dot(487,125,12,I);
  robot(633,135,.88);tag(157,125,'Y = 4',G,152);tag(487,336,'X = 8',G,152);
});
card('Single frame advance',()=>{
  for(const i of [0,1]){
    const x=195+390*i;
    box(x-144,40,288,226,K,i?M:D);
    txt(x,88,'Frame '+(41+i),i?M:I,31);
    line(x-108,144,x+108,144,D,4);
    dot(x+(i?48:-48),144,16,i?M:B);
    txt(x,227,i?'X = 1.50':'X = 1.25',I,36);
  }
  arrow(357,143,422,143,G);transport(390,333,2,1.12);
});
card('Paused on the trail',()=>{
  scene(226,158,1.13);aim(231,168,91,G);
  box(446,56,283,203,K,D);
  txt(587,115,'Z = 1.75',M,36);
  plot(479,151,218,73,[0,.08,.3,.62,.88,1,.92,.7],M);
  dot(697,173,10,G);
  transport(227,330);tag(586,330,'Paused',G,205);
});
card('Track two axes',()=>{
  txt(196,75,'Position',I,40);
  for(const [i,c] of [B,M].entries()){
    const x=456+i*161;
    dot(x,63,11,c);txt(x+43,75,'XY'[i],c,34);
  }
  grid(70,117,640,173,10,4,K);
  plot(70,117,640,173,[0,.06,.14,.26,.41,.61,.76,.83,.91,.97,1],B);
  plot(70,117,640,173,[.88,.97,.9,.62,.22,.11,.23,.51,.71,.74,.65],M);
  line(518,107,518,302,G,4,'6 7');
  dot(518,146,11,B);dot(518,202,11,M);
  txt(195,355,'X  4.15',B,36);txt(530,355,'Y  2.55',M,36);
});
card('Watch the landing',()=>{
  path('M60 76Q180 76 290 245Q414 84 538 245Q606 165 704 245',M,6,N,'8 10');
  line(54,247,725,247,D,5);robot(290,175,.84);
  tag(573,82,'Z = 0.00',G,213);
  path('M463 82H418L327 244',G,3);dot(327,244,8,G);
  transport(390,330,1,1.23);
});
card('Frame log',()=>{
  box(56,35,668,330,K,D);
  for(const [i,t] of ['Frame','X','Y','Z'].entries())txt(160+i*157,91,t,B,31);
  box(76,264,628,76,M);
  times(3,i=>{
    [40+i,['1.00','1.25','1.50'][i],'0.00',['2.10','2.40','2.50'][i]].forEach((t,j)=>txt(160+j*157,166+i*74,t,i===2?K:I,35));
  });
});
card('Transport and playhead',()=>{
  box(44,33,692,334,K,D,25);
  txt(163,105,'Frame 42',G,34);
  transport(525,92,2,.97);
  line(78,155,703,155,D,3);
  times(21,i=>line(90+30*i,175,90+30*i,i%5?186:200,D,3));
  plot(90,213,600,105,[0,.04,.13,.31,.85,1,.89,.48,.25,.3,.56],M);
  line(390,178,390,329,G,4);
  dot(390,213,11,G);
  tag(170,231,'Z = 2.50',G,189);
});
group='live-object-changes';number=0;
card('Ember moves as its X position changes in the editor',()=>{
  for(const [i,x] of [186,594].entries()){
    box(x-142,44,284,223,K,i?M:D);
    line(x-113,232,x+113,232,D,4);
    robot(x+(i?51:-51),161,.84);
    tag(x,323,i?'X = 2':'X = 0',i?M:I,166);
  }
  arrow(352,156,428,156,G);
});
group='texture';number=0;
function slot(x,y,t,c,empty=false){
  box(x-126,y-85,252,170,K,c);
  if(empty){path(`M${x-96} ${y-54}h192v108h-192Z`,D,3,N,'10 10');txt(x,y+11,'Free',M)}
  else tile(x,y);
  txt(x,y+136,t,c,31);
}
card('Free the source',()=>{
  slot(192,169,'CPU',I,true);slot(588,169,'GPU',M);arrow(345,169,435,169);
});
card('Upload in three steps',()=>{
  for(const [i,t] of ['CPU','Upload','GPU'].entries()){
    const x=147+i*243;
    txt(x,92,t,I,36);
    tile(x,192,.8);
    if(i<2)arrow(x+90,192,x+152,192);
  }
  tag(147,314,'Released',G,197);
  tag(633,314,'Resident',M,197);
});
card('Graphics chip',()=>{
  times(8,i=>{for(const y of [55,317])box(299+i*25,y,11,28,G,N,2)});
  box(236,77,307,244,K,M,21,7);tile(390,171,1.18);txt(390,287,'GPU',M,34);
  for(const x of [164,615])times(3,j=>box(x-27,116+j*64,54,35,N,D,4));
});
card('Texture atlas',()=>{
  box(65,47,308,307,K,I,8);
  times(3,i=>times(3,j=>{
    const x=79+i*98,y=61+j*98;
    box(x,y,84,84,[B,P,G,M][(i+j)%4],N,6);
    if(j===i)dot(x+42,y+42,25,K);else path(`M${x+12} ${y+64}l29 -45 31 45Z`,K,3,K);
  }));
  tag(567,138,'GPU',M,222);txt(571,230,'CPU copy',I,35);
  txt(570,280,'released',M,37);
});
card('One copy stays',()=>{
  tile(215,135,1.11);tile(215,272,1.11);
  path('M346 136H397V203H470M346 273H397V202',G,5);
  tile(595,202,1.05);tag(595,81,'GPU',M,125);
  path('M109 82L318 188M109 188L318 82',R,8);
});
card('Memory banks',()=>{
  for(let i=0;i<2;i++){
    const y=113+i*172;
    txt(111,y+11,i?'GPU':'CPU',i?M:I);
    box(192,y-59,535,118,K,i?M:D);
    times(7,j=>box(212+j*72,y-37,61,74,i?[B,M,G,B,M,G,B][j]:K,D,5,2));
  }
  tag(460,113,'Free',I,149);
});
card('Texture on a cube',()=>{
  path('M394 44L591 131 394 219 197 131Z',M,5,'#285349');
  path('M197 131L394 219V372L197 281Z',M,5,K);
  path('M591 131L394 219V372L591 281Z',M,5,'#1c526d');
  push('<g transform="matrix(.57 .25 0 .73 295 251)">');tile(0,0,1.51);push('</g>');
  txt(494,270,'GPU',I,35);tag(146,340,'CPU free',M,207);
});
card('After upload',()=>{
  txt(158,89,'CPU',I);txt(622,89,'GPU',M);
  path('M49 130H729M49 272H729',D,3);
  times(5,i=>{const x=87+i*46;box(x,173,33,56,N,D,4);box(480+i*46,173,33,56,[B,M,G,B,M][i],N,4)});
  arrow(335,199,442,199);txt(161,332,'Released',I);txt(607,332,'Resident',M);
});
card('Keep the pixels',()=>{
  tile(389,168,1.64);
  for(const [i,c] of [M,G,B].entries()){
    for(const side of [-1,1])box(383+side*(220+i*52),110+i*50,28,28,c,N,4);
  }
  txt(390,339,'CPU free · GPU ready',I,37);
});
card('Transfer timeline',()=>{
  txt(107,120,'CPU',I);txt(107,261,'GPU',M);
  box(190,82,257,55,G);box(347,222,356,55,M);
  line(448,42,448,313,I,3,'6 9');arrow(361,152,361,210);
  txt(571,122,'Free',I);txt(531,260,'Texture',K,30);
  arrow(182,335,711,335,B);
});
group='resources';number=0;
function bars(x,y,arr,c=M){
  arr.forEach((h,i)=>box(x+i*55,y-h,38,h,i===arr.length-1?R:c,N,5));
}
card('Still open',()=>{
  for(const [i,x] of [302,456,641].entries()){
    const y=91+104*i;
    txt(104,y+10,'0'+(i+1),I,29);dot(196,y,10,G);
    line(196,y,x,y,i===2?R:M,12);
    if(i<2)tick(x+49,y);else{dot(679,y,25,K,R);txt(679,y+11,'!',R,32)}
  }
});
card('Allocation history',()=>{
  grid(83,66,614,228,10,5,'#51454e');
  plot(83,66,614,228,[0,.1,.64,.2,.8,.26,.77,.33,.95,.45,.87,.58],G);
  line(83,294,701,294,D,4);txt(385,360,'Allocated memory',I,35);
});
card('Missing release',()=>{
  txt(223,73,'Allocated',I);txt(557,73,'Released',I);
  times(3,i=>{
    const y=137+i*90;
    box(160,y-24,126,48,[B,P,G][i]);
    line(304,y,482,y,D,4,'7 9');
    if(i===2){dot(559,y,32,K,R);txt(559,y+12,'?',R,35)}else tick(560,y);
  });
});
card('Outstanding handles',()=>{
  times(5,i=>times(3,j=>{const x=167+111*i,y=83+113*j;
    if(i===3&&j===1)return;box(x-35,y-35,70,70,K,D,9,3);tick(x,y,M);
  }));
  glass(500,196,66);txt(500,214,'!',R,55);
});
card('After scene unload',()=>{
  bars(71,271,[84,135,185,154,112],B);
  arrow(367,202,450,202);
  bars(497,271,[8,8,8,81]);
  line(48,279,337,279,I);line(479,279,724,279,I);
  txt(192,342,'Loaded');txt(610,342,'Unloaded');
});
card('Resource ledger',()=>{
  box(112,43,556,313,K,D);txt(243,101,'Objects',I,32);txt(542,101,'Count',I,32);
  line(149,130,629,130,D,3);
  for(const [i,t] of ['Created','Freed','Live'].entries()){
    const y=180+67*i,c=i===2?G:I;txt(239,y,t,c,32);txt(548,y,[12,11,1][i],c,34);
  }
});
card('Trace the owner',()=>{
  tag(390,73,'Scene',I);
  path('M390 104V155H159V195M390 155H621V195M390 155V195',D,5);
  for(const [i,x] of [159,390,621].entries()){
    tag(x,224,['Mesh','Sound','Texture'][i],i===2?R:B,192);
    if(i<2)tick(x,315);else{line(x,256,x,293,R);txt(x,337,'Live',R)}
  }
});
card('Unreleased block',()=>{
  times(4,j=>times(9,i=>box(73+i*72,56+j*70,61,56,i===5&&j===1?R:K,D,5,2)));
  aim(465,154,52,G);path('M465 209V353H325',G,4);txt(212,365,'Still live',G);
});
card('Object lifetime',()=>{
  robot(158,188,1.03);tag(158,333,'Created',M,196);
  line(254,185,530,185,G,6,'11 12');
  aim(622,185,80,I);txt(621,207,'?',R,69);tag(622,333,'Freed?',I,183);
});
card('Watch the baseline',()=>{
  grid(72,58,636,221,9,4,'#225556');
  path('M72 276H153V114H228V276H305V89H392V276H461V98H549V202H694',B,7);
  line(72,276,707,276,I,3,'8 10');dot(694,202,13,R);
  path('M669 204V276M660 204H678M660 276H678',R,4);txt(390,350,'Memory across reloads',I,35);
});
