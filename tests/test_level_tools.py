"""scripts/level_tools.py: one compile per version of a level tool, shared by every checkout.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_level_tools.py

A stand-in cargo writes the tool's own source into the "binary", so a test can see which version it got.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
CARGO = '''#!/usr/bin/env python3
import os, pathlib, sys
folder = pathlib.Path(sys.argv[sys.argv.index("--manifest-path") + 1]).parent
with open(os.environ["COMPILES"], "a") as log:
    log.write(folder.name + "\\n")
if "broken" in (folder / "src/main.rs").read_text():
    sys.exit(101)
out = folder / "target/release"; out.mkdir(parents=True, exist_ok=True)
(out / "levcomp").write_text((folder / "src/main.rs").read_text() + (folder.parent / "wf_oad/src/lib.rs").read_text())
'''


@pytest.fixture
def machine(tmp_path):
    """Checkouts that share a store: machine(name) makes one; machine.run(checkout) runs the script."""
    tools = tmp_path / "bin"
    tools.mkdir()
    (tools / "cargo").write_text(CARGO)
    (tools / "rustc").write_text('#!/bin/sh\necho "rustc ${RUSTC_TEST_VERSION:-1.85.1}"\n')
    for tool in tools.iterdir():
        tool.chmod(0o755)
    log = tmp_path / "compiles"
    log.touch()

    class Machine:
        store = tmp_path / "store"

        def __call__(self, name):
            root = tmp_path / name
            for path, text in {
                "wftools/levcomp-rs/Cargo.toml": '[package]\nname="levcomp"\n[dependencies]\nwf_oad = { path = "../wf_oad" }\n',
                "wftools/levcomp-rs/Cargo.lock": "",
                "wftools/levcomp-rs/src/main.rs": "main 1\n",
                "wftools/wf_oad/Cargo.toml": '[package]\nname="wf_oad"\n',
                "wftools/wf_oad/src/lib.rs": "oad 1\n",
            }.items():
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text(text)
            (root / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/level_tools.py", root / "scripts")
            return root

        def run(self, root, **env):
            return subprocess.run([sys.executable, root / "scripts/level_tools.py", "levcomp-rs"],
                                  capture_output=True, text=True,
                                  env={**os.environ, "PATH": "%s:%s" % (tools, os.environ["PATH"]), "COMPILES": str(log),
                                       "WF_LEVEL_TOOLS_STORE": str(self.store), **env})

        def compiles(self):
            return len(log.read_text().split())

    return Machine()


def binary(root):
    return root / "wftools/levcomp-rs/target/release/levcomp"


def test_a_second_checkout_gets_the_first_ones_tool(machine):
    a, b = machine("a"), machine("b")
    assert "compiled: levcomp-rs" in machine.run(a).stderr
    assert "from the store: levcomp-rs" in machine.run(b).stderr
    assert machine.compiles() == 1
    assert binary(b).read_text() == binary(a).read_text() == "main 1\noad 1\n"
    assert os.access(binary(b), os.X_OK)
    assert machine.run(b).stderr == "" and machine.compiles() == 1


@pytest.mark.parametrize("path", ["levcomp-rs/src/main.rs", "wf_oad/src/lib.rs"])
def test_changed_source_compiles_again_and_going_back_does_not(machine, path):
    a = machine("a")
    machine.run(a)
    source = a / "wftools" / path
    before = source.read_text()
    source.write_text("changed\n")
    machine.run(a)
    assert machine.compiles() == 2 and "changed" in binary(a).read_text()
    source.write_text(before)
    machine.run(a)
    assert machine.compiles() == 2 and binary(a).read_text() == "main 1\noad 1\n"


def test_another_compiler_or_flags_never_share(machine):
    a = machine("a")
    machine.run(a)
    machine.run(a, RUSTC_TEST_VERSION="1.97.1")
    machine.run(a, RUSTFLAGS="-Awarnings")
    assert machine.compiles() == 3


def test_a_damaged_copy_is_replaced_not_used(machine):
    a, b = machine("a"), machine("b")
    machine.run(a)
    (copy,) = machine.store.glob("levcomp-rs/*/levcomp")
    copy.write_text("damaged")
    machine.run(b)
    assert machine.compiles() == 2 and binary(b).read_text() == "main 1\noad 1\n"
    assert copy.read_text() == "main 1\noad 1\n"


def test_a_failed_compile_stops_and_stores_nothing(machine):
    a = machine("a")
    (a / "wftools/levcomp-rs/src/main.rs").write_text("broken\n")
    assert machine.run(a).returncode != 0
    assert not list(machine.store.glob("levcomp-rs/*"))


def test_off_compiles_in_place(machine):
    a = machine("a")
    machine.run(a, WF_LEVEL_TOOLS_STORE="off")
    assert machine.compiles() == 1 and binary(a).is_file() and not machine.store.exists()


def test_the_image_copy_is_used_only_when_the_store_has_none_and_the_source_matches(machine, tmp_path):
    a, b = machine("a"), machine("b")
    machine.run(a)
    image = tmp_path / "image"
    machine.store.rename(image)
    assert "from the image: levcomp-rs" in machine.run(b, WF_LEVEL_TOOLS_IMAGE=str(image)).stderr
    assert machine.compiles() == 1 and binary(b).read_text() == "main 1\noad 1\n"
    (b / "wftools/wf_oad/src/lib.rs").write_text("oad 2\n")
    assert "compiled" in machine.run(b, WF_LEVEL_TOOLS_IMAGE=str(image)).stderr
    assert "oad 2" in binary(b).read_text()


def test_the_exported_source_alone_gives_the_same_version(machine, tmp_path):
    a = machine("a")
    machine.run(a)
    out = tmp_path / "exported"
    subprocess.run([sys.executable, a / "scripts/level_tools.py", "--export", out, "levcomp-rs"], check=True)
    assert not (out / "wftools/levcomp-rs/target").exists()
    assert "from the store" in machine.run(out).stderr and machine.compiles() == 1


def test_copies_unused_for_sixty_days_are_removed(machine):
    a = machine("a")
    old = machine.store / "levcomp-rs" / "old"
    old.mkdir(parents=True)
    os.utime(old, (0, 0))
    machine.run(a)
    assert not old.exists() and len(list(machine.store.glob("levcomp-rs/*"))) == 1


def test_every_tool_names_a_real_crate_and_its_own_output():
    sys.path.insert(0, str(ROOT / "scripts"))
    import level_tools
    for tool, outputs in level_tools.TOOLS.items():
        assert (ROOT / "wftools" / tool).is_dir()
        assert level_tools.sources(tool)
        assert len({Path(o).name for o in outputs}) == len(outputs)


def test_prep_compiles_from_its_listed_source_alone(tmp_path):
    """A header missing from the list would let a change to it hand out the old prep (.hpi, 2026-12-31)."""
    subprocess.run([sys.executable, ROOT / "scripts/level_tools.py", "--export", tmp_path, "prep"], check=True)
    built = subprocess.run(["bash", tmp_path / "wftools/prep/build.sh"], capture_output=True, text=True)
    assert built.returncode == 0 and (tmp_path / "wftools/prep/prep").is_file(), built.stdout + built.stderr
