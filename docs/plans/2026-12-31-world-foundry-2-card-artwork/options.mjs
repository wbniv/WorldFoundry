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
// Compact silhouettes of the three studio actors used in the feature diagrams.
function ringtail(x,y,s){
  at(x,y,s,()=>{
    const tail='M22 49 C140 36 116 -142 -23 -104';
    path(tail,K,31);path(tail,I,29);path(tail,K,29,N,'16 32');
    dot(0,35,44,D);dot(0,40,30,I);
    for(const side of [-1,1]){
      dot(side*50,-44,20,I);dot(side*50,-44,13,K);
      box(side*26-21,63,42,20,D,K,10,3);
    }
    dot(0,-19,57,I);
    for(const side of [-1,1]){
      dot(side*25,-23,25,K);dot(side*25,-23,15,G);
      dot(side*25,-23,10,K);dot(side*25-4,-27,4,I);
      line(side*7,-39,side*39,-53,I,8);
    }
    dot(0,3,17,I);dot(0,2,9,K);
    path('M-11 14 Q0 25 11 14',K,4);
  });
}
function chameleon(x,y,s){
  at(x,y,s,()=>{
    path('M15 44 C110 94 117 -13 76 5 C50 17 71 48 80 28',M,16);
    dot(0,32,40,M);dot(0,43,28,G);
    path('M-49 -32 Q-12 -60 17 -92 L38 -25Z',M,5,M);
    box(-62,-52,117,76,M,N,37);
    for(const side of [-1,1]){
      dot(side*30-4,-38,29,M);dot(side*30-4,-38,21,G);
      dot(side*30,-38,14,K);dot(side*30+3,-43,5,I);
      box(side*23-18,62,36,18,M,N,8);
    }
    path('M-36 -9 Q-8 15 22 -6',K,5);
  });
}
function gnome(x,y,s){
  at(x,y,s,()=>{
    for(const side of [-1,1]){
      box(side*27-22,57,44,24,K,I,11);
      dot(side*52,28,17,M);
    }
    box(-49,-12,98,73,B,N,22);
    path('M-54 -25 Q-55 24 0 55 Q55 24 54 -25Z',I,5,I);
    path('M-59 -22 Q-51 -91 38 -103 Q24 -74 60 -22Z',R,6,R);
    line(-57,-22,57,-22,R,15);dot(38,-103,12,G);
    dot(0,-11,21,G);path('M-19 13 Q0 3 19 13',K,4);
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
  line(54,247,725,247,D,5);ringtail(290,175,.84);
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
card('A chameleon moves as its X position changes in the editor',()=>{
  for(const [i,x] of [186,594].entries()){
    box(x-142,44,284,223,K,i?M:D);
    line(x-113,232,x+113,232,D,4);
    chameleon(x+(i?51:-51),161,.84);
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

// More texture studies. A patterned square represents the same pixels throughout.
function tex(x,y,s=1,ghost=false){
  at(x,y,s,()=>{
    box(-82,-82,164,164,K,ghost?D:I,9,4);
    times(6,j=>times(6,i=>{
      const c=[B,M,G,R,P][Math.floor(Math.abs(i-2.5)+Math.abs(j-2.5))-1];
      box(-75+i*25,-75+j*25,23,23,ghost?K:c,ghost?D:N,2,1);
    }));
  });
}
function chip(x,y,label,c,filled){
  at(x,y,1,()=>{
    times(8,i=>times(4,k=>at(0,0,1,()=>line(-91+26*i,-118,-91+26*i,-137,c,6),90*k)));
    box(-118,-118,236,236,K,c,22);
    if(filled)tex(0,0,1.02);else txt(0,12,'Free',I,39);
    txt(0,191,label,c,35);
  });
}
function emptySlot(x,y,w,h){
  path('M'+(x-w/2)+' '+(y-h/2)+'h'+w+'v'+h+'h-'+w+'Z',D,4,N,'9 10');
}
function faded(a,fn){push('<g opacity="'+a+'">');fn();push('</g>')}
group='texture';number=10;
card('From chip to chip',()=>{
  chip(200,172,'CPU',B,false);chip(580,172,'GPU',M,true);arrow(353,172,428,172,G);
});
card('Release at upload',()=>{
  const labels=['CPU','GPU'];
  for(const i of [0,1]){
    const y=140+143*i;
    txt(110,y+12,labels[i],i?M:I,36);
    times(3,j=>tex(254+j*198,y,.69,i===0?j===2:j===0));
  }
  ['Load','Upload','Draw'].forEach((t,i)=>txt(254+i*198,53,t,i===1?G:I,29));
});
card('Hand off the pixels',()=>{
  tex(168,179,1.22,true);tex(613,179,1.22);
  times(6,i=>times(3,j=>{
    const x=295+i*34,y=120+j*35+(i%2)*16;
    if((i+j)%4!==0)box(x,y,23,23,[B,M,G][(i+j)%3],N,3);
  }));
  arrow(302,260,478,260,G);
  txt(168,352,'CPU',I,34);txt(613,352,'GPU',M,34);
});
card('One texture in use',()=>{
  tex(225,195,1.68);
  txt(559,120,'GPU',M,46);txt(559,169,'In use',I,32);
  line(440,204,684,204,D,3);
  txt(559,266,'CPU',B,46);txt(559,316,'Released',I,32);
});
card('Texture sample',()=>{
  tile(220,175,1.53);box(272,96,72,72,N,G,3,5);
  path('M344 96L499 55M344 168L499 295',G,3);
  box(499,55,240,240,K,G,5);
  times(6,j=>times(6,i=>box(505+i*38,61+j*38,36,36,Math.hypot(i-2.5,j-2.5)<2.4?G:B,N,1)));
  txt(390,356,'GPU texture',I,42);
});
card('The CPU copy ends here',()=>{
  txt(440,66,'Upload complete',G,32);
  line(440,87,440,347,G,4,'8 8');
  for(const i of [0,1]){
    const y=155+i*132;
    txt(102,y+12,i?'GPU':'CPU',i?M:B,34);
    times(7,j=>{
      const x=204+j*78;
      if(i?j>1:j<3)tex(x,y,.39);else emptySlot(x,y,60,60);
    });
  }
});
card('Unpin the source',()=>{
  for(const i of [0,1]){
    const x=194+i*392;
    box(x-128,53,256,230,K,i?M:D);
    if(i)tex(x,173,.99);else emptySlot(x,173,162,162);
    dot(x,54,15,i?M:D,K,5);
    txt(x,349,i?'GPU · kept':'CPU · free',i?M:I,34);
  }
  arrow(347,166,432,166);
});
card('Free space returns',()=>{
  txt(390,65,'CPU memory',I,39);
  for(const i of [0,1]){
    const y=149+i*133;
    txt(111,y+10,i?'After':'Before',i?M:I,30);
    box(199,y-46,523,92,K,D);
    for(const j of [0,1,6,7])box(210+63*j,y-34,57,68,B,N,5);
    if(i)txt(462,y+12,'Free',M,38);
    else times(4,j=>tex(368+j*63,y,.34));
  }
});
card('Pixel to polygon',()=>{
  tex(172,191,1.23);
  arrow(302,190,422,190,G);
  path('M463 283L564 62 707 283Z',I,5,K);
  times(5,j=>times(j+1,i=>box(555+i*34-j*14,127+j*30,28,26,[B,G,M,P][(j+i)%4],N,2)));
  txt(172,352,'Upload',I);txt(589,352,'GPU',M);
});
card('A single resident copy',()=>{
  for(let i=3;i>=1;i--)faded(.15*i,()=>emptySlot(304-i*47,194,228,228));
  tex(351,193,1.4);
  txt(606,196,'1',M,132);txt(606,249,'GPU copy',I,33);
});
card('Memory pulse',()=>{
  grid(70,102,640,216,10,4,K);
  path('M70 313H180V159H390V313H708',B,8);
  path('M70 328H292V175H708',M,8);
  dot(389,313,10,B);dot(292,175,10,M);
  txt(194,68,'CPU',B,37);txt(589,68,'GPU',M,37);
  arrow(381,77,381,140,G);txt(387,375,'Time',I,28);
});
card('Kept for drawing',()=>{
  scene(528,175,1.15);
  tile(161,175,1.03);arrow(284,175,326,175,G);
  txt(158,337,'Texture',B,32);txt(529,337,'GPU draw',M,32);
});
card('Release the staging area',()=>{
  for(const i of [0,1]){
    const y=117+i*167;
    txt(124,y+13,i?'GPU':'CPU',i?M:B,37);
    box(216,y-62,492,124,K,i?M:D);
    if(i)times(4,j=>tex(282+j*120,y,.59));
    else{emptySlot(462,y,430,87);txt(462,y+12,'Released',I,35)}
  }
});
card('Upload complete',()=>{
  for(let i=3;i>=0;i--)at(319+24*i,148+14*i,1,()=>tile(0,0,1.69),-8);
  dot(550,236,60,M,K,9);at(550,236,1.58,()=>tick(0,0,K));
  txt(390,360,'GPU ready · CPU free',I,39);
});
card('Two rows become one',()=>{
  times(2,i=>{
    const x=191+i*395;
    txt(x,82,i?'After':'Upload',i?M:I,37);
    for(const j of [0,1]){
      const y=169+j*116;
      txt(x-78,y+10,j?'GPU':'CPU',j?M:B,29);
      tile(x+62,y,.79);
      if(i&&!j){box(x-28,y-53,180,106,K);emptySlot(x+62,y,164,92);txt(x+62,y+11,'Free',I,28)}
    }
  });
  arrow(357,220,423,220,G);
});
card('Texture in the graphics card',()=>{
  box(67,63,646,236,K,M,20,6);
  times(19,i=>box(116+i*23,301,16,27,G,N,2));
  times(4,i=>{box(109,101+i*45,82,31,D,N,3);line(196,117+i*45,268,117+i*45,M,3)});
  tex(366,180,1.16);txt(584,200,'GPU',M,64);
});
card('End of the CPU lifetime',()=>{
  txt(136,124,'CPU',B,39);txt(136,283,'GPU',M,39);
  line(240,109,513,109,B,12);dot(240,109,14,K,B);dot(513,109,15,B);
  line(400,268,687,268,M,12);dot(400,268,14,K,M);arrow(667,268,714,268,M);
  arrow(400,137,400,236,G);
  txt(612,119,'Free',I,32);tex(552,268,.61);
});
card('Magnify the GPU copy',()=>{
  chip(251,170,'GPU',M,true);
  glass(516,156,117);tex(516,156,.92);
  txt(555,358,'CPU free',I,33);
});
card('Keep the surface',()=>{
  path('M115 230L382 93 670 212 409 348Z',I,5,K);
  push('<g transform="matrix(1.55 -.79 1.70 .70 394 220)">');tex(0,0,1);push('</g>');
  tag(152,74,'GPU',M,152);path('M152 106V158L246 218',M,4);dot(246,218,9,I);
});
card('The last copy',()=>{
  box(56,48,668,304,K,D);
  txt(202,118,'CPU',B,45);txt(579,118,'GPU',M,45);
  txt(203,261,'0',D,128);
  line(390,80,390,320,D,4);
  tex(534,220,.82);txt(660,254,'1',I,82);
  txt(205,312,'copies',I,27);txt(579,323,'copy',I,27);
});

group='resources';number=10;
function lifetime(x,y,end,open=false,c=open?G:M,w=9){
  line(x,y,end,y,c,w);dot(x,y,11,K,c,4);
  if(open)arrow(end-24,y,end+6,y,c);else dot(end,y,11,c);
}
const types=['Mesh','Sound','Texture'];
function tracks(fn){
  types.forEach((name,i)=>{
    const y=85+i*95;
    txt(116,y+10,name,I,29);fn(y,i);
  });
}
function timeAxis(){
  arrow(212,348,715,348,D);txt(117,358,'Time',I,28);
}
function marker(x,t){
  line(x,92,x,352,I,3,'7 10');tag(x,55,t,I,188);
}
card('One line keeps going',()=>{
  tracks((y,i)=>lifetime(220+i*64,y,[472,560,713][i],i===2));
  timeAxis();
});
card('Past scene unload',()=>{
  marker(549,'Unload');
  types.forEach((v,i)=>{
    const y=139+i*86;
    txt(117,y+10,v,I,29);lifetime(219+35*i,y,i===2?713:454+i*60,i===2);
  });
});
card('Three stops and a survivor',()=>{
  times(4,i=>{
    const y=74+i*82;
    txt(98,y+12,'0'+(i+1),I,34);
    lifetime(178+i*79,y,[364,508,695,598][i],i===2);
    if(i!==2)tick(685,y,M);
  });
});
card('Open versus closed',()=>{
  lifetime(81,151,620);lifetime(81,302,705,true);
  txt(205,100,'Released',M,39);txt(205,254,'Still live',G,39);
  tick(688,151,M);
});
card('Overlapping lifetimes',()=>{
  grid(70,55,642,248,12,4,K);
  [[88,301],[170,469],[282,704],[389,560],[502,649]].forEach(([a,b],i)=>lifetime(a,79+50*i,b,i===2));
  arrow(74,345,704,345,I);
});
card('Spot the open handle',()=>{
  tracks((y,i)=>lifetime(223+36*i,y,[416,500,586][i],i===2));
  glass(589,274,75);lifetime(542,274,635,true);
});
card('Where the texture stays',()=>{
  marker(501,'End');
  [[94,340],[144,386],[181,480],[249,706]].forEach(([a,b],i)=>lifetime(a,116+i*67,b,i===3));
  txt(625,269,'Live',G,31);
});
card('Lifetime key',()=>{
  dot(94,73,11,K,B);txt(196,83,'Create',I,27);
  dot(337,73,11,M);txt(420,83,'Free',I,27);
  arrow(534,73,575,73);txt(655,83,'Live',I,27);
  times(3,i=>lifetime(97+i*99,158+i*79,[375,508,697][i],i===2));
});
card('Time since allocation',()=>{
  tracks((y,i)=>{
    box(223,y-24,483,48,K);
    box(223,y-24,[160,275,470][i],48,i===2?G:M,N,7);
    if(i===2)arrow(679,y,729,y,G);
  });
  txt(455,358,'Frames alive',I,32);
});
card('Two scene cycles',()=>{
  for(const i of [0,1]){
    const x=66+i*336;
    box(x,44,308,312,K,D);
    txt(x+154,102,'Scene '+(i+1),I,32);
    lifetime(x+45,160,x+236);lifetime(x+109,224,x+263);
  }
  lifetime(189,298,692,true);
});
card('Resource lanes',()=>{
  tracks((y,i)=>{
    for(const j of [0,1,2]){
      const a=222+j*172;
      lifetime(a,y,a+109+(i===2&&j===2?42:0),i===2&&j===2);
    }
  });
  timeAxis();
});
card('Texture outlives its owner',()=>{
  gnome(134,133,.8);tex(134,297,.43);
  lifetime(249,132,504);lifetime(249,295,707,true);
  txt(381,85,'Actor',M);txt(407,248,'Texture',G);
  line(504,165,504,350,D,3,'6 8');
});
card('Allocation staircase',()=>{
  grid(67,52,638,236,8,4,K);
  path('M68 288H146V217H229V146H312V75H395V146H478V217H560',M,8);
  arrow(560,217,703,217,G);
  txt(617,165,'1 live',G,36);txt(381,356,'Active resources',I,35);
});
card('Created and freed',()=>{
  for(const i of [0,1]){
    const x=174+417*i;
    txt(x,78,i?'Freed':'Created',I,34);
    times(3,j=>{
      const y=143+j*85;
      if(i===1&&j===2)emptySlot(x,y,77,58);else tex(x,y,.36);
    });
  }
  for(const i of [0,1,2])lifetime(260,143+i*85,i===2?512:502,i===2);
});
card('Lifetime brackets',()=>{
  tracks((y,i)=>{
    const x=225+i*49,b=483+i*77,c=i===2?G:M;
    path('M'+(x+18)+' '+(y-24)+'h-18v48h18',c,6);
    line(x,y,b,y,c,6);
    if(i===2)arrow(b,y,715,y,c);
    else path('M'+(b-18)+' '+(y-24)+'h18v48h-18',c,6);
  });timeAxis();
});
card('Live at this frame',()=>{
  marker(462,'Frame 42');
  [[89,314],[168,607],[259,412],[321,711]].forEach(([x,u],i)=>{
    const y=114+i*69;
    lifetime(x,y,u,i===3);
    if(u>462)dot(462,y,14,I,K,4);
  });
  txt(620,78,'2 live',G,31);
});
card('Resource waterfall',()=>{
  times(7,i=>lifetime(67+i*61,60+i*41,i===4?709:264+i*66,i===4));
  txt(387,365,'Load order',I,32);
});
card('Missing partner',()=>{
  for(const i of [0,1,2]){
    const y=85+i*113;
    dot(106,y,29,K,M);path('M91 '+y+'h30m-15 -15v30',M,6);
    lifetime(174,y,i===2?606:573,i===2);
    if(i<2){dot(667,y,29,K,B);line(651,y,683,y,B,6)}
    else txt(667,y+18,'?',G,55);
  }
});
card('After cleanup',()=>{
  tag(184,76,'Loaded',I,211);tag(594,76,'After',I,207);
  times(3,i=>{
    const y=154+i*82;
    times(3,j=>box(93+j*67,y-26,51,51,i===2&&j===2?G:M,N,7));
    times(3,j=>box(504+j*67,y-26,51,51,i===2&&j===2?G:K,D,7,2));
  });
  arrow(332,235,444,235,I);
});
card('One texture still live',()=>{
  for(const i of [0,1,2]){
    const y=91+i*96;
    if(i===2)tex(105,y,.36);
    if(!i)path('M66 117L104 59 144 117ZM66 117L116 94 144 117M104 59L116 94',B,4);
    if(i===1)times(7,j=>{const h=[7,17,32,13,26,15,5][j];line(70+j*12,y-h,70+j*12,y+h,B,6)});
    lifetime(192+i*77,y,[441,559,700][i],i===2);
  }
  txt(586,359,'Still live',G,32);
});

group='touch';number=0;
function stick(x,y,s=1,dx=0,dy=0){
  at(x,y,s,()=>{
    dot(0,0,73,K,M,5);dot(0,0,48,N,D,3);
    dot(dx,dy,30,M,K,3);
  });
}
function buttons(x,y,s=1,active=3){
  at(x,y,s,()=>[...'DBCA'].forEach((v,i)=>{
    const a=i%2?37:-37,b=i>1?37:-37;
    dot(a,b,31,i===active?G:K,G,3);
    txt(a,b+10,v,i===active?K:I,28);
  }));
}
function phone(x=390,y=200,s=1){
  at(x,y,s,()=>{
    box(-330,-164,660,328,K,I,45,6);
    sun(0,0,1.59);robot(0,31,.78);
    box(-307,-111,11,222,D,N,5);
  });
}
function touchPoint(x,y,c=G){
  dot(x,y,45,N,c,3);dot(x,y,30,N,c,4);dot(x,y,15,I,K,3);
}
function finger(x,y,a,s=1){
  at(x,y,s,()=>{
    path('M-23 142L-80 88Q-100 51 -68 51L-23 77V0Q-23 -43 23 -6V40L84 55Q106 60 106 90L95 152Z',K,6,G);
    box(-12,-9,24,32,I,N,10);
  },a);
}
card('Two thumbs on screen',()=>{
  phone();stick(193,250,.99,-12,-17);buttons(585,250);
  finger(178,230,33,.85);finger(624,287,-23,.72);
});
card('Virtual gamepad',()=>{
  stick(200,188,1.54,19,-19);buttons(579,188,1.59);
  txt(200,358,'Move',M,37);txt(579,358,'Actions',G,37);
});
card('Drag to steer',()=>{
  stick(180,222,1.38);arrow(319,213,451,213,I);
  stick(591,222,1.38,26,-30);arrow(635,164,704,85,M);
  finger(178,219,15,.97);finger(629,180,-15,.97);
});
card('Tap settings',()=>{
  phone();stick(199,264,.8);buttons(573,270,.8);
  tag(540,104,'Settings',G,206);
  touchPoint(632,134);finger(633,135,-9,.92);
});
card('Action button close-up',()=>{
  buttons(303,189,2.04);touchPoint(381,265,I);
  finger(382,260,-42,1.12);tag(579,124,'Tap A',G,186);
});
card('Play on a phone',()=>{
  phone();stick(196,255,1.06,18,-17);buttons(578,255,1.06);
  box(491,78,132,48,K);txt(557,110,'Settings',I,24);
});
card('Direction and tap',()=>{
  stick(180,185,1.4,19,-19);arrow(236,121,300,57,M);
  buttons(572,185,1.42);finger(624,236,-20,.92);
  tag(178,342,'Drag',M,165);tag(471,342,'Tap',G,136);
});
card('Reach zones',()=>{
  phone();faded(.46,()=>{dot(208,244,118,K);dot(571,244,118,K)});
  for(const [x,c] of [[208,M],[571,G]])dot(x,244,116,N,c,5);
  stick(208,244,1.03,-18,9);buttons(571,244,1.05);
});
card('Controller overlay',()=>{
  scene(391,190,1.49);stick(144,233,1.23,16,-20);buttons(633,233,1.23);
  line(241,357,541,357,I,8);
});
card('Move and press together',()=>{
  grid(55,53,670,290,14,6,K);
  stick(181,213,1.24,22,-17);buttons(594,213,1.24);
  robot(382,162,.96);arrow(322,285,457,285,M);
  finger(208,191,24,1.11);finger(640,258,-17,.81);
});
