#!/usr/bin/env python3
"""Run the Walden Ducks director in the engine's real zForth VM and compare every duck with timeline.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py) with deform-block recorded. The
director's binding words are bound to mailboxes this script sets and to the actor writes it reads back. Step 6 of
docs/plans/2026-12-23-walden-ducks-level.md: position to 1 cm of life size, heading to 0.005 turns, joints to 0.002.

    python3 tests/verify_walden_ducks_forth.py [--quick]        # run by task test-walden-ducks-forth
"""
from __future__ import annotations

import datetime
import math
import random
import struct
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

D = level_modules.load("walden_ducks", "director")
tl = D.tl

POSITION, HEADING, JOINT, LIGHT = 0.01, 0.005, 0.002, 0.05       # life metres, turns, turns, s of the light's day
EDGE = 0.0001           # s: at an instant where the timeline itself jumps, either side of it will do
SETTINGS = ("time", "season", "ducklings", "view", "paddle", "wakes")
SETTING_CELL = {name: 1500 + i for i, name in enumerate(SETTINGS)}
X, Y, Z, TURN, VISIBLE, SPEED = range(1, 7)                      # the "mailboxes" the test's outputs write
REPORT = 99                                                       # the "actor" of the words that answer for the level

BINDINGS = {f"wd-in-{name}": f"{cell} read-mailbox" for name, cell in SETTING_CELL.items()}
BINDINGS["wd-out-place"] = (">r " + " ".join(f"{field} 0 pickr write-actor-mailbox" for field in (VISIBLE, TURN, Z, Y, X))
                            + f" wd-speed {SPEED} r> write-actor-mailbox")
BINDINGS["wd-out-pose"] = ">r 8 r> 182 sys drop"                  # the engine's `block cells 8 actor deform-block`
ANSWERS = ("season", "block", "look", "whistle", "view", "wakes")

HOST = mm.HOST
for old, new in (
    ("static std::vector<Fin> fins;", "struct Pose { int actor, kind; std::vector<float> cells; };\nstatic std::vector<Pose> poses;\nstatic std::vector<Fin> fins;"),
    ("  else if ((int)id == 178)", """  else if ((int)id == 182) { Pose p; p.actor = (int)zf_pop(c); p.kind = (int)zf_pop(c); int n = (int)zf_pop(c), b = (int)zf_pop(c);
    for (int i = 0; i < n; i++) { if (!mbx.count(b + i)) { fprintf(stderr, "unset pose cell %d\\n", b + i); std::abort(); } p.cells.push_back(mbx[b + i]); }
    poses.push_back(p); zf_push(c, 0.0f); }
  else if ((int)id == 178)"""),
    ("  for (int i = 1; i < argc; i++) {", "  zf_cell before = 0;\n  for (int i = 1; i < argc; i++) {\n    if (i == argc - 1) zf_uservar_get(&ctx, ZF_USERVAR_HERE, &before);"),
    ("  char line[256];", "  zf_cell after = 0; zf_uservar_get(&ctx, ZF_USERVAR_HERE, &after); printf(\"DICT %d %d %d\\n\", (int)before, (int)after, ZF_DICT_SIZE); fflush(stdout);\n  char line[256];"),
    ("writes.clear(); fins.clear();", "writes.clear(); fins.clear(); poses.clear();"),
    ("""      for (auto& f : fins)""", """      for (auto& p : poses) { printf("P %d %d", p.actor, p.kind); for (float v : p.cells) printf(" %.9g", v); printf("\\n"); }
      for (auto& f : fins)"""),
    ('eval("mm-tick")', 'eval("wd-test")'),
):
    assert HOST.count(old) == 1, f"the Minute Machine host changed: {old!r} not found once"
    HOST = HOST.replace(old, new)

CONSTANTS = ["WALL_HOUR", "WALL_MINUTE", "WALL_SECOND", "WALL_DAY"]


def f32(v):
    return struct.unpack("f", struct.pack("f", v))[0]


