// Controls live inside the player frame so they also work in fullscreen.
export function bindActions({buttons,hint}) {
  document.body.classList.add('study');
  document.getElementById('help').textContent = hint;
  // The shared player's pointer handlers read data-code on each press.
  const actions = Object.entries(buttons);
  document.querySelectorAll('.actions [data-code]').forEach((element,i) => {
    if (i>=actions.length) {
      element.remove();
      return;
    }
    const [code,label] = actions[i];
    element.dataset.code = code;
    element.title = label;
    element.setAttribute('aria-label',label);
    element.querySelector('.caption').textContent = label;
    element.classList.toggle('primary',i===actions.length-1);
  });

  // A quick tap can start and end between engine ticks. Hold only these
  // synthetic actions until the director records the press in mailbox 716.
  const masks = {Space:1,ArrowUp:2048,ArrowDown:4096};
  const waiting = new Set(), pending = new Set();
  window.addEventListener('keydown', e => {
    pending.delete(e.code);
    if (e.bgpSynthetic && buttons[e.code]) waiting.add(e.code);
  },true);
  window.addEventListener('keyup', e => {
    if (e.bgpSynthetic && waiting.has(e.code)) {
      pending.add(e.code);
      e.stopImmediatePropagation();
    }
  },true);
  function release(code) {
    waiting.delete(code);
    if (!pending.delete(code)) return;
    const event = new KeyboardEvent('keyup',{code,key:code,bubbles:true,cancelable:true});
    event.bgpSynthetic = true;
    window.dispatchEvent(event);
  }
  return {
    tick() {
      if (!waiting.size) return;
      const held = window.Module._wf_read_mailbox(716);
      for (const code of waiting) if (held & masks[code]) release(code);
    },
    clear() { waiting.forEach(release); }
  };
}

function strip() {
  const bar = document.createElement('div');
  bar.className = 'study-controls';
  document.querySelector('#stage').append(bar);
  return bar;
}

export function button(parent, label, action) {
  const el = document.createElement('button');
  el.textContent = label;
  el.onpointerdown = event => event.preventDefault();
  el.onclick = () => {
    if (document.activeElement.id!=='canvas') document.getElementById('focus').click();
    action();
  };
  parent.append(el);
  return el;
}

// The player can suspend the canvas on blur independently of the visitor
// holding a frame. Only the next completed engine tick may consume a step.
export function transport() {
  const bar = strip();
  const counter = document.createElement('span');
  bar.append(counter);
  let held = false, stepping = false, suspended = false, stopped = false, frame = 0;
  function sync() {
    const stop = suspended || (held && !stepping);
    if (stopped === stop) return;
    stopped = stop;
    if (stop) window.Module.pauseMainLoop();
    else window.Module.resumeMainLoop();
  }
  const play = button(bar, 'Pause', () => {
    held = !held;
    stepping = false;
    play.textContent = held ? 'Resume' : 'Pause';
    next.disabled = !held;
    sync();
  });
  const next = button(bar, 'Step +1', () => {
    next.disabled = stepping = true;
    sync();
  });
  next.disabled = true;
  return {
    pause(value) {
      suspended = value;
      sync();
    },
    tick() {
      counter.textContent = 'Frame ' + ++frame;
      if (stepping) {
        stepping = next.disabled = false;
        sync();
      }
    }
  };
}

export function slider(label, min, max) {
  const gauge = document.createElement('input');
  Object.assign(gauge,{type:'range',min,max,step:'0.01'});
  gauge.setAttribute('aria-label',label);
  // Native ranges need the default mousedown action. Return focus after
  // that action so the shared player continues ticking throughout a drag.
  gauge.onfocus = () => requestAnimationFrame(()=>{
    if (document.activeElement===gauge) document.getElementById('focus').click();
  });
  return gauge;
}

// Mailbox 730 requests a size. The director copies the actor's three scale
// values back to 732–734, after writing the render scale on each axis.
function pineConsole(code) {
  const bar = strip();
  bar.classList.add('pine-console');
  const row = document.createElement('div');
  const gauge = slider('Center pine scale',.5,1.5);
  gauge.oninput = () => {
    window.Module._wf_write_mailbox(712,1);
    window.Module._wf_write_mailbox(730,gauge.valueAsNumber);
  };
  const value = document.createElement('span');
  const source = document.createElement('pre');
  source.textContent = code+'\n';
  const call = document.createElement('b');
  source.append(call);
  const toggle = button(row,'zForth',()=>{
    source.hidden = !source.hidden;
    toggle.setAttribute('aria-expanded',String(!source.hidden));
  });
  function layout() {
    source.hidden = innerWidth<500 && innerHeight<innerWidth*9/16+220;
    toggle.setAttribute('aria-expanded',String(!source.hidden));
  }
  layout();
  window.addEventListener('resize',layout);
  row.append(gauge,value);
  bar.append(row,source);
  return {
    init() {
      const params = new URLSearchParams(location.search);
      const scale = Number(params.get('scale'));
      if (scale>=.5 && scale<=1.5) window.Module._wf_write_mailbox(730,scale);
      if (params.get('auto')==='false') window.Module._wf_write_mailbox(712,1);
    },
    tick() {
      const scale = window.Module._wf_read_mailbox(732).toFixed(2);
      if (value.textContent===scale+'×') return;
      value.textContent = scale+'×';
      call.textContent = scale+' resize';
      gauge.value = scale;
    }
  };
}

