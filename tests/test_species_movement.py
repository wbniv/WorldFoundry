"""Trajectory and contact regressions against the actual exported Forth programs."""
import ast
import csv
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import pytest
ROOT=Path(__file__).resolve().parents[1]
BUTTON={'right':8192,'left':16384,'up':2048,'down':4096,'ok':1}

@pytest.fixture(scope='module')
def vm(tmp_path_factory):
    tmp=tmp_path_factory.mktemp('species-vm')
    src=(ROOT/'engine/stubs/scripting_zforth.cc').read_text()
    core=src[src.index('static const char* kCoreBootstrap ='):src.index('void Init(')]
    core=re.sub(r'//[^\n]*','',core)
    definitions=''.join(ast.literal_eval(x) for x in re.findall(r'"(?:\\.|[^"\\])*"',core))
    mailbox=(ROOT/'wfsource/source/mailbox/mailbox.inc').read_text()
    constants={f'INDEXOF_{k}':int(v) for k,v in re.findall(r'MAILBOXENTRY\(\s*(\w+)\s*,\s*(\d+)',mailbox)}
    constants.update({f'JOYSTICK_BUTTON_{k}':1<<i for i,k in enumerate('ABCDEFGHIJK')})
    constants.update({f'JOYSTICK_BUTTON_{k}':1<<i for i,k in enumerate(('UP','DOWN','RIGHT','LEFT'),11)})
    definitions+='\n'+''.join(f': {k} {v} ;\n' for k,v in constants.items())
    definitions+=": read-mailbox 128 sys ; : write-mailbox 129 sys ; : write-actor-mailbox 130 sys ; : read-actor-mailbox 152 sys ; : random 153 sys ; : seed-random 154 sys ; : r@ ' lit , 0 , ' pickr , ; immediate\n"
    # The engine's own bridge words (profile-begin 169 .. dfrm-pose), read from the source so the list can't drift.
    definitions+=re.search(r'zf_eval\(&g_ctx, "(: profile-begin [^"]*)"\)',src).group(1)+'\n'
    vendor=ROOT/'engine/vendor/zforth-41db72d1/src/zforth'
    binary=tmp/'vm'
    from forth_math_host import build_c_host; build_c_host(ROOT/'tests/species_vm.c', binary)   # with the engine's math words
    def run(kind,trace):
        level=kind if kind=='tm30_betta' else 'aquarium_'+kind; here=ROOT/'wflevels'/level
        if kind == 'thai_reef' and os.environ.get('REEF_TEST_LEVEL_DIR'):
            here = Path(os.environ['REEF_TEST_LEVEL_DIR'])
        mapping=json.loads((here/'actor-map.json').read_text())
        text=(here/(level+'.lev')).read_text()
        paths=[]
        prefix='sh' if kind=='blue_shrimp' else 'tk'
        entries=('aq-player-tick','barb-player-tick\naq-camera-tick\nsd-tick') if kind=='tiger_barbs' else ('aq-player-tick','discus-player-tick\naq-camera-tick\nsd-tick') if kind=='discus' else ('tk-player-tick','reef-tick') if kind=='thai_reef' else ('tb-tick','tk-director-tick') if kind=='tm30_betta' else (prefix+'-player-tick',prefix+'-director-tick')
        for name,entry in zip(('Player','Director'),entries):
            block=text[text.index('{ \'NAME\' "'+name+'" }'):].split("{ 'OBJ'",1)[0]
            encoded=re.search(r'\{ \'STR\' \{ \'NAME\' "Script" \} \{ \'STR\' ("(?:\\.|[^"\\])*")',block).group(1)
            script=json.loads(encoded).removesuffix('\n'+entry+'\n')
            path=tmp/(kind+name+'.fth');path.write_text(definitions+script);paths.append(path)
        indices = mapping.get('indices', mapping.get('actors'))
        result=subprocess.run([str(binary),*map(str,paths),str(indices['Player']),str(indices['Director']),*entries],input=trace,text=True,capture_output=True)
        assert result.returncode==0,result.stderr
        keys=['frame','x','y','z','vx','vy','vz',*range(600,751),*range(1100,1112),*range(1200,1281),*range(1000,1035),*range(780,791),*range(860,866),'part-x','part-y','part-z','part-a','part-b','part-c','camshot']
        return [dict(zip(keys,map(float,row))) for row in csv.reader(io.StringIO(result.stdout))]
    return run