class Host:
    def __init__(self, tmp: Path, ids, *files):
        self.ids = ids
        names = files or ("bootstrap.fth", "director.fth")
        self.proc = subprocess.Popen([str(tmp / "host"), *(str(tmp / n) for n in names)], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, text=True)
        line = self.proc.stdout.readline().split()
        if not line or line[0] != "DICT":
            raise RuntimeError(f"the director did not load: {line}")
        self.before, self.after, self.size = map(int, line[1:])

    def frame(self, days, hour, minute, second, settings, view=0, wakes=1):
        """(problems, {actor: (place, joints or None)}, {answer: value}) after one tick."""
        cells = {self.ids["WALL_HOUR"]: hour, self.ids["WALL_MINUTE"]: minute, self.ids["WALL_SECOND"]: second, self.ids["WALL_DAY"]: days,
                 SETTING_CELL["time"]: tl.TIMES.index(settings.time), SETTING_CELL["season"]: tl.SEASONS.index(settings.season),
                 SETTING_CELL["ducklings"]: settings.ducklings, SETTING_CELL["view"]: view, SETTING_CELL["paddle"]: int(settings.paddle),
                 SETTING_CELL["wakes"]: wakes}
        self.proc.stdin.write("".join(f"M {k} {v!r}\n" for k, v in cells.items()) + "T\n")
        self.proc.stdin.flush()
        head = self.proc.stdout.readline().split()
        if not head or head[0] != "RESULT":
            raise RuntimeError(f"host: {head}")
        bad = [] if head[1::2] == ["0", "0", "0"] or [head[1], head[3], head[5]] == ["0", "0", "0"] else [f"VM {' '.join(head)}"]
        writes, poses = {}, {}
        while (line := self.proc.stdout.readline().split())[0] != "END":
            if line[0] == "W":
                key = int(line[1]), int(line[2])
                if key in writes:
                    bad.append(f"{key} written twice")
                writes[key] = float(line[3])
            elif line[0] == "P":
                if line[2] != "8" or int(line[1]) in poses:
                    bad.append(f"pose {line[:3]}")
                poses[int(line[1])] = [float(v) for v in line[3:]]
        ducks = {}
        for i, actor in enumerate(tl.ACTORS):
            place = [writes.get((i, field)) for field in range(1, 7)]
            if None in place:
                bad.append(f"{actor} not placed")
                continue
            ducks[actor] = place, poses.get(i)
        return bad, ducks, {name: writes.get((REPORT, k)) for k, name in enumerate(ANSWERS)}

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def build(tmp: Path):
    text = D.script(BINDINGS)
    assert text.rsplit(";", 1)[1].split() == ["wd-tick"], "only the tick may follow the last definition"
    # wd-speed@ is defined after the tick's words, so the test's output word reads the same mailbox itself
    speed = D.expand(D.WORDS)[1]["v"]
    text = text.replace(" wd-speed ", f" {speed} read-mailbox ")
    answers = " ".join(f"wd-{name}@ {k} {REPORT} write-actor-mailbox" for k, name in enumerate(ANSWERS))
    shim = types.SimpleNamespace(definitions=lambda ix: text + f": wd-test wd-tick {answers} ;\n", default_indices=lambda: {})
    ids, _ = mm.build_with(tmp, HOST, CONSTANTS, shim)
    (tmp / "plain.fth").write_text(D.script())
    (tmp / "high.fth").write_text("20000 h !\n")                  # past 16383 every call costs five bytes, not two
    return ids


def turns_apart(a, b):
    return abs((a - b + 0.5) % 1.0 - 0.5)


def differences(actor, got, want):
    """[(kind, error, text)] of one duck."""
    (x, y, z, turn, visible, _), cells = got
    out = [("position", math.dist((x / tl.SCALE, y / tl.SCALE, z / tl.SCALE), want[1:4]), "place"),
           ("heading", turns_apart(turn, want.heading), "heading")]
    if bool(visible) != want.visible or visible not in (0, 1):
        out.append(("visible", math.inf, f"visible {visible}, reference {want.visible}"))
    names = tl.ADULT_JOINTS if actor in tl.ADULTS else tl.DUCKLING_JOINTS
    if (cells is None) != (not visible) or (cells is not None and len(cells) != 3 * len(names)):
        out.append(("visible", math.inf, f"{cells and len(cells)} pose cells at visible {visible}"))
    elif cells is not None:
        out += [("joints", abs(cells[3 * j + a] - want.joints[name][a]), f"{name}.{'xyz'[a]}") for j, name in enumerate(names) for a in range(3)]
    return out


LIMIT = {"position": POSITION, "heading": HEADING, "joints": JOINT, "visible": 0.0}


