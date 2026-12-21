'use strict';
const T=THREE, $=q=>document.querySelector(q), canvas=$('canvas'), world=new T.Scene();
$('#status').textContent='WebGL unavailable. Enable graphics acceleration to view the model.';
const renderer=new T.WebGLRenderer({canvas,antialias:true}),camera=new T.PerspectiveCamera(60,1,.045,1600);
renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
world.background=new T.Color(0xe6e4cf);
world.add(new T.HemisphereLight(0xfff4df,0xb49c82,2));
const sun=new T.DirectionalLight(0xffeacb,2.1);
sun.position.set(-10,18,10);world.add(sun);
const vec=(x,y,z)=>new T.Vector3(x,z,-y),groups=[];
const mat=new T.MeshStandardMaterial({roughness:1,flatShading:true});
const batches=blockout(T,layout);
const routes=new T.Group();world.add(routes);
Object.values(layout.trips).forEach((path,i)=>{
 const line=new T.Line(new T.BufferGeometry().setFromPoints(path.map(([t,x,y,z])=>vec(x,y,z))),new T.LineBasicMaterial({color:[0xad3312,0x2350c8,0xa33183,0xffc71d][i],depthTest:false}));
 line.renderOrder=9;routes.add(line);
});
for(const {shape,layer,parts} of batches.values()){
 const mesh=new T.InstancedMesh(shape,mat,parts.length);
 parts.forEach(([matrix,color],i)=>{mesh.setMatrixAt(i,matrix);mesh.setColorAt(i,color)});
 world.add(mesh);groups.push({mesh,layer,n:parts.length,rest:parts[0][0]});
}
let target=vec(0,0,0),yaw=0,pitch=0,distance=10,label='';
function paint(){
 const dx=distance*Math.cos(pitch);
 camera.position.copy(target).add(new T.Vector3(dx*Math.sin(yaw),distance*Math.sin(pitch),dx*Math.cos(yaw)));
 camera.near=Math.min(2,distance*.0025);
 camera.updateProjectionMatrix();
 mat.wireframe=$('#wire').checked;
 routes.visible=$('#routes').checked;
 const now=new Date();
 const minute=(now.getMinutes()+now.getSeconds()/60)/60;
 const hour=(now.getHours()%12+minute)/12;
 const showHome=Number($('#count').value)>=layout.burrow.site;
 for(const {mesh,layer,n,rest} of groups){
  if(layer==='burrow'||layer.startsWith('Hearth'))mesh.visible=showHome;
  if(layer==='foreground')mesh.position.y=label==='Underground'&&showHome?-9:0;
  if(layer.endsWith('Minute')||layer.endsWith('Hour')){
   const turn=layer.endsWith('Minute')?minute:hour;
   const m=new T.Matrix4().makeRotationZ(-2*Math.PI*turn);
   const e=rest.elements;
   m.scale(new T.Vector3(e[0],e[5],e[10])).setPosition(e[12],e[13],e[14]);
   mesh.setMatrixAt(0,m);
   mesh.instanceMatrix.needsUpdate=true;
  }
  if(layer.startsWith('ClockBird'))mesh.visible=layer==='ClockBird'+$('#bird').selectedIndex;
  if(layer==='homes')mesh.count=(n/96)*Number($('#count').value);
  if(layer==='woods')mesh.visible=$('#trees').checked;
 }
 $('output').value=$('#count').value;
 camera.lookAt(target);renderer.render(world,camera);
 $('#status').textContent=label+'  ·  '+(distance*.1).toFixed(1)+' m to focus';
}
function resize(){
 renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
 camera.aspect=canvas.clientWidth/canvas.clientHeight;paint();
}
const views=[
 ['Clock house',layout.eye,[0,0,layout.eye[2]]],
 ['Workshops',[9,-12,5],[0,0,2.8]],
 ['Neighbourhood',[-25,-38,32],[0,0,1]],
 ['Woodland',[0,-253,392],[0,0,0]],
 ...Object.keys(layout.trips).map((k,i)=>[k,...layout.cameras[i]]),
 ['Door 28',...layout.burrow.door],
 ['Underground',...layout.burrow.section],
 ['Bird',[-6.56,-3.7,5.48],[-6.56,-.92,5.37]]
];
function look(p){
 const v=p.clone().sub(target);distance=v.length();yaw=Math.atan2(v.x,v.z);pitch=Math.asin(v.y/distance);
}
function setView(i){
 const [name,eye,focus]=views[i];label=name;
 if((name==="Door 28"||name==="Underground")&&Number($('#count').value)<layout.burrow.site)$('#count').value=layout.burrow.site;
 target=vec(...focus);look(vec(...eye));
 $('#trees').checked=i<3;$('#routes').checked=i===3;
 document.querySelectorAll('button').forEach((b,j)=>b.classList.toggle('active',i===j));resize();
}
views.forEach(([name],i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>setView(i);$('#views').append(b)});
let prev;
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);prev=[e.clientX,e.clientY]};
canvas.onpointermove=e=>{
 if(!canvas.hasPointerCapture(e.pointerId))return;
 const x=e.clientX-prev[0],y=e.clientY-prev[1];prev=[e.clientX,e.clientY];
 if(e.buttons===2||e.shiftKey){
  const s=1.155*distance/canvas.clientHeight;
  target.add(new T.Vector3(-x*s,y*s,0).applyQuaternion(camera.quaternion));
 }else{
  yaw-=x*.006;pitch=Math.max(-1.54,Math.min(1.565,pitch+y*.006));
 }
 paint();
};
canvas.oncontextmenu=e=>e.preventDefault();
canvas.onwheel=e=>{e.preventDefault();distance=Math.max(.3,Math.min(750,distance*Math.exp(Math.max(-.35,Math.min(.35,e.deltaY*.001)))));paint()};
canvas.ondblclick=e=>{
 const r=canvas.getBoundingClientRect(),ray=new T.Raycaster();
 ray.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera);
 const hit=ray.intersectObjects(groups.filter(g=>g.mesh.visible).map(g=>g.mesh))[0];
 if(hit&&hit.distance>.3){target=hit.point;look(camera.position);paint()}
};
document.querySelectorAll('input,select').forEach(n=>n.oninput=()=>{
 if(label==='Underground'&&Number($('#count').value)<layout.burrow.site)setView(2);
 else paint();
});
new ResizeObserver(resize).observe(canvas);
setView(location.hash==='#bird'?views.length-1:location.hash==='#burrow'?9:0);
setInterval(()=>{if(!document.hidden)paint()},1000);
