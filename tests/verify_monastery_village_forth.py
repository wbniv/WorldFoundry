#!/usr/bin/env python3
"""Run the Cloudgate Gompa director in the engine's real zForth VM and compare every write with timeline.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py), answering property@ from a
table and printing the visibility cells after each frame. Plan docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md
(Verification 2 to 4; HOWTO T4): the hour show frame by frame at noon, midnight, 01:00 and 10:00 (and the stable yak's
walk-out in the 9 s before noon and midnight), the three solos, entry
at 09:59:59, 10:00:10, 10:30:04 and 23:59:59, clock jumps both ways, a whole Journey quarter, dawn and dusk, the settings
(Still, lights off, snow always and never, Houses 0/1/7/14/24, Prayer wheels 0/37/108/200/234 and an out-of-range 500 (clamped to 234), both Cloud seas) and
winter against summer; layout 2's walkers along their tables; every string's fin-deform call (phase on the director's
wind time, amplitude, sweep and spread), which the host records; the stacks stay balanced every frame.

    python3 tests/verify_monastery_village_forth.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

L, tl, D = level_modules.load("monastery_village", "layout", "timeline", "director")
WINTER, SUMMER = 9833, 9833 - 150

HOST = (mm.HOST
        .replace('static std::vector<W> writes;', 'static std::vector<W> writes;\nstatic std::map<std::pair<int,int>, float> props;')
        .replace('  else if ((int)id == 178) { zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f); }\n', '')
        .replace('  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}',
                 '''  else if ((int)id == 178) { int f = (int)zf_pop(c); int a = (int)zf_pop(c); auto it = props.find({a, f});
    zf_push(c, it == props.end() ? 0.0f : it->second); zf_push(c, it == props.end() ? 0.0f : 1.0f); }
  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}''')
        .replace("else if (line[0] == 'T') {", '''else if (line[0] == 'P') { int a, f; float v; sscanf(line + 2, "%d %d %f", &a, &f, &v); props[{a, f}] = v; }
    else if (line[0] == 'Q') { props.clear(); }
    else if (line[0] == 'T') {''')
        .replace('for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);',
                 'for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);\n'
                 '      for (auto& kv : mbx) if ((kv.first >= 200 && kv.first < 300) || (kv.first >= 1000 && kv.first < 1600) || (kv.first >= 1810 && kv.first <= 1832)) printf("V %d %.9g\\n", kv.first, kv.second);')
        .replace('eval("mm-tick")', 'eval("mg-tick")'))
assert HOST.count("mg-tick") == 1 and "(int)id == 178" in HOST and '"V %d' in HOST, "the Minute Machine host changed: patch points not found"
CONSTANTS = ["X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C", "WALL_HOUR", "WALL_MINUTE", "WALL_SECOND", "WALL_DAY"]

FIELDS = json.loads((ROOT / "wflevels/monastery_village/actor-map.json").read_text())["fields"]
AXES = {"x": "X_POS", "y": "Y_POS", "z": "Z_POS", "a": "ROTATION_A", "b": "ROTATION_B", "c": "ROTATION_C"}


class Host:
    def __init__(self, tmp: Path, ids, ix):
        self.ids, self.ix = ids, ix
        self.proc = subprocess.Popen([str(tmp / "host"), str(tmp / "bootstrap.fth"), str(tmp / "director.fth")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def settings(self, still: int, lights: int, snow: int, houses: int = 14, wheels: int = 1, cloud: int = 0, flag_speed: int = 100, smoke: int = 1, effects=None):
        who = self.ix["MonasterySettings"]
        for label, value in (("Camera motion", still), ("Window lights", lights), ("Snowfall", snow), ("Houses", houses),
                             ("Prayer wheels", wheels), ("Cloud sea", cloud), ("Flag flapping speed", flag_speed), ("Chimney smoke", smoke)):
            self.proc.stdin.write(f"P {who} {FIELDS[label]} {value}\n")
        for label in (*L.PERFORMANCE_VISIBILITY, "Dancer models", "Clockface"):
            self.proc.stdin.write(f"P {who} {FIELDS[label]} {(effects or {}).get(label, 1)}\n")
        for label in ('Smaller terrace stone', 'Smaller terrace earth'):
            self.proc.stdin.write(f"P {who} {FIELDS[label]} {(effects or {}).get(label, 0)}\n")
        self.proc.stdin.write(f"P {who} {FIELDS['Simplified waterfall']} {(effects or {}).get('Simplified waterfall', 1)}\n")
        self.proc.stdin.write(f"P {who} {FIELDS['Time of day']} {(effects or {}).get('Time of day', 0)}\n")

    def frame(self, hour: int, minute: int, second: float, day: int = WINTER, *, reset_scene=True, level_time=0):
        if reset_scene:
            self.proc.stdin.write('M 1812 0\n')
            self.proc.stdin.write('M 1818 0\n')
        self.proc.stdin.write(f'M 1906 {level_time}\n')
        for name, v in (("WALL_HOUR", hour), ("WALL_MINUTE", minute), ("WALL_SECOND", second), ("WALL_DAY", day)):
            self.proc.stdin.write(f"M {self.ids[name]} {v!r}\n")
        self.proc.stdin.write("T\n")
        self.proc.stdin.flush()
        head = self.proc.stdout.readline().split()
        if not head or head[0] != "RESULT":
            raise RuntimeError(f"host: {head}")
        writes, cells = {}, {}
        while True:
            line = self.proc.stdout.readline().split()
            if line[0] == "END":
                break
            if line[0] == "W":
                writes[(int(line[1]), int(line[2]))] = float(line[3])
            elif line[0] == "F":                                   # fin-deform: (phase, amplitude, sweep, spread)
                writes[(int(line[1]), "fin")] = tuple(float(v) for v in line[2:6])
            else:
                cells[int(line[1])] = float(line[2])
        return int(head[1]), int(head[3]), int(head[5]), writes, cells

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def _fin_rates():
    """{actor: (rate, offset)}: each string's reference phase is rate x wind time + offset (timeline.py); read from
    the reference at wind times 0 and 1."""
    at0, at1 = tl.frame(10, 5, 0.0, flag_phase=0)[0], tl.frame(10, 5, 0.0, flag_phase=1)[0]
    rates = {name: (at1[(name, axis)] - at0[(name, axis)], at0[(name, axis)]) for name, axis in at0 if axis == "fin_phase"}
    assert len(rates) == len(L.STRINGS) + len(L.LINES), sorted(rates)
    return rates


FIN_RATE = _fin_rates()


def build(tmp: Path):
    ix = {name: 100 + i for i, name in enumerate(D.ACTORS)}
    shim = types.SimpleNamespace(definitions=lambda ix: D.script(ix, FIELDS), default_indices=lambda: ix)
    ids, ix = mm.build_with(tmp, HOST, CONSTANTS, shim)
    with (tmp / "bootstrap.fth").open("a") as f:
        f.write(f": property@ 178 sys ; : deform-block {ix['HornL']} = if 1598 else 1599 then >r drop drop r> write-mailbox 0 ; : lion-pose drop drop drop drop drop drop drop ;\n")                     # as scripting_zforth.cc registers it
    return ids, ix


def cases():
    out = []
    for hour in (0, 12, 1, 10):                                      # the hour show, frame by frame (25 fps)
        out += [(hour, 0, 0.013 + 0.04 * i) for i in range(626)]
    out += [(10, 0, 25.0 + 0.1 * i) for i in range(50)]               # the long horns sound on to 26 s and are home at 28 s
    for hour in (11, 23):                                            # the stable yak's walk-out, in the 8 s before the hour
        out += [(hour, 59, 51.013 + 0.04 * i) for i in range(225)]
    for minute, hours in ((15, (10,)), (30, (10, 11)), (45, (10,))):  # the solos; both lions
        for hour in hours:
            out += [(hour, minute, 0.007 + 0.1 * i) for i in range(85)]
    out += [(9, 59, 59.0), (10, 0, 10.0), (10, 30, 4.0), (23, 59, 59.0), (0, 0, 0.0)]
    out += [(10, 0, 0.0), (9, 59, 59.5), (10, 0, 12.0), (10, 0, 3.0)]      # jumps both ways mid-show
    out += [(14, m, s) for m in range(15) for s in (0.3, 13.7, 29.1, 44.9, 58.2)]  # a whole Journey quarter
    out += [(h, m, s) for h in (11, 22) for m in range(0, 60, 2) for s in (0.0, 41.0)]            # caravan, pack yak, villagers, smoke, lamps
    out += [(h, m, 0.0) for h, m in ((5, 30), (6, 0), (6, 31), (17, 20), (17, 45), (18, 0), (18, 31), (23, 0))]
    # layout 2's walkers: the villager up the kora (its wheels turning), the one coming down, the pack yak, the caravan
    # out of the well and into its stalls and out again (docs/plans/2026-12-03-gompa-layout-and-paths.md)
    out += [(10, m, s) for m in range(0, 15) for s in (7.3, 22.9, 38.1, 53.6)]
    out += [(10, 2, 0.5 * i + .011) for i in range(240)]
    return out


def compare(tag, got, want, ids, ix, bad, worst):
    r, dsp, rsp, writes, cells = got
    if r != 0 or dsp != 0 or rsp != 0:
        bad.append(f"{tag}: VM result {r}, data stack {dsp}, return stack {rsp}")
        return
    poses, want_cells = want
    for (name, axis), value in poses.items():
        if axis in ("fin_phase", "fin_amp"):                    # the deformer call, recorded by the host
            if (ix[name], "fin") not in writes:
                bad.append(f"{tag} {name}: no fin-deform call")
                continue
            phase, amplitude, sweep, spread = writes[(ix[name], "fin")]
            if abs(sweep - .03) > 1e-6 or spread != 1:
                bad.append(f"{tag} {name}: fin-deform sweep {sweep} spread {spread}, want .03 and 1")
            if axis == "fin_amp":
                d, have = abs(amplitude - value), amplitude
            else:
                # the phase runs on the director's accumulated wind time (cell 1810), not the reference's clock
                # seconds: the reference's phase is linear in that time (FIN_RATE), and the deformer takes it mod 1
                value = FIN_RATE[name][0] * cells[1810] + FIN_RATE[name][1]
                d, have = abs((phase - value + .5) % 1.0 - .5), phase
            worst["fin"] = max(worst["fin"], d)
            if d > 2e-3:
                bad.append(f"{tag} {name}.{axis}: forth {have:.6f} reference {value:.6f}")
            continue
        if axis == "morph":                                       # the cells' block the host's deform-block was given
            if cells.get({"HornL": 1598, "HornR": 1599}[name]) != value:
                bad.append(f"{tag} {name}: no morph call on block {value}")
            continue
        key = (ix[name], ids[AXES[axis]] if isinstance(axis, str) else axis)
        if key not in writes:
            bad.append(f"{tag} {name}.{axis}: not written")
            continue
        have = writes[key]
        if axis in ("a", "b", "c"):
            d, kind, lim = abs((have - value + .5) % 1.0 - .5), "rot", 2e-4
        elif name.startswith("Fall") and axis != 3051:        # a sawtooth whose period is the streak pattern: a wrap is no jump
            d, kind, lim = abs((have - value + 1.2) % 2.4 - 1.2), "pos", 2e-3
        elif name.startswith("Fall") and axis == 3051:             # an opacity: the steep fade-in turns the float32 clock's ulp into 3e-3 of alpha, under one 8-bit step (4e-3)
            d, kind, lim = abs(have - value), "alpha", 5e-3
        else:
            # A float32 clock second (ulp 6e-5 s near 900) and float32 coefficients: 2 mm is the most a correct
            # director can differ from the float64 model here; the camera's fastest is 2.5 m/s.
            d, kind, lim = abs(have - value), "pos", 2e-3
        worst[kind] = max(worst[kind], d)
        if d > lim:
            bad.append(f"{tag} {name}.{axis}: forth {have:.6f} reference {value:.6f}")
    for c, value in want_cells.items():
        smooth = L.HORN_MORPH_CELL0 <= c < L.HORN_MORPH_CELL0 + 6       # the swell's weights, not on/off cells
        if abs(cells.get(c, -1) - value) > (1e-3 if smooth else 1e-6):
            bad.append(f"{tag} cell {c}: forth {cells.get(c)} reference {value}")


def run(tmp: Path):
    ids, ix = build(tmp)
    host = Host(tmp, ids, ix)
    bad, worst, count = [], {"pos": 0.0, "rot": 0.0, "alpha": 0.0, "fin": 0.0}, 0
    try:
        sys.path.insert(0, str(ROOT / 'wflevels/monastery_village'))
        import show_schedule
        for samples in (
            [(3602, 10), (3722, 10), (3723, 11), (3771, 59), (4455, 743), (4500, 788)],
            [(3500, 10), (3640, 10), (3655, 25), (3706, 76), (4455, 825)],
            [(3500, 10), (7300, 10), (7366, 76)],
            [(3580, 10), (3630, 10), (3650, 30), (3701, 81)],
            [(4500, 0), (4551, 51), (3500, 52), (3555, 107)],
        ):
            reference = show_schedule.ShowSchedule()
            for i, (wall, sim) in enumerate(samples):
                expected = reference.step(WINTER * 86400 + wall, sim)
                actual = host.frame(wall // 3600, wall % 3600 // 60, wall % 60,
                                    reset_scene=(i == 0), level_time=sim)[4]
                if expected is None:
                    assert actual[1830] == -1 and actual[1831] == -1000, (wall, actual)
                else:
                    assert actual[1830] == expected[0] and abs(actual[1831] - expected[1]) < .001, (wall, actual, expected)
        host.settings(0, 1, 0)
        host.frame(23, 58, 20, day=WINTER, level_time=0)
        midnight_show = host.frame(0, 0, 20, day=WINTER + 1, reset_scene=False, level_time=0)
        assert midnight_show[4][1830] == (WINTER + 1) * 96 and midnight_show[4][1831] == -15
        before_missed = host.frame(10, 58, 20, level_time=10)
        after_missed = host.frame(11, 0, 40, reset_scene=False, level_time=10)
        assert after_missed[4][1831] == -15
        for actor in ('Camera', 'LookAt'):
            for axis in ('x', 'y', 'z'):
                key = (ix[actor], ids[AXES[axis]])
                assert abs(before_missed[3][key] - after_missed[3][key]) < 1e-5, (actor, axis)
        delayed = host.frame(11, 0, 55, reset_scene=False, level_time=25)
        assert delayed[4][1831] == 0 and delayed[4][L.SPLIT_DANCER_CELL] == 1
        finished = host.frame(11, 1, 46, reset_scene=False, level_time=76)
        assert finished[4][1830] == -1 and finished[4][L.SPLIT_DANCER_CELL] == 0
        on_schedule = host.frame(11, 15, 0, reset_scene=False, level_time=910)
        assert on_schedule[4][1830] % 4 == 1 and on_schedule[4][1831] == 0
        interrupted = host.frame(11, 0, 5, level_time=5)
        held_show = host.frame(11, 5, 5, reset_scene=False, level_time=5)
        assert interrupted[4][1831] == held_show[4][1831] == 5
        for actor in ('Camera', 'LookAt', 'DancerBody0'):
            for axis in ('x', 'y', 'z'):
                key = (ix[actor], ids[AXES[axis]])
                assert abs(interrupted[3][key] - held_show[3][key]) < 1e-5, (actor, axis)
        continuing = host.frame(11, 5, 6, reset_scene=False, level_time=6)
        assert continuing[4][1831] == 6 and continuing[4][L.SPLIT_DANCER_CELL] == 1
        before = host.frame(10, 8, 10, level_time=5)
        after = host.frame(10, 8, 40, reset_scene=False, level_time=5)
        for actor in ('Camera', 'LookAt'):
            for axis in ('x', 'y', 'z'):
                key = (ix[actor], ids[AXES[axis]])
                assert abs(before[3][key] - after[3][key]) < 1e-5, (actor, axis)
        hand = (ix['minute_hand'], ids['ROTATION_B'])
        assert after[3][hand] > before[3][hand], 'clock hand must still show wall time'
        resumed = host.frame(10, 8, 41, reset_scene=False, level_time=6)
        assert resumed[3] != after[3], 'scene must resume when level time advances'
        before_midnight = host.frame(23, 59, 50, day=WINTER, level_time=20)
        paused_midnight = host.frame(0, 0, 20, day=WINTER + 1, reset_scene=False, level_time=20)
        for actor in ('Camera', 'LookAt'):
            for axis in ('x', 'y', 'z'):
                key = (ix[actor], ids[AXES[axis]])
                assert abs(before_midnight[3][key] - paused_midnight[3][key]) < 1e-5, (actor, axis)
        host.proc.stdin.write("M 1907 0.1\n")
        host.settings(0, 1, 0, flag_speed=100)
        first = host.frame(10, 59, 59.95)[4][1810]
        host.settings(0, 1, 0, flag_speed=0)
        stopped = host.frame(11, 0, 0.05)[4][1810]
        host.settings(0, 1, 0, flag_speed=200)
        resumed = host.frame(11, 0, 0.15)[4][1810]
        assert abs(first - .1) < 1e-4 and abs(stopped - first) < 1e-4 and abs(resumed - first - .2) < 1e-4
        host.settings(0, 1, 0, smoke=0)
        compare("smoke off at 18:05", host.frame(18, 5, 0.0), tl.frame(18, 5, 0.0, day=WINTER, smoke=0), ids, ix, bad, worst)
        count += 1
        for h, m, s in ((10, 8, 30.0), (22, 8, 30.0), (12, 0, 9.0), (6, 10, 0.0), (18, 5, 0.0)):
            for choice in (1, 2, 3, 4, 0):
                for still in (0, 1):
                    host.settings(still, 1, 0, effects={'Time of day': choice})
                    compare(f"{h:02}:{m:02} time of day {choice} still={still}", host.frame(h, m, s),
                            tl.frame(h, m, s, day=WINTER, still=still, effects={'Time of day': choice}), ids, ix, bad, worst)
                    count += 1
        for mode in (1, 0, 1):
            effects = {'Clockface': mode}
            host.settings(0, 1, 0, effects=effects)
            compare(f"clockface {mode}", host.frame(0, 0, .6),
                    tl.frame(0, 0, .6, day=WINTER, effects=effects), ids, ix, bad, worst)
            count += 1
        for minute, second in ((0, 10), (45, 4), (5, 0)):
            for step, mode in enumerate((1, 0, 1)):
                effects = {'Dancer models': mode}
                host.settings(0, 1, 0, effects=effects)
                got = host.frame(12, minute, second, reset_scene=(step == 0), level_time=0)
                compare(f"dancers {minute=} {mode=}", got,
                        tl.frame(12, minute, second, day=WINTER, effects=effects), ids, ix, bad, worst)
                count += 1
        for setting in L.PERFORMANCE_VISIBILITY:
            host.settings(0, 1, 0, effects={setting: 0})
            compare(f"{setting} off", host.frame(18, 5, 0.0), tl.frame(18, 5, 0.0, day=WINTER, effects={setting: 0}), ids, ix, bad, worst)
            count += 1
        host.settings(0, 1, 0, effects={'Smaller terrace earth': 1})
        compare('smaller terrace earth', host.frame(18, 5, 0.0), tl.frame(18, 5, 0.0, day=WINTER, effects={'Smaller terrace earth': 1}), ids, ix, bad, worst)
        host.settings(0, 1, 0, effects={'Simplified waterfall': 1})
        compare('simplified waterfall', host.frame(18, 5, 0.0), tl.frame(18, 5, 0.0, day=WINTER, effects={'Simplified waterfall': 1}), ids, ix, bad, worst)
        host.settings(0, 1, 0, effects={'Simplified waterfall': 0})
        compare('original waterfall', host.frame(18, 5, 0.0), tl.frame(18, 5, 0.0, day=WINTER, effects={'Simplified waterfall': 0}), ids, ix, bad, worst)
        count += 1
        modes = ((0, 1, 0, WINTER, 14, 108, 0), (1, 1, 0, WINTER, 14, 108, 0), (0, 0, 1, SUMMER, 14, 108, 0),
                 (0, 1, 2, WINTER, 14, 108, 0), (0, 1, 0, SUMMER, 14, 108, 0), (0, 1, 0, WINTER, 0, 0, 1),
                 (0, 1, 0, WINTER, 24, 500, 0), (0, 1, 0, WINTER, 24, 234, 0), (0, 1, 0, WINTER, 1, 200, 1), (0, 1, 0, WINTER, 7, 37, 0))
        for still, lights, snow, day, houses, wheels, cloud in modes:
            host.settings(still, lights, snow, houses, wheels, cloud)
            for h, m, s in (cases() if (still, lights, snow, day, houses, wheels, cloud) == modes[0] else cases()[::17]):
                count += 1
                compare(f"{h:02}:{m:02}:{s:06.3f} still={still} lights={lights} snow={snow} day={day} houses={houses} "
                        f"wheels={wheels} cloud={cloud}",
                        host.frame(h, m, s, day), tl.frame(h, m, s, day=day, still=still, lights=lights, snow=snow,
                                                           houses=houses, wheels=wheels, cloud=cloud),
                        ids, ix, bad, worst)
        host.proc.stdin.write("Q\n")                               # no settings object: the defaults apply
        count += 1
        compare("defaults 21:40", host.frame(21, 40, 0.0), tl.frame(21, 40, 0.0, day=WINTER), ids, ix, bad, worst)
    finally:
        host.close()
    return count, worst, bad


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = run(Path(tmp))
    for line in bad[:40]:
        print("FAIL", line)
    print(f"{count} frames; worst position {worst['pos'] * 1000:.3f} mm, rotation {worst['rot']:.2e} rev, "
          f"fin-deform {worst['fin']:.2e}; "
          f"{len(bad)} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
