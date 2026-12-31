// Run with Node to regenerate the ten Video capture alternatives.
import {writeFileSync} from 'node:fs';
const paper='#f2ede6',black='#10202a',gold='#ffd598',mint='#83edc4',blue='#8edcff',red='#ff765c';
const names=['Bounce test','Rolling wheel','Camera pan','Takeoff','Follow the arc','Pendulum','Downhill','Wave','Motion trails','Loop the loop'];
function render(index,strip,title){
  const n=index+1;
  const out=[], add=s=>out.push(s);
  const box=(x,y,w,h,c,r=0)=>add(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}"/>`);
  const dot=(x,y,r,c)=>add(`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`);
  const path=(d,c,w=3,f='none')=>add(`<path d="${d}" fill="${f}" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`);
  const label=(x,y,t,c,z)=>add(`<text x="${x}" y="${y}" fill="${c}" font-size="${z}">${t}</text>`);
  add(`<svg xmlns="http://www.w3.org/2000/svg" width="780" height="400" viewBox="0 0 780 400" font-family="DejaVu Sans,sans-serif" font-weight="bold"><title>${title}</title>`);
  const accent=[mint,gold,blue,red,gold,blue,mint,blue,gold,red][index];
  const bg=['#4c3021','#173f50','#225556','#343359','#211b20','#173f50','#3a3153','#101e31','#4c3021','#285349'][strip];
  box(0,0,780,400,bg);
  const angle=[0,-8,0,-9,0,7,9,0,-5,6][strip];
  const xRec=angle>0?620:55;
  dot(xRec,46,12,red);label(xRec+26,56,'REC',paper,30);
  label(angle>0?45:595,366,'MPEG-4',paper,32);
  const cells=[7,6,5,7,1,7,6,1,6,7][index];
  add(`<g transform="rotate(${angle} 390 200)">`);
  box(-48,84,880,232,black,4);
  for(let x=-32;x<823;x+=32)for(const y of [94,291])box(x,y,20,15,paper,3);
  const left=22, span=736, w=span/cells;
  for(let i=0;i<cells;i++){
    const t=i/Math.max(1,cells-1), x=left+w*(i+.5), a=Math.PI*t;
    const c=n===3?'#1c526d':n===8?'#173f50':'#132a30';
    box(x-w/2+3,120,w-6,160,c,4);
    if(n===1||n===4||n===7){
      const y=n===1?151+98*(2*t-1)**2:n===4?250-103*t*t:145+100*t;
      const bx=x+(t-.5)*36;
      if(n===1)path(`M${x-w/2+9} 269h${w-18}`,blue,2);
      if(n===7)path(`M${x-w/2+4} ${y+10}l${w-8} 20`,paper,4);
      if(n===4){
        path(`M${bx} ${y+30}V${y+10+55*t}`,gold,6);
        path(`M${bx-19} ${y+17}l19 -43 19 43-19 -7Z`,accent,2,accent);
      }else{
        dot(bx,y,18,accent);dot(bx-5,y-6,5,paper);
      }
    }
    if(n===2||n===10){
      const y=200,r=n===2?43:36;
      dot(x,y,r,accent);dot(x,y,r-7,black);
      add(`<g transform="rotate(${t*280} ${x} ${y})">`);
      if(n===2)path(`M${x-r} ${y}h${2*r}M${x} ${y-r}v${r*2}`,gold,4);
      dot(x,y-r,10,n===2?red:paper);add('</g>');
      if(n===2)path(`M${x-51} 246h102`,blue,3);
    }
    if(n===3){
      add(`<clipPath id="p${i}"><rect x="${x-w/2+3}" y="120" width="${w-6}" height="160"/></clipPath><g clip-path="url(#p${i})">`);
      dot(x+47-80*t,164,18,gold);
      path(`M${x-100-85*t} 282l103 -113 90 93 62 -66 93 86Z`,mint,2,mint);
      path(`M${x-128*t-106} 281l132 -64 80 45 85 -30 45 49Z`,black,2,black);
      add('</g>');
    }
    if(n===6){
      const theta=-.33*Math.cos(a),bx=x+102*Math.sin(theta),by=145+102*Math.cos(theta);
      path(`M${x} 145L${bx} ${by}`,paper,4);dot(x,145,7,gold);dot(bx,by,15,accent);
    }
    if(n===9){
      for(let k=3;k>=0;k--){
        add(`<g opacity="${1-k*.23}">`);
        const bx=x+17-k*12,by=235-74*Math.sin(a-k*.1);
        box(bx-19,by-19,38,38,k?red:gold,7);add('</g>');
      }
    }
  }
  if(n===5||n===8){
    const points=Array.from({length:13},(_,i)=>[54+56*i,205+(n===5?47*Math.cos(Math.PI*i/6):50*Math.sin(Math.PI*i/3))]);
    path('M'+points.map(p=>p.join(' ')).join('L'),accent,3);
    points.forEach(([x,y],i)=>{
      add(`<g opacity="${.32+.68*(i%7)/6}">`);dot(x,y,16,accent);add('</g>');
    });
    for(let x=82;x<740;x+=112)path(`M${x} 120v160`,black,7);
  }
  add('</g></svg>');
  return out.join('\n')+'\n';
}

for(const [index,name] of names.entries()){
  const id=String(index+1).padStart(2,'0');
  writeFileSync(new URL('film-'+id+'.svg',import.meta.url),render(index,index,id+' · '+name));
}
// Final selection uses the motion in 05 on the strip from 06.
writeFileSync(new URL('video-capture-diagram.svg',import.meta.url),
  render(4,5,'A golden ball traces an arc across a tilted filmstrip.'));