// The wreck's height and the host gauge share the level's depth mailbox.
// A slider movement writes back to the same running simulation.
function diveConsole() {
  const bar = strip();
  const label = document.createElement('span');
  const gauge = slider('Depth in metres',0,8);
  gauge.oninput = () => window.Module._wf_write_mailbox(730, gauge.valueAsNumber);
  bar.append(label, gauge);
  return () => {
    const depth = window.Module._wf_read_mailbox(730);
    label.textContent = 'Depth ' + depth.toFixed(1) + ' m';
    gauge.value = depth;
  };
}

// The slider asks for a number of figures in mailbox 736. The level stores it in
// its settings and drops a new pile. Physics never skips a step: when a step takes
// longer than 1/60 s the engine runs one per frame, so the pile falls more slowly.
function ragdollPile() {
  const bar = strip();
  const label = document.createElement('span');
  const gauge = slider('Number of figures',1,160);
  gauge.step = '1';
  gauge.value = '10';
  gauge.onchange = () => window.Module._wf_write_mailbox(736,gauge.valueAsNumber);
  bar.append(label,gauge);
  let frames = 0, since = performance.now(), slow = '';
  return () => {
    const now = performance.now();
    if (++frames && now-since>1000) {
      const speed = frames*1000/(now-since)/60;
      slow = gauge.valueAsNumber>10 && speed<.9 ? ' · slow motion, about '+speed.toFixed(speed<.1 ? 2 : 1)+'× speed' : '';
      frames = 0;
      since = now;
    }
    const text = gauge.value+(gauge.value==='1' ? ' figure' : ' figures')+slow;
    if (label.textContent!==text) label.textContent = text;
  };
}

function blockStack() {
  const canvas = document.getElementById('canvas');
  canvas.style.cursor = 'crosshair';
  canvas.addEventListener('click', event=>{
    // Intersect the viewing ray with the front of the stack in study_striker.py.
    const box = canvas.getBoundingClientRect();
    const right = (event.clientX-box.left-box.width/2)/box.height;
    const up = .5-(event.clientY-box.top)/box.height;
    const pan = Math.atan2(.82,5.6);
    const tilt = Math.atan2(3-1.32,Math.hypot(.82,5.6));
    const focal = Math.sqrt(3)/2;
    const forward = focal*Math.cos(tilt)+up*Math.sin(tilt);
    const distance = (5.6-.435)/(forward*Math.cos(pan)+right*Math.sin(pan));
    const height = 3 + distance*(up*Math.cos(tilt)-focal*Math.sin(tilt));
    window.Module._wf_write_mailbox(741,Math.max(.74,height));
  });
}

function hatchery() {
  const bar = strip();
  const canvas = document.getElementById('canvas');
  const hatch = document.querySelector('.actions [data-code="Space"]');
  // The four cup centers project to 18%, 39%, 61% and 82% of the fixed view.
  canvas.addEventListener('click',event=>{
    const rect = canvas.getBoundingClientRect();
    const x = (event.clientX-rect.left)/rect.width;
    const y = (event.clientY-rect.top)/rect.height;
    if (x<.07 || x>=.93 || y<.14 || y>.80) return;
    const cup = 1+Math.floor((x-.07)/.215);
    if (y<.48 && !window.Module._wf_read_mailbox(730+cup)) return;
    window.Module._wf_write_mailbox(735,cup);
  });
  return {tick() {
    const count = window.Module._wf_read_mailbox(730);
    const next = window.Module._wf_read_mailbox(713) ? 'orange' : 'blue';
    const text = count+' / 4 · Next shell '+next;
    if (text===bar.textContent) return;
    bar.textContent = text;
    hatch.title = count===4 ? 'Clear' : 'Hatch';
    hatch.setAttribute('aria-label',hatch.title);
    hatch.querySelector('.caption').textContent = hatch.title;
  }};
}