class Tally:
    def __init__(self):
        self.samples = self.edges = self.posed = self.startled = 0
        self.worst = {"position": (0.0, ""), "heading": (0.0, ""), "joints": (0.0, "")}
        self.bad, self.seen = [], set()

    def check(self, host, date, hour, minute, second, settings):
        second = min(f32(second), 59.99999)
        second = f32(second)
        day, sod = tl.day_of_year(date.month, date.day), hour * 3600 + minute * 60 + second
        tag = f"{date} {hour:02}:{minute:02}:{second:08.5f} {settings.time}, {settings.season}, {settings.ducklings}"
        problems, ducks, answers = host.frame((date - datetime.date(2000, 1, 1)).days, hour, minute, second, settings)
        self.samples += 1
        self.bad += [f"{tag}: {p}" for p in problems]
        m, want = tl.resolve(tl.Clock(day, sod), settings), tl.frame(tl.Clock(day, sod), settings)
        self.startled += m.u >= 0
        self.seen.add((settings.time, m.season, m.block, m.u >= 0))
        if tl.SEASONS[int(answers["season"])] != m.season or answers["block"] != m.block or (answers["whistle"] >= 0) != (m.u >= 0):
            self.bad.append(f"{tag}: answers {answers}, reference {m.season} {m.block} {m.u}")
        if abs((answers["look"] - m.look_seconds + 43200) % 86400 - 43200) > LIGHT:
            self.bad.append(f"{tag}: light at {answers['look']}, reference {m.look_seconds}")
        near = None
        for actor, got in ducks.items():
            self.posed += got[1] is not None
            errors = differences(actor, got, want[actor])
            if any(e > LIMIT[kind] for kind, e, _ in errors):
                near = near or [tl.frame(tl.Clock(day, sod + d), settings) for d in (-EDGE, EDGE)]
                for other in near:
                    again = differences(actor, got, other[actor])
                    if all(e <= LIMIT[kind] for kind, e, _ in again):
                        self.edges += 1
                        break
                else:
                    self.bad += [f"{tag}: {actor} {what} off by {e:.5f}" for kind, e, what in errors if e > LIMIT[kind]]
                continue
            for kind, e, what in errors:
                if kind in self.worst and e > self.worst[kind][0]:
                    self.worst[kind] = e, f"{actor} {what} {tag}"