def settings_reads(kind):
    """Where a level's director reads its settings: since cd6b9e9e0 moved settings to actor OADs, from the settings
    object's catalog fields (ReefSettings 129-132, PlantedTankSettings' Water type 130), not the Director's own
    fields 1-4. {cell or word: (actor, field)}, parsed from the generated Director script (triage 2026-11-26)."""
    level = 'aquarium_' + kind
    text = (ROOT/'wflevels'/level/(level+'.lev')).read_text()
    block = text[text.index('{ \'NAME\' "Director" }'):].split("{ 'OBJ'", 1)[0]
    script = json.loads(re.search(r'\{ \'STR\' \{ \'NAME\' "Script" \} \{ \'STR\' ("(?:\\.|[^"\\])*")', block).group(1))
    reads = {int(cell): (int(a), int(f)) for a, f, cell in re.findall(r'(\d+) (\d+) property(?:-int-bytes)?@ if .*? then (\d+) tk!', script)}
    reads.update({word: (int(a), int(f)) for word, a, f in re.findall(r': (\S+) (\d+) (\d+) property@ if else drop \S+ then ;', script)})
    return reads


def test_reef_boxfish_input_starts_and_stops(vm):
    rows = vm('thai_reef', 'reset 0 0 2.5\nstep 60 8192 .0166667\nstep 180 0 .0166667\n')
    assert rows[59]['vx'] > .5
    assert abs(rows[-1]['vx']) < .01


def _reef_scene():
    """The reef scene module, imported as part of its package (its anchor
    table resolves placements through reef.placement)."""
    import sys
    for path in (ROOT / 'wflevels' / 'aquarium_tanks', ROOT / 'wflevels' / 'aquarium_thai_reef'):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    from reef import scene
    return scene

def test_reef_humbugs_detect_player_near_their_coral(vm):
    scene = _reef_scene()
    x, y, z = scene.anchor_map()['humbug_pair']
    near = vm('thai_reef', f'reset {x} {y} {z}\nstep 1 0 .0166667\n')
    far = vm('thai_reef', 'reset 4 0 2\nstep 1 0 .0166667\n')
    assert near[-1][641] != 0
    assert far[-1][641] == 0
    retreat = vm('thai_reef', f'reset {x} {y} {z}\nstep 60 0 .0166667\nstep 360 8192 .0166667\nstep 180 0 .0166667\n')
    assert retreat[29][741] > .9
    assert any(not row[641] and row[740] > 1 and row[741] > .9 for row in retreat)
    assert retreat[-1][741] < .01

def test_reef_worm_crowns_retract_near_player(vm):
    near = vm('thai_reef', 'reset -2.75 -.95 2\nstep 60 0 .0166667\n')
    far = vm('thai_reef', 'reset 4 0 4\nstep 60 0 .0166667\n')
    assert near[8][642] < .05  # closes within 0.15 seconds at 60 Hz
    assert far[0][642] > .99  # open on first frame when unthreatened
    assert near[-1][642] < .3
    assert far[-1][642] > .9
    retreat = vm('thai_reef', 'reset -2.75 -.95 2\nstep 60 0 .0166667\nstep 180 8192 .0166667\nstep 300 0 .0166667\n')
    assert retreat[239][642] < .3
    assert retreat[-1][642] > .9
    reopening = next(i for i in range(60, len(retreat)) if retreat[i][1007] == 0)
    assert retreat[reopening][642] < .1
    assert retreat[reopening + 90][642] > .95  # unfurls over 1.5 seconds
    # Worm mouths come from the reef generator (plan 2026-11-08 W1); put the
    # fish just in front of worm 0 and check each worm reacts on its own.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wflevels' / 'aquarium_thai_reef'))
    from reef.scene import worm_mouths
    worms = worm_mouths()
    fish = tuple(worms[0]['mouth'][i] + .3 * worms[0]['normal'][i] for i in range(3))
    individual = vm('thai_reef', 'reset {:.4f} {:.4f} {:.4f}\nstep 180 0 .0166667\n'.format(*fish))
    near = [i for i, w in enumerate(worms) if math.dist(fish, w['mouth']) < .75]
    far = max(range(len(worms)), key=lambda i: math.dist(fish, worms[i]['mouth']))
    assert 0 in near and math.dist(fish, worms[far]['mouth']) > .85
    assert all(individual[-1][1020 + i] < .2 for i in near)
    assert individual[-1][1020 + far] > .9
    timers = [individual[-1][1000 + i] for i in near]
    assert all(3 <= t <= 8 for t in timers) and len(near) >= 2 and len(set(timers)) > 1


