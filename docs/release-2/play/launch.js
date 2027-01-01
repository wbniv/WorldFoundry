// Loaded only by the protected web build. Static file previews keep their lightbox.
const featureLevels = {
  'impasto-shading':'impasto_study', 'particle-effects':'monastery_village',
  'time-of-day':'walden_pond', 'light-filtering':'faery_garden',
  aquarium_blue_shrimp:'aquarium_blue_shrimp', 'live-level-settings':'japanese_maple',
  mipmapping:'monastery_village', browser_player:'moon_site01',
  'jolt-physics':'marble-madness-3d-astra', 'cel-shading':'aquarium_thai_reef_anime',
  'watercolor-wash':'gnome_cuckoo_village', 'phong-highlights':'baseline',
  'brushed-metal':'triple_axis_tourbillon', 'local-lamps':'triple_axis_tourbillon',
  'strip-lights':'triple_axis_tourbillon', 'calculated-shadows':'triple_axis_tourbillon',
  'static-mesh-culling':'faery_garden', 'static-mesh-batching':'faery_garden',
  'ambient-light-from-blender':'aquarium_idle', 'key-lighting':'snowgoons',
  'backface-culling':'qbert_practice', 'skeletal-rigging':'pose_ray',
  'audio-reactive':'crab_tanks', 'deformed-surfaces':'aquarium_jellyfish',
  'per-object-scale':'scalecard', 'frame-stepping':'smb_w1_3',
  'embedded-rendering':'moon_site01', 'spawn-templates':'spawn_study',
  'touch-controls':'tide_harbour', baseline:'baseline', 'video-capture':'condo_639_640',
  'about-sheets':'monastery_village', 'loading-progress':'iceland_cuckoo_village',
  'phone-controller':'baseline'
};

function enableLevel({card,title,image,img,button,demo}){
  const key=image.split('.')[0];
  const id=demo ? key : featureLevels[key];
  if(!id || !Object.hasOwn(launchTitles,id)) return;
  card.classList.add('playable');
  card.dataset.level=id;
  const zoom=document.createElement('button');
  zoom.className='enlarge';
  zoom.setAttribute('aria-label','Enlarge '+title);
  zoom.textContent='⤢';
  zoom.onclick=button.onclick;
  const label='Play '+launchTitles[id];
  button.setAttribute('aria-label',label);
  button.title=label;
  card.append(zoom);
  button.onclick=()=>launch({card,button,img,image,id,zoom});
  card.addEventListener('click',e=>{
    if(!e.target.closest('button,a') && !window.getSelection().toString()) button.click();
  });
}

