// Loaded only by the protected web build. Static file previews keep their lightbox.
function enableLevel({card,id,image,img,button}){
  if(!id || !Object.hasOwn(launchTitles,id)) return;
  card.classList.add('playable');
  if(musicLevels.includes(id)) card.classList.add('with-music');
  card.dataset.level=id;
  const zoom=document.createElement('button');
  zoom.className='enlarge';
  zoom.setAttribute('aria-label','Enlarge '+launchTitles[id]);
  zoom.textContent='⤢';
  zoom.onclick=button.onclick;
  const label='Play '+launchTitles[id]+(musicLevels.includes(id) ? ' with music' : '');
  button.setAttribute('aria-label',label);
  button.title=label;
  card.append(zoom);
  button.onclick=()=>launch({card,button,img,image,id,zoom});
  card.addEventListener('click',e=>{
    if(!e.target.closest('button,a,input,pre') && !window.getSelection().toString()) button.click();
  });
}

let currentLevel;
function launch({card,button,img,image,id,zoom}){
  if(currentLevel) return;
  // The click on the card is what lets the page make sound. The level's player picks this up.
  window.galleryAudio=musicLevels.includes(id) && window.AudioContext ? new AudioContext() : null;
  galleryAudio?.resume();
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const session=new AbortController();
  currentLevel=session;
  const {signal}=session;
  const layer=document.createElement('dialog');
  layer.id='level-view';
  if(id==='scalecard') layer.classList.add('pines');
  if(musicLevels.includes(id)) layer.classList.add('music-level');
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
  poster.src=currentPhoto(card,img);
  poster.alt=img.alt;
  document.body.append(layer);
  layer.showModal();
  // Put the page back ourselves. The browser's own restoring can land over a hundred pixels off.
  const place={top:scrollY,width:innerWidth};
  history.scrollRestoration='manual';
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
      const params=new URLSearchParams({level:id});
      if(id==='scalecard'){
        params.set('scale',card.querySelector('input').value);
        params.set('auto',card.querySelector('.pine-sample button').getAttribute('aria-pressed'));
      }
      player=mountPlayer(host,{src:'engine/?'+params,
        title:launchTitles[id],autoHeight:false});
    }catch(e){console.error(e);fail()}
  }
  host.addEventListener('player-state',e=>{
    if(player && e.detail.instanceId===player.instanceId && e.detail.state==='error') fail();
  });
  window.addEventListener('message',e=>{
    if(!player || e.origin!==location.origin || e.source!==player.frame.contentWindow ||
       e.data?.type!=='wf-gallery' || e.data.instance!==player.instanceId) return;
    if(e.data.event==='progress' && !drawn) status.textContent=e.data.message;
    if(e.data.event==='frame'){drawn=true;reveal()}
    if(e.data.event==='close') close();
  },{signal});
  function close(fromHistory=false,showStill=false){
    if(closing) return;
    closing=true;
    if(innerWidth===place.width) window.scrollTo({top:place.top,behavior:'instant'});
    else card.scrollIntoView({block:'center',behavior:'instant'});
    session.abort();
    galleryAudio?.close();
    window.galleryAudio=null;
    layer.classList.remove('live','landed');
    layer.classList.add('leaving');
    dispose();
    const remember=()=>setTimeout(()=>{if(!currentLevel || currentLevel===session) history.scrollRestoration='auto'});
    if(!fromHistory && history.state?.galleryLevel===id){
      window.addEventListener('popstate',remember,{once:true});
      history.back();
    }else remember();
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