def test_reef_feather_dusters_retract_independently(vm):
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())
    x,y,z = mapping['anchors']['feather_duster']
    rows = vm('thai_reef', f'reset {x-.63} {y} {z}\nstep 60 0 .0166667\nstep 360 16384 .0166667\nstep 360 0 .0166667\n')
    assert rows[12][784] < .05
    assert rows[12][787] > .95
    assert rows[-1][784] > .95


def test_flowerpot_sway_accelerates_with_current(vm):
    rows = vm('thai_reef', 'reset 4 0 2\nstep 3000 0 .0166667\n')
    def phase_step(i):
        return (rows[i+1][789] - rows[i][789]) % 1
    assert phase_step(1500) > phase_step(0) * 1.1

def test_reef_cleaning_waits_for_a_stationary_visitor(vm):
    # The station is on the cave floor (plan W3); the fish waits just above it.
    sx, sy, sz = _reef_scene().anchor_map()['cleaner_station']
    fz = round(max(.9, sz + .3), 4)
    rows = vm('thai_reef', f'reset {sx} {sy} {fz}\nstep 180 0 .0166667\nstep 60 8192 .0166667\n')
    assert rows[59][644] < 2
    assert rows[179][644] >= 2
    assert rows[-1][644] == 0
    assert rows[59][743] == 0
    assert rows[179][743] > 3
    # Swimming away for 1 s takes the fish out of the station's reach, which now ends the
    # clean (until 2026-11-09 the shrimp kept cleaning and followed it across the tank).
    assert (rows[-1]['x'] - sx) ** 2 + (rows[-1]['z'] - sz) ** 2 >= 1
    assert rows[-1][743] == 0
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())['actors']
    cleaning = vm('thai_reef', f'reset {sx} {sy} {fz}\nset 650 {mapping["ShrimpOne"]}\nstep 240 0 .0166667\n')
    assert cleaning[-1][743] > 0
    assert abs(cleaning[-1]['part-y'] - (sy - .06)) < .03     # legs on the fish's back
    assert abs(cleaning[-1]['part-z'] - (fz + .24)) < .03


def test_reef_cleaning_ends_when_the_fish_leaves_reach(vm):
    """Regression (reactions review 2026-11-09): a fish that leaves mid-clean used to be
    chased across the tank by both shrimp for the rest of the 5 s timer. Leaving the
    station's reach (x,z distance >= 1) must end the clean within a tick or two, and the
    shrimp must head back to the station."""
    sx, sy, sz = _reef_scene().anchor_map()['cleaner_station']
    fz = round(max(.9, sz + .3), 4)
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())['actors']
    rows = vm('thai_reef', f'reset {sx} {sy} {fz}\nset 650 {mapping["ShrimpOne"]}\n'
                           f'step 150 0 .0166667\nstep 240 8192 .0166667\nstep 120 0 .0166667\n')
    assert rows[149][743] > 0                                  # cleaning under way
    out = next(i for i in range(150, len(rows))
               if (rows[i]['x'] - sx) ** 2 + (rows[i]['z'] - sz) ** 2 >= 1)
    assert all(rows[i][743] > 0 for i in range(150, out - 1))  # still cleaning while in reach
    assert rows[out + 1][743] == 0                             # ends at once on leaving
    assert all(r[743] == 0 for r in rows[out + 1:])
    far = max(abs(r['part-x'] - sx) for r in rows[out:])
    assert far < 1.2, f'shrimp followed the fish {far:.2f} units'
    assert abs(rows[-1]['part-x'] - sx) < .1                   # back at the station


def test_guard_crab_is_on_the_camera_facing_host_coral():
    scene = _reef_scene()
    anchors = scene.anchor_map()
    x, y, z = anchors['guard_crab']
    # The host head stands on the rock top (plan W3); the crab keeps its
    # authored place on the head's camera-facing branches.
    hx, hy, hz = anchors['cauliflower']
    assert abs(x - hx) < .5
    assert -.4 < y - hy < 0
    assert hz - .25 < z < hz + .5


