// Preview adapter for the shared player. Keep the engine and its preload files intact.
import {studies} from './studies.js';
import {drawMeter} from './meter.js';
const query = new URLSearchParams(location.search);
const id = query.get('level');
const send = event => parent.postMessage({type:'wf-gallery', event, instance:query.get('instance')},location.origin);
window.addEventListener('keydown', e=>{
  if(e.key==='Escape' && !document.fullscreenElement && !document.webkitFullscreenElement &&
     document.querySelector('#menu').hidden){
    e.preventDefault();
    e.stopImmediatePropagation();
    send('close');
  }
},true);

async function fetchLevel(path){
  const response = await fetch(path);
  if(!response.ok) throw Error('Level download failed');
  const data = response.body.pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(data).arrayBuffer());
}

export function createAdapter(){
  return {
    async start({canvas,config,ready,error,progress}){
      if(!Object.hasOwn(config.levels,id)) throw Error('Unlisted level');
      const file = config.files[id];
      const bytes = file ? fetchLevel(file).catch(e=>{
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
          if (measure) {
            const {calls,triangles,assignments} = measure();
            const label = studies[id].meter === 'lights' ? assignments+' lamp assignments · '+calls+' draws' : calls+' draws · '+triangles+' triangles';
            if (counts.textContent !== label) counts.textContent = label;
          }
          if(presented) return;
          presented=true;
          send('frame');
        },
        async onRuntimeInitialized(){
          try{
            if(bytes){
              const data=await bytes;
              if(!data) return;
              window.Module.FS_createDataFile('/'+id+'-standalone.iff',null,data,true,true,true);
            }
            window.Module.callMain(config.arguments);
            ready();
          }catch(e){error('Could not load the level.',e)}
        }
      };
      const script = document.createElement('script');
      script.src='wf_game.js';
      script.onerror=()=>error('Could not download the engine.');
      document.body.append(script);
    },
    pause(){window.Module?.pauseMainLoop?.()},
    resume(){window.Module?.resumeMainLoop?.()},
    release(){},
    capabilities:{webgl2:true,fidelity:false}
  };
}