let currentLevel;
function launch({card,button,img,image,id,zoom}){
  if(currentLevel) return;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const session=new AbortController();
  currentLevel=session;
  const {signal}=session;
  const layer=document.createElement('dialog');
  layer.id='level-view';
  layer.setAttribute('aria-labelledby','level-name');
  layer.innerHTML=`
    <div class="surround" inert aria-hidden="true"></div>
    <div class="screen">
      <div class="level-bar"><strong id="level-name"></strong>
        <button class="return" autofocus aria-label="Back to cards">Back to cards ×</button>
      </div>
      <div class="game"></div>
      <div class="cover"><img alt=""></div>
      <div class="load"><span role="status">Loading…</span>
        <button hidden class="retry">Retry</button>
        <button hidden class="still">View screenshot</button>
      </div>
    </div>`;
  const find=s=>layer.querySelector(s);
  const screen=find('.screen'), host=find('.game'), poster=find('.cover img');
  const status=find('[role=status]'), retry=find('.retry'), still=find('.still');
  find('strong').textContent=launchTitles[id];
  const origin=img.getBoundingClientRect();
  const slot=card.getBoundingClientRect();
  const animations=[];
  let player, timeout, arrived=false, drawn=false, closing=false, attempt=0, flight;
  const duration=reduced ? 0 : 680;
  function animate(node,frames,ms=duration){
    const a=node.animate(frames,{duration:ms,fill:'both',easing:'cubic-bezier(.42,0,.16,1)'});
    animations.push(a);
    return a;
  }
  if(!reduced){
    const edge=innerWidth<700 ? 10 : 22;
    const gap=parseFloat(getComputedStyle(card.parentNode).gap);
    for(const neighbor of card.parentNode.children){
      if(neighbor.hidden) continue;
      const r=neighbor.getBoundingClientRect();
      if(r.bottom<0 || r.top>innerHeight) continue;
      const copy=neighbor.cloneNode(true);
      copy.querySelector('img').loading='eager';
      Object.assign(copy.style,{position:'absolute',left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
      find('.surround').append(copy);
      if(neighbor===card){
        animate(copy,[{opacity:1},{opacity:0}],170);
        continue;
      }
      let x=0,y=0;
      if(r.top<slot.top-1) y=Math.min(0,edge-slot.top+gap);
      else if(r.top>slot.top+1) y=Math.max(0,innerHeight-edge-slot.bottom-gap);
      else if(r.left<slot.left) x=edge-slot.left+gap;
      else x=innerWidth-edge-slot.right-gap;
      animate(copy,[{transform:'none',opacity:1},{transform:'translate('+x+'px,'+y+'px)',opacity:.48}],600);
    }
  }
  poster.src=img.src;
  poster.alt=img.alt;
  document.body.append(layer);
  layer.showModal();
  history.pushState({galleryLevel:id},'');
  function position(){
    const rect=find('.cover').getBoundingClientRect();
    const ratio=(img.naturalWidth || 16)/(img.naturalHeight || 9);
    const fitted=r=>Math.min(r.width,r.height*ratio);
    const source=closing ? img.getBoundingClientRect() : origin;
    const dx=source.left+source.width/2-rect.left-rect.width/2;
    const dy=source.top+source.height/2-rect.top-rect.height/2;
    return 'translate('+dx+'px,'+dy+'px) scale('+fitted(source)/fitted(rect)+')';
  }
  const opening=position();
  flight=animate(find('.cover'),[{transform:opening},{transform:'none'}]);
  animate(find('.level-bar'),[{opacity:0},{opacity:0,offset:.7},{opacity:1}]);
  if(img.src!==new URL(imagePath(image),location.href).href){
    const capture=new Image();
    capture.alt='';
    capture.src=imagePath(image);
    capture.onload=()=>{
      if(closing) return;
      find('.cover').append(capture);
      animate(capture,[{opacity:0},{opacity:1}],reduced?0:170);
    };
  }
  flight.onfinish=()=>{
    if(closing) return;
    arrived=true;
    layer.classList.add('landed');
    reveal();
  };
  function reveal(){
    if(!arrived || !drawn || closing || !player) return;
    clearTimeout(timeout);
    layer.classList.add('live');
    player.frame.focus({preventScroll:true});
    player.resume();
  }
  function dispose(){
    clearTimeout(timeout);
    player?.destroy();
    player=null;
  }
  function fail(){
    if(closing) return;
    dispose();
    layer.classList.remove('live');
    status.textContent='Unable to start this level.';
    retry.hidden=still.hidden=false;
  }
  async function start(){
    const token=++attempt;
    retry.hidden=still.hidden=true;
    drawn=false;
    status.textContent='Loading '+launchTitles[id]+'…';
    timeout=setTimeout(fail,45000);
    try{
      const {mountPlayer}=await import('./engine/embed.js');
      if(closing || token!==attempt || !retry.hidden) return;
      player=mountPlayer(host,{src:'engine/?level='+encodeURIComponent(id),
        title:launchTitles[id],autoHeight:false});
    }catch(e){console.error(e);fail()}
  }
  host.addEventListener('player-state',e=>{
    if(player && e.detail.instanceId===player.instanceId && e.detail.state==='error') fail();
  });
  window.addEventListener('message',e=>{
    if(!player || e.origin!==location.origin || e.source!==player.frame.contentWindow ||
       e.data?.type!=='wf-gallery' || e.data.instance!==player.instanceId) return;
    if(e.data.event==='frame'){drawn=true;reveal()}
    if(e.data.event==='close') close();
  },{signal});
  function close(fromHistory=false,showStill=false){
    if(closing) return;
    closing=true;
    session.abort();
    layer.classList.remove('live','landed');
    layer.classList.add('leaving');
    dispose();
    if(!fromHistory && history.state?.galleryLevel===id) history.back();
    const finish=()=>{
      layer.close();
      layer.remove();
      currentLevel=null;
      button.focus({preventScroll:true});
      if(showStill) zoom.click();
    };
    if(reduced) return finish();
    flight.effect.setKeyframes([{transform:position()},{transform:'none'}]);
    for(const a of animations){
      a.onfinish=null;
      a.playbackRate=-680/440;
      a.play();
    }
    Promise.all(animations.map(a=>a.finished)).then(finish);
  }
  find('.return').onclick=()=>close();
  retry.onclick=start;
  still.onclick=()=>close(false,true);
  layer.oncancel=e=>{e.preventDefault();close()};
  window.addEventListener('popstate',()=>close(true),{signal});
  window.addEventListener('resize',()=>{
    if(!arrived) animations.forEach(a=>a.finish());
    // Cloned rows were measured in the previous orientation.
    find('.surround').hidden=true;
  },{signal});
  start();
}
