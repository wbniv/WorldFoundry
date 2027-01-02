import subprocess,sys,json,time
from playwright.sync_api import sync_playwright
JS='''async start=>{
 const c=new AudioContext(), b=await c.decodeAudioData(await (await fetch('/v2/play/king.mp3')).arrayBuffer());
 const s=c.createBufferSource(), sp=c.createChannelSplitter(2), an=[0,1].map(()=>{const a=c.createAnalyser();a.fftSize=4096;a.smoothingTimeConstant=0;return a});
 s.buffer=b; s.connect(c.destination); s.connect(sp); an.forEach((a,i)=>sp.connect(a,i));
 const HZ=[32,70,150,330,710,1550,3350,7300,16000],W=[32,60,111,206,384,716,1332,2480,4617,8595,16000],d=new Float32Array(2048);
 const bands=(a,e)=>{a.getFloatFrequencyData(d);const k=e.map(f=>Math.ceil(f*4096/c.sampleRate));return e.slice(1).map((_,i)=>{let p=0;for(let j=k[i];j<k[i+1];j++)p+=10**(d[j]/10);return 10*Math.log10(Math.max(1e-9,p*2/.3046))})};
 const cl=x=>Math.max(0,Math.min(1,x)); window.seen=[]; window.cost=[];
 const t=()=>{const q=performance.now(),l=bands(an[0],HZ),r=bands(an[1],HZ),v=l.map((x,i)=>cl((Math.max(x,r[i])+58+1.25*i)/50));
  v.forEach((x,i)=>Module._wf_write_mailbox(600+i,x)); an.forEach((a,ch)=>bands(a,W).forEach((x,i)=>Module._wf_write_mailbox(620+ch*10+i,cl((x+65)/60))));
  window.cost.push(performance.now()-q); window.seen.push(v); requestAnimationFrame(t)};
 s.start(0,start); window.ac=c; window.t0=c.currentTime; t(); return [c.state,c.sampleRate,b.duration]}'''
srv=subprocess.Popen([sys.executable,'-m','http.server','17829','--bind','127.0.0.1','--directory',sys.argv[1]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
    for id in ('crab_tanks','crab_choir','signal_cathedral'):
      pg=b.new_page(viewport={'width':1280,'height':800}); pg.set_default_timeout(40000)
      errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
      for _ in range(40):
        try: pg.goto(f'http://127.0.0.1:17829/v2/play/?demo={id}'); break
        except Exception: pg.wait_for_timeout(100)
      pg.locator(f'#demos article[data-level={id}] .photo').click(); pg.wait_for_selector('#level-view.live'); f=pg.locator('iframe').element_handle().content_frame()
      pg.screenshot(path=f'pr-{id}-quiet.png')
      print(id,f.evaluate(JS,38)); f.wait_for_function('ac.currentTime-t0>4')
      pg.screenshot(path=f'pr-{id}-loud.png')
      print('  ',f.evaluate('''()=>({n:seen.length,max:[...Array(8).keys()].map(i=>+Math.max(...seen.map(s=>s[i])).toFixed(2)),min:[...Array(8).keys()].map(i=>+Math.min(...seen.slice(5).map(s=>s[i])).toFixed(2)),box:[...Array(8).keys()].map(i=>+Module._wf_read_mailbox(600+i).toFixed(2)),ms:+(cost.reduce((a,b)=>a+b)/cost.length).toFixed(3)})'''),errs); pg.close()
    b.close()
finally: srv.terminate()
