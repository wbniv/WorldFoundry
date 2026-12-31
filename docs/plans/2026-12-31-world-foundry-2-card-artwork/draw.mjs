// Editable vector plates for the release artwork plan. Run with Node.
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {readFileSync,writeFileSync} from 'node:fs';
const ink='#f2ede6', gold='#ffd598', mint='#83edc4', ice='#8edcff', red='#ff765c',
  purple='#c7afff', dim='#77909d', dark='#10202a', none='none';
const palettes={
  geometry:['#173f50','#101e31',ice], controls:['#3a3153','#191929',purple],
  engines:['#133f3d','#0f2028',mint], tools:['#4c3021','#211b20',gold],
  scripts:['#343359','#121e32',purple], languages:['#173e50','#13182e',ice]
};
let group, buf;
const smokeDir=new URL('../../diagnostics/walden-smoke-2026-12-24/',import.meta.url);
const write = s=>buf.push('  '+s);
const seq=n=>Array.from({length:n},(_,i)=>i);
const path=(d,c=ink,w=3,f=none,dash='')=>write(`<path d="${d}" stroke="${c}" stroke-width="${w}" fill="${f}" stroke-dasharray="${dash||'none'}"/>`);
const line=(x,y,u,v,c,w,dash)=>path(`M${x} ${y}L${u} ${v}`,c,w,none,dash);
const rect=(x,y,w,h,f=dark,c=none,r=10,b=2)=>write(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${c}" stroke-width="${b}"/>`);
const circle=(x,y,r,c=ink,s=none,w=3)=>write(`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${s}" stroke-width="${w}"/>`);
const text=(x,y,t,c=ink,z=23,align='middle')=>write(`<text x="${x}" y="${y}" font-size="${z}" text-anchor="${align}" fill="${c}">${t}</text>`);
function tag(x,y,t,c=ink,w=148,z=22){
  rect(x-w/2,y-24,w,48,dark,c,9); text(x,y+8,t,c,z);
}
function layer(x,y,draw,s=1,a=0,opacity=1){
  write(`<g transform="translate(${x} ${y}) scale(${s}) rotate(${a})" opacity="${opacity}">`);
  draw(); write('</g>');
}
function head(u,v,a,c){
  layer(u,v,()=>path('M0 0L-17 -8L-14 0L-17 8Z',c,2,c),1,a);
}
function arrow(x,y,u,v,c=gold,w=4,dash=''){
  line(x,y,u,v,c,w,dash);head(u,v,Math.atan2(v-y,u-x)*180/Math.PI,c);
}
function card(name,title,draw){
  const [a,b,g]=palettes[group];
  buf=[`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 400" width="780" height="400" role="img">
  <title>${title}</title>
  <defs>
    <linearGradient id="sky" x2=".85" y2="1"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>
    <pattern id="graph" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="${g}" opacity=".14"/></pattern>
  </defs>
  <rect width="780" height="400" fill="url(#sky)"/>
  <rect width="780" height="400" fill="url(#graph)"/>
  <g stroke-linejoin="round" stroke-linecap="round" font-family="Space Grotesk,DejaVu Sans,sans-serif" font-weight="bold">`];
  draw();
  write('</g>');
  writeFileSync(new URL(name+'.svg',import.meta.url),buf.join('\n')+'\n</svg>\n');
}
function cube(x,y,s,c,ghost=false){
  layer(x,y,()=>{
    for(const [d,o] of [['M0 -70L81 -34L0 3L-81 -34Z',.52],['M-81 -34L0 3V87L-81 50Z',.24],['M81 -34L0 3V87L81 50Z',.08]]){
      if(!ghost) layer(0,0,()=>path(d,none,0,c),1,0,o);
      path(d,c,3,none,ghost?'9 9':'');
    }
  },s);
}
function robot(x,y,c,s=1){
  layer(x,y,()=>{
    line(0,-38,0,-59,c,6);circle(0,-60,7,c);
    rect(-52,-41,104,74,c,none,19);rect(-41,-27,82,42,dark,none,14);
    for(const a of [-1,1]){rect(20*a-5,-17,10,21,c);rect(25*a-13,37,26,12,c);}
  },s);
}
function cursor(x,y){
  layer(x,y,()=>path('M0 0L14 74L31 55L51 87L67 76L47 46L74 41Z',dark,5,ink));
}
function wave(x,y,c,k=1){
  for(const i of seq(29)){
    let h=5+Math.abs(Math.sin(i*.25*k)*Math.cos(i*.88))*45;
    line(x+i*7,y-h,x+i*7,y+h,c,4);
  }
}
function screen(x,y,w,h,c){
  rect(x-w/2,y-h/2,w,h,dark,c,12,4);
  line(x,y+h/2,x,y+h/2+22,c,6);line(x-w*.23,y+h/2+23,x+w*.23,y+h/2+23,c,5);
}
function mountain(x,y,s,c){
  layer(x,y,()=>{
    circle(52,-49,22,gold);
    path('M-95 16L-21 -66L18 -20L41 -38L95 16Z',c,3,c);
    path('M-52 -31L-21 -66L6 -34L-20 -43Z',ink,2,ink);
  },s);
}
group='geometry';
card('backface-culling','A front-facing triangle is drawn. A reversed triangle is culled.',()=>{
  // The same camera and projected triangle, with the face normal reversed.
  line(390,44,390,356,dim,2,'6 10');
  for(const [x,facing] of [[0,true],[390,false]]) layer(x,0,()=>{
    const c=facing?mint:red;
    text(195,60,facing?'Front face':'Back face',c,31);
    path('M101 196L204 108M101 196L211 278',dim,2,none,'6 7');
    rect(27,177,46,38,gold,none,6);
    path('M74 187L98 175V217L74 205Z',gold,2,gold);
    path('M204 108L211 278L295 203Z',c,4,facing?'#22625e':none,facing?'':'10 8');
    arrow(237,196,facing?121:351,196,c,6);
    circle(237,196,7,ink);
    tag(195,338,facing?'Drawn':'Culled',c,168,27);
  });
});
card('deformed-surfaces','The normal turns with a tilted face.',()=>{
  for(let [x,a] of [[213,0],[574,-32]]){
    layer(x,225,()=>{
      if(a)line(0,0,0,-145,dim,4,'7 9');
      layer(0,0,()=>{
        path('M-148 34L-80 -34H150L76 34Z',ice,4,'#1c526d');
        line(-80,-34,76,34,ice);
        arrow(0,0,0,-150,mint,6);
        path('M22 0V-22H0',gold,3);circle(0,0,7,gold);
      },1,a);
    });
    text(x,363,a?'After deformation':'Original face',ink,24);
  }
});
card('transform-gizmos','Three translation axes and a rotation about the upright axis.',()=>{
  cube(484,204,1.22,dim,true);
  cube(370,205,1.35,ice);
  arrow(370,205,370,44,ice,6);text(395,55,'Z',ice,26);
  arrow(370,205,608,99,mint,6);text(637,103,'Y',mint,26);
  arrow(370,205,607,312,red,6);text(637,326,'X',red,26);
  path('M229 147C49 211 232 316 464 283',gold,6); head(464,283,-9,gold);
  circle(370,205,10,ink,dark);text(154,309,'Rotate',gold,25);
});
card('light-filtering','One light reaches the cottage and the other falls short.',()=>{
  for(const [x,r,c] of [[220,177,gold],[626,95,ice]]){
    layer(x,202,()=>circle(0,0,r,c),1,0,.09);
    circle(x,202,r,none,c,2);
    for(const i of seq(8))layer(x,202,()=>line(26,0,40,0,c,4),1,i*45);
    circle(x,202,15,c);
  }
  rect(345,176,112,116,dark,mint);
  path('M309 188Q319 100 399 100Q477 100 490 188Z',ink,3,red);
  circle(370,146,15,ink);circle(426,128,11,ink);
  rect(382,230,36,62,gold,none,15);
  text(219,302,'In range',gold);text(624,342,'Excluded',ice);
});
card('mipmapping','A checkerboard texture sampled from successively smaller levels.',()=>{
  for(const [j,n] of [8,4,2,1].entries()){
    const x=[158,405,580,700][j],w=240/2**j;
    for(const i of seq(n*n))rect(x-w/2+i%n*30,193-w/2+Math.floor(i/n)*30,30,30,n===1?dim:(i+Math.floor(i/n))%2?ice:dark,none,0);
    rect(x-w/2,193-w/2,w,w,none,ice,1);
    text(x,355,'Level '+j,ink,20);
  }
  for(const [a,b] of [[288,338],[476,539],[621,675]])arrow(a,193,b,193,gold);
});
card('ambient-light-from-blender','Ambient light fills the dark side of a sphere under the same key light.',()=>{
  for(const [x,on] of [[195,false],[585,true]]) layer(x,0,()=>{
    const id=on?'fill':'direct';
    write(`<defs><radialGradient id="${id}" cx="28%" cy="24%" r="74%">
      <stop stop-color="${ink}"/><stop offset=".33" stop-color="${gold}"/>
      <stop offset=".63" stop-color="${on?purple:'#c28347'}"/>
      <stop offset=".83" stop-color="${on?'#1c526d':dark}"/>
      <stop offset="1" stop-color="${on?'#285349':dark}"/></radialGradient></defs>`);
    text(0,54,on?'Ambient on':'Ambient off',on?ice:ink,31);
    write(`<ellipse cx="22" cy="322" rx="134" ry="19" fill="${dark}"/>`);
    circle(0,198,116,'url(#'+id+')',on?ice:dim,2);
    if(on) for(const a of [-35,0,35,70]){
      layer(0,198,()=>arrow(175,0,131,0,ice,4),1,a);
    }
  });
  line(390,36,390,364,dim,2,'6 10');
});
card('key-lighting','Parallel light rays brighten the facing side of a cube.',()=>{
  text(163,76,'Key light',gold,32);
  for(let i=0;i<3;i++) arrow(62+i*56,114,277,264-i*39,gold,5);
  const top='M460 68L620 141L460 214L300 141Z';
  path(top,gold,3,gold);
  path('M300 141L460 214V359L300 286Z',gold,3,'#c28347');
  path('M620 141L460 214V359L620 286Z',ice,3,dark);
  path('M545 258H672V229',ice,3);
  text(670,211,'Shade',ice,27);
});
card('calculated-shadows','A sphere blocks rays from a point light before they reach the floor.',()=>{
  const x=166, y=68;
  path('M166 68L385 304H692Z',none,0,dark);
  rect(55,304,670,21,ice,none,3);
  rect(385,304,307,21,dark,none,2);
  for(const end of [82,222,385,692]) line(x,y,end,302,gold,3,end===385||end===692?'8 7':'');
  circle(x,y,18,gold);
  for(let i=0;i<10;i++) layer(x,y,()=>line(28,0,38,0,gold,4),1,36*i);
  text(231,77,'Lamp',gold,27,'start');
  circle(339,191,40,mint,ink,3);
  path('M306 214Q356 219 360 157Q394 184 367 218Q337 246 306 214',none,0,'#338576');
  path('M386 190H490',mint,3);
  text(508,198,'Blocker',mint,27,'start');
  text(540,367,'Shadow',ink,29);
});
card('frame-stepping','The debugger pauses playback and advances the scene by one frame.',()=>{
  rect(54,54,672,292,dark,ice,16,3);
  text(96,115,'PAUSED',gold,28,'start');
  text(681,115,'FRAME 042',ice,28,'end');
  line(98,171,682,171,dim,4);
  for(let i=0;i<25;i++){
    const x=102+i*24;
    line(x,160,x,i%4?180:190,dim,3);
  }
  line(390,146,390,202,gold,5);
  path('M379 141H401L390 156Z',gold,3,gold);
  for(const x of [170,390,610])rect(x-84,224,168,87,x===610?mint:dark,x===610?mint:dim,10,3);
  path('M155 244L192 267L155 290Z',ink,3,ink);
  for(const x of [372,397])rect(x,245,12,44,gold,none,2);
  path('M584 245L618 267L584 289Z',dark,3,dark);
  line(630,245,630,289,dark,7);
});
card('live-object-changes','An empty base gains a cube and its size changes.',()=>{
  for(let i=0;i<3;i++){
    let x=151+i*238;
    path(`M${x} 197l96 46 -96 46 -96 -46Z`,ice,3,dark);
    if(i)cube(x,243-i*56,.64*i,i===1?gold:mint);
    text(x,339,['Empty','Create','Resize'][i],ink,24);
  }
  arrow(215,156,306,156);arrow(459,156,510,156);
});
card('undo-and-redo','Reverse and replay a change to the orientation of one object.',()=>{
  for(let i=0;i<3;i++)layer(160+i*230,204,()=>cube(0,0,.91,[dim,ice,mint][i]),1,30*i);
  path('M466 126Q322 3 181 113',gold,4);head(181,113,142,gold);text(521,72,'Undo',gold,26);
  path('M307 279Q448 397 607 291',mint,4);head(607,291,-34,mint);text(244,334,'Redo',mint,26);
});
card('room-bounds-warnings','A single actor sits beyond the edge of its assigned room.',()=>{
  for(let i=0;i<2;i++){
    const x=80+i*256;
    rect(x,69,246,260,dark,ice,4,4);
    text(x+123,114,'Room '+(i+1),ice,23);
    robot(x+122,221,mint,.83);
  }
  robot(675,215,red,.74);circle(675,212,61,none,red,4);
  text(674,322,'Outside',red,23);
});

group='controls';
card('desktop-navigation','Select a row with a pointer and return using Backspace.',()=>{
  for(let i=0;i<3;i++){
    rect(69,78+i*80,303,63,i===1?mint:dark,dim);
    text(96,118+i*80,['Level','Display','Sound'][i],i===1?dark:ice,25,'start');
  }
  cursor(268,185);tag(551,189,'⌫   Backspace',gold,262,27);
  path('M650 239V300H420',gold,5);head(420,300,180,gold);
});
card('hold-to-repeat','Hold the key through the first delay to repeat the action.',()=>{
  tag(126,116,'Hold →',gold,156,25);
  path('M232 154H268V85H657V154H715',gold,5);
  for(const x of [268,478,538,598,658]){
    line(x,162,x,267,dim,2,'4 9');circle(x,213,9,mint);
  }
  text(373,193,'Delay',ink,21);
  slider(83,292,615,.934,mint);
});
function slider(x,y,w,k,c){
  line(x,y,x+w,y,dim,9);line(x,y,x+w*k,y,c,9);circle(x+w*k,y,16,dark,c,6);
}


card('short-menu-presses','A brief tap between two frame boundaries reaches the menu.',()=>{
  for(let [x,l] of [[185,'Frame A'],[449,'Frame B']]){
    line(x,85,x,321,dim,3,'8 10');text(x,65,l,ice);
  }
  path('M65 238H277V133H334V238H479',mint,6);
  text(305,104,'Tap',mint,24);
  arrow(446,238,540,238,gold);
  rect(553,99,168,202,dark,gold);
  for(let i=0;i<3;i++)rect(575,133+i*49,124,33,i?dim:gold);
  text(637,345,'Menu',gold,24);
});
card('property-catalog','Two objects receive one field definition and maintain independent values.',()=>{
  tag(390,79,'Light intensity',gold,252,26);
  path('M390 103V144H199V191M390 144H581V191',gold,3);
  for(let [x,k,c,t] of [[199,.22,ice,'Lamp A'],[581,.85,mint,'Lamp B']]){
    for(let i=3;i>0;i--)layer(x,199,()=>circle(0,0,24+i*k*25,c),1,0,.13);
    circle(x,199,21,c);slider(x-125,285,250,k,c);text(x,349,t,ink,24);
  }
});
card('automatic-tv-resolution','Initial grid of 800 by 450 pixels inside a television.',()=>{
  screen(390,177,496,279,ink);
  for(let i=1;i<16;i++)line(142+i*31,40,142+i*31,313,dim,1);
  for(let i=1;i<9;i++)line(145,38+i*31,636,38+i*31,dim,1);
  rect(209,129,362,94,dark,gold);text(390,190,'800 × 450',gold,46);
  text(390,275,'Auto start',ink,24);
});
function android(x,y,s){
  layer(x,y,()=>{
    for(const side of [-1,1]){
      line(side*53,-38,side*82,-89,mint,9);
      rect(side*120-16,20,32,104,mint,none,16);
      rect(side*48-17,120,34,66,mint,none,16);
    }
    path('M-93 4A93 75 0 0 1 93 4Z',mint,2,mint);
    path('M-93 20H93V120Q93 140 73 140H-73Q-93 140-93 120Z',mint,2,mint);
    for(const side of [-1,1])circle(side*43,-27,7,dark);
  },s);
}
card('android-player','The Android robot in a landscape phone.',()=>{
  rect(122,45,536,310,dark,mint,44,6);
  rect(175,61,435,278,none,dim,20,3);
  line(148,170,148,230,dim,7);circle(634,200,11,none,dim,4);
  android(391,160,.87);
});
card('linux','A penguin on a Linux desktop monitor.',()=>{
  screen(390,176,460,270,ice);
  path('M312 265Q265 255 304 188Q324 162 325 129C329 36 451 36 455 129Q456 162 476 188Q515 255 468 265Z',dim,3,dark);
  path('M390 143C342 143 303 268 390 268C477 268 438 143 390 143Z',ink,2,ink);
  for(const side of [-1,1]){
    circle(390+side*19,124,15,ink);circle(390+side*15,126,7,dark);
    layer(390+side*48,255,()=>rect(-32,-15,64,30,gold,none,13),1,side*-17);
  }
  path('M363 149Q390 126 417 149L390 166Z',gold,3,gold);
});
card('macos','A Mac desktop with the macOS Dock.',()=>{
  rect(167,32,446,275,ink,none,16);
  rect(177,42,426,218,dark,none,9);
  path('M340 306H440L455 349H325Z',ink,2,ink);
  line(299,349,481,349,ink,9);
  text(390,161,'macOS',ink,62);
  rect(244,200,292,48,none,dim,14);
  for(const [i,c] of [ice,mint,purple,gold,red,ice,mint].entries())rect(257+i*39,209,30,30,c,none,8);
});
card('ios','An iPhone in front of an iPad.',()=>{
  rect(254,30,371,282,dark,ink,26,6);
  rect(270,47,339,248,none,purple,15,3);
  text(449,191,'iPad',purple,54);
  rect(154,119,134,248,dark,ink,25,6);
  rect(193,132,56,11,ink,none,6);
  text(221,253,'iPhone',ice,30);
  line(198,351,244,351,ink,5);
});
card('browser_player','Browser player with a joystick, play button and fullscreen control.',()=>{
  rect(137,46,506,308,dark,ice,23,5);
  line(138,109,642,109,ice,4);
  for(const [i,c] of [red,gold,mint].entries())circle(173+i*31,78,9,c);
  rect(273,67,330,22,none,dim,10);
  circle(390,223,68,none,mint,6);
  path('M370 184L432 223 370 262Z',mint,3,mint);
  circle(210,280,41,none,dim,4);circle(221,271,19,ice);
  path('M558 268V250H576M591 250H609V268M609 283V301H591M576 301H558V283',ink,5);
});
card('chromecast-with-google-tv','Chromecast with Google TV and a directional remote.',()=>{
  screen(357,177,440,250,ink);
  text(357,189,'Google TV',ink,48);
  for(const [i,c] of [ice,red,gold,mint].entries())circle(309+i*32,231,9,c);
  layer(594,222,()=>{
    rect(-49,-148,98,296,dark,ink,49,5);
    circle(0,-90,38,ink);circle(0,-90,23,dark);text(0,-82,'OK',gold,19);
    for(const i of seq(4))for(const x of [-18,18])circle(x,-20+i*36,10,i===0&&x>0?ice:ink);
  },1,14);
});
card('touch-controls','A thumb drag moves the viewpoint while a second touch steers the camera.',()=>{
  rect(67,45,646,309,dark,ink,38,5);
  path('M117 277L300 184H467L645 277M300 184V86H467V184M300 86L127 45M467 86L650 45',dim,3);
  rect(348,110,65,74,none,gold,1);
  for(const [x,c] of [[198,mint],[579,gold]]){
    circle(x,233,68,dark,c,3);circle(x,233,38,none,dim,2);circle(x,233,13,c);
  }
  arrow(198,226,198,123,mint,6);arrow(565,233,477,233,gold,6);
  text(198,336,'Move',mint);text(579,336,'Look',gold);
});
card('google-tv-screensavers','A television shows a clock over moonlit mountains and a lake.',()=>{
  screen(390,187,520,292,ink);
  rect(144,55,492,264,'#173f50',none,4);
  circle(537,127,46,gold);circle(555,109,41,'#173f50');
  for(const [x,y] of [[190,115],[312,91],[418,157],[466,92],[588,165],[237,167],[387,107]]){
    path(`M${x-6} ${y}h12m-6 -6v12`,ice,3);
  }
  path('M145 242L240 188L299 211L403 148L523 235L591 189L635 214V289H145Z',none,0,'#22625e');
  path('M145 225L202 192L353 267L510 200L579 236L635 227V297H145Z',none,0,dark);
  rect(144,267,492,52,'#1c526d',none,1);
  for(let i=0;i<4;i++)line(478+9*i,275+i*11,570-10*i,275+i*11,gold,3);
  circle(304,191,82,dark,ink,5);
  for(let i=0;i<12;i++)layer(304,191,()=>line(0,-70,0,-62,gold,4),1,i*30);
  path('M266 167L304 191L349 152',ink,9);circle(304,191,8,gold);
});


group='engines';
card('smoke-detail','Light, Balanced and Full smoke detail on the same train at Walden Pond.',()=>{
  for(const [i,name] of ['Light','Balanced','Full'].entries()){
    const file=new URL('plume-'+name.toLowerCase()+'.png',smokeDir);
    const crop=execFileSync('convert',[fileURLToPath(file),'-crop','182x280+564+32','+repage','png:-']);
    write(`<image x="${i*260}" width="260" height="400" href="data:image/png;base64,${crop.toString('base64')}"/>`);
    tag(130+i*260,343,name,ink,194,29);
  }
  for(const x of [260,520]) line(x,0,x,400,ink,5);
});


card('static-mesh-culling','Buildings outside the camera view are excluded.',()=>{
  path('M388 319L130 50H650Z',ice,3,'#225556');
  for(const [x,y,on] of [[114,205,0],[237,260,0],[316,129,1],[444,169,1],[552,92,1],[631,227,0]]){
    cube(x,y,.53,on?mint:dim,!on);
  }
  rect(350,318,76,43,gold);
  path('M365 315L351 288H425L411 315Z',gold,2,gold);
});
card('static-mesh-batching','Three compatible objects feed one draw while another stays separate.',()=>{
  for(let [i,x] of [121,293,465,657].entries()){
    cube(x,113,.73,i===3?gold:mint);
    line(x,183,x,226,i===3?gold:mint);
  }
  path('M121 226H465',mint);arrow(293,226,293,284,mint);arrow(657,226,657,284,gold);
  tag(293,316,'One draw',mint,227,25);tag(657,316,'Separate',gold,173);
});
card('explicit-engine-limits','An extra actor crosses the end of an occupied row of slots.',()=>{
  for(let i=0;i<5;i++){
    const x=113+i*112;
    rect(x-47,121,94,120,dark,mint);robot(x,183,mint,.68);
  }
  line(623,67,623,300,red,5,'9 8');robot(695,182,red,.75);
  text(340,292,'All slots in use',ink,26);text(624,347,'Limit reached',red,26);
});
card('texture-memory','After upload the source slot clears and the GPU retains the texture.',()=>{
  for(let i of [0,1]){
    const x=98+i*413;
    text(x+85,69,i?'GPU':'CPU',ink,30);
    for(let j of seq(16))rect(x+j%4*44,100+Math.floor(j/4)*44,42,42,i?(j+Math.floor(j/4))%2?mint:dark:none,i?none:dim,3);
    text(x+87,333,i?'Resident':'Freed',i?mint:dim,23);
  }
  arrow(305,188,475,188,gold);text(390,154,'Upload',gold,23);
});
card('resource-diagnostics','Three illustrative resource lifetimes. The third remains open.',()=>{
  for(let [i,x,u,t] of [[0,206,468,'Mesh'],[1,308,572,'Sound'],[2,398,708,'Texture']]){
    const y=90+i*92,c=i===2?gold:mint;
    text(60,y+8,t,ink,24,'start');line(x,y,u,y,c,10);circle(x,y,11,dark,c);
    if(i===2)head(u,y,0,c);else circle(u,y,11,c);
  }
  arrow(205,341,712,341,dim,3);text(113,349,'Time',dim);
});
card('memory-checks','The first overrun crosses a buffer boundary into its guard.',()=>{
  for(const i of seq(10)){
    const x=75+i*63;
    rect(x,168,56,79,dark,i<7?ice:red,6,3);
    if(i>=7)for(const j of seq(3))line(x+10,200+j*16,x+45,177+j*16,red,3);
  }
  text(290,300,'Buffer',ice,27);text(610,300,'Guard',red,27);
  path('M107 102H543V150',gold,5);head(543,151,90,gold);text(390,73,'Write past end',gold,22);
});
card('level-memory-budgets','An override changes the video allocation without changing the other pool.',()=>{
  for(const i of [0,1]){
    let y=101+i*115;
    text(47,y+41,i?'Override':'Default',ink,22,'start');
    rect(187,y,503,66,dark,dim);rect(193,y+6,167,54,ice);rect(368,y+6,145+i*170,54,gold);
  }
  rect(194,322,22,22,ice);text(231,341,'Level',ice,22,'start');
  rect(370,322,22,22,gold);text(409,341,'Video memory',gold,22,'start');
});
card('packed-audio','A sound waveform and a scene travel together in one level file.',()=>{
  mountain(185,139,1.06,mint);wave(83,264,ice);arrow(310,200,448,200,gold);
  path('M480 54H632L692 114V346H480ZM632 54V114H692',gold,4,dark);
  text(539,108,'IFF',gold,30);mountain(586,195,.84,mint);wave(489,271,ice);
});
card('sound-banks','Two different triggers select two different sound effects.',()=>{
  rect(364,50,332,300,dark,ice);
  for(let i of [0,1]){
    let y=132+i*135,c=i?dim:gold;
    tag(152,y,i?'Step':'Impact',c,178,25);
    arrow(255,y,405,y,c);
    wave(445,y,c,1+i*.5);
  }
});
card('shared-documents','A moved block and a new light from two edits appear together.',()=>{
  for(let [x,y,lit,block] of [[176,109,false,true],[176,292,true,false],[589,202,true,true]]){
    rect(x-98,y-73,196,146,dark,ice,3);
    if(lit)circle(x+55,y-34,18,gold);
    if(block)cube(x-26,y+12,.55,mint);else cube(x+31,y+16,.5,dim,true);
  }
  path('M275 109H345L417 202L345 292H275',gold,4);arrow(417,202,476,202,gold);
});
card('embedded-rendering','The game is drawn inside the viewport of a host application.',()=>{
  rect(92,41,596,315,dark,ice,10,3);
  for(let i=0;i<3;i++)circle(123+26*i,68,6,[red,gold,mint][i]);
  rect(111,96,397,233,none,mint);mountain(314,253,1.6,mint);
  for(let i=0;i<5;i++)slider(539,132+i*41,116,[.1,.5,.2,.8,.55][i],i===1?gold:dim);
});

group='tools';
card('soundfont-subsets','Extract only the instrument rows used in the score.',()=>{
  for(const [i,l] of ['Organ','Flute','Harp','Brass','Cello'].entries()){
    const y=62+i*69,c=i%2?mint:dim;
    tag(184,y,l,c,217,24);
    if(i%2){
      const z=i===1?153:249;
      arrow(313,y,493,z,gold);tag(610,z,l,mint,192,24);
    }
  }
  text(610,78,'Subset',gold,24);
});
function file(x,y,label,c=gold,s=1){
  layer(x,y,()=>{
    path('M-66 -85H20L66 -39V85H-66ZM20 -85V-39H66',c,4,dark);
    text(0,29,label,c,30);
  },s);
}
function container(icon,accent,label){
  rect(149,77,304,246,dark,accent,6,6);
  rect(165,92,272,216,none,dim,4,3);
  for(const side of [-1,1])layer(side<0?149:453,200,()=>{
    const h=side*95;
    path(`M0 -123L${h} -157V157L0 123Z`,accent,5,dark);
    for(const i of [1,2,3])line(h*i/4,-111-i*8,h*i/4,111+i*8,dim,8);
  });
  icon();
  arrow(576,200,631,200,accent,6);
  file(690,200,label,accent,.72);
}
card('release-checks','A release package is checked for a signature, alignment and required assets.',()=>{
  file(145,201,'APK');
  for(const [i,l] of ['Signature','Alignment','Assets'].entries()){
    let y=92+i*108;
    path(`M220 201H331V${y}H397`,dim,4);head(397,y,0,dim);
    tag(535,y,l,mint,204,25);circle(681,y,25,mint);
    path(`M666 ${y}l10 11 18 -23`,dark,5);
  }
});
card('containerized-android-builds','The Android robot inside an open container with an APK output.',()=>{
  container(()=>android(301,170,.68),mint,'APK');
});
card('blender-in-a-container','The Blender icon inside an open container with a level output.',()=>{
  const logo=readFileSync(new URL('blender.svg',import.meta.url),'utf8');
  container(()=>layer(196,94,()=>write(logo),1.65),gold,'.lev');
});

card('rust-compilers','Two Rust compilers handle text chunks and level data.',()=>{
  for(const [i,a,b,c] of [[0,'Text','iffcomp','IFF'],[1,'.lev','levcomp','Level']]){
    let y=111+i*178;
    file(117,y,a,ice,.78);arrow(194,y,263,y);tag(390,y,b,gold,203,29);
    arrow(516,y,583,y);file(665,y,c,mint,.78);
  }
});
card('video-capture','A sequence of rendered frames enters an MPEG-4 file.',()=>{
  rect(53,95,470,206,dark,ink,6);
  for(let y of [105,278])for(let i of seq(19))rect(65+i*24,y,13,13,ink,none,2);
  for(let i of seq(3)){
    rect(67+i*151,130,141,135,none,dim,4);
    circle(92+i*196,166,16,gold);
    mountain(136+i*151,232,.61,ice);
  }
  arrow(534,199,591,199,gold);file(665,199,'.mp4',gold,.9);
});
card('debian-packages','APT delivers the command line tools and Blender add-on.',()=>{
  const swirl=readFileSync(new URL('debian-logo.png',import.meta.url)).toString('base64');
  rect(85,88,188,188,ink,none,25);
  write(`<image href="data:image/png;base64,${swirl}" x="103" y="106" width="152" height="152"/>`);
  text(179,326,'Debian',ink,34);
  path('M285 179H359V112H437M359 179V277H437',ice,4);
  for(const [y,t] of [[112,'CLI tools'],[277,'Blender add-on']]){
    head(437,y,0,ice);tag(585,y,t,mint,235,24);
  }
});
card('desktop-builds','One CMake source list feeds both development and release builds.',()=>{
  for(let i=2;i>=0;i--){
    rect(79-i*10,96+i*11,135,158,dark,ice,8,3);
  }
  for(let i=0;i<5;i++)line(102,130+i*22,189-(i%2)*29,130+i*22,ice,5);
  text(138,326,'Source list',ice,26);
  arrow(238,187,295,187,gold);
  tag(389,187,'CMake',gold,164,30);
  path('M472 187H505V103H547M505 187V271H547',mint,4);
  for(const [y,label] of [[103,'Development'],[271,'Release']]){
    head(547,y,0,mint);
    tag(654,y,label,mint,190,24);
  }
});
card('local-ci','The local workstation runs its build and tests together.',()=>{
  screen(390,172,525,260,ice);
  for(const [i,t] of ['Build','Test','Verify'].entries()){
    let x=227+i*163;
    circle(x,148,45,mint);
    path(`M${x-21} 146l16 18 26 -32`,dark,8);text(x,249,t,ink,25);
    if(i<2)arrow(x+55,148,x+108,148,dim);
  }
  line(183,357,597,357,ice,9);
});
card('blender-test-matrix','Each version is tested against the same set of example shapes.',()=>{
  for(const [i,c] of [gold,mint,ice].entries()){
    const x=308+i*160;
    cube(x,77,.39,c);circle(x,205,30,c);robot(x,316,c,.53);
    text(58,105+i*105,'Build '+['A','B','C'][i],ink,23,'start');
  }
  for(let y of [143,262])line(53,y,716,y,dim,2);
  for(let x of [220,391,550])line(x,37,x,370,dim,2);
});
card('level-recreation','The mesh, texture and script combine into a scene.',()=>{
  for(let [i,t] of ['Mesh','Texture','Script'].entries()){
    let y=96+i*107;tag(155,y,t,[ice,mint,gold][i],189,25);
    arrow(270,y,430,203,[ice,mint,gold][i]);
  }
  cube(582,197,1.48,mint);robot(582,241,gold,.68);
});
card('incremental-builds','Rebuild Level 2, reuse Levels 1 and 3, then repack cd.iff with all three levels.',()=>{
  path('M150 193V242H630V193',mint,4);
  arrow(390,193,390,282,mint,5);
  for(const [i,x] of [150,390,630].entries()){
    const changed=i===1, c=changed?gold:mint;
    rect(x-100,43,200,150,dark,c,15,4);
    text(x,99,'Level '+(i+1),ink,34);
    line(x-74,118,x+74,118,dim,2);
    text(x,165,changed?'Rebuild':'Reuse',c,33);
  }
  rect(203,286,374,76,dark,mint,14,4);
  for(const [i,c] of [mint,gold,mint].entries())rect(236+i*28,305,20,38,c,none,4);
  text(434,336,'Repack cd.iff',ink,33);
});

card('blender-add-ons','An object in the outliner corresponds to the selected wireframe mesh.',()=>{
  rect(52,54,282,292,dark,dim);
  text(89,110,'Scene',ink,28,'start');
  path('M98 137V296H145M98 170H145M98 231H145',dim,3);
  for(let [i,t] of ['Camera','Mesh','Light'].entries()){
    tag(218,171+i*62,t,i===1?gold:ice,134);
  }
  arrow(305,232,420,232,gold);cube(571,183,1.36,gold);
  circle(571,187,9,ink);
});

group='scripts';
card('frame-rate-mailbox','Frame ticks feed a mailbox that a level script reads.',()=>{
  for(const [i,x] of [80,139,201,252,311,383,454,532,587,644,701].entries()){
    line(x,80,x,155,i%2?mint:ice,8);
  }
  line(71,155,711,155,dim,3);arrow(390,169,390,229,gold);
  tag(390,273,'Frame rate',gold,188,25);
  arrow(500,273,555,273,mint);tag(641,273,'Script',mint,130);
});
card('live-script-changes','A live script edit changes the next segment of an actor’s path.',()=>{
  robot(108,263,mint,.81);
  path('M177 258H379L692 258',dim,4,none,'8 12');
  line(177,258,379,258,mint,6);arrow(379,258,638,95,gold,6);
  for(const i of seq(4))circle(190+i*52,258,7,mint);
  tag(379,109,'Edit script',gold,177,24);line(379,138,379,239,gold,3,'5 9');circle(379,258,14,dark,gold);
  robot(683,73,gold,.64);text(593,313,'Old path',dim);
});
card('neural-forth','Overlapping fuzzy distance sets feed the low-health flee rule.',()=>{
  // Breakpoints from engine/neural-forth/examples/mamdani-npc.fth.
  path('M68 73V268H428',dim,4);
  path('M68 106H194L284 268',red,6);
  path('M212 268L302 106H428',mint,6);
  text(144,77,'Close',red,23);text(361,77,'Far',mint,23);
  text(70,302,'0',dim);text(427,302,'1',dim);text(248,332,'Distance',ink,25);
  tag(606,94,'Close',red,222);tag(606,161,'Low health',red,222);
  arrow(606,196,606,248,gold);
  tag(606,291,'Strong flee',gold,222,26);
});
card('math-words','A rotating unit vector projects to the matching sample of a sine wave.',()=>{
  circle(171,203,105,none,dim,3);
  line(45,203,734,203,dim);line(171,66,171,339,dim);line(316,68,316,339,dim);
  const a=Math.PI/3,x=171+105*Math.cos(a),y=203-105*Math.sin(a);
  arrow(171,203,x,y,mint,5);line(x,y,382,y,gold,3,'7 7');line(382,y,382,203,gold,4);
  path(seq(133).map(i=>(i?'L':'M')+(316+3*i)+' '+(203-105*Math.sin(i*Math.PI/66)).toFixed(3)).join(''),ice,5);
  circle(382,y,9,gold);text(430,74,'sin θ',gold,26);text(224,190,'θ',mint,25);
});
card('per-script-language','Each script selects its own language handler.',()=>{
  for(const [i,t,u,c] of [[0,'Forth','zForth',ice],[1,'JavaScript','QuickJS',gold],[2,'Wren','Wren',mint]]){
    let y=94+105*i;
    file(121,y,'&lt;/&gt;',c,.49);tag(305,y,t,c,188);
    arrow(417,y,527,y,c);tag(630,y,u,c,168);
  }
});
card('lua-debugger','A breakpoint pauses execution while the current value is inspected.',()=>{
  rect(56,72,390,252,dark,dim);
  for(let i of seq(5)){
    let y=117+i*43;
    if(i===2){rect(72,y-26,357,40,'#51454e');circle(98,y-6,9,red);}
    text(127,y,['local v = 0','v = v + 1','step(v)','move(v)','return v'][i],i===2?gold:ink,23,'start');
  }
  arrow(455,199,531,199,gold);tag(635,199,'v = 1',gold,173,29);
  text(635,133,'Watch',ink,24);
});
card('scene-debugging','A live bridge links a watched position to one selected actor.',()=>{
  screen(208,195,297,216,ice);robot(208,198,mint,1.1);
  path('M120 158V132H150M266 132H296V158M296 229V255H266M150 255H120V229',gold,4);
  arrow(379,169,489,169,gold);arrow(489,226,379,226,ice);
  tag(621,197,'Position',mint,199,25);text(470,339,'Debug bridge',ink,22);
});
card('remote-input','Holding right and pressing up produces a right-angle path.',()=>{
  for(const [i,t] of ['Press →','Hold →','Release','Press ↑'].entries())tag(148,84+77*i,t,i===2?dim:mint,181,23);
  rect(308,52,401,296,dark,dim);
  line(392,272,626,272,mint,5);arrow(626,272,626,103,gold,5);
  for(let i of seq(5))circle(390+59*i,272,8,ice);
  robot(388,271,mint,.55);
});
card('mailbox-writes','A mailbox write changes the state of a door.',()=>{
  tag(151,193,'Write 1',gold,176,28);arrow(258,193,318,193);
  for(let i of seq(4))rect(338,79+62*i,134,56,i===1?gold:dark,dim);
  text(405,179,'1',dark,29);arrow(489,193,547,193);
  path('M571 295V96H684V295Z',mint,5,dark);
  path('M571 96L648 62V326L571 295Z',mint,4,'#2c575b');circle(631,196,7,gold);
});
card('actor-mailboxes','An actor requests a mailbox from another actor, which returns a value.',()=>{
  robot(138,187,ice,1.15);robot(637,187,mint,1.15);
  text(138,295,'Actor A',ice,25);text(637,295,'Actor B',mint,25);
  arrow(229,157,536,157,ice);text(385,119,'Read slot',ice,22);
  arrow(536,234,229,234,gold);text(385,283,'Value',gold,22);
});
card('collision-reports','Two actors touch at a shared contact point.',()=>{
  circle(281,184,109,dark,ice,5);
  rect(390,75,207,218,dark,mint,1,5);
  arrow(221,184,335,184,ice,6);arrow(536,184,444,184,mint,6);
  circle(390,184,12,gold);line(390,198,390,314,gold,3,'6 8');
  text(390,354,'Contact',gold,26);text(274,344,'A',ice,24);text(501,344,'B',mint,24);
});
card('display-dimensions','One control stays pinned to the bottom right as screen dimensions change.',()=>{
  for(const [x,y,w,h] of [[81,106,356,197],[536,45,159,290]]){
    rect(x,y,w,h,dark,ice,17,4);
    arrow(x+27,y+28,x+w-28,y+28,mint);arrow(x+27,y+28,x+27,y+h-28,gold);
    text(x+w/2,y+63,'W',mint,22);text(x+58,y+h/2+12,'H',gold,22);
    circle(x+w-44,y+h-44,22,red);text(x+w-44,y+h-36,'A',dark);
  }
});
card('frame-rate','Measured FPS on Cast 1 during one minute at Walden Pond, full smoke detail.',()=>{
  const samples=readFileSync(new URL('fps.csv',smokeDir),'utf8').trim().split('\n').slice(1).map(row=>Number(row.split(',')[1]));
  text(58,75,'FPS',mint,41,'start');
  text(718,72,'Walden Pond  /  Cast 1',ink,25,'end');
  for(const fps of [20,25,30]){
    const y=120+(30-fps)*15;
    line(102,y,718,y,dim,2,'5 9'); text(56,y+9,String(fps),ice,24);
  }
  const curve=samples.map((v,i)=>(i?'L':'M')+(102+i*616/(samples.length-1))+' '+(120+(30-v)*15)).join('');
  layer(0,0,()=>path(curve+'V320H102Z',none,0,mint),1,0,.14);
  path(curve,mint,5);
  circle(718,120+(30-samples[samples.length-1])*15,8,gold);
  text(102,360,'0 s',ink,24);text(718,360,'60 s',ink,24);
});

group='languages';
card('forth','The value is below the destination index on the Forth stack.',()=>{
  for(let [i,x,t] of [[0,149,'Read 100'],[1,391,'Push 101'],[2,632,'Write 101']]){
    path(`M${x-79} 80V267H${x+79}V80`,ice,5);
    if(i<2)tag(x,223,'Value',mint,138,24);
    if(i===1)tag(x,158,'101',gold,138,24);
    text(x,328,t,ink,25);
  }
  arrow(244,187,296,187);arrow(487,187,539,187);
});
card('lua-5-4','The same local name in two different actor environments.',()=>{
  for(let [x,c,t,v] of [[212,mint,'Actor A',3],[568,gold,'Actor B',7]]){
    rect(x-143,51,286,298,dark,c,25);
    robot(x,146,c,.87);text(x,224,t,c,25);tag(x,289,'local v = '+v,ink,201);
  }
});
card('pilot','Matching a response follows the success branch. A miss returns to the prompt.',()=>{
  tag(155,183,'Ask',ice,158,25);arrow(232,182,299,182,ice);
  path('M396 91L492 182L396 273L300 182Z',gold,4,dark);text(396,190,'Match?',gold,23);
  arrow(499,182,574,182,mint);text(540,146,'Yes',mint);
  tag(656,182,'Next',mint,126,24);path('M396 273V328H155V219',red,4);head(155,219,-90,red);
  text(277,306,'Retry',red);
});
card('fennel','A nested expression compiles into a Lua call.',()=>{
  path('M229 99V165H128V203M229 165H316V203M316 251V299',ice,4);
  tag(229,80,'write-mailbox',ice,237);tag(128,226,'101',gold,106);
  tag(316,226,'read-mailbox',mint,197);tag(316,323,'100',gold,106);
  arrow(429,188,482,188,gold);
  rect(498,90,245,210,dark,purple);
  text(621,145,'Lua',purple,29);text(621,208,'write_mailbox(101,',ink,19);text(621,246,'read_mailbox(100))',mint,19);
});
card('javascript','A QuickJS generator yields and resumes on another update.',()=>{
  for(let i of seq(3)){
    let x=148+i*241;
    rect(x-84,112,168,146,dark,i===1?gold:mint);
    text(x,193,['Run','Yield','Resume'][i],i===1?gold:mint,25);
    if(i)arrow(x-145,186,x-94,186,ice);
  }
  text(390,64,'QuickJS',ink,26);path('M65 287V306H476V287M549 287V306H715V287',dim,3);
  text(268,350,'Update',ice);text(632,350,'Next update',ice);
});
card('wren','The active fiber passes control to a second fiber and later resumes.',()=>{
  for(let i of [0,1]){
    text(51,131+i*150,'Fiber '+(i?'B':'A'),i?mint:ice,24,'start');
    line(175,125+i*150,712,125+i*150,dim,3,'8 9');
  }
  line(175,125,328,125,ice,12);line(328,275,556,275,mint,12);line(556,125,712,125,ice,12);
  arrow(328,132,328,257,gold);arrow(556,268,556,144,gold);
  text(251,210,'Call',gold);text(635,210,'Return',gold);
});
card('webassembly','A module reaches the host through imported read and write functions.',()=>{
  rect(62,49,292,300,dark,ice,18);rect(428,49,292,300,dark,mint,18);
  text(208,106,'Module',ice,28);text(574,106,'Host',mint,28);
  for(let [i,t,n] of [[0,'$read','Slot 100'],[1,'$write','Slot 101']]){
    let y=183+98*i;tag(205,y,t,ice,146,24);tag(574,y,n,mint,157,24);
    arrow(291,y,481,y,gold);
  }
});

// Adjacent swatch legend includes every SVG paint used by these drawings.
const paints = [...new Set([ink,gold,mint,ice,red,purple,dim,dark,...Object.values(palettes).flat(),
  '#22625e','#1c526d','#225556','#51454e','#2c575b','#132a30','#285349','#c28347','#338576','#ffffff','#265787','#e87d0d'])];
const height=34+Math.ceil(paints.length/5)*72;
const swatches=paints.map((p,i)=>{
  const x=16+i%5*154,y=22+Math.floor(i/5)*72;
  return `  <rect x="${x}" y="${y}" width="137" height="36" fill="${p}" stroke="${dim}"/>
  <text x="${x+68}" y="${y+58}" text-anchor="middle">${p}</text>`;
});
writeFileSync(new URL('swatches.svg',import.meta.url),`<svg xmlns="http://www.w3.org/2000/svg" width="784" height="${height}" viewBox="0 0 784 ${height}">
  <title>sRGB paints for the vector studies</title>
  <rect width="784" height="${height}" fill="${dark}"/>
  <g font-family="monospace" font-size="19" fill="${ink}">
${swatches.join('\n')}
  </g>
</svg>\n`);
