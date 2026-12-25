// The proposed lighting rows and what they do to the lamps, shared by light.html and form.html (mockup.py inlines it).
const S={};
const WARM=[1,.82,.58], WHITE=[1,.95,.88], COOL=[.55,.70,1], FIRE=[1,.60,.25];
// lamp: bearing (0 = from the viewer, + = right), height, colour, power
const SCENES=[
 {n:'As now',amb:1,l:[[-90,0,[1,.9,.75],1]]},
 {n:'One lamp',amb:.30,l:[[-40,45,WARM,1]]},
 {n:'Two lamps',amb:.24,l:[[-55,35,WARM,1],[60,25,COOL,.75]]},
 {n:'Showcase',amb:.34,l:[[-30,55,WHITE,.45],[45,50,WHITE,.35],[180,30,WHITE,.5]]},
 {n:'From behind',amb:.15,l:[[150,35,WARM,1.2],[-120,10,COOL,.7]]},
 {n:'Candlelight',amb:.16,l:[[-20,-25,FIRE,1.05]]}];
const MOVES=['Still','Slow circle','Swing','Minute hand','Follow the day'];
const ROWS={
 scene:{n:'Lighting',v:SCENES.map(s=>s.n),h:'A ready-made set of lamps. As now is the clock that ships'},
 turn:{n:'Turn',lo:-180,hi:180,d:0,u:'°',h:'Moves the lamps around the clock'},
 raise:{n:'Raise',lo:-90,hi:90,d:0,u:'°',h:'Lifts or lowers the lamps'},
 bright:{n:'Brightness',lo:0,hi:200,d:100,u:'%',h:'How strong the lamps are'},
 warm:{n:'Warmth',lo:-100,hi:100,d:0,u:'',h:'Cooler to the left and warmer to the right'},
 room:{n:'Room light',lo:0,hi:100,d:100,u:'%',h:'The even light from everywhere. Less of it makes the lamps show more'},
 move:{n:'Movement',v:MOVES,h:'What the lamps do by themselves'},
 near:{n:'Distance',lo:35,hi:100,d:100,u:'%',h:'Bring the first lamp close. At 100% it is a sun and far away'},
 spread:{n:'Spread',lo:10,hi:100,d:100,u:'%',h:'Narrow the first lamp to a spot. Needs a lamp that is close'},
 strip:{n:'Lamp shape',v:['Point','Strip'],h:'A strip draws the highlight out into a long streak'},
 shade:{n:'Ring shadows',v:['Off','On'],h:'The rings block the light from each other'},
 tex:{n:'Metal',v:['Painted light','Runtime light'],h:'From Phase 2'}};
const clock=()=>{const q=new URLSearchParams(location.search).get('clock');if(q){const [h,m]=q.split(':');return +h+m/60;}const d=new Date();return d.getHours()+d.getMinutes()/60+d.getSeconds()/3600;};
const DEG=Math.PI/180, aim=(b,h)=>[Math.sin(b*DEG)*Math.cos(h*DEG),-Math.cos(b*DEG)*Math.cos(h*DEG),Math.sin(h*DEG)];
function lamps(t){const s=SCENES[S.scene],w=S.warm/100,mv=S.move,now=clock();
 return s.l.map(([b,h,c,p],i)=>{let turn=S.turn,up=S.raise,dir=null,day=1;
  if(mv===1)turn+=360*t/60; if(mv===2)turn+=50*Math.sin(2*Math.PI*t/20);
  if(mv===3&&!i){const a=(now%1)*2*Math.PI;dir=[Math.sin(a),-.55,Math.cos(a)];}
  if(mv===4&&!i){const a=(now-6)/12*Math.PI;dir=[-Math.cos(a),-.45,Math.abs(Math.sin(a))*.9+.08];day=now>=6&&now<18?1:.45;}
  let k=p*S.bright/100*day; if(S.scene===5)k*=.9+.07*Math.sin(t*9.1)+.05*Math.sin(t*23.7);
  const tint=[1+.22*w,1-.02*Math.abs(w),1-.38*w].map(x=>Math.min(1.25,x)); return [dir||aim(b+turn,h+up),c.map((x,j)=>x*tint[j]*k)];});}
const lampLook=t=>{const a=SCENES[S.scene].amb*S.room/100;return {bg:[.035,.04,.065],amb:[a,a,a*(S.scene?1.08:1)],lamps:lamps(t),tex:S.tex,hi:S.tex?3:0,re:0,rf:0,near:S.near<100?S.near*.12:S.strip?12:0,cone:S.near<100&&S.spread<100?Math.cos(S.spread/100*.9):0,strip:S.strip?2.6:0,shade:S.shade};};
