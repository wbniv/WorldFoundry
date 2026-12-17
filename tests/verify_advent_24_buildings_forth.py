#!/usr/bin/env python3
"""Run the generated Advent 24 Buildings directors in the real zForth VM and compare them with timeline.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py) with the advent tick word,
and the visibility cells printed as well as the actor writes. Plan docs/plans/2026-12-01-advent-24-buildings.md,
Verification 3 and 4:

  - dream: every frame of the 8 -> 9 December midnight at 0.5 s, slot boundaries on 1, 12 and 24 December, the
    final hold, 31 December and outside December; camera, plaque and surprise headings, focus and lock, and the
    visibility cells against timeline.dream; never a future door;
  - app: a scripted remote (move, Select, wait, Select; Select on a future door; Up/Down; held keys; the 12 s
    auto-close) at 60 frames a second, frame by frame against timeline.App;
  - the stacks stay balanced every frame.

    python3 tests/verify_advent_24_buildings_forth.py
"""
from __future__ import annotations

import math
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

L, tl, AF = level_modules.load("advent_24_buildings", "layout", "timeline", "forth")

HOST = (mm.HOST
        .replace('eval("mm-tick")', 'eval("av-tick")')
        .replace('for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);',
                 'for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);\n'
                 '      for (auto& kv : mbx) if ((kv.first >= 300 && kv.first < 600) || (kv.first >= 1020 && kv.first < 1044) || kv.first == 1937 || kv.first == 1938) printf("V %d %.9g\\n", kv.first, kv.second);'))
assert 'eval("av-tick")' in HOST and '"V %d' in HOST, 'the Minute Machine host changed: patch points not found'
CONSTANTS = ["FOG_NEAR", "FOG_FAR", "X_POS", "Y_POS", "Z_POS", "X_SCALE", "Y_SCALE", "Z_SCALE", "ROTATION_B", "ROTATION_C", "WALL_HOUR", "WALL_MINUTE", "WALL_SECOND", "WALL_DAY",
             "DELTA_TIME", "HARDWARE_JOYSTICK1_RAW", "WALL_UTC_OFFSET", "MATERIAL_OPACITY"]


