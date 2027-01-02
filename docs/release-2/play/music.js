// Plays a piece and writes its loudness, by frequency, into a sound-reactive level.
// The formulas and mailboxes are those of Homeboard's CrabBands.java and dream_host.cc.
const FFT = 4096;
const BANDS = [32,70,150,330,710,1550,3350,7300,16000];
const WALLS = [32,60,111,206,384,716,1332,2480,4617,8595,16000];
const BLACKMAN = .3046; // mean square of the analyser's window
const clamp = x => Math.max(0,Math.min(1,x));

/** Loudness in dB of each range between edges, from an AnalyserNode spectrum. */
export function loudness(spectrum, rate, edges) {
  const bins = edges.map(hz=>Math.min(FFT/2,Math.ceil(hz*FFT/rate)));
  return edges.slice(1).map((_,i)=>{
    let power = 0;
    for (let k=bins[i];k<bins[i+1];k++) power += 10**(spectrum[k]/10);
    return Math.max(-90,10*Math.log10(Math.max(1e-9,2*power/BLACKMAN)));
  });
}

/** Mailboxes 600 to 607 take the louder side of each band, 620 to 639 the two walls. */
export function levels(left, right, rate) {
  const a = loudness(left,rate,BANDS), b = loudness(right,rate,BANDS);
  const walls = [left,right].flatMap(side=>loudness(side,rate,WALLS).map(db=>clamp((db+65)/60)));
  return {bands:a.map((db,i)=>clamp((Math.max(db,b[i])+58+i*1.25)/50)), walls};
}

function node(parent, tag, className, text='') {
  const el = document.createElement(tag);
  el.className = className;
  el.textContent = text;
  parent.append(el);
  return el;
}

