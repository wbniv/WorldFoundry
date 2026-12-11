#!/usr/bin/env python3
"""Run the seven Aquarium tanks' settings in the engine's real zForth VM.

Plan docs/plans/2026-12-11-aquarium-tank-settings.md, verification step 3. For each tank the exported
Player and Director scripts (wflevels/<id>/<id>.lev) load into the VM with the engine's own words
(engine/stubs/scripting_zforth.cc Init, the math table, the mailbox and joystick constants) and
`: property@ 178 sys ;`, which the host answers from a table as the settings holder would:

  - the holder's actor index and field indices in the Director are the holder's place in the level
    and the catalog's indices;
  - Speed absent, Slow, Normal, Fast: the Director's poll writes 1, .5, 1, 2 to the speed cell;
  - the time warp: a Player and a Director run at Fast with half the frame time write exactly what
    they write at Normal with the whole frame time, but every velocity written to X/Y/ZSPEED is
    doubled (40 frames, with joystick input, a dart and idle frames);
  - Population (Tiger Barbs, Blue Shrimp): at the maximum nothing is hidden; at a lower count the
    residents beyond it are scaled to .001 once, and raising it shows them again at their size;
  - every frame leaves both stacks empty.

  python3 tests/verify_aquarium_tank_settings_forth.py [--against REF] [TANK ...]

--against REF (or --against-dir DIR holding <id>/<id>.lev) also runs each tank's REF scripts (for example HEAD before this change) beside the new
ones with no holder answering: every actor write and every mailbox must be identical, except the
new cells, which is the "defaults behave as before" check in the VM.
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "wflevels/aquarium_tanks"))
import tank_settings as ts  # noqa: E402

CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"
ZF = ROOT / "engine/vendor/zforth-41db72d1"

HOST = r'''
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
#include "zforth.h"
#include "forth_math_zforth.hpp"
static zf_ctx ctx;
static std::map<int, float> mbx;
static std::map<std::pair<int, int>, float> amb, props;
struct W { int kind, actor, idx; float val; };
static std::vector<W> writes;
static void popn(zf_ctx* c, int n) { for (int k = 0; k < n; k++) zf_pop(c); }
extern "C" zf_input_state zf_host_sys(zf_ctx* c, zf_syscall_id id, const char*) {
  const int s = (int)id;
  if (id == ZF_SYSCALL_EMIT) zf_pop(c);
  else if (id == ZF_SYSCALL_TELL) { zf_pop(c); zf_pop(c); }
  else if (s == 128) { int i = (int)zf_pop(c); zf_push(c, mbx.count(i) ? mbx[i] : 0.0f); }
  else if (s == 129) { int i = (int)zf_pop(c); float v = zf_pop(c); mbx[i] = v; }
  else if (s == 130) { int a = (int)zf_pop(c); int i = (int)zf_pop(c); float v = zf_pop(c); writes.push_back({0, a, i, v}); amb[{a, i}] = v; }
  else if (s == 152) { int a = (int)zf_pop(c); int i = (int)zf_pop(c); zf_push(c, amb.count({a, i}) ? amb[{a, i}] : 0.0f); }
  else if (s == 153) zf_push(c, 0.0f);                               // random: deterministic here
  else if (s == 154) zf_pop(c);                                      // seed-random
  else if (s == 169 || s == 170) zf_pop(c);                          // profile-begin/end ( section -- )
  else if (s >= 171 && s <= 174) {                                   // fish/fin/swim/jelly-deform: record the args
    static const int n[] = {3, 5, 8, 5}; int k = n[s - 171]; std::vector<float> a(k);
    for (int i = k - 1; i >= 0; --i) a[i] = zf_pop(c);
    for (int i = 0; i < k - 1; ++i) writes.push_back({s, (int)a[k - 1], i, a[i]}); }
  else if (s == 175) popn(c, 2);                                     // plant-register
  else if (s == 176) popn(c, 2);                                     // plant-step
  else if (s == 177) popn(c, 7);                                     // lion-pose
  else if (s == 178) { int f = (int)zf_pop(c); int a = (int)zf_pop(c); auto it = props.find({a, f});
    zf_push(c, it == props.end() ? 0.0f : it->second); zf_push(c, it == props.end() ? 0.0f : 1.0f); }
  else if (s == 182) { int a = (int)zf_pop(c); int kind = (int)zf_pop(c); int n = (int)zf_pop(c); int b = (int)zf_pop(c);
    writes.push_back({s, a, kind, (float)(n * 100000 + b)}); zf_push(c, 0.0f); }
  else if (s >= 128 && wf::forthmath::HandleSyscall(c, s - 128)) {}
  else { fprintf(stderr, "unexpected syscall %d\n", s); std::abort(); }
  return ZF_INPUT_INTERPRET;
}
extern "C" void zf_host_trace(zf_ctx*, const char*, va_list) {}
extern "C" zf_cell zf_host_parse_num(zf_ctx* c, const char* s) {
  char* e; float n = strtof(s, &e);
  if (*e) { fprintf(stderr, "Unknown: %s\n", s); zf_abort(c, ZF_ABORT_NOT_A_WORD); }
  return n;
}
static std::string slurp(const char* path) {
  FILE* f = fopen(path, "r"); std::string s; char buf[4096]; size_t n;
  while ((n = fread(buf, 1, sizeof buf, f)) > 0) s.append(buf, n);
  fclose(f); return s;
}
static int eval(const std::string& s) { return (int)zf_eval(&ctx, s.c_str()); }
int main(int argc, char** argv) {
  zf_init(&ctx, 0); zf_bootstrap(&ctx);
  std::string body = slurp(argv[3]);
  for (int i = 1; i <= 2; i++) {
    int r = eval(slurp(argv[i])); if (r) { printf("LOADERR %s %d\n", argv[i], r); return 1; }
    if (i == 1) {
      for (const auto& w : wf::forthmath::kWords) {
        char buf[64]; snprintf(buf, sizeof buf, ": %s %d sys ;", w.name, 128 + w.custom);
        if (eval(buf)) { printf("REGERR %s\n", w.name); return 1; }
      }
      if (eval(": r@ ' lit , 0 , ' pickr , ; immediate")) { printf("REGERR r@\n"); return 1; }
    }
  }
  printf("READY\n"); fflush(stdout);
  char line[512];
  while (fgets(line, sizeof line, stdin)) {
    if (line[0] == 'M') { int i; float v; sscanf(line + 2, "%d %f", &i, &v); mbx[i] = v; }
    else if (line[0] == 'A') { int a, i; float v; sscanf(line + 2, "%d %d %f", &a, &i, &v); amb[{a, i}] = v; }
    else if (line[0] == 'P') { int a, f; float v; sscanf(line + 2, "%d %d %f", &a, &f, &v); props[{a, f}] = v; }
    else if (line[0] == 'Q') props.clear();
    else if (line[0] == 'E' || line[0] == 'T') {
      writes.clear();
      int r = line[0] == 'T' ? eval(body) : eval(std::string(line + 2));
      zf_cell d = 0, rs = 0; zf_uservar_get(&ctx, ZF_USERVAR_DSP, &d); zf_uservar_get(&ctx, ZF_USERVAR_RSP, &rs);
      printf("RESULT %d dsp %d rsp %d\n", r, (int)d, (int)rs);
      for (auto& w : writes) printf("W %d %d %d %.9g\n", w.kind, w.actor, w.idx, w.val);
      for (auto& kv : mbx) printf("C %d %.9g\n", kv.first, kv.second);
      printf("END\n"); fflush(stdout);
      if (r) zf_abort(&ctx, ZF_OK);
    }
  }
}
'''


def engine_words() -> str:
    """The words the engine defines before any script: kCoreBootstrap, then every literal zf_eval in
    Init (the templated tables are registered by the host), then the constants."""
    src = (ROOT / "engine/stubs/scripting_zforth.cc").read_text()
    core = src[src.index("static const char* kCoreBootstrap ="):src.index("void Init(")]
    core = re.sub(r"//[^\n]*", "", core)
    text = "".join(ast.literal_eval(x) for x in re.findall(r'"(?:\\.|[^"\\])*"', core))
    text += "\n: emit 0 sys ; : tell 2 sys ;"
    init = src[src.index("void Init("):src.index("void Shutdown(")]
    for call in re.findall(r"zf_eval\(&g_ctx,((?:\s*\"(?:\\.|[^\"\\])*\")+)\s*\)", init):
        literal = "".join(ast.literal_eval(x) for x in re.findall(r'"(?:\\.|[^"\\])*"', call))
        if "%" not in literal and "r@" not in literal:
            text += "\n" + literal
    mailbox = (ROOT / "wfsource/source/mailbox/mailbox.inc").read_text()
    for name, value in re.findall(r"MAILBOXENTRY\(\s*([A-Za-z0-9_]+)\s*,\s*(-?\d+)\s*\)", mailbox):
        text += f"\n: INDEXOF_{name} {value} ;"
    stub = (ROOT / "engine/stubs/scripting_stub.cc").read_text()
    for name, value in re.findall(r'\{\s*"(JOYSTICK_[A-Z_]+)",\s*(\d+)\s*\}', stub):
        text += f"\n: {name} {value} ;"
    return text + "\n"


def mailbox(name: str) -> int:
    text = (ROOT / "wfsource/source/mailbox/mailbox.inc").read_text()
    return int(re.search(rf"MAILBOXENTRY\(\s*{name}\s*,\s*(\d+)\s*\)", text).group(1))


def build(tmp: Path) -> Path:
    (tmp / "engine.fth").write_text(engine_words())
    (tmp / "host.cc").write_text(HOST)
    inc = ["-I" + str(ROOT / "engine/stubs"), "-I" + str(ZF / "src/zforth")]
    subprocess.run(["cc", *inc, "-c", str(ZF / "src/zforth/zforth.c"), "-o", str(tmp / "vm.o")], check=True)
    subprocess.run(["c++", "-std=c++17", "-O1", *inc, str(tmp / "host.cc"), str(tmp / "vm.o"), "-o", str(tmp / "host")],
                   check=True)
    return tmp / "host"


SCRIPT = re.compile(r"""\{ 'NAME' "Script" \} \{ 'STR' ("(?:[^"\\]|\\.)*")""")
NAME = re.compile(r"""\{ 'NAME' "([^"]+)" \}""")


