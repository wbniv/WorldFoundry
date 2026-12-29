#!/usr/bin/env python3
"""wasm-size-breakdown.py: where the bytes of a WebAssembly build go.

Reads a .wasm that carries a name section (link with --profiling-funcs) and
attributes every function body to the object file or system library that
defines it, then groups those into components (Jolt, engine subsystem, libc,
libc++ ...). Data segments are reported by size; a wasm-ld link map
(-Wl,--Map=FILE) attributes them to their origin as well.

  scripts/wasm-size-breakdown.py build/wf_game.wasm \
      --objects build/CMakeFiles --libs "$EM_CACHE/sysroot/lib/wasm32-emscripten" \
      --nm "$EMSDK/upstream/bin/llvm-nm" --json out.json

Attribution is by symbol name, so code inlined into a caller counts as the
caller's. Without --objects/--libs only name-prefix rules apply.

Used by docs/investigations/2026-12-29-webassembly-engine-size.md.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys

SECTION_NAMES = {
    0: "custom", 1: "type", 2: "import", 3: "function", 4: "table", 5: "memory",
    6: "global", 7: "export", 8: "start", 9: "element", 10: "code", 11: "data",
    12: "datacount", 13: "tag",
}


def leb(buf, pos):
    """Decode an unsigned LEB128 at pos; return (value, next position)."""
    result = shift = 0
    while True:
        byte = buf[pos]
        pos += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, pos
        shift += 7


def skip_limits(buf, pos):
    flags = buf[pos]
    pos += 1
    _, pos = leb(buf, pos)
    if flags & 1:
        _, pos = leb(buf, pos)
    return pos


def parse(path):
    """Parse the sections needed for a size report."""
    buf = open(path, "rb").read()
    if buf[:4] != b"\0asm":
        sys.exit(f"{path}: not a wasm file")
    pos = 8
    out = {
        "file_size": len(buf), "sections": [], "func_sizes": [], "func_names": {},
        "imported_funcs": 0, "data_segments": [], "import_count": 0, "export_count": 0,
        "elem_entries": 0, "type_count": 0,
    }
    while pos < len(buf):
        sec_start = pos
        sid = buf[pos]
        pos += 1
        size, pos = leb(buf, pos)
        body, end = pos, pos + size
        name = SECTION_NAMES.get(sid, f"id{sid}")
        if sid == 0:
            nlen, p = leb(buf, body)
            cname = buf[p:p + nlen].decode("utf-8", "replace")
            name = f"custom:{cname}"
            if cname == "name":
                p += nlen
                while p < end:
                    sub = buf[p]
                    p += 1
                    slen, p = leb(buf, p)
                    if sub == 1:  # function names
                        q = p
                        count, q = leb(buf, q)
                        for _ in range(count):
                            idx, q = leb(buf, q)
                            ln, q = leb(buf, q)
                            out["func_names"][idx] = buf[q:q + ln].decode("utf-8", "replace")
                            q += ln
                    p += slen
        elif sid == 1:
            out["type_count"], _ = leb(buf, body)
        elif sid == 2:
            count, p = leb(buf, body)
            out["import_count"] = count
            for _ in range(count):
                for _ in range(2):
                    ln, p = leb(buf, p)
                    p += ln
                kind = buf[p]
                p += 1
                if kind == 0:
                    _, p = leb(buf, p)
                    out["imported_funcs"] += 1
                elif kind == 1:
                    p += 1
                    p = skip_limits(buf, p)
                elif kind == 2:
                    p = skip_limits(buf, p)
                elif kind == 3:
                    p += 2
                elif kind == 4:
                    p += 1
                    _, p = leb(buf, p)
        elif sid == 7:
            out["export_count"], _ = leb(buf, body)
        elif sid == 10:
            count, p = leb(buf, body)
            for _ in range(count):
                fsize, p2 = leb(buf, p)
                out["func_sizes"].append(fsize + (p2 - p))
                p = p2 + fsize
        elif sid == 11:
            count, p = leb(buf, body)
            for _ in range(count):
                flags, p = leb(buf, p)
                offset = None
                if flags & 2:
                    _, p = leb(buf, p)
                if not flags & 1:  # active: offset expression
                    if buf[p] == 0x41:  # i32.const
                        p += 1
                        # signed LEB, but data offsets are small positives
                        offset, p = leb(buf, p)
                    while buf[p] != 0x0B:
                        p += 1
                    p += 1
                dlen, p = leb(buf, p)
                out["data_segments"].append({"offset": offset, "size": dlen})
                p += dlen
        out["sections"].append({"name": name, "size": end - sec_start})
        pos = end
    return out


def run_lines(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    return proc.stdout.splitlines()


def find_files(root, suffixes):
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if f.endswith(suffixes):
                yield os.path.join(dirpath, f)


def symbol_origins(nm, roots, cxxfilt):
    """Map symbol name (mangled and demangled) -> origin (object or archive path)."""
    origins = {}
    files = []
    for root in roots:
        if os.path.isfile(root):
            files.append(root)
        else:
            files.extend(sorted(find_files(root, (".o", ".a", ".obj"))))
    mangled = []
    for i in range(0, len(files), 200):
        for line in run_lines([nm, "--defined-only", "-A", "--no-sort"] + files[i:i + 200]):
            # path[:member]: addr type name   (address is absent for bitcode)
            m = re.match(r"^(.*?): *(?:[0-9a-fA-F]+ )?(-+ )?([A-Za-z]) (.+)$", line)
            if not m:
                continue
            path, kind, sym = m.group(1), m.group(3), m.group(4)
            if kind not in "TtWwVvDdRrBbSs":
                continue
            # a weak (linkonce) definition never displaces a strong one
            weak = kind in "WwVv"
            prev = origins.get(sym)
            if prev is None or (prev[1] and not weak):
                origins[sym] = (path, weak, kind)
                mangled.append(sym)
    if cxxfilt and mangled:
        proc = subprocess.run([cxxfilt], input="\n".join(mangled), capture_output=True,
                              text=True, errors="replace")
        for sym, dem in zip(mangled, proc.stdout.splitlines()):
            if dem != sym and dem not in origins:
                origins[dem] = origins[sym]
    return origins


PREFIX_RULES = [
    # (regex on the function name, component, sub-component)
    (r"^(ma_|drwav|drflac|drmp3|ma_dr)", "miniaudio", None),
    (r"^(tsf_|tsf__|tml_)", "TinySoundFont (MIDI)", None),
    (r"^(stbi_|stbi__|stb_|stbtt_|stbiw_|stbi_write)", "stb (image/font)", None),
    (r"^(zf_)", "zForth", None),
    (r"^(void |bool |int |unsigned |float |char |[A-Za-z_:<>]+ )?JPH::", "Jolt Physics", None),
    (r"\bJPH::", "Jolt Physics", None),
    (r"^(emscripten_gl|gl[A-Z]|_?emscripten_webgl|emscripten_webgl)", "Emscripten GL glue", None),
    (r"^(dlmalloc|dlfree|dlrealloc|dlcalloc|emmalloc|sbrk|emscripten_builtin_)", "malloc", None),
    (r"^(std::__2::|std::|operator new|operator delete|__cxa_|__cxx|__gxx)", "libc++ / libc++abi", None),
]


def classify(name, origins):
    """Return (component, sub) for a function name."""
    base = re.sub(r"( \(\.llvm\.\d+\))+$", "", name)   # a static promoted by ThinLTO, demangled
    base = re.sub(r"\.(llvm\.\d+|\d+|lto_priv\.\d+|cold|part\.\d+)+$", "", base)
    for pat, comp, sub in PREFIX_RULES[:4]:
        if re.search(pat, base):
            return comp, sub
    hit = origins.get(name) or origins.get(base)
    if hit:
        path = hit[0]
        comp = origin_component(path)
        if comp:
            # templates instantiated in engine objects still belong to their library
            if re.search(r"\bJPH::", base) and comp[0] != "Jolt Physics":
                return "Jolt Physics", "templates instantiated in the engine"
            if comp[0].startswith("WF engine") and re.match(r"^(std::__2::|std::)", base):
                return "libc++ / libc++abi", "templates instantiated in the engine"
            return comp
    for pat, comp, sub in PREFIX_RULES[4:]:
        if re.search(pat, base):
            return comp, sub
    return "unattributed", None


def origin_component(path):
    p = path.replace("\\", "/")
    m = re.search(r"/sysroot/lib/wasm32-emscripten/(?:[^/]+/)*?(lib[^/:]+)\.a", p)
    if m:
        lib = re.sub(r"-(mt|debug|noexcept|except|ww|asan|legacyexcept|wasmexcept|"
                     r"getprogname|webgl2|ofb|full_es3|emu|mimalloc|tracing|memvalidate|"
                     r"verbose|ubsan|64|lto|pic|optz|nocatch)\b", "", m.group(1))
        groups = {
            "libc": "libc (musl)", "libm": "libc (musl)", "libc_optz": "libc (musl)",
            "libc++": "libc++ / libc++abi", "libc++abi": "libc++ / libc++abi",
            "libunwind": "libc++ / libc++abi",
            "libcompiler_rt": "compiler-rt", "libdlmalloc": "malloc", "libemmalloc": "malloc",
            "libmalloc": "malloc", "libGL": "Emscripten GL glue", "libhtml5": "Emscripten runtime",
            "libal": "Emscripten runtime", "libnoexit": "Emscripten runtime",
            "libstubs": "Emscripten runtime", "libsockets": "Emscripten runtime",
            "libstandalonewasm": "Emscripten runtime", "libembind": "Emscripten runtime",
            "libprintf_long_double": "libc (musl)", "libcrt1": "Emscripten runtime",
        }
        return groups.get(lib, f"system: {lib}"), lib
    m = re.search(r"CMakeFiles/Jolt\.dir/.*?/Jolt/(.+)/[^/]+$", p)
    if m:
        return "Jolt Physics", m.group(1)
    if "CMakeFiles/zforth.dir" in p:
        return "zForth", None
    m = re.search(r"wfsource/source/([^/]+)/", p)
    if m:
        return f"WF engine: {m.group(1)}", os.path.basename(p)
    m = re.search(r"engine/neural-forth/", p)
    if m:
        return "Neural Forth", os.path.basename(p)
    m = re.search(r"engine/stubs/([^/]+)", p)
    if m:
        return "WF engine: stubs (script/physics bridges)", m.group(1)
    if re.search(r"wf_property|\.rlib|/rust/|\.rcgu\.o", p):
        return "Rust (property core + std)", None
    m = re.search(r"CMakeFiles/([^/]+)\.dir", p)
    if m:
        return f"target {m.group(1)}", os.path.basename(p)
    return None


def map_data_chunks(path):
    """Input chunks of the DATA output section of a wasm-ld link map, without .bss.

    Returns [(address, size, origin, section)] sorted by address.
    """
    chunks = []
    in_data = False
    for line in open(path, errors="replace"):
        fields = line.split(None, 3)
        if len(fields) == 4 and re.fullmatch(r"[A-Z]+(\(.*\))?", fields[3].strip()):
            in_data = fields[3].strip() == "DATA"
            continue
        if not in_data:
            continue
        m = re.match(r"\s*([0-9a-f]+)\s+[0-9a-f]+\s+([0-9a-f]+)\s{9}(\S.*?):\((.*)\)\s*$", line)
        if m and not m.group(4).startswith(".bss"):
            chunks.append((int(m.group(1), 16), int(m.group(2), 16), m.group(3), m.group(4)))
    chunks.sort()
    return chunks


def map_origin_component(origin, member_dirs):
    """Component of a link-map origin such as `libwfengine.a(actor.cc.o at 123)`."""
    if origin == "<internal>":
        return "string literals (merged across all objects)", None
    m = re.search(r"\(([^()]+?\.o)(?: at \d+)?\)", origin)
    member = m.group(1) if m else None
    if "libJolt.a" in origin:
        return "Jolt Physics", member
    if "libzforth.a" in origin:
        return "zForth", member
    if "libwfengine.a" in origin or "wf_game.dir" in origin:
        path = member_dirs.get(member, "")
        return origin_component(path) or ("target wfengine", member)
    if re.search(r"libwf_attr|\.rcgu\.o", origin):
        return "Rust (property core + std)", None
    m = re.search(r"(lib[A-Za-z0-9_+]+)[^/]*\.a", origin)
    if m:
        return origin_component(f"/sysroot/lib/wasm32-emscripten/{m.group(1)}.a") or (f"system: {m.group(1)}", member)
    return "unattributed", origin[:60]


def attribute_data(w, chunks, member_dirs):
    """Share each final data segment's bytes among the map chunks its addresses cover."""
    comp = collections.Counter()
    sub = collections.defaultdict(collections.Counter)
    starts = [c[0] for c in chunks]
    import bisect
    for seg in w["data_segments"]:
        if seg["offset"] is None:
            comp["unattributed"] += seg["size"]
            continue
        lo, hi = seg["offset"], seg["offset"] + seg["size"]
        covered = 0
        i = max(0, bisect.bisect_right(starts, lo) - 1)
        while i < len(chunks) and chunks[i][0] < hi:
            addr, size, origin, section = chunks[i]
            n = min(hi, addr + size) - max(lo, addr)
            if n > 0:
                c, s2 = map_origin_component(origin, member_dirs)
                comp[c] += n
                sub[c][s2 or "-"] += n
                covered += n
            i += 1
        if seg["size"] > covered:
            comp["padding between chunks"] += seg["size"] - covered
    return comp, sub


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wasm")
    ap.add_argument("--objects", action="append", default=[],
                    help="directory (or archive) of the build's object files; repeatable")
    ap.add_argument("--libs", action="append", default=[],
                    help="directory of system libraries (.a); repeatable")
    ap.add_argument("--nm", default="llvm-nm")
    ap.add_argument("--cxxfilt", default=None, help="llvm-cxxfilt (default: next to --nm)")
    ap.add_argument("--map", help="wasm-ld link map (-Wl,--Map=FILE): attributes the data section")
    ap.add_argument("--json", help="write the full result as JSON")
    ap.add_argument("--top", type=int, default=25, help="largest functions to list")
    args = ap.parse_args()

    w = parse(args.wasm)
    cxxfilt = args.cxxfilt or os.path.join(os.path.dirname(args.nm), "llvm-cxxfilt")
    if not os.path.exists(cxxfilt):
        cxxfilt = None
    origins = symbol_origins(args.nm, args.objects + args.libs, cxxfilt) if (args.objects or args.libs) else {}

    comp = collections.Counter()
    sub = collections.defaultdict(collections.Counter)
    count = collections.Counter()
    funcs = []
    for i, size in enumerate(w["func_sizes"]):
        name = w["func_names"].get(i + w["imported_funcs"], f"func{i}")
        c, s = classify(name, origins)
        comp[c] += size
        count[c] += 1
        sub[c][s or "-"] += size
        hit = origins.get(name)
        funcs.append((size, name, c, re.sub(r"^.*(CMakeFiles|wasm32-emscripten)/", "", hit[0]) if hit else ""))
    code_total = sum(w["func_sizes"])

    print(f"file: {args.wasm}  {w['file_size']:,} bytes")
    print("\nsections:")
    for s in w["sections"]:
        print(f"  {s['name']:<28}{s['size']:>10,}  {100 * s['size'] / w['file_size']:5.1f}%")
    print(f"\nfunctions: {len(w['func_sizes']):,} defined, {w['imported_funcs']} imported; "
          f"named: {len(w['func_names']):,}; symbols known: {len(origins):,}")
    print(f"\ncode by component ({code_total:,} bytes of function bodies):")
    for c, size in comp.most_common():
        print(f"  {c:<48}{size:>10,}  {100 * size / code_total:5.1f}%  {count[c]:>5} fns")
    data_total = sum(d["size"] for d in w["data_segments"])
    print(f"\ndata segments: {len(w['data_segments'])}, {data_total:,} bytes")
    data_comp, data_sub = collections.Counter(), {}
    if args.map:
        member_dirs = {}
        for root in args.objects:
            if os.path.isdir(root):
                for f in find_files(root, (".o",)):
                    member_dirs.setdefault(os.path.basename(f), f)
        data_comp, data_sub = attribute_data(w, map_data_chunks(args.map), member_dirs)
        print("data by component:")
        for c, size in data_comp.most_common():
            print(f"  {c:<48}{size:>10,}  {100 * size / max(1, data_total):5.1f}%")
    print(f"\ntop {args.top} functions:")
    for size, name, c, _origin in sorted(funcs, reverse=True)[:args.top]:
        print(f"  {size:>8,}  [{c}]  {name[:110]}")

    if args.json:
        json.dump({
            "file": args.wasm, "file_size": w["file_size"], "sections": w["sections"],
            "code_total": code_total, "data_total": data_total,
            "functions_defined": len(w["func_sizes"]), "functions_imported": w["imported_funcs"],
            "components": [{"name": c, "size": s, "functions": count[c],
                            "sub": sub[c].most_common()} for c, s in comp.most_common()],
            "data_segment_count": len(w["data_segments"]),
            "data_components": [{"name": c, "size": sz, "sub": data_sub[c].most_common(12)}
                                for c, sz in data_comp.most_common()],
            "functions": [{"size": s, "name": n, "component": c, "origin": o}
                          for s, n, c, o in sorted(funcs, reverse=True)],
        }, open(args.json, "w"), indent=1)


if __name__ == "__main__":
    main()
