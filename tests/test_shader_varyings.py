"""Every built-in shader program fits what OpenGL ES 3.0 and WebGL2 promise: 15 varying vectors.

A desktop driver allows more, so linking there proves nothing, and a program that does not link stops the engine.
This counts by itself, for every program the backend can ask for, by the packing rules of the GLSL ES specification.
"""
import ast
import itertools
import re
from collections import Counter
from pathlib import Path

import pytest

from test_style_shader_compile import BACKEND, _shader, variants

PROMISED = 15                                       # GL_MAX_VARYING_VECTORS in GLES 3.0 and WebGL2
SIZE = {"float": 1, "vec2": 2, "vec3": 3, "vec4": 4}
SOURCE = BACKEND.read_text()
HEADER = (BACKEND.parent.parent / "renderer_backend.hp").read_text()
VERTEX, FRAGMENT = _shader("kVS", SOURCE), _shader("kFS", SOURCE)
LIGHTS = int(re.search(r"RB_MAX_LIGHTS\s*=\s*(\d+)", HEADER).group(1))
BLOCKERS = int(re.search(r"RB_MAX_BLOCKERS\s*=\s*(\d+)", HEADER).group(1))


def shorten(text):
    """Only the lines that can matter here, so that thousands of variants take seconds."""
    return "\n".join(line for line in text.split("\n") if line.startswith("#") or re.search(r"\bv_|gl_FragCoord|^(in|out) ", line))


VERTEX, FRAGMENT = shorten(VERTEX), shorten(FRAGMENT)


def preprocess(text, defines):
    """The lines this variant keeps, and its macros. The shaders use only #if/#ifdef/#elif/#else with defined()."""
    macros = dict((m.group(1), m.group(2).strip()) for m in re.finditer(r"#define (\w+)(?:\([^)]*\))?(.*)", defines))
    kept, stack = [], []                            # stack: this branch is on, one was taken already, the outer one is on
    for line in text.split("\n"):
        word = line.split()[0] if line.split() else ""
        on = not stack or (stack[-1][0] and stack[-1][2])

        def true(condition):
            condition = re.sub(r"defined\s*\(\s*(\w+)\s*\)", lambda m: str(m.group(1) in macros), condition)
            condition = condition.replace("||", " or ").replace("&&", " and ").replace("!", " not ")
            assert re.fullmatch(r"(?:True|False|or|and|not|[\s()])+", condition), f"teach this test: {line}"
            return eval(condition)

        if word in ("#if", "#ifdef", "#ifndef"):
            rest = line.split(None, 1)[1]
            value = true(rest) if word == "#if" else (rest.split()[0] in macros) == (word == "#ifdef")
            stack.append([value, value, on])
        elif word == "#elif":
            top = stack[-1]
            top[0] = not top[1] and true(line.split(None, 1)[1])
            top[1] = top[1] or top[0]
        elif word == "#else":
            stack[-1][0] = not stack[-1][1]
        elif word == "#endif":
            stack.pop()
        elif on:
            if m := re.match(r"#define (\w+)(?:\([^)]*\))?(.*)", line):
                macros[m.group(1)] = m.group(2).strip()
            kept.append(line.split("//")[0])
    assert not stack
    return kept, macros


def declared_varyings(kept, macros, word):
    """{name: (type, rows)} and the lines without those declarations."""
    declared, rest = {}, []
    for line in kept:
        found = False
        for m in re.finditer(rf"(?:^|;)\s*{word} (?:(?:lowp|mediump|highp) )?(\w+)\s+([^;()]+);", line):
            found = True
            for one in m.group(2).split(","):
                name, count = re.fullmatch(r"\s*(\w+)\s*(?:\[(\w+)\])?\s*", one).groups()
                declared[name] = m.group(1), int(macros.get(count, count) if count else 1)
        rest.append(re.sub(rf"(?:^|;)\s*{word} (?:(?:lowp|mediump|highp) )?\w+\s+[^;()]+;", ";", line) if found else line)
    return declared, rest