def clocks(time, rng, extra):
    """(hour, minute, second): the whole whistle, both sides of every block boundary, and `extra` at random."""
    out = [(rng.randrange(24), 0, s) for s in (0.0, 0.4, 1.0, 1.5, 2.2, 3.3, 5.1, 6.0, 8.4, 8.6, 9.7, 12.5, 15.9, 18.7, 21.9, 22.1, 23.0, 23.9, 24.1, 27.0)]
    out += [(rng.randrange(24), 59, s) for s in (57.0, 59.9)]
    if time == "Local":
        starts = list(tl.BLOCK_STARTS) + [0]
    else:
        ends = [sum(tl.FAST_LENGTHS[:b]) - tl.FAST_PHASE for b in range(6)] if time == "Fast day" else [-tl.FIXED_PHASE]
        starts = [240 * rng.randrange(1, 359) + e for e in ends]
    for start in starts:
        for d in (-5.0, -0.7, -0.01, 0.0, 0.01, 0.7, 3.1, 6.3):
            whole, part = divmod(d, 1)
            sod = int(start + whole) % 86400
            out.append((sod // 3600, sod // 60 % 60, sod % 60 + part))
    out += [(rng.randrange(24), rng.randrange(60), rng.uniform(0, 60)) for _ in range(extra)]
    return out


SEASON_DAYS = {"Spring": (4, 20), "Summer": (7, 1), "Autumn": (10, 20), "Winter": (1, 10)}


def sweep(host, tally, extra):
    rng = random.Random(20261223)
    for time in tl.TIMES:
        for season in tl.SEASONS:
            for name, (month, day) in SEASON_DAYS.items():
                if season != "Local" and name != "Summer":
                    continue                                     # the date matters only to the Local season
                for i, (h, m, s) in enumerate(clocks(time, rng, extra)):
                    settings = tl.Settings(time, season, (0, 7, 12)[(i + i // 3) % 3], paddle=i % 11 != 10)
                    tally.check(host, datetime.date(2026, month, day), h, m, s, settings)
    for brood in range(13):                                      # every brood size, in file, bunched and fanned out
        for h, m, s in clocks("Fast day", rng, extra // 4):
            tally.check(host, datetime.date(2026, 7, 1), h, m, s, tl.Settings(ducklings=brood))


def seasons(host, tally):
    """Every season's first day and the day before it, and the end of February, from 2000 to 2099."""
    for year in range(2000, 2100):
        days = [datetime.date(year, m, d) for m, d, _ in tl.SEASON_STARTS]
        days += [d - datetime.timedelta(1) for d in days] + [datetime.date(year, 3, 1), datetime.date(year, 2, 28), datetime.date(year, 1, 1),
                                                              datetime.date(year, 12, 31), datetime.date(year, 3, 1) - datetime.timedelta(1)]
        for date in days:
            tally.check(host, date, 16, 7, 12.5, tl.Settings("Local", "Local", 3))


def jumps(tmp, ids, host, tally):
    """A clock thrown about: each stop must give, to the last bit, what a VM that has just started gives there."""
    stops = [((2026, 7, 1), 9, 31, 2.25, tl.Settings("Local", "Local", 12)), ((2026, 1, 2), 3, 0, 5.0, tl.Settings("Local", "Local", 12)),
             ((2026, 10, 20), 16, 0, 6.5, tl.Settings("Local", "Local", 0)), ((2026, 7, 1), 0, 2, 41.75, tl.Settings()),
             ((2026, 7, 1), 23, 59, 59.9, tl.Settings("Night")), ((2027, 4, 9), 6, 45, 30.0, tl.Settings("Dawn", "Local", 7, False)),
             ((2026, 7, 1), 16, 0, 5.75, tl.Settings("Day", "Summer", 12))]
    count = 0
    for a in stops:
        fresh = Host(tmp, ids)
        want = fresh.frame((datetime.date(*a[0]) - datetime.date(2000, 1, 1)).days, *a[1:])
        fresh.close()
        for b in stops:
            for date, *at in (b, a):
                tally.check(host, datetime.date(*date), *at)
            got = host.frame((datetime.date(*a[0]) - datetime.date(2000, 1, 1)).days, *a[1:])
            if got != want:
                tally.bad.append(f"jump from {b} to {a} is not what a fresh start gives")
            count += 1
    return count


def run(quick=False):
    with tempfile.TemporaryDirectory(prefix="wd-forth-") as t:
        tmp = Path(t)
        ids = build(tmp)
        sizes = []
        for files in (("bootstrap.fth", "plain.fth"), ("bootstrap.fth", "high.fth", "plain.fth")):
            h = Host(tmp, ids, *files)
            sizes.append(h.after - h.before)
            h.close()
        host, tally = Host(tmp, ids), Tally()
        try:
            sweep(host, tally, 20 if quick else 150)
            seasons(host, tally)
            jumped = jumps(tmp, ids, host, tally)
        finally:
            host.close()
    return tally, jumped, sizes


def main() -> int:
    if set(sys.argv[1:]) & {"-h", "--help"}:
        print(__doc__)
        return 0
    tally, jumped, sizes = run("--quick" in sys.argv)
    for line in tally.bad[:40]:
        print("FAIL", line)
    missing = [(t, s, b) for t in ("Fast day", "Local") for s in SEASON_DAYS for b in range(6) if not any(x[:3] == (t, s, b) for x in tally.seen)]
    print(f"{tally.samples} samples ({tally.startled} in a whistle), {tally.posed} poses, {len(tally.seen)} kinds of moment; "
          f"{jumped} clock jumps bit-identical to a fresh start; {tally.edges} ducks matched within {EDGE * 1000:g} ms of a jump in the timeline")
    for kind, unit, scale in (("position", "mm of life size", 1000), ("heading", "turns", 1), ("joints", "turns", 1)):
        e, where = tally.worst[kind]
        print(f"worst {kind}: {e * scale:.6f} {unit} ({where})")
    print(f"dictionary: director {sizes[0]} bytes, {sizes[1]} when loaded above address 16383, of {131072}")
    if missing:
        print(f"FAIL never sampled: {missing}")
    print("PASS" if not tally.bad and not missing else f"FAIL: {len(tally.bad)} mismatches")
    return 1 if tally.bad or missing else 0


if __name__ == "__main__":
    sys.exit(main())