// Read only the thumbnail from the level's own About record. The locator
// and the RGB layout are defined in scripts/about_art.py.
function cabinet(data) {
  const view = new DataView(data.buffer,data.byteOffset,data.length);
  const sector = 2048;
  const u32 = at => view.getUint32(at,true);
  const u16 = at => view.getUint16(at,true);
  const end = sector + 8 + u32(sector+4);
  const text = (at,n) => new TextDecoder().decode(data.subarray(at,at+n));
  for (let at=sector+44; at+12<=end; at+=4) {
    if (text(at,4)!=='ABUT') continue;
    const chunk = sector + u32(at+4);
    const p = chunk + 8, size = u32(chunk+4);
    const w = u16(p+4), h = u16(p+6);
    const n = data[p+8], v = data[p+9];
    const start = (10+n+v+3) & ~3;
    if (text(chunk,4)!=='ABUT' || ![1,2].includes(u16(p)) || u16(p+2)!==1 ||
        !w || !h || w*h>2048*2048 || start+w*h*3>size || p+size>data.length) break;
    const bar = strip();
    const card = document.createElement('div');
    const title = document.createElement('strong');
    title.textContent = text(p+10,n)+' · v'+text(p+10+n,v);
    const thumb = document.createElement('canvas');
    thumb.width = w;
    thumb.height = h;
    const ctx = thumb.getContext('2d'), image = ctx.createImageData(w,h);
    for (let i=0, j=p+start; i<image.data.length; i+=4) {
      image.data[i] = data[j++];
      image.data[i+1] = data[j++];
      image.data[i+2] = data[j++];
      image.data[i+3] = 255;
    }
    ctx.putImageData(image,0,0);
    card.hidden = true;
    card.append(thumb,title);
    bar.append(card);
    const open = button(bar, 'About', () => {
      card.hidden = !card.hidden;
      open.textContent = card.hidden ? 'About' : 'Close';
      open.setAttribute('aria-expanded',String(!card.hidden));
    });
    return;
  }
  throw Error('Missing or invalid level artwork');
}

function recording() {
  const bar = strip();
  bar.classList.add('comparison');
  const movie = document.createElement('video');
  movie.controls = movie.playsInline = movie.hidden = true;
  movie.setAttribute('aria-label','Desktop engine recording of The flipbook');
  bar.append(movie);
  const toggle = button(bar, 'Watch desktop capture', () => {
    movie.hidden = !movie.hidden;
    bar.parentElement.classList.toggle('comparing',!movie.hidden);
    toggle.textContent = movie.hidden ? 'Watch desktop capture' : 'Close capture';
    if (movie.hidden) movie.pause();
    else {
      if (!movie.src) movie.src = 'study_flipbook.mp4';
      movie.play().catch(() => {}); // Native playback controls remain available.
    }
  });
}

// Only the level writes the Palette property. Reflect the value it reads back,
// so Space, Reset and a direct choice always agree with the visible petals.
function bloomSettings() {
  const panel = strip();
  panel.classList.add('bloom-settings');
  const canvas = document.getElementById('canvas');
  new ResizeObserver(()=>{
    panel.style.top = (canvas.offsetTop + canvas.offsetHeight/2)+'px';
  }).observe(canvas);
  panel.innerHTML = '<strong>Level settings</strong><fieldset><legend>Palette</legend></fieldset>';
  const field = panel.querySelector('fieldset');
  const choices = ['Scarlet','Rose','Apricot','Golden','Violet','Ivory'].map((name,i)=>{
    const option = button(field,name,()=>window.Module._wf_write_mailbox(730,i+1));
    option.style.setProperty('--petal',['#ef4128','#ff7f9e','#ffab65','#ffc82e','#bf8cff','#faf1da'][i]);
    return option;
  });
  let selected = -1;
  return {tick() {
    const current = window.Module._wf_read_mailbox(731);
    if (selected===current) return;
    selected=current;
    choices.forEach((choice,i)=>choice.setAttribute('aria-pressed',String(i===current)));
  }};
}

// The level owns the swim and cancels Demo on real input. Only write on
// opening or an explicit toggle, so release and resume stay in manual mode.
function arowanaDemo() {
  const mode = 787;
  let restart = false;
  const active = () => window.Module._wf_read_mailbox(mode) !== 0;
  const toggle = button(strip(), 'Demo', () => {
    if (active()) window.Module._wf_write_mailbox(mode, 0);
    else restart = !restart;
  });
  return {
    init() { window.Module._wf_write_mailbox(mode, 1); },
    tick() {
      // 700 holds the last physical buttons. Wait out a held direction.
      if (restart && !window.Module._wf_read_mailbox(700)) {
        window.Module._wf_write_mailbox(mode, 1);
        restart = false;
      }
      const pressed = String(active());
      if (toggle.getAttribute('aria-pressed') !== pressed)
        toggle.setAttribute('aria-pressed', pressed);
    }
  };
}

export function studyControls(id, data, load, study) {
  if (id==='aquarium_arowana') return arowanaDemo();
  if (id==='study_bloom') return bloomSettings();
  if (id==='scalecard') return pineConsole(study.code);
  if (id==='study_impact') return transport();
  if (id==='study_depth') return {tick:diveConsole()};
  if (id==='study_hatchery') return hatchery();
  if (id==='study_ragdoll_pile') return {tick:ragdollPile()};
  if (id==='study_striker') blockStack();
  if (id==='study_cabinet') cabinet(data);
  if (id==='study_flipbook') recording();
  if (id==='study_circus') {
    const bar = strip();
    return {tick() {
      if (bar.textContent) return;
      bar.textContent = load.bytes.toLocaleString()+' bytes · '+Math.round(load.download)+
        ' ms download · '+Math.round(performance.now()-load.start)+' ms to first frame';
    }};
  }
}
