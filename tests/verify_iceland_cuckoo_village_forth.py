#!/usr/bin/env python3
"""Run the Yule Lads' Cove director in the engine's real zForth VM and compare every write with timeline.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py), printing the visibility
cells after each frame and the dictionary's size after loading. Plan docs/plans/2026-12-02-icelandic-cuckoo-
village.md, Acceptance 3 (HOWTO T4):

  - the hour show frame by frame at noon, midnight, 01:00 and 10:00 (12, 12, 1 and 10 puffin calls), and the three
    solos;
  - every action boundary of the show and the solos, just before, on and after it;
  - entry at 09:59:59, 10:00:10, 10:30:04, 23:59:59, noon and midnight, and clock jumps both ways (every frame is a
    jump: the director keeps no state, so a jump is just the next sample);
  - the waterfall's sawtooth compared modulo its pattern step (HOWTO pitfall);
  - a whole Journey quarter, Still, dawn and dusk, Window lights off, Houses 0, 6 and 24 and Numerals Roman and
    Arabic, answered to property@ from a table as the IcelandVillageSettings holder would; and with no holder at
    all, the defaults (Runes);
  - every hour of the day in each Numerals style: the style's own ring for that half of the day and no other;
  - the stacks stay balanced every frame.

    python3 tests/verify_iceland_cuckoo_village_forth.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

L, tl, _F, D = level_modules.load("iceland_cuckoo_village", "layout", "timeline", "forth", "director")

HOST = (mm.HOST
        .replace('static std::vector<W> writes;', 'static std::vector<W> writes;\nstatic std::map<std::pair<int,int>, float> props;')
        .replace('  else if ((int)id == 178) { zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f); }\n', '')
        .replace('  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}',
                 '''  else if ((int)id == 178) { int f = (int)zf_pop(c); int a = (int)zf_pop(c); auto it = props.find({a, f});
    zf_push(c, it == props.end() ? 0.0f : it->second); zf_push(c, it == props.end() ? 0.0f : 1.0f); }
  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}''')
        .replace("else if (line[0] == 'T') {", '''else if (line[0] == 'P') { int a, f; float v; sscanf(line + 2, "%d %d %f", &a, &f, &v); props[{a, f}] = v; }
    else if (line[0] == 'Q') { props.clear(); }
    else if (line[0] == 'T') {''', 1)
        .replace('for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);',
                 'for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);\n'
                 '      for (auto& kv : mbx) if (kv.first >= 200 && kv.first < 332) printf("V %d %.9g\\n", kv.first, kv.second);')
        .replace("else if (line[0] == 'T') {",
                 '''else if (line[0] == 'H') { zf_cell h = 0; zf_uservar_get(&ctx, ZF_USERVAR_HERE, &h); printf("HERE %d\\n", (int)h); fflush(stdout); }
    else if (line[0] == 'T') {''')
        .replace('eval("mm-tick")', 'eval("ic-tick")'))
assert HOST.count("ic-tick") == 1 and '"V %d' in HOST and "HERE %d" in HOST and "(int)id == 178" in HOST, \
    "the Minute Machine host changed: patch points not found"
CONSTANTS = ["X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C", "WALL_HOUR", "WALL_MINUTE", "WALL_SECOND", "WALL_DAY"]
# the settings holder's field indices, as the catalog tool gives them for icelandvillagesettings.oad (checked against
# the exported actor map by tests/test_iceland_cuckoo_village.py)
FIELDS = {"Window lights": 129, "Camera motion": 130, "Houses": 131, "Seasonal events": 132, "Numerals": 133,
          "Surf foam": 139, "Waterfall streaks": 140, "Grass": 141, "Shore puffins": 142,
          "Sky": 143, "Clockwork show": 144, "Sea motion": 145, "Boat motion": 146, "Sky detail": 147, "Time of day": 148,
          "Chimney smoke": 150, "Changing wind": 151, "Wind cycle": 152, "Smoke cycle": 153,
          "Smoke phase spacing percent": 154, "Smoke drift cm": 155, "Smoke rise cm": 156,
          "Smoke opacity percent": 157, "Smoke starting size percent": 158, "Smoke growth percent": 159,
          "Smoke fade in percent": 160, "Smoke fade out start percent": 161}
AXES = {"x": "X_POS", "y": "Y_POS", "z": "Z_POS", "a": "ROTATION_A", "b": "ROTATION_B", "c": "ROTATION_C"}


class Host:
    def __init__(self, tmp: Path, ids, ix):
        self.ids, self.ix = ids, ix
        self.proc = subprocess.Popen([str(tmp / "host"), str(tmp / "bootstrap.fth"), str(tmp / "director.fth")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def settings(self, still: int, lights: int, houses: int, numerals: int):
        """The holder's fields, answered to property@ as the engine would."""
        who = self.ix[L.SETTINGS_TYPE]
        for label, value in (("Camera motion", still), ("Window lights", lights), ("Houses", houses),
                             ("Numerals", numerals)):
            self.proc.stdin.write(f"P {who} {FIELDS[label]} {value}\n")

    def no_holder(self):
        """No settings object (an older engine or level): property@ answers \"not valid\" and the defaults apply."""
        self.proc.stdin.write("Q\n")

    def here(self) -> int:
        self.proc.stdin.write("H\n")
        self.proc.stdin.flush()
        return int(self.proc.stdout.readline().split()[1])

    def frame(self, hour: int, minute: int, second: float, day=0):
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
            else:
                cells[int(line[1])] = float(line[2])
        return int(head[1]), int(head[3]), int(head[5]), writes, cells

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def build(tmp: Path):
    ix = {name: 100 + i for i, name in enumerate(D.ACTORS)}
    shim = types.SimpleNamespace(definitions=lambda ix: D.script(ix, FIELDS), default_indices=lambda: ix)
    ids, ix = mm.build_with(tmp, HOST, CONSTANTS, shim)
    with (tmp / "bootstrap.fth").open("a") as f:
        f.write(": property@ 178 sys ;\n")                     # as scripting_zforth.cc registers it
    return ids, ix


