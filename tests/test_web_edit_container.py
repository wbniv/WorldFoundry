"""The browser editor and the JavaScript-only HOWTO build and run in containers, not on the host.

Static pins on the tasks, scripts and documents, plus the two pieces that can run without a
build: the scripts' help and guards, and build.py's reading of Ninja's link command.
"""
from __future__ import annotations

import importlib.util
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
BUILD_SH = REPO / "scripts" / "build-web-edit-container.sh"
HOWTO_DIR = REPO / "docs" / "howto" / "wf-game-without-webassembly"
SHELL_SCRIPTS = [BUILD_SH, REPO / "scripts" / "web-edit" / "smoke.sh", HOWTO_DIR / "verify.sh"]


def read(path: str) -> str:
    file = REPO / path
    assert file.is_file(), f"missing {path} (in a sparse checkout, add it)"
    return file.read_text()


def tasks() -> dict:
    return yaml.safe_load(read("Taskfile.yml"))["tasks"]


# ── tasks ───────────────────────────────────────────────────────────────────────────────
def test_the_editor_builds_in_the_container():
    task = tasks()["build-web-edit"]
    assert task["cmds"] == ["scripts/in-linux-container.sh scripts/build-web-edit-container.sh {{.CLI_ARGS}}"]
    assert task["deps"] == ["vendor-unpack"]
    assert tasks()["serve-web-edit"]["dir"] == "build-web-edit"
    assert "out=/src/build-web-edit" in BUILD_SH.read_text()


@pytest.mark.parametrize("name", ["build-web-host", "setup-emsdk", "emsdk-manager", "dev-setup-web-edit"])
def test_the_host_toolchain_tasks_are_gone(name):
    assert name not in tasks()


CURRENT = ["Taskfile.yml", "CLAUDE.md", "README.md", "web/README.md", "docs/wf-edit-manual.md",
           "docs/wf-edit-web-testing.md", "docs/howto/wf-game-without-webassembly.md",
           ".claude/memory/MEMORY.md", ".claude/memory/project_wasm_editor_rust_toolchain.md",
           "engine/vendor/README.md"]
CODE = [p for d in ("scripts", "tests", "docs/howto/wf-game-without-webassembly")
        for p in (REPO / d).rglob("*") if p.suffix in (".py", ".sh", ".js") and p != Path(__file__).resolve()]
GONE = re.compile(r"emsdk-6\.0\.0/emsdk_env|engine/vendor/emsdk-6\.0\.0/upstream|emsdk-6\.0\.0\"|"
                  r"task (setup-emsdk|build-web-host|dev-setup-web-edit|emsdk-manager)\b")


def test_nothing_current_uses_the_hosts_emscripten():
    assert len(CODE) > 20
    texts = {path: read(path) for path in CURRENT}
    texts.update({str(p.relative_to(REPO)): p.read_text(errors="replace") for p in CODE})
    hits = [f"{path}: {m.group(0)}" for path, text in texts.items() for m in GONE.finditer(text)]
    assert not hits, "\n".join(hits)


# ── the build script ────────────────────────────────────────────────────────────────────
def test_the_build_script_configures_the_editor_with_the_images_toolchain():
    script = BUILD_SH.read_text()
    for needed in ('. "$EMSDK/emsdk_env.sh"', "-DWF_ENABLE_WEB_EDITOR=ON",
                   "-DRust_CARGO_TARGET=wasm32-unknown-emscripten", "--target wf_edit_web",
                   "export EM_CACHE=/build/emcache", "levtree=/build/web-edit-levtree",
                   '-DWF_LEVTREE_TARGET_DIR="$levtree"'):
        assert needed in script, needed
    assert "rustup" not in script and "curl" not in script
    assert "RUN CARGO_HOME=/opt/cargo /opt/cargo/bin/rustup target add --toolchain 1.85.1 wasm32-unknown-emscripten" \
        in read("docker/Dockerfile.linux-test")


def test_the_yrs_patch_is_applied_once_without_git_finding_a_repository():
    script = BUILD_SH.read_text()
    patch = "docs/patches/yrs-0.26-undo-options-default-emscripten.patch"
    assert f"yrs_patch=/src/{patch}" in script
    assert 'GIT_DIR=/dev/null git apply "$@" "$yrs_patch"' in script
    # already applied is detected first, and a drifted submodule is a failure
    assert script.index("yrs_apply --reverse --check") < script.index("elif yrs_apply --check")
    assert re.search(r"else\s+fail \"the yrs patch neither applies nor is applied", script)
    assert "task build-web-edit" in read(patch)