def test_reef_clam_closes_under_fish_and_reopens(vm):
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())
    x = mapping['anchors']['giant_clam'][0]
    rows = vm('thai_reef', f'reset {x} -1.15 1.5\nstep 60 0 .0166667\nstep 360 16384 .0166667\nstep 300 0 .0166667\n')
    assert rows[30][745] > .95
    assert any(0 < row[746] < 3 and row[745] > .95 for row in rows)
    assert rows[-1][745] < .01


def test_reef_nudibranch_crawls_along_the_sand(vm):
    # Plan W3: the slug crawls at the foot of the left rock without bobbing
    # (it used to rise and fall 0.07 while hanging 0.33 above the sand).
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())['actors']
    rows = vm('thai_reef', f'reset 4 0 2\nset 650 {mapping["Nudibranch"]}\nstep 600 0 .0166667\n')
    rest_z = _reef_scene().anchor_map()['nudibranch'][2]
    assert max(r['part-x'] for r in rows) - min(r['part-x'] for r in rows) > .3
    assert all(abs(r['part-z'] - rest_z) < .001 for r in rows[1:])


def test_reef_guard_crab_reacts_to_nearby_boxfish(vm):
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())['actors']
    scene = _reef_scene()
    x, y, z = scene.anchor_map()['guard_crab']
    actor = mapping['GuardCrab']
    near = vm('thai_reef', f'reset {x} {y} {z}\nset 650 {actor}\nstep 1 0 .0166667\n')
    far = vm('thai_reef', f'reset 4 0 2\nset 650 {actor}\nstep 1 0 .0166667\n')
    assert near[-1]['part-a'] == pytest.approx(.16)
    assert far[-1]['part-a'] == pytest.approx(0)

    retreat = vm('thai_reef', f'reset {x} {y} {z}\nset 650 {actor}\nstep 60 0 .0166667\nstep 360 8192 .0166667\nstep 180 0 .0166667\n')
    assert any(0 < row[643] < 1 and row['part-a'] == pytest.approx(.16) for row in retreat)
    assert retreat[-1]['part-a'] == pytest.approx(0)
    assert max(row['part-z'] for row in far + retreat) - min(row['part-z'] for row in far + retreat) > .1

def test_reef_camera_starts_wide_and_can_change_to_close(vm):
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())['actors']
    rows = vm('thai_reef', 'reset .7 -.5 3.535\nstep 1 0 .05\nset 648 1\nstep 1 0 .05\n')
    assert rows[0]['camshot'] == mapping['cs_wide']
    assert rows[1]['camshot'] == mapping['cs_close']

@pytest.mark.parametrize('kind',['betta','lionfish'])
@pytest.mark.parametrize('hz',[20,30,60])
def test_fish_forward_reversal_and_camera_facing_arc(vm,kind,hz):
    rows=vm(kind,f'reset 0 0 2.5\nstep {hz} 8192 {1/hz}\nstep {hz*4} 16384 {1/hz}\nstep {hz*3} 0 {1/hz}\n')
    assert rows[hz-1]['vx']>.7
    turn=rows[hz:hz*3]
    assert any(r['vy']<-.03 for r in turn),'reversal should show the head toward the front glass'
    assert any(r['vx']<-.6 for r in turn)
    assert math.sqrt(sum(rows[-1][k]**2 for k in ['vx','vy','vz']))<.003
    for row in rows:
        yaw=row[602]*math.tau;pitch=row[700]*math.tau
        forward=(math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch))
        assert all(abs(row[k]-row[704]*f)<.008 for k,f in zip(['vx','vy','vz'],forward))
        assert abs(row['y'])<=.2701

@pytest.mark.parametrize('kind',['betta','lionfish'])
def test_pitch_attachment_and_wall_recovery(vm,kind):
    rows=vm(kind,'reset 4.69 0 2.5\nstep 80 16384 .05\nstep 50 2048 .05\n')
    assert rows[60]['x']<3.5
    assert rows[-1][700]>.07 and rows[-1]['vz']>.25
    assert abs(rows[-1]['part-b']+rows[-1][700])<.1
    assert all(abs(r['x'])<=4.7001 and abs(r['y'])<=.2701 for r in rows)