# Every action boundary (seconds after the hour, or into a solo); each is sampled just before, on and just after.
SHOW_EDGES = [0.0, 0.2, 0.6, 0.8, 0.9, 1.0, 1.3, 1.4, 1.6, 1.8, 2.4, 2.6, 2.8, 3.0, 3.1, 3.2, 3.5, 3.8, 5.0, 6.5, 8.0,
              9.5, 11.0, 12.5, 14.0, 15.5, 15.6, 16.0, 16.4, 16.8, 17.2, 17.6, 18.8, 19.2, 19.4, 19.8, 20.0, 21.7, 21.9,
              22.0, 22.2, 23.5, 23.99, 24.0]
SOLO_EDGES = [0.0, 0.4, 0.6, 0.7, 1.6, 1.9, 2.1, 2.2, 5.4, 5.6, 5.8, 5.9, 7.1, 7.4, 7.9, 7.99, 8.0]


def cases():
    out = []
    for hour in (0, 12, 1, 10):                                      # the hour show, frame by frame (25 fps)
        out += [(hour, 0, 0.013 + 0.04 * i) for i in range(626)]
        out += [(hour, 0, max(0.0, e + d)) for e in SHOW_EDGES for d in (-0.003, 0.0, 0.003)]
        out += [(hour, 0, 1.0 + 1.4 * k + d) for k in range(13) for d in (-0.002, 0.0, 0.002, 0.4, 0.799, 0.801)]
    for minute in (15, 30, 45):                                      # the solos
        out += [(10, minute, 0.007 + 0.1 * i) for i in range(85)]
        out += [(10, minute, max(0.0, e + d)) for e in SOLO_EDGES for d in (-0.003, 0.0, 0.003)]
    out += [(9, 59, 59.0), (10, 0, 10.0), (10, 30, 4.0), (23, 59, 59.0), (12, 0, 0.0), (0, 0, 0.0), (11, 59, 59.999)]
    out += [(10, 0, 0.0), (9, 59, 59.5), (10, 0, 12.0), (10, 0, 3.0), (10, 0, 20.0), (10, 0, 4.0), (10, 30, 30.0)]
    out += [(14, m, s) for m in range(15) for s in (0.3, 13.7, 29.1, 44.9, 58.2)]  # a whole Journey quarter
    out += [(h, m, 0.0) for h, m in ((5, 30), (6, 0), (6, 31), (17, 20), (17, 45), (18, 0), (18, 31), (23, 0))]
    return out


