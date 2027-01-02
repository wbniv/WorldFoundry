// Preview adapter for the shared player. Keep the engine and its preload files intact.
import {mountStudio} from './mount-studio.js';
import {pairedView} from './paired-view.js';
import {studies} from './studies.js';
import {drawMeter} from './meter.js';
import {bindActions,studyControls} from './study-controls.js';
import {music} from './music.js';
import {firstPiece,pieces} from './music-list.js';
const query = new URLSearchParams(location.search);
const id = query.get('level');
const send = (event, message) => parent.postMessage({type:'wf-gallery', event, message, instance:query.get('instance')},location.origin);
window.addEventListener('keydown', e=>{
  if(e.key==='Escape' && !document.fullscreenElement && !document.webkitFullscreenElement &&
     document.querySelector('#menu').hidden){
    e.preventDefault();
    e.stopImmediatePropagation();
    send('close');
  }
},true);

async function fetchLevel(path,load){
  const response = await fetch(path);
  if(!response.ok) throw Error('Level download failed');
  let body = response.body;
  if (id==='study_circus') {
    const total = Number(response.headers.get('Content-Length'));
    body = body.pipeThrough(new TransformStream({
      transform(chunk,controller) {
        load.bytes += chunk.byteLength;
        send('progress','Carousel · '+load.bytes.toLocaleString()+
          (total ? ' / '+total.toLocaleString() : '')+' bytes');
        controller.enqueue(chunk);
      },
      flush() {
        load.download = performance.now()-load.start;
        send('progress','Carousel · Preparing first frame…');
      }
    }));
  }
  const data = body.pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(data).arrayBuffer());
}

export function createAdapter(){
  let controls, actions, band;
  return {
    async start({canvas,config,ready,error,progress}){
      if(!Object.hasOwn(config.levels,id)) throw Error('Unlisted level');
      if (firstPiece[id]) band=music(pieces,firstPiece[id]);
      else if (studies[id]) actions=bindActions(studies[id]);
      const file = config.files[id];
      const load = {bytes:0,start:performance.now()};
      const bytes = file ? fetchLevel(file,load).catch(e=>{
        error('Could not download the level.',e);
        return null;
      }) : null;
      const measure = studies[id]?.meter && drawMeter(canvas);
      let counts;
      if (measure) {
        counts = document.createElement('span');
        counts.className = 'draw-meter';
        document.querySelector('#stage').append(counts);
      }
      let presented=false;
      canvas.addEventListener('webglcontextlost',()=>error('Graphics context lost.'));
      window.Module = {
        canvas, noInitialRun:true, arguments:config.arguments, setStatus:progress,
        locateFile:path=>new URL(path,location.href).href,
        onAbort:detail=>error('Could not start the level.',detail),
        // RunLevelWeb loads the level before registering WebTick. Its first
        // postMainLoop follows StepFrame(true), before browser composition.
        postMainLoop(){
          actions?.tick();
          controls?.tick();
          band?.tick();
          if (measure) {
            const {calls,triangles,assignments} = measure();
            const label = studies[id].meter === 'lights' ? assignments+' lamp assignments · '+calls+' draws' : calls+' draws · '+triangles+' triangles';
            if (counts.textContent !== label) counts.textContent = label;
          }
          if(presented || controls?.waiting) return;
          presented=true;
          send('frame');
        },
        async onRuntimeInitialized(){
          try{
            if(bytes){
              const level=await bytes;
              if(!level) return;
              const data=mountStudio(level,window.FS);
              // Emscripten callMain prepends the program name to its argument array.
              controls=id==='impasto_study' || id==='study_pair'
                ? pairedView(canvas,id,data,config.arguments.slice(),error)
                : studyControls(id,data,load,studies[id]);
              window.Module.FS_createDataFile('/'+id+'-standalone.iff',null,data,true,true,true);
            }
            window.Module.callMain(config.arguments);
            controls?.init?.();
            ready();
          }catch(e){error('Could not load the level.',e)}
        }
      };
      const script = document.createElement('script');
      script.src='wf_game.js';
      script.onerror=()=>error('Could not download the engine.');
      document.body.append(script);
    },
    pause(){band?.hold(true);if (controls?.pause) controls.pause(true); else window.Module?.pauseMainLoop?.()},
    resume(){band?.hold(false);if (controls?.pause) controls.pause(false); else window.Module?.resumeMainLoop?.()},
    release(){actions?.clear()},
    capabilities:{webgl2:true,fidelity:false}
  };
}
