import importlib.util
from pathlib import Path
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("apk_assets", ROOT / "scripts/check-screensaver-apk-assets.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.parametrize("flavor", check.ASSETS)
def test_detects_missing_or_stale_packaged_assets(tmp_path, flavor):
    apk = tmp_path / "test.apk"
    for source in check.ASSETS[flavor].values():
        path = tmp_path / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(source.encode())
    with ZipFile(apk, "w") as archive:
        for member, source in check.ASSETS[flavor].items():
            archive.writestr(member, (tmp_path / source).read_bytes())
    check.verify(apk, flavor, tmp_path)
    source = next(iter(check.ASSETS[flavor].values()))
    (tmp_path / source).write_bytes(b"changed")
    with pytest.raises(ValueError, match="differs"):
        check.verify(apk, flavor, tmp_path)
    with ZipFile(apk, "w"):
        pass
    with pytest.raises(ValueError, match="missing"):
        check.verify(apk, flavor, tmp_path)