def compare(tag, got, want, ids, ix, bad, worst):
    r, dsp, rsp, writes, cells = got
    if r != 0 or dsp != 0 or rsp != 0:
        bad.append(f"{tag}: VM result {r}, data stack {dsp}, return stack {rsp}")
        return
    poses, want_cells = want
    for (name, axis), value in poses.items():
        key = (ix[name], ids[AXES[axis]] if isinstance(axis, str) else axis)
        if key not in writes:
            bad.append(f"{tag} {name}.{axis}: not written")
            continue
        have = writes[key]
        # A rising puff wraps from its end pose to its start pose while fully
        # transparent. Float32 rounding can put the two clocks on opposite
        # sides of that invisible wrap; still compare the opacity itself.
        if (name.startswith('Smoke') and axis in ('x', 'y', 'z', 3040, 3041, 3042)
                and poses.get((name, 3051), 1) < 1 / 255
                and writes.get((ix[name], 3051), 1) < 1 / 255):
            continue
        if (name, axis) in L.SAWTOOTH:                               # wraps by one pattern step: compare modulo it
            step = L.SAWTOOTH[name, axis]
            d, kind, lim = abs((have - value + step / 2) % step - step / 2), "pos", 2e-3
        elif axis in ("a", "b", "c"):
            d, kind, lim = abs((have - value + .5) % 1.0 - .5), "rot", 2e-4
        else:
            # float32 clock second and coefficients: 2 mm is the most a correct director can differ from the model
            d, kind, lim = abs(have - value), "pos", 2e-3
        worst[kind] = max(worst[kind], d)
        if d > lim:
            bad.append(f"{tag} {name}.{axis}: forth {have:.6f} reference {value:.6f}")
    for c, value in want_cells.items():
        if abs(cells.get(c, -1) - value) > 1e-6:
            bad.append(f"{tag} cell {c}: forth {cells.get(c)} reference {value}")


