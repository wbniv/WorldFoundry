import {button,slider} from './study-controls.js';

// Both canvases run the same standalone IFF. Each frame has its own SDL,
// WebGL and Emscripten globals. Input stays with the first player.
export function pairedView(canvas, id, bytes, args, error) {
  const compare = id === 'impasto_study';
  const box = document.createElement('div');
  box.className = 'paired-view ' + (compare ? 'paint-view' : 'reverse-view');
  const frame = document.createElement('iframe');
  frame.title = compare ? 'Ordinary texture' : 'Reverse camera';
  frame.tabIndex = -1;
  canvas.before(box);
  box.append(canvas, frame);
  const doc = frame.contentDocument;
  doc.body.style.cssText = 'margin:0;overflow:hidden';
  const other = doc.createElement('canvas');
  other.id = 'canvas';
  other.style.cssText = 'display:block;width:100vw;height:100vh';
  doc.body.append(other);
  const switches = new Map();
  if (compare) {
    const settings = document.createElement('div');
    settings.className = 'paint-options';
    for (const [cell,label] of [[722,'Camera'],[723,'Flow'],[724,'Light'],[725,'Relief']]) {
      const toggle = button(settings,label,()=>{
        const game = window.Module;
        game._wf_write_mailbox(cell,1-game._wf_read_mailbox(cell));
      });
      switches.set(cell,toggle);
    }
    box.append(settings);
    const range = slider('Ordinary texture share',0,100);
    range.step = '1';
    range.value = 50;
    range.oninput = () => {
      box.style.setProperty('--split', range.value + '%');
      range.setAttribute('aria-valuetext',range.value + '% ordinary, ' + (100-range.value) + '% impasto');
    };
    range.oninput();
    const bar = document.createElement('div');
    bar.className = 'paint-divider';
    bar.append('Ordinary', range, 'Impasto');
    box.append(bar);
    document.getElementById('help').textContent =
      'Drag the divider to compare the same paint. Left toggles camera motion, Right toggles paint flow, Up toggles the light sweep, Space toggles relief, Down resets.';
  }

  let started = false, paused = false, drawn = false;
  const second = frame.contentWindow.Module = {
    canvas:other, noInitialRun:true,
    locateFile:path => new URL(path,location.href).href,
    onAbort:reason => error('Second view stopped.',reason),
    onRuntimeInitialized() {
      try {
        second.FS_createDataFile('/'+id+'-standalone.iff',null,new frame.contentWindow.Uint8Array(bytes),true,true,true);
        second.callMain(args);
        started = true;
        if (paused) second.pauseMainLoop();
      } catch (e) { error('Could not open the second view.',e); }
    },
    preMainLoop() {
      // The first director owns the clock and inputs. The second draws
      // its other camera or the flat treatment from that same state.
      second._wf_write_mailbox(720,1);
      for (const cell of [721,722,723,724]) {
        const value = window.Module._wf_read_mailbox(cell);
        if (!Number.isFinite(value)) return false;
        second._wf_write_mailbox(cell,value);
      }
    },
    postMainLoop() { drawn = true; }
  };
  other.addEventListener('webglcontextlost',()=>error('Second graphics context lost.'));
  const loader = doc.createElement('script');
  loader.src = new URL('wf_game.js',location.href).href;
  loader.onerror = () => error('Could not load the second player.');
  doc.body.append(loader);
  return {
    tick() {
      for (const [cell,toggle] of switches) {
        const pressed = String(window.Module._wf_read_mailbox(cell)===0);
        if (toggle.getAttribute('aria-pressed')!==pressed) toggle.setAttribute('aria-pressed',pressed);
      }
    },
    get waiting() { return !drawn; },
    pause(value) {
      if (paused===value) return;
      paused=value;
      for (const game of started ? [window.Module,second] : [window.Module]) {
        if (paused) game.pauseMainLoop();
        else game.resumeMainLoop();
      }
    }
  };
}
