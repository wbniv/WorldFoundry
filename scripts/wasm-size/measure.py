#!/usr/bin/env python3
"""measure.py [VARIANT...]: raw, gzip -9 and Brotli -11 sizes of each built web variant.

Reads build-docker/wasm-size/out/VARIANT/wf_game.{wasm,js,html} (all variants by default),
prints one line each and writes build-docker/wasm-size/sizes.json. Needs the Python
`brotli` module. Variants come from scripts/wasm-size/run.sh variant.sh.
"""
import gzip, json, os, sys
if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__)
    sys.exit(0)
import brotli
here = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build-docker", "wasm-size")
out = os.path.join(here, "out")
names = sys.argv[1:] or sorted(os.listdir(out))
res = {}
for v in names:
    row = {}
    for f in ("wf_game.wasm", "wf_game.js", "wf_game.html"):
        p = os.path.join(out, v, f)
        if not os.path.exists(p):
            continue
        cache = p + ".sizes.json"
        st = os.stat(p)
        if os.path.exists(cache) and os.stat(cache).st_mtime >= st.st_mtime:
            row[f] = json.load(open(cache))
            continue
        d = open(p, "rb").read()
        row[f] = {"raw": len(d), "gzip": len(gzip.compress(d, 9)), "brotli": len(brotli.compress(d, quality=11, lgwin=24))}
        json.dump(row[f], open(cache, "w"))
    if row:
        res[v] = row
        tot = {k: sum(r[k] for r in row.values()) for k in ("raw", "gzip", "brotli")}
        w = row.get("wf_game.wasm", {}); j = row.get("wf_game.js", {})
        print(f"{v:<26} wasm {w.get('raw',0):>9,} gz {w.get('gzip',0):>8,} br {w.get('brotli',0):>8,} | js {j.get('raw',0):>7,} gz {j.get('gzip',0):>6,} br {j.get('brotli',0):>6,} | all br {tot['brotli']:>8,}")
json.dump(res, open(os.path.join(here, "sizes.json"), "w"), indent=1)
