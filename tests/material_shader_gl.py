"""Live GLX verification. Run tests/build_material_shader_fixture.sh first."""
import os
from pathlib import Path
import socket
import subprocess
import sys
from PIL import Image, ImageChops
from debug_bridge_client import BridgeClient

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build-docker/shader-test'
VS = """layout(location=0) in vec3 pos;
layout(location=2) in vec2 uv;
out vec2 coord;
uniform mat4 u_mvp;
void main(){ coord=uv; gl_Position=u_mvp*vec4(pos,1); }"""
FS = """in vec2 coord;
out vec4 frag;
uniform sampler2D u_tex, u_relief;
uniform vec4 u_reliefUV;
uniform vec3 u_impasto;
void main(){
    vec3 base=texture(u_tex,coord).rgb;
    vec3 relief=texture(u_relief,coord*u_reliefUV.xy+u_reliefUV.zw).rgb;
    frag=vec4(0.02*base.r,0.8+0.1*relief.g,0.1*u_impasto.z,1);
}"""


def exercise(engine, static):
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port = s.getsockname()[1]
    prefix = 'static' if static else 'stream'
    cmd = [engine, '-L'+str(OUT/'midnight_painters-standalone.iff'), '-rate20',
           '-width=960','-height=540','--no-fps','--vram-width=4096','--vram-height=2048',
           '--vram-slot-width=2048','--vram-slot-height=1024','--vram-perm-width=2048',
           '--vram-perm-height=2048','--debug-bind','127.0.0.1','--debug-port',str(port),
           f'--static-mesh={static}', '--static-mesh-bake-budget=0']
    with (OUT/(prefix+'.log')).open('w') as log:
        proc = subprocess.Popen(cmd,cwd=ROOT/'wfsource/source/game',stdout=log,stderr=log,
                                env=dict(os.environ,WF_WALL_CLOCK="2026-12-12T10:05:00@0",WF_REST_PORT='0'))
        try:
            client = BridgeClient(port=port,timeout=15)
            client.set_mailbox(690,1)

            def capture(name):
                # Reload acknowledges the program swap before the front buffer
                # catches up. Drain queued frames before sampling the new draw.
                for label in ('settle', 'settle', 'settle', name):
                    path = OUT/f'{prefix}-{label}.png'
                    client.send({'op':'screenshot','filename':str(path)})
                    msg = client.wait_for(lambda m:m.get('op') in ('screenshot_done','error'),timeout=15)
                    assert msg and msg['op']=='screenshot_done', msg
                # Compare only opaque panel interiors. The HUD and moving scenery
                # outside the panels are independent of the material programs.
                frame = Image.open(path).convert('RGB')
                assert frame.size == (960,540)
                panels = Image.new('RGB', (6*120,240))
                for i in range(6):
                    x = 18 + 159*i
                    panels.paste(frame.crop((x,150,x+120,390)),(120*i,0))
                return panels

            capture('warmup')
            before = capture('before')
            assert client.material_shader('IMPA','green',VS,FS)['op']=='shader_reloaded'
            green = capture('green')
            failed = client.material_shader('IMPA','broken',VS,'broken')
            assert failed['op']=='error' and 'fragment' in failed['log'],failed
            assert client.material_shader('IMPA','missing',VS,'out vec4 frag;void main(){frag=vec4(1);}')['op']=='error'
            wrong = FS.replace('vec3 u_impasto', 'vec2 u_impasto').replace('u_impasto.z','u_impasto.y')
            assert client.material_shader('IMPA','wrong-type',VS,wrong)['op']=='error'
            assert client.material_shader('FAKE','unknown',VS,FS)['op']=='error'
            after = capture('after-error')
            assert client.material_shader('IMPA','reset')['op']=='shader_reloaded'
            reset = capture('reset')
            client.close()
            delta = ImageChops.difference(before, green)
            print(prefix,'changed bounds',delta.getbbox(),flush=True)
            for i in range(6):
                bounds = (i*120,0,i*120+120,240)
                changed = delta.crop(bounds).getbbox() is not None
                assert changed == (1 <= i <= 4), (prefix,i,changed)
                low,high = before.crop(bounds).getextrema()[0]
                assert (high-low > 8) == (1 <= i <= 3), (prefix,i,low,high)
            for i in (4,5):
                assert before.crop((0,0,120,240)).tobytes() == before.crop((i*120,0,i*120+120,240)).tobytes()
            assert ImageChops.difference(green,after).getbbox() is None
            assert ImageChops.difference(before,reset).getbbox() is None
            return before
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__=='__main__':
    binary = str(Path(sys.argv[1]).resolve())
    a,b = [exercise(binary, mode) for mode in (0,1)]
    peak = max(high for low, high in ImageChops.difference(a,b).getextrema())
    print('static/stream maximum channel difference',peak)
    assert peak <= 2
