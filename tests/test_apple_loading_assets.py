"""The level loading screen's files reach an Apple app bundle.

CMake's Ninja and Makefile generators leave *.manifest sources out of a bundle, so the
Mac app once shipped the loading picture without the levels.manifest that names it. This
configures a tiny bundle for macOS (configure only: no Apple compiler is needed) with the
same cmake/loading-assets.cmake and reads which files the build would copy.
"""
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
GENERATORS = {"Ninja": ("ninja", "build.ninja"), "Unix Makefiles": ("make", "build.make")}


@pytest.mark.parametrize("generator", GENERATORS)
def test_manifest_and_pictures_are_copied_into_the_bundle(tmp_path, generator):
    tool, rules = GENERATORS[generator]
    for needed in ("cmake", tool, "cc"):
        if not shutil.which(needed):
            pytest.skip(f"{needed} is not installed")
    art = tmp_path / "art"
    art.mkdir()
    (art / "levels.manifest").write_text("level monastery_village-standalone.iff | Cloudgate Gompa\n")
    (art / "monastery_village.png").write_bytes(b"png")
    (tmp_path / "m.c").write_text("int main(void){return 0;}\n")
    (tmp_path / "CMakeLists.txt").write_text(
        "cmake_minimum_required(VERSION 3.20)\nproject(p C)\n"
        "add_executable(app m.c)\nset_target_properties(app PROPERTIES MACOSX_BUNDLE TRUE)\n"
        f'include("{ROOT}/cmake/loading-assets.cmake")\n'
        f'wf_add_loading_assets(app "{art}")\n')
    build = tmp_path / "b"
    run = subprocess.run(
        ["cmake", "-G", generator, "-S", str(tmp_path), "-B", str(build),
         "-DCMAKE_SYSTEM_NAME=Darwin", "-DCMAKE_C_COMPILER=cc", "-DCMAKE_C_COMPILER_FORCED=1",
         "-DCMAKE_OSX_SYSROOT=/", "-DCMAKE_INSTALL_NAME_TOOL=/bin/true"],
        capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    text = "".join(p.read_text() for p in build.rglob(rules))
    for name in ("Resources/levels.manifest", "Resources/loading/monastery_village.png"):
        assert f"app.app/Contents/{name}:" in text, f"{generator} does not copy {name}"


def test_the_engine_build_uses_it():
    text = (ROOT / "CMakeLists.txt").read_text()
    assert 'wf_add_loading_assets(wf_game "${WF_LOADING_ASSETS_DIR}")' in text
