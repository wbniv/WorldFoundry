"""Step 9: the GLSL and Metal shader sources, old (HEAD) and new (work tree), preprocess to the same tokens."""
import importlib.util, itertools, re, subprocess, sys
from pathlib import Path
new_root, old_root = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("t", new_root / "tests/test_style_shader_compile.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
def glsl(root, name):
    t.BACKEND = root / "wfsource/source/gfx/glpipeline/backend_modern.cc"
    return t._shader(name, t.BACKEND.read_text())
def metal(root):
    gfx = root / "wfsource/source/gfx"
    src = (gfx / "metal/backend_metal.mm").read_text()
    body = src[src.index("static constexpr const char* kMSL ="):]
    body = body[:body.index(')MSL";') + 6]
    body = re.sub(r'#include "\.\./(\w+\.inc)"', lambda m: (gfx / m.group(1)).read_text(), body)
    text = "".join(m.group(2) for m in re.finditer(r'R"(\w+)\((.*?)\)\1"', body, re.S))
    return text.replace("#include <metal_stdlib>", "")
def cpp(text, defines):
    r = subprocess.run(["cpp", "-P", "-undef", "-x", "c", "-"] + ["-D%s=1" % d for d in defines],
                       input=text, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:400]
    return r.stdout.split()
flags = ["WF_STYLE", "WF_WATERCOLOR", "WF_LAMPS", "WF_SCENE", "WF_CEL"]
combos = [c for n in range(len(flags) + 1) for c in itertools.combinations(flags, n)]
bad = 0
for label, old, new, extra in (("GLSL kVS", glsl(old_root, "kVS"), glsl(new_root, "kVS"), []),
                               ("GLSL kFS", glsl(old_root, "kFS"), glsl(new_root, "kFS"), []),
                               ("Metal kMSL", metal(old_root), metal(new_root), ["__METAL_VERSION__"])):
    same = sum(cpp(old, list(c) + extra) == cpp(new, list(c) + extra) for c in combos)
    tokens = len(cpp(new, flags + extra))
    print("%-10s old %6d bytes, new %6d bytes; %d of %d define combinations preprocess to identical tokens (%d tokens with all five)" % (
        label, len(old.encode()), len(new.encode()), same, len(combos), tokens))
    bad += len(combos) - same
sys.exit(1 if bad else 0)