def used_varyings(defines, fragment=None):
    """What the fragment shader declares and also uses."""
    declared, rest = declared_varyings(*preprocess(fragment or FRAGMENT, defines), "in")
    # A macro may stand for a varying, or for text that uses one, so its body counts wherever it is kept.
    body = "\n".join(rest) + "\n" + defines
    used = {name: kind for name, kind in declared.items() if re.search(rf"\b{name}\b", body)}
    if re.search(r"\bgl_FragCoord\b", body):        # some implementations take it from the same rows
        used["gl_FragCoord"] = "vec4", 1
    return used


def written_varyings(defines):
    """What the vertex shader passes on, used or not: a driver need not drop the rest before it counts."""
    kept, macros = preprocess(VERTEX, defines)
    return declared_varyings([line for line in kept if not line.startswith("layout")], macros, "out")[0]


def rows(varyings):
    """GLSL ES 1.00 appendix A.7, which GLES 3.0 keeps: widest first, arrays in neighbouring rows of the same columns."""
    grid = []

    def place(count, columns, bottom=False):
        height = len(grid)
        starts = range(height + 1)
        if bottom:                                  # the second pair of columns fills from the bottom up
            starts = [r for r in range(height - count, -1, -1)] + [height]
        for r in starts:
            if all(r + k >= height or not any(grid[r + k][c] for c in columns) for k in range(count)):
                while len(grid) < r + count:
                    grid.append([False] * 4)
                for k in range(count):
                    for c in columns:
                        grid[r + k][c] = True
                return r + count
        raise AssertionError

    for kind in ("vec4", "vec3"):
        for one, count in varyings.values():
            if one == kind:
                place(count, range(SIZE[kind]))
    for one, count in varyings.values():
        if one == "vec2":
            left = all(any(grid[r][:2]) for r in range(len(grid)))
            half = [r for r in range(len(grid)) if any(grid[r][:2]) and not any(grid[r][2:])]
            place(count, (2, 3) if left and len(half) >= count else (0, 1), left)
    for one, count in varyings.values():
        if one == "float":                          # the column with the fewest free rows that still takes it
            free = [(sum(not row[c] for row in grid), c) for c in range(4)]
            fits = [f for f in free if f[0] >= count] or [(0, 3)]
            place(count, (min(fits)[1],))
    return len(grid)


def lamp_surfaces():
    """Surfaces in LampProgramFor and MetalDefines, read from the backend, so a new one is counted too."""
    listed = re.search(r"const surfaces\[\] = \{(.*?)\};", SOURCE, re.S).group(1)
    paint = ast.literal_eval(re.search(r"PaintDefines =\s*(\"[^;]*\");", SOURCE).group(1))
    for one in ast.literal_eval("[" + listed.replace("PaintDefines", repr(paint)) + "]"):
        yield one, 0
    kinds = ast.literal_eval("[" + re.search(r"const defines\[kMetalKinds\] = \{(.*?)\};", SOURCE, re.S).group(1) + "]")
    assert len(kinds) == 3
    for kind, highlights, blinn, relief in itertools.product(kinds, range(LIGHTS + 1), (False, True), (False, True)):
        if relief and (not highlights or "WF_TEX_MODE 0" in kind):
            continue                                # relief needs a picture and a highlight
        yield ("#define WF_NO_PALETTE 1\n#define WF_METL 1\n" + kind +
               (f"#define WF_METL_LAMPS {highlights}\n" if highlights else "") +
               ("#define WF_METL_BLINN 1\n" if highlights and blinn else "") +
               ("#define WF_METL_RELIEF 1\n" if relief else "")), highlights