export function music(pieces, first) {
  document.body.classList.add('music');
  const canvas = document.getElementById('canvas');
  const big = node(document.getElementById('stage'),'button','music-start');
  const bar = document.createElement('div');
  bar.className = 'music-bar';
  document.getElementById('touch').prepend(bar);
  const toggle = node(bar,'button','music-toggle');
  const next = node(bar,'button','music-next','Next piece');
  const about = node(bar,'div','music-about');
  const title = node(about,'strong','');
  const credit = node(about,'span','');
  const message = node(about,'span','music-message');
  message.setAttribute('role','status');
  const volume = node(bar,'input','music-volume');
  Object.assign(volume,{type:'range',min:0,max:1,step:.05,value:.8});
  volume.setAttribute('aria-label','Music volume');
  document.getElementById('help').textContent =
    'Play a piece and watch the level follow it. At zero volume the level still moves.';

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const spectra = [new Float32Array(FFT/2),new Float32Array(FFT/2)];
  // The gallery unlocks the sound with the click on the card. Opened on its own, this page needs a press.
  const unlocked = window.parent!==window && window.parent.galleryAudio;
  let state = 'silent', index = pieces.findIndex(piece=>piece.file===first), turn = 0, held = Boolean(unlocked);
  let context, gain, splitter, analysers, source;

  function show(value, text='') {
    state = value;
    const piece = pieces[index];
    document.body.dataset.music = state;
    big.hidden = state!=='silent' && state!=='ended';
    big.textContent = state==='ended' ? '▶ Play again' : '▶ Play with music ♫';
    toggle.hidden = !big.hidden;
    toggle.disabled = state==='loading';
    toggle.textContent = {loading:'Loading…',playing:'❚❚ Pause',failed:'Try again'}[state] || '▶ Play';
    title.textContent = piece.title;
    credit.replaceChildren(piece.credit+' · ');
    const link = document.createElement('a');
    Object.assign(link,{href:piece.page,target:'_blank',rel:'noopener noreferrer'});
    link.innerHTML = '<u></u> <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="6" width="12" height="12" rx="2.5"/><rect x="9" y="3" width="12" height="12" rx="2.5" opacity="0.5"/></svg>';
    link.firstChild.textContent = piece.source;
    credit.append(link);
    message.textContent = text;
    sync();
  }

  // The shared player resumes every suspended context on a click, and a browser can
  // settle two quick calls in either order. Steer back whenever the state changes.
  function sync() {
    if (!context) return;
    const wanted = !held && (state==='playing' || state==='loading');
    gain.gain.value = wanted ? volume.valueAsNumber : 0;
    if (wanted && context.state==='suspended') context.resume().catch(leaving);
    if (!wanted && context.state==='running') context.suspend().catch(leaving);
  }

  // Closing the card also closes the sound, which rejects a resume still waiting.
  function leaving(error) {
    if (context.state!=='closed') throw error;
  }

  function open() {
    context = unlocked || new AudioContext();
    context.onstatechange = sync;
    splitter = context.createChannelSplitter(2);
    gain = context.createGain();
    gain.connect(context.destination);
    // Measured before the volume, so a muted level still moves.
    analysers = [0,1].map(side=>{
      const analyser = context.createAnalyser();
      Object.assign(analyser,{fftSize:FFT,smoothingTimeConstant:0});
      splitter.connect(analyser,side);
      return analyser;
    });
  }

  function silence() {
    if (!source) return;
    source.onended = null;
    source.stop();
    source.disconnect();
    source = null;
  }

  async function start() {
    const mine = ++turn;
    silence();
    show('loading');
    try {
      if (!context) {
        open();
        // Resumed inside the press: browsers refuse sound otherwise.
        if (!unlocked) context.resume().catch(leaving);
      }
      sync();
      const reply = await fetch('music/'+pieces[index].file);
      if (!reply.ok) throw Error('HTTP '+reply.status);
      const buffer = await context.decodeAudioData(await reply.arrayBuffer());
      if (mine!==turn) return;
      source = context.createBufferSource();
      source.buffer = buffer;
      source.connect(gain);
      source.connect(splitter);
      source.onended = () => {source = null;show('ended')};
      source.start();
      show('playing');
    } catch (error) {
      console.warn('Gallery music:',error);
      if (mine===turn) show('failed','The music did not load. The scene works without it.');
    }
  }

  // The shared player pauses the level when the canvas loses focus. Hand it straight back.
  function press(button, action) {
    button.onpointerdown = event=>event.preventDefault();
    button.onclick = () => {
      if (document.activeElement!==canvas) document.getElementById('focus').click();
      action();
    };
  }
  press(big,start);
  press(toggle,()=>{
    if (state==='playing') show('paused');
    else if (state==='paused') show('playing');
    else start();
  });
  press(next,()=>{
    index = (index+1)%pieces.length;
    start();
  });
  volume.oninput = sync;
  volume.onchange = () => document.getElementById('focus').click();
  // Dragging the slider must not stop the level it is being judged by.
  volume.onpointerdown = event => {
    event.preventDefault();
    volume.setPointerCapture(event.pointerId);
    const move = e=>{
      const box = volume.getBoundingClientRect();
      volume.value = (e.clientX-box.left)/box.width;
      volume.oninput();
    };
    move(event);
    volume.onpointermove = move;
  };
  volume.onpointerup = volume.onpointercancel = () => {volume.onpointermove = null};
  show('silent');
  window.addEventListener('pagehide',silence);
  if (unlocked) start();

  return {
    tick() {
      const write = window.Module._wf_write_mailbox;
      let bands, walls;
      if (state==='playing' && context.state==='running') {
        analysers.forEach((analyser,side)=>analyser.getFloatFrequencyData(spectra[side]));
        ({bands,walls} = levels(...spectra,context.sampleRate));
      }
      for (let i=0;i<8;i++) write(600+i,bands ? bands[i] : 0);
      for (let i=0;i<20;i++) write(620+i,walls ? walls[i] : 0);
      write(608,reduced.matches ? 1 : 0);
    },
    // The player calls this when the tab is hidden, the menu opens or the page loses focus.
    hold(value) {
      held = value;
      sync();
    }
  };
}
