import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_wrapper_mounts_generated_view_and_preserves_other_mounts(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts/run-with-schema-view.sh", scripts)
    container = scripts / "in-linux-container.sh"
    container.write_text('#!/bin/sh\nmkdir -p build-docker/schema-views/view-test\nprintf "/src/build-docker/schema-views/view-test\\n"\n')
    container.chmod(0o755)
    result = tmp_path / "mounts.txt"
    env = dict(os.environ, WF_CONTAINER_MOUNTS="/other:/other:ro")
    subprocess.run(["bash", str(scripts / "run-with-schema-view.sh"), sys.executable, "-c",
                    "import os,pathlib,sys; pathlib.Path(sys.argv[1]).write_text(os.environ['WF_CONTAINER_MOUNTS'])",
                    str(result)], cwd=tmp_path, env=env, check=True)
    assert result.read_text() == f"/other:/other:ro {tmp_path}/build-docker/schema-views/view-test:/src/wfsource/source/oas:ro"


def test_wrapper_rejects_conflicting_schema_mount(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts/run-with-schema-view.sh", scripts)
    env = dict(os.environ, WF_CONTAINER_MOUNTS="/other:/src/wfsource/source/oas:ro")
    run = subprocess.run(["bash", str(scripts / "run-with-schema-view.sh"), "true"],
                         cwd=tmp_path, env=env, capture_output=True, text=True)
    assert run.returncode != 0
    assert "already configured" in run.stderr


def test_wrapper_is_not_reentered_for_an_active_view(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts/run-with-schema-view.sh", scripts)
    result = tmp_path / "result"
    env = dict(os.environ, WF_SCHEMA_VIEW_ACTIVE="1")
    subprocess.run(["bash", str(scripts / "run-with-schema-view.sh"), sys.executable, "-c",
                    "import pathlib,sys; pathlib.Path(sys.argv[1]).write_text('ran')", str(result)],
                   cwd=tmp_path, env=env, check=True)
    assert result.read_text() == "ran"


@pytest.mark.parametrize("profile", ["planted", "advent", "clocks", "seahorse", "aquarium:aquarium_plants", "aquarium-dream"])
def test_wrapper_retries_with_complete_view(tmp_path, profile):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts/run-with-schema-view.sh", scripts)
    container = scripts / "in-linux-container.sh"
    container.write_text('#!/bin/sh\nmkdir -p build-docker/schema-views/view-test\nprintf "/src/build-docker/schema-views/view-test\\n"\n')
    container.chmod(0o755)
    worker = tmp_path / "worker.sh"
    worker.write_text('#!/bin/sh\nif [ ! -e tried ]; then touch tried; exit 75; fi\nprintf "%s" "$WF_CONTAINER_MOUNTS" > mounts\n')
    env = dict(os.environ, WF_SCHEMA_PROFILE=profile, WF_CONTAINER_MOUNTS="/other:/other:ro")
    subprocess.run(["bash", str(scripts / "run-with-schema-view.sh"), "bash", str(worker)],
                   cwd=tmp_path, env=env, check=True)
    assert (tmp_path / "mounts").read_text() == f"/other:/other:ro {tmp_path}/build-docker/schema-views/view-test:/src/wfsource/source/oas:ro"


@pytest.mark.parametrize("profile", ["planted", "advent", "clocks", "seahorse", "aquarium:aquarium_plants", "aquarium-dream"])
def test_wrapper_retries_with_observed_schemas(tmp_path, profile):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts/run-with-schema-view.sh", scripts)
    container = scripts / "in-linux-container.sh"
    container.write_text('''#!/bin/sh
mkdir -p build-docker/schema-views/view-test
printf '["actor", "player"]\\n' > build-docker/schema-views/view-test/.wf-schema-selection.json
printf "/src/build-docker/schema-views/view-test\\n"
''')
    container.chmod(0o755)
    worker = tmp_path / "worker.sh"
    worker.write_text('''#!/bin/sh
if [ ! -e tried ]; then
    touch tried
    printf '["newclass"]\\n' > "${WF_SCHEMA_MISSING_FILE#/src/}"
    exit 75
fi
printf "%s" "$WF_SCHEMA_EXTRA" > selected
''')
    env = dict(os.environ, WF_SCHEMA_PROFILE=profile)
    subprocess.run(["bash", str(scripts / "run-with-schema-view.sh"), "bash", str(worker)],
                   cwd=tmp_path, env=env, check=True)
    assert (tmp_path / "selected").read_text() == "actor,newclass,player"


@pytest.mark.parametrize("script,args", [
    ("aquarium-levels.sh", ["update"]),
    ("clocks-levels.sh", ["update"]),
    ("update-planted-level.sh", []),
    ("advent-levels.sh", ["update"]),
])
def test_host_level_build_enters_schema_wrapper(tmp_path, script, args):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts" / script, scripts)
    wrapper = scripts / "run-with-schema-view.sh"
    wrapper.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > wrapper-args\n')
    env = dict(os.environ)
    env.pop("WF_IN_CONTAINER", None)
    env.pop("WF_SCHEMA_VIEW_ACTIVE", None)
    for key in list(env):
        if key.startswith("ADVENT_"):
            env.pop(key)
    subprocess.run(["bash", str(scripts / script), *args], cwd=tmp_path, env=env, check=True)
    assert any(Path(arg).name == script for arg in (tmp_path / "wrapper-args").read_text().splitlines())


@pytest.mark.parametrize("forward", [False, True])
def test_aquarium_forwards_generator_options_only_when_requested(tmp_path, forward):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts/aquarium-levels.sh", scripts)
    container = scripts / "in-linux-container.sh"
    container.write_text('#!/bin/sh\nprintf "%s" "$WF_CONTAINER_ENV" > forwarded\n')
    container.chmod(0o755)
    env = dict(os.environ, WF_SCHEMA_VIEW_ACTIVE="1", TANK_COUNT="9")
    env.pop("WF_IN_CONTAINER", None)
    if forward:
        env["WF_AQUARIUM_FORWARD_OPTIONS"] = "1"
    else:
        env.pop("WF_AQUARIUM_FORWARD_OPTIONS", None)
    subprocess.run(["bash", str(scripts / "aquarium-levels.sh"), "update", "aquarium_betta"],
                   cwd=tmp_path, env=env, check=True)
    names = (tmp_path / "forwarded").read_text().split()
    assert ("TANK_COUNT" in names) is forward