class Host:
    def __init__(self, tmp: Path, ids):
        self.ids = ids
        self.proc = subprocess.Popen([str(tmp / "host"), str(tmp / "bootstrap.fth"), str(tmp / "director.fth")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def frame(self, day: int, sod: float, dt: float = 1 / 60, raw: int = 0, snow: int = 1,
              ambient: int = 1, drift: int = 1, lights: int = 1, pace: int = 20, mode: int = 3, control: int = 1,
              candles: int = 1, flicker: int = 1, tod: int = 0, forest_candles: int = 1, many_candles: int = 0, haze: int = 1,
              stars: int = 1, twinkle: int = 1, count: int = L.SKY_STARS_DEFAULT, size: int = 1, strength: int = L.SKY_TWINKLE_STRENGTH,
              speed: int = L.SKY_TWINKLE_SPEED, style: int = L.STYLE_NATURAL, moon: int = 1, glow: int = 1, utc_offset: int = 0, detail: int = 1, detail_lod: int = 1, inspect: int = 0):
        h, m = int(sod // 3600) % 24, int(sod // 60) % 60
        sec = sod % 60.0
        for name, v in (("WALL_DAY", day), ("WALL_HOUR", h), ("WALL_MINUTE", m), ("WALL_SECOND", sec),
                        ("DELTA_TIME", dt), ("HARDWARE_JOYSTICK1_RAW", raw), ("WALL_UTC_OFFSET", utc_offset)):
            self.proc.stdin.write(f"M {self.ids[name]} {v!r}\n")
        # the property@ stub answers field N from mailbox 1000 + N: every settings field has its default unless set here
        values = {"Snowfall": snow, "Ambient motion": ambient, "Camera drift": drift, "Window lights": lights, "Reveal pace": pace,
                  "Camera motion": mode, "Camera control": control, "Inspect houses": inspect, AF.DETAIL_FIELD: detail,
                  AF.FOREST_FIELD: 1, AF.CANDLES_FIELD: candles, AF.FOREST_CANDLES_FIELD: forest_candles, AF.MANY_CANDLES_FIELD: many_candles, AF.FLICKER_FIELD: flicker, AF.TIME_FIELD: tod, AF.HAZE_FIELD: haze,
                  AF.STARS_FIELD: stars, AF.TWINKLE_FIELD: twinkle, AF.COUNT_FIELD: count, AF.SIZE_FIELD: size, AF.STRENGTH_FIELD: strength,
                  AF.SPEED_FIELD: speed, AF.STYLE_FIELD: style, AF.MOON_FIELD: moon, AF.GLOW_FIELD: glow, AF.DETAIL_LOD_FIELD: detail_lod,
                  **dict(zip(AF.LOOK_FIELDS, AF.LOOK_DEFAULTS))}
        for name, index in AF.DEFAULT_FIELDS.items():
            self.proc.stdin.write(f"M {1000 + index} {values[name]}\n")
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


def build(tmp: Path, mode: str):
    shim = types.SimpleNamespace(definitions=lambda ix: AF.definitions(ix, mode), default_indices=AF.default_indices)
    ids, ix = mm.build_with(tmp, HOST, CONSTANTS, shim)
    with (tmp / "bootstrap.fth").open("a") as f:
        f.write("\n: property@ nip 1000 + read-mailbox 1 ;\n")
    return ids, ix


def compare_frame(tag, got, frame, sod, ix, ids, bad, worst, candle_settings=(1, 1, 1, 0), tod=0, haze=1):
    r, dsp, rsp, writes, cells = got
    if r != 0 or dsp != 0 or rsp != 0:
        bad.append(f"{tag}: VM result {r}, data stack {dsp}, return stack {rsp}")
        return
    for name, period in (("StationHour", 43200), ("StationMinute", 3600)):
        got_angle = writes.get((ix[name], ids["ROTATION_B"]))
        expected = (sod % period) / period
        if got_angle is None or abs((got_angle - expected + .5) % 1.0 - .5) > 1e-4:
            bad.append(f"{tag} {name}: expected {expected}, got {got_angle}")
    for name, period in (("WatermillWheel", 20), ("WindmillSails", L.WINDMILL_PERIOD)):
        got_angle = writes.get((ix[name], ids["ROTATION_B"]))
        expected = (sod % period) / period
        if got_angle is None or abs((got_angle - expected + .5) % 1.0 - .5) > 1e-4:
            bad.append(f"{tag} {name}: expected {expected}, got {got_angle}")
    poses, want_cells = tl.poses(frame, sod)
    want_cells.update(tl.candle_cells(frame, sod, candles=candle_settings[0], flicker=candle_settings[1], forest_candles=candle_settings[2], many_candles=candle_settings[3], tod=tod))
    want_cells.update(tl.tod_cells(sod, tod))
    want_cells.update(tl.haze_cells(haze))
    for name, want in tl.tod_opacity(sod, tod).items():          # the sky layers' and veils' opacity writes
        have = writes.get((ix[name], L.OPACITY_CELL))
        if have is None or abs(have - want) > 2e-3:
            bad.append(f"{tag} {name} opacity: forth {have} reference {want:.4f}")
    for name, pose in poses.items():
        actor = ix[name]
        checks = [("ROTATION_C", 3)] if name.startswith(("Plaque", "Surprise")) else [("X_POS", 0), ("Y_POS", 1), ("Z_POS", 2)]
        for fname, k in checks:
            key = (actor, ids[fname])
            if key not in writes:
                bad.append(f"{tag} {name}.{fname}: not written")
                continue
            want, have = pose[k], writes[key]
            if fname.startswith("ROTATION"):
                d, kind, lim = abs((have - want + .5) % 1.0 - .5), "rot", 1e-4
            else:
                # The director's clock is a float32 second of the hour (ulp 2.4e-4 s below 3600); the camera flies at up
                # to about 20 m/s, so 5 mm is the most a correct float32 director can differ from the float64 model.
                d, kind, lim = abs(have - want), "pos", 5e-3
            worst[kind] = max(worst[kind], d)
            if d > lim:
                bad.append(f"{tag} {name}.{fname}: forth {have:.6f} reference {want:.6f}")
    for c, want in want_cells.items():
        have = cells.get(c)
        if have is None or abs(have - want) > 1e-6:
            bad.append(f"{tag} cell {c}: forth {have} reference {want}")


def run_dream(tmp: Path):
    ids, ix = build(tmp, "dream")
    host = Host(tmp, ids)
    bad, worst = [], {"pos": 0.0, "rot": 0.0}
    D = tl.day_number
    cases = []
    d8, d9 = D(2026, 12, 8), D(2026, 12, 9)
    cases += [(d8, 86400 - 30 + 0.5 * i) for i in range(60)] + [(d9, 0.5 * i) for i in range(500)]
    for day in (D(2026, 12, 1), D(2026, 12, 12), D(2026, 12, 24)):
        n = tl.eligible(day)
        cyc = n * L.PACE + L.HOLD_END
        for k in range(n + 1):
            for du in (-0.01, 0.01, 1.0, 2.2, 3.3, 4.7, 6.0, 10.0, 17.4, 17.6, 19.0):
                t = 3 * cyc + k * L.PACE + du
                cases.append((day, t))
    cases += [(D(2026, 12, 31), 43200.0 + i * 3.1) for i in range(40)]
    cases += [(D(2026, 11, 30), 100.0), (D(2027, 1, 1), 5.0), (D(2028, 2, 29), 7.0), (D(2028, 12, 9), 50000.0)]
    clock = tl.CameraClock()          # the director's camera clock is state: the model keeps it too, and a jump of a second or more snaps
    for day, sod in cases:
        got = host.frame(day, sod)
        compare_frame(f"dream {tl.civil_from_day(day)} {sod:.2f}", got, tl.dream(day, sod, cam=clock.update(sod, 1 / 60)), sod, ix, ids, bad, worst)
    for value in (0, 1, 0, 1):
        result = host.frame(d9, 360.0, snow=value)
        for group in range(L.SNOW_GROUPS):
            if result[4].get(L.SNOW_CELL0 + group) != value:
                bad.append(f"snow setting {value} group {group}: {result[4].get(L.SNOW_CELL0 + group)}")
    for sod in (360.0, 361.0):
        result = host.frame(d9, sod, snow=1)
        for group in range(L.SNOW_GROUPS):
            phase = (sod / 20 + group / L.SNOW_GROUPS) % 1
            expected = 36 - phase * 40
            actual = result[3].get((ix[f'SnowFlight{group:02}'], ids['Z_POS']))
            if actual is None or abs(actual - expected) > .01:
                bad.append(f"snow group {group} at {sod}: expected height {expected}, got {actual}")
    slow = host.frame(d9, 25, pace=40)
    fast = host.frame(d9, 25, pace=12)
    if slow[4].get(L.VIS_SURPRISE0 + 1) == fast[4].get(L.VIS_SURPRISE0 + 1):
        bad.append('reveal pace did not change the active cycle')
    dark = host.frame(d9, 100, lights=0)
    if any(dark[4].get(L.VIS_WINDOWS0 + i) != 0 for i in range(24)):
        bad.append('window lights setting did not turn the windows off')
    still_a = host.frame(d9, 300, ambient=0)
    still_b = host.frame(d9, 301, ambient=0)
    for name in ('WatermillWheel', 'WindmillSails'):
        key = (ix[name], ids['ROTATION_B'])
        if still_a[3].get(key) != still_b[3].get(key):
            bad.append(f'{name} moved while ambient motion was off')
    if host.frame(d9, 301, ambient=1)[4].get(L.VIS_TRAIN) != 1:
        bad.append('station train did not enter during its visible interval')
    if host.frame(d9, 310, ambient=1)[4].get(L.VIS_TRAIN) != 0:
        bad.append('station train stayed visible outside its interval')
    host.close()
    return len(cases), worst, bad


def run_app(tmp: Path):
    ids, ix = build(tmp, "app")
    host = Host(tmp, ids)
    model = tl.App()
    bad, worst = [], {"pos": 0.0, "rot": 0.0}
    day, sod, dt = tl.day_number(2026, 12, 12), 64800.0, 1 / 60
    # (frames, raw) segments: each press is one frame down then released
    script = [(30, 0), (1, L.BTN_A), (60 * 5, 0), (1, L.BTN_A), (60 * 4, 0),          # open 12, close it
              (1, L.BTN_RIGHT), (2, 0), (1, L.BTN_A), (60, 0),                            # 13 is future: shake
              (1, L.BTN_UP), (2, 0), (1, L.BTN_UP), (2, 0), (1, L.BTN_DOWN), (2, 0),       # 13 -> 5 -> 5 -> 13
              (1, L.BTN_LEFT), (2, 0), (1, L.BTN_LEFT), (20, L.BTN_LEFT), (2, 0),          # held key: one step
              (1, L.BTN_A), (60 * 18, 0),                                                  # 11: auto-close after 12 s
              (1, L.BTN_DOWN), (2, 0), (1, L.BTN_DOWN), (2, 0), (1, L.BTN_RIGHT), (2, 0),  # clamp at the bottom row
              (1, L.BTN_UP), (2, 0), (70, L.BTN_A), (30, 0),                               # a long OK: the form's, no door
              (20, L.BTN_A), (60 * 6, 0),                                                  # a 1/3 s press: opens
              (120, L.BTN_RIGHT), (60 * 6, 0), (90, L.BTN_UP), (60 * 2, 0), (70, L.BTN_DOWN), (60 * 8, 0),   # steer, release, glide back
              (90, L.BTN_TURN_L), (30, 0), (45, L.BTN_TURN_R | L.BTN_IN), (60 * 6, 0),     # touch drag and spread: no wait, ease in; glide back
              (40, L.BTN_OUT), (1, L.BTN_TURN_L | L.BTN_LEFT), (20, L.BTN_TURN_L | L.BTN_LEFT), (60 * 8, 0),   # pinch in; a key with its twin
              (1, L.BTN_TURN_R), (2, 0), (1, L.BTN_A), (60, 0),                           # a one-frame touch bit never moves the door focus or presses OK
              (60 * 130, 0)]                                                               # idle: the tour passes blend in
    frames = 0
    for count, raw in script:
        for _ in range(count):
            sod += dt
            got = host.frame(day, sod, dt, raw)
            want = model.step(day, sod, dt, raw)
            compare_frame(f"app frame {frames} raw {raw}", got, want, sod, ix, ids, bad, worst)
            frames += 1
            if len(bad) > 20:
                host.close()
                return frames, worst, bad
    host.close()
    # the other Camera motion settings, and Camera control off: a hold, a release and a long idle against the same model
    for mode, control in ((0, 1), (1, 1), (2, 1), (3, 0)):
        other = Host(tmp, ids)
        model = tl.App(mode=mode, control=control)
        sod2 = 64800.0
        for count, raw in ((30, 0), (150, L.BTN_LEFT), (60 * 8, 0), (100, L.BTN_UP), (60 * 70, 0)):
            for _ in range(count):
                sod2 += dt
                got = other.frame(day, sod2, dt, raw, mode=mode, control=control)
                want = model.step(day, sod2, dt, raw)
                compare_frame(f"app mode {mode} control {control} frame {frames} raw {raw}", got, want, sod2, ix, ids, bad, worst)
                frames += 1
        other.close()
    # Inspect houses: every house in every view, taps, holds, touch, a change of mind in mid-flight, the way back, a long OK, the setting
    # switched off from under it, a future door, and outside December
    R, Lf, U, Dn, A = L.BTN_RIGHT, L.BTN_LEFT, L.BTN_UP, L.BTN_DOWN, L.BTN_A
    tour = [(30, 0), (1, A), (160, 0)]
    for _ in L.INSPECT_VIEWS:
        tour += [(3, R), (90, 0)] * 24 + [(3, U), (90, 0)]
    tour += [(3, Lf), (20, 0), (3, Lf), (90, 0), (3, Dn), (90, 0), (90, R), (30, 0), (200, Lf), (10, 0), (60, U), (200, Dn), (3, R), (100, 0),
             (30, L.BTN_TURN_L), (30, L.BTN_IN), (30, 0), (3, R | U), (90, 0), (70, A), (30, 0), (3, A), (40, 0), (3, A), (200, 0), (3, A), (150, 0)]
    for date, seconds, segments in ((day, 0, tour), (tl.day_number(2026, 7, 1), 0, tour[:8] + [(3, A), (200, 0)]), (day, 1, tour[:8])):
        other, model, sod6 = Host(tmp, ids), tl.App(inspect=1), 64800.0
        for count, raw in segments + [(0, 0)] + ([(200, -1)] if seconds else []):
            for _ in range(count):
                sod6 += dt
                model.inspect = 0 if raw == -1 else 1
                got = other.frame(date, sod6, dt, max(raw, 0), inspect=model.inspect)
                want = model.step(date, sod6, dt, max(raw, 0))
                compare_frame(f"app inspect frame {frames} raw {raw}", got, want, sod6, ix, ids, bad, worst)
                frames += 1
                if len(bad) > 20:
                    other.close()
                    return frames, worst, bad
        other.close()
    # Candles off, and Flicker off, against the model: the sticks and flames hide, or pose 1 holds; and the same on a day before the finale
    # (24 December has the tree, so its candles and flames show) and outside December (nothing is lit)
    for candles, flicker, forest_candles, many_candles in ((0, 1, 1, 1), (1, 0, 1, 0), (1, 1, 1, 0), (1, 1, 0, 0), (1, 1, 0, 1), (1, 1, 1, 1)):
        for d2, label in ((day, "12 Dec"), (tl.day_number(2026, 12, 24), "24 Dec"), (tl.day_number(2026, 7, 1), "July")):
            other, model, sod3 = Host(tmp, ids), tl.App(), 64800.0
            for _ in range(180):
                sod3 += dt
                got = other.frame(d2, sod3, dt, 0, candles=candles, flicker=flicker, forest_candles=forest_candles, many_candles=many_candles)
                want = model.step(d2, sod3, dt, 0)
                compare_frame(f"app candles {candles} flicker {flicker} forest candles {forest_candles} many {many_candles} {label} frame {frames}", got, want, sod3, ix, ids, bad, worst,
                              candle_settings=(candles, flicker, forest_candles, many_candles))
                frames += 1
            other.close()
    # Time of day: each mode at the edges and middles of both transitions, noon, evening and night (the opacities, the visibility
    # cells and the veils following the camera), with Candles = Night, which follows the same setting
    for tod in (0, 1, 2, 3):
        for hour in (0.0, 5.4, 5.75, 6.0, 6.25, 6.6, 12.0, 17.4, 17.75, 18.0, 18.25, 18.6, 23.0):
            other, model, sod4 = Host(tmp, ids), tl.App(), hour * 3600.0
            for _ in range(8):
                sod4 += dt
                got = other.frame(day, sod4, dt, 0, tod=tod, candles=2, many_candles=1)
                want = model.step(day, sod4, dt, 0)
                compare_frame(f"app time of day {tod} at {hour} frame {frames}", got, want, sod4, ix, ids, bad, worst, candle_settings=(2, 1, 1, 1), tod=tod)
                frames += 1
            other.close()
    # Depth haze: the camera's fog distances follow the checkbox, ticked or not, in the app and with the other settings changed
    for haze in (0, 1, 0):
        other, model, sod5 = Host(tmp, ids), tl.App(), 64800.0
        for _ in range(6):
            sod5 += dt
            got = other.frame(day, sod5, dt, 0, haze=haze)
            want = model.step(day, sod5, dt, 0)
            compare_frame(f"app depth haze {haze} frame {frames}", got, want, sod5, ix, ids, bad, worst, haze=haze)
            frames += 1
        other.close()
    still = Host(tmp, ids)
    a = still.frame(day, 300, drift=0)
    b = still.frame(day, 301, drift=0)
    for axis in ('X_POS', 'Y_POS', 'Z_POS'):
        key = (ix['cs_wide'], ids[axis])
        if a[3].get(key) != b[3].get(key):
            bad.append(f'wide camera {axis} moved while drift was off')
    still.close()
    return frames, worst, bad


def main() -> int:
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        return 0
    failed = False
    for name, run in (("dream", run_dream), ("app", run_app)):
        with tempfile.TemporaryDirectory(prefix=f"advent-forth-{name}-") as t:
            n, worst, bad = run(Path(t))
        print(f"{name}: {n} frames, worst position {worst['pos']:.2e} m, worst heading {worst['rot']:.2e} rev, "
              f"{len(bad)} mismatches")
        for line in bad[:20]:
            print("  ", line)
        failed |= bool(bad)
    print("PASS" if not failed else "FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