def level(text: str) -> tuple[list[str], dict[str, str]]:
    """(object names in actor order, {name: script}) of an exported .lev."""
    names, scripts = [], {}
    for block in text.split("{ 'OBJ'")[1:]:
        name = NAME.search(block).group(1)
        names.append(name)
        found = SCRIPT.search(block)
        if found and json.loads(found.group(1)):
            scripts[name] = json.loads(found.group(1))
    return names, scripts


def split(script: str) -> tuple[str, str]:
    script = script[len("\\ wf\n"):] if script.startswith("\\ wf\n") else script
    end = script.rstrip().rfind(";") + 1
    return script[:end] + "\n", script[end:].strip() + "\n"


class Host:
    def __init__(self, exe: Path, tmp: Path, tag: str, script: str):
        defs, body = split(script)
        (tmp / f"{tag}.fth").write_text(defs)
        (tmp / f"{tag}.body").write_text(body)
        self.proc = subprocess.Popen([str(exe), str(tmp / "engine.fth"), str(tmp / f"{tag}.fth"), str(tmp / f"{tag}.body")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        first = self.proc.stdout.readline().strip()
        if first != "READY":
            raise RuntimeError(f"{tag}: {first}")

    def send(self, line: str):
        self.proc.stdin.write(line + "\n")

    def run(self, command: str = "T"):
        self.send(command)
        self.proc.stdin.flush()
        head = self.proc.stdout.readline().split()
        if not head or head[0] != "RESULT":
            raise RuntimeError(f"host: {head}")
        writes, cells = [], {}
        while True:
            line = self.proc.stdout.readline().split()
            if line[0] == "END":
                break
            if line[0] == "W":
                writes.append((int(line[1]), int(line[2]), int(line[3]), float(line[4])))
            else:
                cells[int(line[1])] = float(line[2])
        return (int(head[1]), int(head[3]), int(head[5])), writes, cells

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def catalog(tank: str) -> dict:
    out = subprocess.run([str(CATALOG), str(ts.oad_path(ROOT, tank))], check=True, capture_output=True, text=True).stdout
    return {f["key"]: f["index"] for f in json.loads(out)["fields"] if f["width"]}


stats: list[str] = []
DT, JOY = mailbox("DELTA_TIME"), mailbox("HARDWARE_JOYSTICK1_RAW")
VELOCITY = {mailbox(n) for n in ("XSPEED", "YSPEED", "ZSPEED")}
SCALES = {mailbox(n) for n in ("X_SCALE", "Y_SCALE", "Z_SCALE")}
RIGHT, UP, A = 8192, 2048, 1


def inputs(frame: int) -> int:
    """Idle, then right, then right+up, a dart (A), then idle again: every path of the controllers."""
    if 4 <= frame < 16:
        return RIGHT
    if 16 <= frame < 24:
        return RIGHT | UP
    if frame == 26:
        return A
    return 0


def same(a: float, b: float) -> bool:
    return a == b or (math.isfinite(a) and math.isfinite(b) and abs(a - b) <= 1e-6 * max(1.0, abs(a), abs(b)))


def warp(exe, tmp, tank, role, script, owner, field, bad, frames=40):
    """Normal at DT 0.04 against Fast at DT 0.02: identical, velocities doubled."""
    normal, fast = Host(exe, tmp, f"{tank}-{role}-n", script), Host(exe, tmp, f"{tank}-{role}-f", script)
    try:
        for host, speed, dt in ((normal, 1, .04), (fast, 2, .02)):
            host.send(f"P {owner} {field} {speed}")
            host.send(f"M {DT} {dt}")
            if role == "Player":
                host.send(f"M {ts.SPEED_CELL} {ts.SPEED_FACTORS[speed]}")
        moving = poses = 0
        for frame in range(frames):
            for host in (normal, fast):
                host.send(f"M {JOY} {inputs(frame)}")
            (rn, wn, cn), (rf, wf, cf) = normal.run(), fast.run()
            moving += any(cn.get(c, 0.0) != 0.0 for c in VELOCITY)
            poses += len(wn)
            tag = f"{tank} {role} frame {frame}"
            if rn != (0, 0, 0) or rf != (0, 0, 0):
                bad.append(f"{tag}: VM result/stacks normal {rn} fast {rf}")
                return
            if len(wn) != len(wf):
                bad.append(f"{tag}: {len(wn)} actor writes at Normal, {len(wf)} at Fast")
                return
            for x, y in zip(wn, wf):
                if x[:3] != y[:3] or not same(x[3], y[3]):
                    bad.append(f"{tag}: write {x} at Normal, {y} at Fast")
                    return
            for cell in sorted(set(cn) | set(cf)):
                a, b = cn.get(cell, 0.0), cf.get(cell, 0.0)
                if cell == DT or cell == ts.SPEED_CELL:
                    continue
                want = 2 * a if cell in VELOCITY else a
                if not same(b, want):
                    bad.append(f"{tag}: cell {cell} {b} at Fast, want {want} (Normal {a})")
                    return
        # The comparison means something only if the script moved: the Player swims, the Director poses.
        if role == "Player" and moving < frames // 4:
            bad.append(f"{tank} Player: a velocity was written on only {moving} of {frames} frames")
        if role == "Director" and poses < frames:
            bad.append(f"{tank} Director: only {poses} actor writes in {frames} frames")
        stats.append(f"{tank} {role}: {moving} frames moving, {poses} actor and deform writes compared")
    finally:
        normal.close(), fast.close()


def speed_poll(exe, tmp, tank, script, owner, field, bad):
    host = Host(exe, tmp, f"{tank}-poll", script)
    try:
        for value, factor in ((None, 1), (0, .5), (1, 1), (2, 2)):
            host.send("Q")
            if value is not None:
                host.send(f"P {owner} {field} {value}")
            stacks, _, cells = host.run("E ts-speed-poll")
            if stacks != (0, 0, 0) or cells.get(ts.SPEED_CELL) != factor:
                bad.append(f"{tank}: Speed {value}: cell {cells.get(ts.SPEED_CELL)} stacks {stacks}, want {factor}")
    finally:
        host.close()


def population(exe, tmp, tank, script, names, owner, field, bad):
    """Run the Director: full population hides nothing; a lower one hides exactly the rest; back up shows them."""
    maximum = ts.TANKS[tank][2]
    host = Host(exe, tmp, f"{tank}-pop", script)
    index = {n: i + 1 for i, n in enumerate(names)}
    if tank == "aquarium_tiger_barbs":
        groups = [[index[f"tiger-barb-{k}"]] if f"tiger-barb-{k}" in index else [] for k in range(1, maximum + 1)]
        live = lambda k, pop: k < pop                                     # follower k + 1
    else:
        groups = [[index[n] for n in names if n.startswith(f"shrimp-{k + 1:02d}-")] for k in range(maximum)]
        live = lambda k, pop: (k * 10) % 23 < pop
    if not all(groups) or len({a for g in groups for a in g}) != sum(map(len, groups)):
        bad.append(f"{tank}: could not find each resident's actors in the level ({[len(g) for g in groups][:5]}...)")
        host.close()
        return
    try:
        host.send(f"M {DT} .04")
        previous = maximum
        for frame, pop in enumerate([None, None, 10, 10, 0, maximum, maximum]):
            host.send("Q")
            if pop is not None:
                host.send(f"P {owner} {field} {pop}")
            stacks, writes, cells = host.run()
            if stacks != (0, 0, 0):
                bad.append(f"{tank} population {pop} frame {frame}: stacks {stacks}")
                return
            hidden = {a for kind, a, i, v in writes if kind == 0 and i in SCALES and abs(v - .001) < 1e-6}
            shown = {a for kind, a, i, v in writes if kind == 0 and i in SCALES and v > .01}
            want = pop if pop is not None else maximum
            moved = {a for kind, a, i, v in writes if kind != 0 or i not in SCALES}
            for k, actors in enumerate(groups):
                if not live(k, want) and set(actors) & moved:
                    bad.append(f"{tank} population {pop} frame {frame}: parked resident {k + 1} was still posed")
                was, now = live(k, previous), live(k, want)
                if was and not now and not set(actors) <= hidden:
                    bad.append(f"{tank} population {pop} frame {frame}: resident {k + 1} not hidden")
                if now and not was and not set(actors) <= shown:
                    bad.append(f"{tank} population {pop} frame {frame}: resident {k + 1} not shown again")
                # frame 0 is the level's setup, which writes every resident's size once
                if was == now and set(actors) & (hidden | (shown if frame > 0 else set())):
                    bad.append(f"{tank} population {pop} frame {frame}: resident {k + 1} rescaled without a change")
            previous = want
            if cells.get(ts.POPULATION_CELL) != want:
                bad.append(f"{tank} population {pop}: cell {cells.get(ts.POPULATION_CELL)}, want {want}")
    finally:
        host.close()


def against(exe, tmp, tank, role, old, new, bad, frames=24):
    """REF's script and the new one, no holder: identical except the new cells."""
    a, b = Host(exe, tmp, f"{tank}-{role}-old", old), Host(exe, tmp, f"{tank}-{role}-new", new)
    try:
        for frame in range(frames):
            for host in (a, b):
                host.send(f"M {DT} .04")
                host.send(f"M {JOY} {inputs(frame)}")
            (ra, wa, ca), (rb, wb, cb) = a.run(), b.run()
            tag = f"{tank} {role} against REF frame {frame}"
            if ra != (0, 0, 0) or rb != (0, 0, 0) or wa != wb:
                bad.append(f"{tag}: writes differ ({len(wa)} REF, {len(wb)} new; stacks {ra} {rb})")
                return
            new_cells = {ts.SPEED_CELL, ts.POPULATION_CELL}
            diff = [c for c in set(ca) | set(cb) if c not in new_cells and ca.get(c) != cb.get(c)]
            if diff:
                bad.append(f"{tag}: cells differ {sorted(diff)[:8]}")
                return
    finally:
        a.close(), b.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tanks", nargs="*", default=list(ts.TANKS))
    ap.add_argument("--against", metavar="REF")
    ap.add_argument("--against-dir", type=Path, metavar="DIR",
                    help="like --against, from DIR/<id>/<id>.lev (for a container without the repository's .git)")
    args = ap.parse_args()
    bad: list[str] = []
    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        exe = build(tmp)
        for tank in args.tanks:
            names, scripts = level((ROOT / f"wflevels/{tank}/{tank}.lev").read_text())
            fields = catalog(tank)
            holder = ts.type_name(tank)
            owner = names.index(holder) + 1 if holder in names else None
            if owner is None or names.count(holder) != 1:
                bad.append(f"{tank}: the level does not hold exactly one {holder}")
                continue
            director, player = scripts["Director"], scripts["Player"]
            want = f": ts-speed@ {owner} {fields['Speed']} property@ if else drop 1 then ;"
            if want not in director:
                bad.append(f"{tank}: the Director does not read Speed as {want!r}")
            if ts.TANKS[tank][2] is not None:
                want = f": ts-pop@ {owner} {fields['Population']} property@ if else drop {ts.TANKS[tank][2]} then"
                if want not in director:
                    bad.append(f"{tank}: the Director does not read Population as {want!r}")
            count = len(bad)
            speed_poll(exe, tmp, tank, director, owner, fields["Speed"], bad)
            warp(exe, tmp, tank, "Player", player, owner, fields["Speed"], bad)
            warp(exe, tmp, tank, "Director", director, owner, fields["Speed"], bad)
            if ts.TANKS[tank][2] is not None:
                population(exe, tmp, tank, director, names, owner, fields["Population"], bad)
            if args.against or args.against_dir:
                old = ((args.against_dir / tank / f"{tank}.lev").read_text() if args.against_dir else
                       subprocess.run(["git", "-C", str(ROOT), "show", f"{args.against}:wflevels/{tank}/{tank}.lev"],
                                      check=True, capture_output=True, text=True).stdout)
                _, old_scripts = level(old)
                against(exe, tmp, tank, "Player", old_scripts["Player"], player, bad)
                against(exe, tmp, tank, "Director", old_scripts["Director"], director, bad)
            print(f"{tank}: {'ok' if len(bad) == count else 'FAIL'} (holder {holder} actor {owner}; fields "
                  + ", ".join(f"{k} {fields[k]}" for k in ("Speed", "Population") if k in fields) + ")")
    for line in stats:
        print(" ", line)
    for line in bad[:60]:
        print("FAIL", line)
    print(f"{len(args.tanks)} tanks; {len(bad)} failures")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