def test_jelly_pulses_do_not_restart_and_release_retains_drift(vm):
    rows=vm('jellyfish','reset 0 0 2.6\nstep 80 8193 .05\nstep 60 4096 .05\n')
    phases=[r[732] for r in rows[:80]]
    resets=[i for i in range(1,len(phases)) if phases[i]<phases[i-1]]
    assert len(resets)<=2 and all(b-a>=55 for a,b in zip(resets,resets[1:]))
    assert rows[79]['vx']>.02 and rows[80]['vx']>.01
    assert rows[-1]['vz']<-.05,'Down suppresses strokes and lets drag/settling act'
    assert all(abs(r['y'])<=.3401 and 1.8499<=r['z']<=3.6501 for r in rows)
    # Resident state changes through integrated motion with staggered stroke clocks.
    assert rows[0][1200]!=rows[-1][1200]
    assert rows[-1][1203]!=rows[-1][1219]

def test_remote_chord_and_resume_rearm(vm):
    for kind in ['betta','lionfish','jellyfish','blue_shrimp']:
        rows=vm(kind,'reset 0 0 2.5\nstep 1 2049 .05\nstep 4 2049 .05\nstep 1 0 .05\nstep 10 2048 .05\nstep 1 2048 2\nstep 5 2048 .05\n')
        mode=628 if kind=='blue_shrimp' else 604
        assert rows[0][mode]==1
        assert abs(rows[-6]['vz'])<.001,(kind,rows[-6]['vz'])
        if kind in ['jellyfish','blue_shrimp']:
            assert all(r['vz']<=.001 for r in rows[-5:])
        else:
            assert all(abs(r['vz'])<.001 for r in rows[-5:])

def test_shrimp_stops_walking_swims_and_escapes_backwards(vm):
    rows=vm('blue_shrimp','reset 1.9 -.65 .965\nstep 40 8192 .05\nstep 80 0 .05\nstep 30 2048 .05\nstep 1 0 .05\nstep 3 1 .05\n')
    assert rows[39]['x']>2.8
    assert abs(rows[119][639]-rows[109][639])<.001,'idle walking legs keep cycling'
    assert rows[149]['z']>1.3 and rows[149][684]>.02
    assert rows[-1]['vx']<0 and rows[-1][636]>0
    assert all(r['z']>=.9649 for r in rows)

def test_urchin_depth_diagonal_cap_and_action_only_view(vm):
    # Saltwater (PlantedTankSettings' Water type = 1) is the urchin's tank; with no properties pg-salt reads freshwater and the goby plays.
    actor, field = settings_reads('plants')['pg-salt']           # the Water type field of PlantedTankSettings
    rows=vm('plants',f'prop {actor} {field} 1\nreset 0 -.5 .865\nstep 1200 10240 .05\nstep 40 1 .05\n')
    assert rows[1199]['x']>.50 and rows[1199]['y']>0
    assert all(math.sqrt(r['vx']**2+r['vy']**2)<=.012501 for r in rows)
    assert all(abs(r['z']-.865)<1e-6 for r in rows)
    assert rows[1200][625]==rows[1199][625]  # Native tap/hold controller owns this now.
    # The gait phase in 740 went with urchin phase 2 (775f883c): world-space foot contacts in 840-967 replaced it.
    # tests/test_urchin_motion.py covers them on the engine's Forth host (displacement-driven cycling, planted pads).

