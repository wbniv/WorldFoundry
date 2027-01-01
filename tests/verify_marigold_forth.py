#!/usr/bin/env python3
"""Run a Marigold village's director in the engine's real zForth VM and compare every write with its timeline.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py), printing the visibility cells
after each frame. Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, Phase 2's gate (HOWTO T4):

  - the hour, frame by frame, at 01:00, 10:00, noon and midnight (1, 10, 12 and 12 calls), and just before, on and after
    every moment something starts or ends in it;
  - every hour of the day on and round the hour, in both Numerals styles;
  - entry at 09:59:59, 10:00:10, 10:30:04, 23:59:59, noon and midnight, and clock jumps both ways (the director keeps no
    state, so a jump is just the next sample);
  - the sun at 06:00 and 17:59, the moon at 18:00 and 05:59;
  - a whole Journey quarter, Still and each review view;
  - the settings, answered to property@ from a table as the MexicanVillageSettings holder would, and once with no holder at
    all: every one alone at each of its values, by day, at dusk and by night, and several together;
  - day and night minute by minute, the papel picado's ripple through the hour, and the seasonal sets on every day of a
    common and of a leap year, and round each window's first and last moment;
  - the stacks balanced every frame.

    python3 tests/verify_marigold_forth.py
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path
import subprocess
import sys
import tempfile
import types

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

CELLS = (700, 960)                       # the visibility mailboxes the host prints
BONES = range(800, 854)                  # marigold_troupe's block for deform-block, which lies between them
HOST = (mm.HOST
        .replace('for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);',
                 'for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);\n'
                 f'      for (auto& kv : mbx) if (kv.first >= {CELLS[0]} && kv.first < {CELLS[1]}) '
                 'printf("V %d %.9g\\n", kv.first, kv.second);\n'
                 '      for (auto& p : poses) { printf("D %d", p.actor); for (float v : p.c) printf(" %.9g", v); printf("\\n"); } poses.clear();')
        .replace('  else if ((int)id == 178) { zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f); }\n', '')
        .replace('static std::vector<W> writes;', 'static std::vector<W> writes;\nstatic std::map<std::pair<int,int>, float> props;\n'
                 'struct Pose { int actor; std::vector<float> c; };\nstatic std::vector<Pose> poses;   // deform-block calls, with the block as it stood')
        .replace('  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}',
                 """  else if ((int)id == 178) { int f = (int)zf_pop(c); int a = (int)zf_pop(c); auto it = props.find({a, f});
    zf_push(c, it == props.end() ? 0.0f : it->second); zf_push(c, it == props.end() ? 0.0f : 1.0f); }
  else if ((int)id == 182) { int a = (int)zf_pop(c), k = (int)zf_pop(c), n = (int)zf_pop(c), b = (int)zf_pop(c);
    Pose p{a, {}}; for (int i = 0; i < n; i++) p.c.push_back(mbx[b + i]); poses.push_back(p); zf_push(c, k == 8 ? 0.0f : 5.0f); }
  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}""")
        .replace("else if (line[0] == 'T') {",
                 '''else if (line[0] == 'P') { int a, f; float v; sscanf(line + 2, "%d %d %f", &a, &f, &v); props[{a, f}] = v; }
    else if (line[0] == 'Q') { props.clear(); }
    else if (line[0] == 'H') { zf_cell h = 0; zf_uservar_get(&ctx, ZF_USERVAR_HERE, &h); printf("HERE %d\\n", (int)h); fflush(stdout); }
    else if (line[0] == 'T') {''')
        .replace('eval("mm-tick")', 'eval("mc-tick")'))
assert HOST.count('mc-tick') == 1 and '"V %d' in HOST and 'HERE %d' in HOST and 'id == 182' in HOST and 'std::vector<Pose> poses' in HOST, 'the Minute Machine host changed'
CONSTANTS = ['X_POS', 'Y_POS', 'Z_POS', 'ROTATION_A', 'ROTATION_B', 'ROTATION_C', 'WALL_HOUR', 'WALL_MINUTE', 'WALL_SECOND', 'WALL_DAY']
AXES = dict(x='X_POS', y='Y_POS', z='Z_POS', a='ROTATION_A', b='ROTATION_B', c='ROTATION_C')


class Host:
    def __init__(self, tmp, ids):
        self.ids, self.poses, self.sent, self.fins = ids, {}, 0, {}
        self.proc = subprocess.Popen([str(tmp / 'host'), str(tmp / 'bootstrap.fth'), str(tmp / 'director.fth')],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def line(self):
        out = self.proc.stdout.readline().split()
        if not out:
            raise RuntimeError('the VM host stopped')
        return out

    def here(self):
        print('H', file=self.proc.stdin, flush=True)
        return int(self.line()[1])

    def settings(self, who, values):
        print('Q', file=self.proc.stdin)
        for field, v in values.items():
            print('P', who, field, v, file=self.proc.stdin)

    def frame(self, hour, minute, second, mailboxes):
        self.fins = {}
        for mailbox, v in {self.ids['WALL_HOUR']: hour, self.ids['WALL_MINUTE']: minute, self.ids['WALL_SECOND']: second,
                           **mailboxes}.items():
            print('M', mailbox, repr(v), file=self.proc.stdin)
        print('T', file=self.proc.stdin, flush=True)
        head = self.line()
        if head[0] != 'RESULT':
            raise RuntimeError(f'host: {head}')
        writes, cells = {}, {}
        while (line := self.line())[0] != 'END':
            if line[0] == 'W':
                writes[int(line[1]), int(line[2])] = float(line[3])
            elif line[0] == 'D':
                self.poses[int(line[1])] = [float(v) for v in line[2:]]       # a mesh keeps its last pose
                self.sent += 1
            elif line[0] == 'F':
                self.fins[int(line[1])] = (float(line[2]), float(line[3]))
            elif int(line[1]) not in BONES:
                cells[int(line[1])] = float(line[2])
        return (int(head[1]), int(head[3]), int(head[5])), writes, cells

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


FIELDS = {'tod': 132, 'still': 134, 'parade': 135, 'houses': 136, 'nu': 137, 'season': 138, 'density': 140, 'glow': 141,
          'windows': 142, 'falls': 143, 'paper': 144}         # as the catalog gives them (tests/test_mexican_cuckoo_village_settings.py)


def cases(CK, SC):
    """(hour, minute, second, overrides) for the whole gate."""
    out = []
    for hour in (1, 10, 12, 0):
        end = CK.Clock.last_bob_ends(hour)
        edges = [*CK.DOORS, CK.DOORS[0] + CK.DOORS[1], CK.OUT[0], sum(CK.OUT), end, end + CK.IN[0], end + sum(CK.IN),
                 end + CK.SHUT[0], end + sum(CK.SHUT), CK.SHOW_LEN]
        edges += [CK.CALL_FIRST + k * CK.CALL_GAP + d for k in range(13) for d in (0, CK.BOB_LEN / 2, CK.BOB_LEN)]
        out += [(hour, 0, 0.013 + 0.04 * i, {}) for i in range(626)]
        out += [(hour, 0, max(0.0, e + d), {}) for e in edges for d in (-0.003, 0.0, 0.003)]
    for numerals in (0, 1):
        for hour in range(24):
            out += [(hour, m, s, {'nu': numerals}) for m, s in ((0, 0.0), (0, 1.4), (0, 16.8), (8, 30.0), (59, 59.99))]
    # the troupe: each solo frame by frame, the joins of both shows, and jumps into and out of them
    from_to = [x + d for x in (0, .3, 2.7, 3.2, 3.6, 3.7, 4.2, 10.9, 13.6, 14, 17.7, 18.4, 18.7, 19.4, 22.9, 23.6, 24) for d in (-.002, .002)]
    for m in (0, 15, 30, 45):
        out += [(9, m, .017 + .05 * i, {}) for i in range(285)] + [(9, m, s, {}) for s in from_to if s >= 0]
    out += [(9, m, s, {}) for m, s in ((0, 9.0), (7, 9.0), (15, 9.0), (30, 9.0), (45, 9.0), (46, 9.0), (0, 20.0), (44, 59.9), (1, 0.0))]
    jumps = ((9, 59, 59.0), (10, 0, 10.0), (10, 30, 4.0), (23, 59, 59.0), (12, 0, 0.0), (0, 0, 0.0), (11, 59, 59.999),
             (10, 0, 12.0), (10, 0, 3.0), (10, 0, 20.0), (9, 59, 59.5), (10, 0, 4.0), (6, 0, 0.0), (17, 59, 59.0),
             (18, 0, 0.0), (5, 59, 59.0))
    out += [(*t, {}) for t in jumps]
    out += [(14, m, s, {}) for m in range(15) for s in (0.3, 13.7, 29.1, 44.9, 58.2)]
    out += [(10, 7, 20.0, {'view': v}) for v in range(6)]
    # the village's life: the settings one by one and together, the day minute by minute, the seasonal sets
    values = {'tod': range(5), 'still': (0, 1), 'parade': (0, 1), 'houses': (0, 1, 18, 34, 35), 'nu': (0, 1), 'season': (0, 1), 'density': range(3),
              'glow': (0, 1), 'windows': (0, 1), 'falls': (0, 1), 'paper': (0, 1)}
    out += [(h, m, s, {k: v}) for k, vs in values.items() for v in vs for h, m, s in ((10, 0, 6.0), (15, 15, 5.0), (17, 55, 2.0), (23, 7, 31.5))]
    out += [(21, 0, 7.5, {k: v if on else 0 for k, v in dict(parade=1, houses=35, glow=1, windows=1, falls=1, paper=1, tod=4).items()}) for on in (0, 1)]
    out += [(21, 3, 7.5, None)]                                                         # no holder: the defaults
    out += [(h, m, (7.3 * m) % 60, {}) for h in range(24) for m in range(1, 60, 1 if h in (5, 6, 17, 18, 19) else 9)]
    jan = {y: SC.wall_day(dt.date(y, 1, 1)) for y in (2026, 2027, 2028)}
    out += [(h, 30, 0.0, {'day': jan[y] + d}) for y, h in ((2027, 19), (2028, 12)) for d in range(365 + (y == 2028))]
    for m, d, times in ((9, 15, ((17, 59, 59.0), (18, 0, 0.0))), (9, 17, ((0, 0, 0.0),)), (10, 31, ((0, 0, 0.0),)), (11, 2, ((23, 59, 59.0),)), (12, 24, ((23, 59, 59.0),))):
        out += [(*t, {'day': SC.wall_day(dt.date(2026, m, d)), **o}) for t in times for o in ({}, {'season': 0}, {'paper': 0})]
    return out


def run(level='mexican_cuckoo_village', spoil=lambda script: script, first=False):
    """(frames, worst, mismatches, dictionary bytes). `spoil` edits the script first: a test uses it to show that a
    wrong director fails, and `first` stops at the first mismatch."""
    L, tl, D, CK = load(level)
    import marigold_life as LIFE
    labels = {name: label for name, label, _ in LIFE.SETTINGS}
    worst, bad, count = {'metres': 0.0, 'revolutions': 0.0}, [], 0
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        actors = {a: 100 + i for i, a in enumerate(D.ACTORS)}
        shim = types.SimpleNamespace(definitions=lambda ix: ': deform-block 182 sys ;\n' + spoil(D.script(ix, {labels[k]: f for k, f in FIELDS.items()})), default_indices=lambda: actors)
        ids, ix = mm.build_with(tmp, HOST, CONSTANTS, shim)
        host = Host(tmp, ids)
        try:
            here = host.here()
            for hour, minute, second, options in cases(CK, LIFE.SC):
                if first and bad:
                    break
                count += 1
                tag = f'{hour:02}:{minute:02}:{second:06.3f} {options or ""}'
                holder, options = options is not None, options or {}
                chosen = {k: options.get(k, LIFE.DEFAULTS[k]) for k in FIELDS}
                host.settings(ix[LIFE.SETTINGS_TYPE], {FIELDS[k]: v for k, v in chosen.items()} if holder else {})
                state, writes, cells = host.frame(hour, minute, second, {L.VIEW_MAILBOX: options.get('view', 0), ids['WALL_DAY']: options.get('day', 0)})
                if state != (0, 0, 0):
                    bad.append(f'{tag}: VM result, data stack, return stack {state}')
                    continue
                want, want_cells = tl.frame(hour, minute, second, **options)
                keys = {(ix[a], ids[AXES[axis]] if axis in AXES else axis): (a, axis) for a, axis in want}
                for key in keys.keys() ^ writes.keys():
                    bad.append(f'{tag}: {keys.get(key, key)} is written by only one of the two')
                for key in keys.keys() & writes.keys():
                    value, have = want[keys[key]], writes[key]
                    turn = keys[key][1] in ('a', 'b', 'c')
                    d = abs((have - value + .5) % 1 - .5) if turn else abs(have - value)
                    if keys[key][0].startswith('FountainDrops'):           # a layer that has slid one spacing looks as it did
                        d = min(d, abs(d - LIFE.DROP))
                    kind = 'revolutions' if turn else 'metres'
                    worst[kind] = max(worst[kind], d)
                    if d > (2e-4 if turn else 2e-3):
                        bad.append(f'{tag} {keys[key]}: forth {have:.6f}, reference {value:.6f}')
                for name, channels in tl.poses(minute, second, chosen['parade']).items():
                    have = host.poses.get(ix[name], [0.0] * len(channels))         # never posed: the mesh as modelled
                    if len(have) != len(channels):
                        bad.append(f'{tag} {name}: {len(have)} channels, reference {len(channels)}')
                        continue
                    d = max(abs((a - b + .5) % 1 - .5) for a, b in zip(have, channels))
                    worst['revolutions'] = max(worst['revolutions'], d)
                    if d > 2e-4:
                        bad.append(f'{tag} {name}: a bone is {d:.6f} turns off')
                want_fins = {ix[a]: v for a, v in tl.fins(hour, minute, second, **{k: v for k, v in options.items() if k != 'view'}).items()}
                if want_fins.keys() != host.fins.keys() or any(abs(a - b) > 2e-3 for k, v in want_fins.items() for a, b in zip(v, host.fins[k])):
                    bad.append(f'{tag} papel picado: forth {host.fins}, reference {want_fins}')
                if not minute % 15 == 0 and host.sent > 4:
                    bad.append(f'{tag}: {host.sent} poses sent between shows')
                host.sent = 0
                if cells != want_cells:
                    bad.append(f'{tag} cells (forth, reference): ' + str({k: (cells.get(k), want_cells.get(k)) for k in cells.keys() | want_cells.keys()
                                                                          if cells.get(k) != want_cells.get(k)}))
        finally:
            host.close()
    return count, worst, bad, here


def load(level):
    """The village's modules with the kit's clock, which the village's layout puts on the path."""
    kit = str(ROOT / 'wflevels/marigold_common')
    before = list(sys.path)
    try:
        L, tl, D = level_modules.load(level, 'layout', 'timeline', 'director')
        sys.path.insert(0, kit)
        import marigold_clock as CK
    finally:
        sys.path[:] = before
    return L, tl, D, CK


def main():
    count, worst, bad, here = run()
    for line in bad[:40]:
        print('FAIL', line)
    print(f'{count} frames; worst {worst["metres"] * 1000:.3f} mm and {worst["revolutions"]:.2e} revolutions; '
          f'{len(bad)} mismatches; zForth dictionary {here} bytes after loading the director')
    return 1 if bad else 0


if __name__ == '__main__':
    if '-h' in sys.argv[1:] or '--help' in sys.argv[1:]:
        sys.exit(__doc__)
    sys.exit(main())
