#!/usr/bin/env python3
"""Run the owned Release soak and restore only the preferences changed here."""
import json,subprocess,sys
from pathlib import Path
base=Path(__file__).resolve().parent;out=base/'release-soak';out.mkdir(exist_ok=True)
source=Path('docs/diagnostics/chromecast-screensaver-select-J-821b2b666c27/screensaver.json')
state=json.loads(source.read_text());fields={f['key']:f for f in state['screensaver']['content_settings']['settings'] if 'key' in f}
saved={fields[k]['wire_id']:fields[k]['value'] for k in ['Growth speed','Hold seconds']}
(out/'saved-preferences.json').write_text(json.dumps({'settings':saved,'restore_component':'org.worldfoundry.seahorsegrid/org.worldfoundry.screensaver.SeahorseGridDreamService'},indent=2)+'\n')
def task(name,*args,required=True):
 p=subprocess.run(['task',*args,'DEVICE=chromecast-test-02'],capture_output=True,text=True);(out/(name+'.log')).write_text(p.stdout+p.stderr)
 print(name,p.returncode,flush=True)
 if required and p.returncode:raise RuntimeError(p.stderr)
try:
 task('set-speed','chromecast:screensaver-setting','SETTING_ID=31.131','VALUE=6')
 task('set-hold','chromecast:screensaver-setting','SETTING_ID=31.140','VALUE=5')
 subprocess.run([sys.executable,str(base/'measure-planted.py'),'--device','chromecast-test-02','--name','release-soak','--target','51','--duration','3600','--apk','/home/will/WorldFoundry-wbniv/build-docker/runtime-editing-android/planted-release-followups.apk'],check=True)
finally:
 job=out/'job.txt'
 if job.exists():
  subprocess.run(['task','chromecast:input:finish','JOB='+job.read_text().strip()],capture_output=True,text=True)
  subprocess.run(['task','chromecast:watch','JOB='+job.read_text().strip()],capture_output=True,text=True)
 task('restore-provider','chromecast:screensaver-select','COMPONENT=org.worldfoundry.plantedtank/org.worldfoundry.screensaver.PlantedTankDreamService',required=False)
 for wire,value in saved.items():task('restore-'+wire,'chromecast:screensaver-setting','SETTING_ID='+wire,'VALUE='+str(value),required=False)
 task('restore-selection','chromecast:screensaver-select','COMPONENT=org.worldfoundry.seahorsegrid/org.worldfoundry.screensaver.SeahorseGridDreamService',required=False)
