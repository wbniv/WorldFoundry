"""Run with python3 on Linux with gcc, ghc and strip. Write CSV to stdout."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from check_level_scripts import engine_prelude

ZF = ROOT / "engine/vendor/zforth-41db72d1/src/zforth"
STUBS = ROOT / "engine/stubs"


def sample(work, case, run, writer):
    name, *args = case.split()
    exe = work / name
    with subprocess.Popen([exe, *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as proc:
        for ticks in (0, 1, 10000, 1000000):
            line = proc.stdout.readline().strip()
            if line.startswith("context="):
                if run == 1:
                    print(line, file=sys.stderr)
                line = proc.stdout.readline().strip()
            assert line == "sample", line
            data = Path(f"/proc/{proc.pid}/smaps_rollup").read_text()
            kb = {s.split()[0]: int(s.split()[1]) for s in data.splitlines()[1:]}
            writer.writerow([case, exe.stat().st_size, run, ticks, kb["Rss:"], kb["Pss:"],
                             kb["Private_Clean:"] + kb["Private_Dirty:"]])
            proc.stdin.write("\n")
            proc.stdin.flush()
        assert proc.wait() == 0


def main():
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for file in ("host.c", "Player.hs"):
            (work / file).write_bytes((HERE / file).read_bytes())
        (work / "prelude.h").write_text("static const char prelude[] = " +
                                         json.dumps(engine_prelude()) + ";\n")

        def build(*args):
            subprocess.run(args, cwd=work, check=True, stdout=sys.stderr)

        build("gcc", "-O2", "host.c", "-o", "control")
        build("gcc", "-O2", "-std=gnu11", "-fno-strict-aliasing", "-DFORTH",
              f"-I{STUBS}", f"-I{ZF}", "host.c", ZF / "zforth.c", "-o", "zforth")
        build("ghc", "-O2", "-c", "Player.hs")
        build("ghc", "-optc-O2", "-optc-DHASKELL", "-c", "host.c")
        build("ghc", "-O2", "-no-hs-main", "host.o", "Player.o", "-o", "ghc-player")
        build("strip", "control", "zforth", "ghc-player")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(["case", "file_bytes", "run", "ticks", "rss_KiB", "pss_KiB", "private_KiB"])
        for run in range(1, 6):
            for case in ("control", "zforth", "ghc-player", "ghc-player small"):
                sample(work, case, run, writer)


if __name__ == "__main__":
    main()
