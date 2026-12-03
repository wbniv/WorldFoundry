import importlib.util
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("schema_access", ROOT / "scripts/schema_access.py")
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


@pytest.mark.skipif(sys.platform != "linux", reason="build containers use Linux inotify")
def test_records_child_process_schema_opens(tmp_path):
    schemas = tmp_path / "schemas"
    schemas.mkdir()
    (schemas / "used.oad").write_text("schema")
    (schemas / "unused.oad").write_text("schema")
    (schemas / "other.txt").write_text("other")
    with trace.SchemaAccess(schemas) as watch:
        subprocess.run([sys.executable, "-c", "from pathlib import Path; import sys; "
                        "p=Path(sys.argv[1]); (p/'used.oad').read_bytes(); (p/'other.txt').read_bytes()",
                        str(schemas)], check=True)
        assert watch.opened() == {"used.oad"}
        assert watch.opened() == set()
    with pytest.raises(trace.SchemaTraceError, match="closed"):
        watch.opened()


@pytest.mark.skipif(sys.platform != "linux", reason="build containers use Linux inotify")
def test_fails_closed_on_kernel_queue_overflow(tmp_path, monkeypatch):
    with trace.SchemaAccess(tmp_path) as watch:
        event = trace.EVENT.pack(-1, trace.IN_Q_OVERFLOW, 0, 0)
        monkeypatch.setattr(trace.os, "read", lambda *_: event)
        with pytest.raises(trace.SchemaTraceError, match="interrupted"):
            watch.opened()


@pytest.mark.skipif(sys.platform != "linux", reason="build containers use Linux inotify")
def test_records_open_before_a_failing_grandchild_exits(tmp_path):
    (tmp_path / "new-class.oad").write_text("schema")
    child = "from pathlib import Path; import sys; Path(sys.argv[1]).read_bytes(); sys.exit(7)"
    parent = "import subprocess,sys; sys.exit(subprocess.call([sys.executable, '-c', sys.argv[1], sys.argv[2]]))"
    with trace.SchemaAccess(tmp_path) as watch:
        result = subprocess.run([sys.executable, "-c", parent, child, str(tmp_path / "new-class.oad")])
        assert result.returncode == 7
        assert watch.opened() == {"new-class.oad"}


@pytest.mark.skipif(sys.platform != "linux", reason="build containers use Linux inotify")
def test_fails_closed_if_watched_directory_moves(tmp_path):
    schemas = tmp_path / "schemas"
    schemas.mkdir()
    with trace.SchemaAccess(schemas) as watch:
        schemas.rename(tmp_path / "moved")
        with pytest.raises(trace.SchemaTraceError, match="interrupted"):
            watch.opened()