def every_program():
    styles = [(s, w) for s in (False, True) for w in (False, True)]
    for style, wash in styles:
        head = ("#define WF_WATERCOLOR 1\n" if wash else "") + ("#define WF_STYLE 1\n" if style else "")
        for defines in variants(style):
            yield (head if "WF_WATERCOLOR" not in defines else head.replace("#define WF_WATERCOLOR 1\n", "")) + defines
        for (surface, highlights), lamps, beam, strip, blockers in itertools.product(
                list(lamp_surfaces()), range(1, LIGHTS + 1), (0, 1), (0, 1), range(BLOCKERS + 1)):
            if 0 < highlights < lamps or (style and "WF_IMPASTO" in surface):
                continue                            # each lamp has its highlight; a style turns impasto off
            yield (head + surface + ("#define WF_INTERPOLATED 1\n" if highlights and not style else "") +
                   f"#define WF_LAMPS {lamps}\n" + "#define WF_LAMP_CONE 1\n" * beam + "#define WF_LAMP_STRIP 1\n" * strip +
                   (f"#define WF_BLOCKERS {blockers}\n#define WF_SHADE " +
                    " * ".join(f"WF_BLOCK(shadeRing, {j})" for j in range(blockers)) + "\n" if blockers else ""))


def kind_of(defines):
    names = [name for word, name in (("WF_METL_LAMPS", "metal"), ("WF_METL", "metal, no highlight"), ("WF_IMPASTO", "impasto"),
             ("WF_BATCH", "static page"), ("WF_SCENE", "scene"), ("WF_SKYI", "sky"), ("WF_PLANAR", "mirror"))
             if f"#define {word} " in defines]
    lamps = "WF_LAMPS " in defines
    extra = [name for word, name in (("WF_WATERCOLOR", "wash"), ("WF_STYLE", "style")) if f"#define {word} " in defines]
    return " + ".join([(names or ["ordinary"])[0]] + extra + ["lamps"] * lamps)


def largest():
    most, whole, count = {}, {}, 0
    for defines in every_program():
        used = used_varyings(defines)
        need, written = rows(used), written_varyings(defines)
        assert not (missing := set(used) - set(written) - {"gl_FragCoord"}), f"{missing} never written: {defines}"
        whole[kind_of(defines)] = max(whole.get(kind_of(defines), 0), rows({**written, **used}))
        count += 1
        if need > most.get(kind_of(defines), (0,))[0]:
            most[kind_of(defines)] = need, defines, used
    return most, whole, count


def test_the_packing_rules():
    assert rows({"a": ("vec3", 1), "b": ("float", 1)}) == 1
    assert rows({"a": ("vec3", 1), "b": ("vec2", 1)}) == 2          # a pair never shares a row with a triple
    assert rows({"a": ("vec2", 1), "b": ("vec2", 1)}) == 1
    assert rows({"a": ("vec2", 3), "b": ("vec2", 2), "c": ("float", 1)}) == 3
    assert rows({"a": ("vec4", 1), "b": ("vec3", 3), "c": ("float", 3), "d": ("float", 1)}) == 5


def test_only_what_the_fragment_shader_uses_counts():
    assert used_varyings("", "in vec3 v_a, v_b[2];\nvoid main() { frag = v_b[1]; }") == {"v_b": ("vec3", 2)}
    assert used_varyings("", "in mediump vec3 v_a, v_b[2];\nvoid main() { frag = v_b[1]; }") == {"v_b": ("vec3", 2)}


def test_every_program_fits_the_promised_varyings():
    most, whole, count = largest()
    assert count > 2000
    over = {kind: (need, Counter(t for t, n in used.values() for _ in range(n)))
            for kind, (need, _, used) in most.items() if need > PROMISED}
    assert not over, "\n".join(f"{kind}: {need} of {PROMISED} vectors, {dict(parts)}" for kind, (need, parts) in over.items())
    assert not {kind: need for kind, need in whole.items() if need > PROMISED}, "with what is written but not used"


if __name__ == "__main__":                          # the largest of each kind
    found, whole, total = largest()
    print(total, "programs")
    for kind, (need, defines, used) in sorted(found.items(), key=lambda item: -item[1][0]):
        flat = " ".join(d.split()[1] + ("=" + d.split()[2] if d.split()[2:] and d.split()[2] != "1" else "")
                        for d in defines.strip().split("\n") if d and "WF_SHADE" not in d)
        print(f"{need:3} used, {whole[kind]:2} written  {kind:42} {flat}")