def test_native_jelly_apex_margin_roots_and_repeatable_rest(tmp_path):
    source=tmp_path/'jelly.cc'
    source.write_text('''
#include <cassert>
#include <cmath>
#include <renderassets/jelly_deform.h>
int main() {
 using wf_render::JellyWeight;
 float x,y,z;
 auto apex=JellyWeight::make(0,0,.30f);
 auto margin=JellyWeight::make(.48f,0,0);
 auto root=JellyWeight::make(.13f,0,0);
 auto arm=JellyWeight::make(.13f,0,-1.f);
 apex.deform(1,.2f,.025f,.025f,x,y,z); assert(z==.30f && x==0 && y==0);
 margin.deform(1,.2f,0,0,x,y,z); assert(std::abs(x-.3936f)<.00001f && z==0);
 root.deform(1,.2f,.025f,.025f,x,y,z); assert(std::abs(x-.1066f)<.00001f && y==0 && z==0);
 arm.deform(1,.2f,.025f,.025f,x,y,z); assert(x<.01f && y>.14f && z==-1.f);
 for(int i=0;i<100000;i++) arm.deform((i%100)/100.f,i*.01f,.025f,-.025f,x,y,z);
 arm.deform(0,0,0,0,x,y,z);
 float rx,ry,rz;arm.deform(0,0,0,0,rx,ry,rz);
 assert(x==rx && y==ry && z==rz); // rest cache, no accumulated movement
}
''')
    binary=tmp_path/'jelly'
    subprocess.run(['c++','-std=c++11','-I'+str(ROOT/'wfsource/source'),str(source),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)

@pytest.mark.parametrize('kind',['betta','lionfish'])
def test_full_pitched_banked_rig_keeps_floor_and_glass_clear(kind):
    import importlib.util
    import sys
    import numpy as np
    sys.path.insert(0,str(ROOT/'wflevels/aquarium_tanks'))
    if kind=='betta':
        sys.path.insert(0,str(ROOT/'wflevels/aquarium_betta'))
        from detailed_model import detailed_models
        meshes,offsets=detailed_models()
    else:
        from lionfish_mouth import feeding_models
        meshes,offsets=feeding_models()
    spec=importlib.util.spec_from_file_location('movement_config',ROOT/f'wflevels/aquarium_{kind}/config.py')
    cfg=importlib.util.module_from_spec(spec);spec.loader.exec_module(cfg)
    mapping=json.loads((ROOT/f'wflevels/aquarium_{kind}/actor-map.json').read_text())
    points=np.array([tuple(v[i]+off[i] for i in range(3)) for mesh,off in zip(meshes,offsets) for v in mesh.vertices])
    for pitch in (-math.pi/6,0,math.pi/6):
        for roll in (-.018*math.tau,0,.018*math.tau):
            ca,sa=math.cos(roll),math.sin(roll);cb,sb=math.cos(-pitch),math.sin(-pitch)
            posed=points@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]).T@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]]).T
            # Extra reserve for free-edge deformation/local sculling, in addition to root pose.
            radial=np.sqrt(posed[:,0]**2+posed[:,1]**2).max()+.12
            assert radial+mapping['limits'][1]<1.524
            assert radial+mapping['limits'][0]<5.969
            assert cfg.BOTTOM+posed[:,2].min()-.04>.635
            assert cfg.TOP+posed[:,2].max()+.04<4.826


def test_jelly_bounded_slow_frame_integration(vm):
    ends=[]
    for dt,n in [(.05,240),(.1,120),(.15,80)]:
        rows=vm('jellyfish',f'reset 0 0 2.6\nstep {n} 8193 {dt}\n')
        assert all(abs(r['x'])<=4.7001 and abs(r['y'])<=.3401 and 1.8499<=r['z']<=3.6501 for r in rows)
        ends.append(rows[-1])
    assert max(r['x'] for r in ends)-min(r['x'] for r in ends)<.10
    assert max(r['z'] for r in ends)-min(r['z'] for r in ends)<.10


def test_reef_director_reads_reef_settings(vm):
    """ReefSettings (plan W5a): defaults without a catalog, panel values with one."""
    mapping = json.loads((ROOT/'wflevels/aquarium_thai_reef/actor-map.json').read_text())
    director = mapping.get('indices', mapping['actors'])['Director']
    defaults = vm('thai_reef', 'reset 4 0 4\nstep 2 0 .0166667\n')
    assert (defaults[-1][860], defaults[-1][861], defaults[-1][862], defaults[-1][863]) == (0, 3, 1, 0)
    reads = settings_reads('thai_reef')                          # Layout, Rocks, Colonies: cells 860-862
    chosen = vm('thai_reef', ''.join(f'prop {reads[cell][0]} {reads[cell][1]} {v}\n' for cell, v in ((860, 1), (861, 5), (862, 2)))
                + 'reset 4 0 4\nstep 2 0 .0166667\n')
    assert (chosen[-1][860], chosen[-1][861], chosen[-1][862]) == (1, 5, 2)
