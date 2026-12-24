"""The Metal backend's style-off program must be the pre-style shader, token for token.

Reef plan step 14 (2026-11-09): with every style field at 0, Metal moved 3 pixels by
1/255 against the pre-style engine (macos-style-metal runs 6af14d47 and 6af1a232).
A probe without the style work in wf_vs was pixel-identical (run 6af1ade1), so the
unused style arithmetic changed fast-math code generation. The fix compiles kMSL
twice, with and without WF_STYLE, like GL's #ifdef WF_STYLE. This test keeps the
style-off text equal to fd9349c8's shader (tests/fixtures/renderer/
metal-prestyle-functions.msl) and checks the host builds and selects both programs.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "wfsource/source/gfx/metal/backend_metal.mm"
FIXTURE = ROOT / "tests/fixtures/renderer/metal-prestyle-functions.msl"
TOKEN = re.compile(r"[A-Za-z_]\w*|\d+\.\d*|\.\d+|\d+|\S")


def kmsl():
    shared = (BACKEND.parent.parent / "watercolor.inc").read_text().split('R"WC(')[1].split(')WC"')[0]
    source = BACKEND.read_text().replace(')MSL"\n#include "../watercolor.inc"\nR"MSL(', shared)
    shared = (BACKEND.parent.parent / "underwater.inc").read_text().split('R"UW(')[1].split(')UW"')[0]
    cel = (BACKEND.parent.parent / "cel.inc").read_text().split('R"CEL(')[1].split(')CEL"')[0]
    source = source.replace(')MSL"\n#include "../underwater.inc"\n#include "../cel.inc"\nR"MSL(', shared + cel)
    return source.split('R"MSL(', 1)[1].split(')MSL"', 1)[0]


def preprocess(text, defined):
    """The subset kMSL uses: #ifdef/#ifndef/#else/#endif and object-like #define."""
    macros, stack, out = {}, [], []
    for line in text.splitlines():
        directive = line.strip()
        if directive.startswith(("#ifdef", "#ifndef")):
            name = directive.split()[1]
            stack.append((name in defined) == directive.startswith("#ifdef"))
        elif directive.startswith("#else"):
            stack[-1] = not stack[-1]
        elif directive.startswith("#endif"):
            stack.pop()
        elif not all(stack):
            continue
        elif directive.startswith("#define"):
            _, name, value = directive.split(None, 2)
            macros[name] = value
        else:
            out.append(line)
    assert not stack, "unbalanced #ifdef in kMSL"
    tokens = []
    for token in TOKEN.findall(re.sub(r"//[^\n]*", "", "\n".join(out))):
        tokens.extend(TOKEN.findall(macros[token]) if token in macros else [token])
    return tokens


def section(tokens, start, end_marker=None):
    i = next(n for n in range(len(tokens)) if tokens[n:n + len(start)] == start)
    if end_marker is None:
        return tokens[i:]
    j = next(n for n in range(i, len(tokens)) if tokens[n:n + len(end_marker)] == end_marker)
    return tokens[i:j]


def test_style_off_shader_is_the_pre_style_shader():
    expected = preprocess(FIXTURE.read_text(), set())
    actual = preprocess(kmsl(), set())
    vertex_out = ["struct", "VertexOut"]
    assert section(actual, vertex_out, ["}", ";"]) == section(expected, vertex_out, ["}", ";"])
    functions = ["vertex", "VertexOut", "wf_vs"]
    assert section(actual, functions) == section(expected, functions), (
        "kMSL without WF_STYLE differs from the pre-style wf_vs/wf_fs; keep every style "
        "addition inside #ifdef WF_STYLE")


def test_style_program_keeps_the_style_math():
    tokens = preprocess(kmsl(), {"WF_STYLE"})
    text = " ".join(tokens)
    for needle in ("style_absorb", "style_caustic", "exp", "floor", "v . absorb", "v . caustic"):
        assert needle in text, f"style program lost {needle!r}"


def test_hemisphere_fill_uses_style_only_for_lit_solid_batches():
    source = BACKEND.read_text()
    assert "u . hemisphere . w" in " ".join(preprocess(kmsl(), {"WF_STYLE"}))
    assert "u.lighting && u.hemisphere.w > 0.f" in source
    assert "!_curTexture && _shader.code == wfshader::STND" in source


def test_host_builds_and_selects_both_programs():
    source = BACKEND.read_text()
    assert '@"WF_STYLE"' in source and "preprocessorMacros" in source
    for name in ("_stylePipeline", "_styleBlendPipeline"):
        assert f"{name} = [_device newRenderPipelineStateWithDescriptor" in source
    selection = re.search(r"setRenderPipelineState:\(_bitmapPass[^;]+;", source, re.S)
    assert selection and "RBStyleShadingActive" in source[selection.start() - 700:selection.start()]
    assert "_styleBlendPipeline" in selection.group(0) and "_stylePipeline" in selection.group(0)