def run(tmp: Path):
    ids, ix = build(tmp)
    host = Host(tmp, ids, ix)
    bad, worst, count = [], {"pos": 0.0, "rot": 0.0}, 0
    try:
        here = host.here()
        for label, argument, value, default in (
            ("Changing wind", "wind", 0, 1), ("Wind cycle", "wind_cycle", 0, 2),
            ("Smoke cycle", "smoke_cycle", 2, 1), ("Smoke phase spacing percent", "smoke_spacing", 50, 31),
            ("Smoke drift cm", "smoke_drift", 50, 160), ("Smoke rise cm", "smoke_rise", 100, 240),
            ("Smoke opacity percent", "smoke_opacity", 20, 45),
            ("Smoke starting size percent", "smoke_size", 80, 50), ("Smoke growth percent", "smoke_growth", 30, 120),
            ("Smoke fade in percent", "smoke_fade_in", 40, 20),
            ("Smoke fade out start percent", "smoke_fade_out", 75, 55),
        ):
            host.proc.stdin.write(f"P {ix[L.SETTINGS_TYPE]} {FIELDS[label]} {value}\n")
            compare(f"{label}={value}", host.frame(10, 1, 15), tl.frame(10, 1, 15, **{argument: value}),
                    ids, ix, bad, worst)
            host.proc.stdin.write(f"P {ix[L.SETTINGS_TYPE]} {FIELDS[label]} {default}\n")
            count += 1
        for still, lights, houses, numerals in ((0, 1, L.DEFAULT_HOUSES, 0), (1, 1, L.DEFAULT_HOUSES, 0),
                                                (0, 0, L.DEFAULT_HOUSES, 0), (0, 1, 0, 0), (0, 1, 6, 0), (1, 0, 24, 0),
                                                (0, 1, L.DEFAULT_HOUSES, 1), (1, 0, 24, 2)):
            host.settings(still, lights, houses, numerals)
            default = (still, lights, houses, numerals) == (0, 1, L.DEFAULT_HOUSES, 0)
            hours = [(h, 7, 30.0) for h in range(24)] + [(11, 59, 59.999), (12, 0, 0.0), (23, 59, 59.999), (0, 0, 0.0)]
            for h, m, s in (cases() if default else cases()[::17]) + hours:
                count += 1
                compare(f"{h:02}:{m:02}:{s:06.3f} still={still} lights={lights} houses={houses} numerals={numerals}",
                        host.frame(h, m, s), tl.frame(h, m, s, still=still, lights=lights, houses=houses,
                                                      numerals=numerals), ids, ix, bad, worst)
        host.settings(1, 1, 6, 0)
        for label, argument in (("Chimney smoke", "smoke"), ("Surf foam", "surf"),
                                ("Waterfall streaks", "fall"), ("Grass", "grass"), ("Shore puffins", "birds"), ("Sky", "sky"),
                                ("Sea motion", "sea_motion"), ("Boat motion", "boat_motion"), ("Sky detail", "sky_detail")):
            who = ix[L.SETTINGS_TYPE]
            for value in (0, 1):
                host.proc.stdin.write(f"P {who} {FIELDS[label]} {value}\n")
                count += 1
                compare(f"{label}={value}", host.frame(21, 3, 5),
                        tl.frame(21, 3, 5, still=1, houses=6, **{argument: value}), ids, ix, bad, worst)
            if label == "Sky detail":
                for detail in (0, 1):
                    host.proc.stdin.write(f"P {who} {FIELDS[label]} {detail}\n")
                    for sky in (0, 1):
                        host.proc.stdin.write(f"P {who} {FIELDS['Sky']} {sky}\n")
                        for hour in (6, 12, 18, 23):
                            count += 1
                            compare(f"sky detail={detail} sky={sky} hour={hour}", host.frame(hour, 0, 0),
                                    tl.frame(hour, 0, 0, still=1, houses=6, sky=sky, sky_detail=detail),
                                    ids, ix, bad, worst)
                host.proc.stdin.write(f"P {who} {FIELDS['Sky']} 1\n")
                host.proc.stdin.write(f"P {who} {FIELDS[label]} 1\n")
        for mode in range(5):
            who = ix[L.SETTINGS_TYPE]
            host.proc.stdin.write(f"P {who} {FIELDS['Time of day']} {mode}\n")
            count += 1
            compare(f"time preview={mode}", host.frame(14, 30, 5),
                    tl.frame(14, 30, 5, still=1, houses=6, time_of_day=mode), ids, ix, bad, worst)
        host.proc.stdin.write(f"P {who} {FIELDS['Time of day']} 0\n")
        who = ix[L.SETTINGS_TYPE]
        host.proc.stdin.write(f"P {who} {FIELDS['Clockwork show']} 0\n")
        _, _, _, writes, _ = host.frame(21, 0, 5)
        moving = [ix[f'{stem}{i}'] for stem in ('Lad', 'Prop', 'GateL', 'GateR') for i in range(1, L.N + 1)]
        moving += [ix['Puffin'], ix['Hatch']]
        if any(actor in moving for actor, _ in writes):
            bad.append('Clockwork show off: clockwork actors were still moved')
        host.proc.stdin.write(f"P {who} {FIELDS['Clockwork show']} 1\n")
        _, _, _, writes, _ = host.frame(21, 0, 5)
        if not all(any(actor == a for actor, _ in writes) for a in moving):
            bad.append('Clockwork show on: some clockwork actors did not resume')
        import datetime
        host.settings(1, 1, 6, 0)
        for year in (2000, 2026, 2099, 2100, 2400):
            for month, day in ((1, 1), (12, 10), (12, 11), (12, 24), (12, 25)):
                wall_day = (datetime.date(year, month, day) - datetime.date(2000, 1, 1)).days
                for enabled in (0, 1):
                    host.proc.stdin.write(f"P {ix[L.SETTINGS_TYPE]} {FIELDS['Seasonal events']} {enabled}\n")
                    count += 1
                    compare(f"season {year}-{month}-{day} enabled={enabled}", host.frame(21, 3, 5, wall_day),
                            tl.frame(21, 3, 5, still=1, houses=6, wall_day=wall_day, seasonal_events=enabled), ids, ix, bad, worst)
        host.proc.stdin.write(f"P {ix[L.SETTINGS_TYPE]} {FIELDS['Seasonal events']} 1\n")
        host.settings(0, 1, L.DEFAULT_HOUSES, 2)               # Arabic, then the holder goes: back to Runes
        host.no_holder()                                       # no settings object: the defaults apply
        for h, m, s in ((21, 40, 0.0), (10, 0, 10.0), (14, 2, 30.0), (3, 0, 0.0)):
            count += 1
            compare(f"no holder {h:02}:{m:02}:{s:06.3f}", host.frame(h, m, s), tl.frame(h, m, s), ids, ix, bad, worst)
    finally:
        host.close()
    return count, worst, bad, here


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad, here = run(Path(tmp))
    for line in bad[:40]:
        print("FAIL", line)
    print(f"{count} frames; worst position {worst['pos'] * 1000:.3f} mm, rotation {worst['rot']:.2e} rev; "
          f"{len(bad)} mismatches; zForth dictionary {here} bytes after loading the director")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