def test_cmake_takes_levtrees_cargo_directory_from_the_build_script():
    cmake = read("CMakeLists.txt")
    assert "set(WF_LEVTREE_TARGET_DIR " in cmake
    assert "${WF_LEVTREE_TARGET_DIR}/release/levtree" in cmake
    assert "${WF_LEVTREE_TARGET_DIR}/wasm32-unknown-emscripten/release/liblevtree.a" in cmake
    assert "--target-dir ${WF_LEVTREE_TARGET_DIR}" in cmake
    assert "wftools/levtree-rs/target/release" not in cmake


@pytest.mark.parametrize("script", SHELL_SCRIPTS, ids=lambda p: str(p.relative_to(REPO)))
def test_shell_scripts_are_strict_and_have_help(script):
    assert "set -euo pipefail" in script.read_text()
    assert os.access(script, os.X_OK)
    for flag in ("-h", "--help"):
        done = subprocess.run([str(script), flag], capture_output=True, text=True)
        assert done.returncode == 0 and done.stdout.startswith("Usage:"), done.stderr


def test_the_build_script_refuses_to_run_without_the_images_emscripten():
    done = subprocess.run([str(BUILD_SH)], capture_output=True, text=True,
                          env=dict(os.environ, EMSDK="/nonexistent"))
    assert done.returncode == 2
    assert re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ build-web-edit: run inside the container", done.stderr)


# ── the JavaScript-only HOWTO ───────────────────────────────────────────────────────────
def build_helper():
    spec = importlib.util.spec_from_file_location("wf_js_build", HOWTO_DIR / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ninja_link(tmp_path, monkeypatch, command: str):
    helper = build_helper()
    helper.SDK = tmp_path / "emsdk"
    (tmp_path / "build.ninja").write_text("")
    monkeypatch.setattr(helper.subprocess, "check_output",
                        lambda *a, **k: "em++ -c one.cpp\n" + command.format(sdk=helper.SDK) + "\n")
    return helper.link_command(tmp_path, tmp_path / "work")


LINK = (": && {sdk}/upstream/emscripten/em++ -O3 -flto=thin --shell-file /src/web/shell.html main.o "
        "-o wf_game.html  libwfengine.a  runtime-properties/libwf_attr_edit.a  libJolt.a && :")


def test_build_py_takes_the_link_line_from_ninja(tmp_path, monkeypatch):
    args = ninja_link(tmp_path, monkeypatch, LINK)
    assert args[0].endswith("/em++") and ":" not in args and "&&" not in args
    assert args[args.index("-o") + 1] == str(tmp_path / "work/site/wf_game.html")
    assert "runtime-properties/libwf_attr_edit.a" not in args
    assert str(tmp_path / "work/attr.o") in args and "-sWASM=0" in args


@pytest.mark.parametrize("command, message", [
    (LINK.replace("-flto=thin ", ""), "ThinLTO"),
    (LINK.replace("runtime-properties/libwf_attr_edit.a", "libother.a"), "Check the link layout"),
])
def test_build_py_refuses_a_link_line_it_does_not_understand(tmp_path, monkeypatch, command, message):
    with pytest.raises(SystemExit, match=message):
        ninja_link(tmp_path, monkeypatch, command)


def test_build_py_names_the_missing_web_build(tmp_path):
    with pytest.raises(SystemExit, match="task build-web"):
        build_helper().link_command(tmp_path, tmp_path / "work")


def test_the_howto_builds_and_checks_in_containers():
    howto = read("docs/howto/wf-game-without-webassembly.md")
    assert "task build-web\n" in howto
    assert 'scripts/in-linux-container.sh python3 "$howto/build.py" "$work"' in howto
    assert '"$howto/verify.sh" "$work"' in howto
    for stale in ("link.txt", "build-web-host", "emsdk_env", "rustup toolchain", "pip install", "verify.py"):
        assert stale not in howto, stale
    assert not (HOWTO_DIR / "verify.py").exists()
    assert "delete window.WebAssembly;" in (HOWTO_DIR / "verify.js").read_text()