def test_cutout_materials_have_their_own_program():
    """Without it, iOS drew each chimney smoke card of Yule Lads' Cove as a dark square
    (2026-12-17): only the GL backend dropped an ALPHA_CUTOUT picture's empty texels."""
    rule = " ".join(TOKEN.findall(
        "if ((is_white > 0.5 || (u.use_tex & 2) != 0) && hole_alpha < 0.5) discard_fragment();"))
    for extra in (set(), {"WF_STYLE"}, {"WF_INDEXED_PALETTE"}, {"WF_STYLE", "WF_INDEXED_PALETTE"}):
        assert rule in " ".join(preprocess(kmsl(), {"WF_CUTOUT"} | extra))
        assert "hole_alpha" not in preprocess(kmsl(), extra), "only cutout batches pay for the test"
    indexed = " ".join(preprocess(kmsl(), {"WF_CUTOUT", "WF_INDEXED_PALETTE"}))
    assert "hole_alpha = tex . read ( p ) . a ;" in indexed
    gl = (ROOT / "wfsource/source/gfx/glpipeline/backend_modern.cc").read_text()
    assert "(is_white > 0.5 || (WF_TEX_MODE & 2) != 0) && texel.a < 0.5) discard;" in gl, "GL changed its rule: change both"

    source = BACKEND.read_text()
    setter = re.search(r"void SetAlphaCutout\(bool enabled\) override\s*\{(.*?)\n    \}", source, re.S).group(1)
    assert setter.index("Flush();") < setter.index("_alphaCutout = enabled;")
    assert "if (_alphaCutout && !_bitmapPass && u.use_tex != 0)" in source


def test_paint_variants_only_use_their_own_inputs():
    source = BACKEND.read_text()
    base = preprocess(kmsl(), set())
    for variant in ("WF_IMPASTO", "WF_SKYI"):
        tokens = preprocess(kmsl(), {"WF_PAINT", variant})
        assert "relief" in tokens and "paintSlope" in tokens
        assert "texture ( 2 )" in " ".join(tokens)
        assert "buffer ( 2 )" in " ".join(tokens)
        assert ("paintEye" in tokens) == (variant == "WF_IMPASTO")
        assert ("paintNormal" in tokens) == (variant == "WF_IMPASTO")
        assert ("paintedSky" in tokens) == (variant == "WF_SKYI")
        assert ("gradient2d" in tokens) == (variant == "WF_IMPASTO")
        assert tokens.index("paintSlope") < tokens.index("wf_fs")
    assert not {"relief", "paintEye", "paintSlope", "paintedSky"}.intersection(base)
    assert "setFragmentTexture:HandleToTex(map) atIndex:2" in source
    assert "setFragmentBytes:paint length:sizeof(paint) atIndex:2" in source
    assert "return PaintPipeline(true) != nil" in source


def test_scene_variant_keeps_uv2_and_glow_separate_from_ordinary_draws():
    base = preprocess(kmsl(), set())
    scene = preprocess(kmsl(), {"WF_SCENE", "WF_INDEXED_PALETTE"})
    for name in ("SceneParams", "sceneEye", "bakeMap", "wf_down", "wf_combine"):
        assert name in scene and name not in base
    text = " ".join(scene)
    assert "v . palette_dark . xy * fx . bakeUV . xy" in text
    assert "source [ [ color ( 1 ) ] ]" in text
    assert "discard_fragment" in text
    assert BACKEND.read_text().count("sMetalBackend.EndEncoding();") == 3


def test_compile_material_variants_with_apple_toolchain(tmp_path):
    import shutil
    import pytest

    if not shutil.which("xcrun"):
        pytest.skip("requires Apple Metal tools")
    compile_material_variants(tmp_path)


def compile_material_variants(tmp_path):
    import subprocess

    shader = tmp_path / "paint.metal"
    shader.write_text(kmsl())
    for sdk in ("macosx", "iphoneos"):
        subprocess.run(
            ["xcrun", "--sdk", sdk, "metal", "-c", "-DWF_STYLE=1", "-DWF_SCENE=1",
             "-DWF_PHONG=1", "-DWF_WATERCOLOR=1", "-DWF_INDEXED_PALETTE=1",
             str(shader), "-o", str(tmp_path / f"{sdk}-water-scene.air")],
            check=True, timeout=60,
        )
        for variant in ("WF_IMPASTO", "WF_SKYI", "WF_STYLE", "WF_SCENE"):
            defines = [] if variant == "WF_STYLE" else ["-DWF_PAINT=1"]
            if variant == "WF_SCENE":
                defines = ["-DWF_INDEXED_PALETTE=1", "-DWF_WATERCOLOR=1"]
            elif variant == "WF_STYLE":
                defines = ["-DWF_WATERCOLOR=1"]
            if variant in ("WF_SCENE", "WF_STYLE"):
                defines.append("-DWF_PHONG=1")
            subprocess.run(
                ["xcrun", "--sdk", sdk, "metal", "-c", *defines, "-D" + variant + "=1",
                 str(shader), "-o", str(tmp_path / f"{sdk}-{variant}.air")],
                check=True, timeout=60,
            )

def test_phong_uses_interpolated_normals_in_scene_and_style():
    for variant in ("WF_SCENE", "WF_STYLE"):
        tokens = " ".join(preprocess(kmsl(), {variant, "WF_PHONG"}))
        assert "smoothN = cof * v . normal" in tokens
        assert "float3 N = v . lit * rsqrt ( max ( dot ( v . lit , v . lit )" in tokens
    assert "const bool styled = u.lighting == 2" in BACKEND.read_text()
