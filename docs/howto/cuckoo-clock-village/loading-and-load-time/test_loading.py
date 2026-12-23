"""Tests for the loading-and-load-time resources, and the engine and host facts the sub-HOWTO states.

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/loading-and-load-time/test_loading.py
"""
import importlib.util
import re
import struct
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))

import load_seek_replay as R  # noqa: E402
import load_timeline as T  # noqa: E402
import loading_art as A  # noqa: E402

S = R.S
FIX = HERE / 'fixtures'
JAVA = ROOT / 'android/screensaver/src/main/java/org/worldfoundry/screensaver'
YULE_ART = ROOT / 'docs/plans/2026-12-02-icelandic-cuckoo-village/loading-1280x720.png'


# ---------------------------------------------------------------- load_timeline

# (fixture, expected stage seconds), read by hand from the logcats and matching the cast1 tables
# the sub-HOWTO quotes.
EXPECTED = {
    'pack-deflated-yule-J-2e6d445b270c': {
        'audio ready → UI_FONT': 0.988, 'loading: start → leveldata': 0.002, 'leveldata → assets=0/N': 11.417,
        'assets=0/N → assets=N/N': 0.052, 'assets=N/N → presented': 0.305, 'loading: start → presented': 11.776,
        'host start → presented': 13.815},
    'probe-deflated-yule-J-48127a9549cf': {
        'audio ready → UI_FONT': 0.068, 'loading: start → assets=0/N': 0.165, 'loading: start → presented': 0.585,
        'host start → presented': 0.865},
    'pack-deflated-gompa-J-80cb83f4a1ae': {
        'audio ready → UI_FONT': 1.036, 'loading: start → leveldata': 0.960, 'leveldata → assets=0/N': 9.671,
        'assets=0/N → assets=N/N': 0.611, 'assets=N/N → presented': 1.413},
    'pack-stored-yule-J-fd941f3635d4': {
        'audio ready → UI_FONT': 0.020, 'loading: start → assets=0/N': 0.016, 'loading: start → presented': 0.433,
        'host start → presented': 0.544},
    'pack-stored-gompa-J-6826abaaf39a': {
        'loading: start → assets=0/N': 0.518, 'loading: start → presented': 2.189, 'host start → presented': 2.284},
    # a build that reports six stages (since 2026-12-14); its diagnostic's table gives 234 ms and 902 ms
    'pack-staged-yule-J-e3d10ce6a590': {
        'loading: start → assets=0/N': 0.008, 'assets=0/N → assets=N/N': 0.226, 'loading: start → presented': 0.902,
        'host start → presented': 1.247},
}


@pytest.mark.parametrize('name', sorted(EXPECTED))
def test_timeline_reproduces_recorded_launches(name):
    path, = FIX.glob(f'{name}.logcat.txt')
    got = dict(T.stages(T.timeline(path.read_text())))
    for label, seconds in EXPECTED[name].items():
        assert got[label] == pytest.approx(seconds, abs=0.0015), label


def test_timeline_counts_and_overlay_rate():
    found = T.timeline((FIX / 'pack-deflated-yule-J-2e6d445b270c.logcat.txt').read_text())
    assert (found['level'], found['assets']) == (18, 7)
    assert found['draw-fps'] == pytest.approx(15.31, abs=0.01)
    staged = T.timeline((FIX / 'pack-staged-yule-J-e3d10ce6a590.logcat.txt').read_text())
    assert (staged['level'], staged['assets']) == (18, 10)                  # not the 0 of 1 written before the read


def test_timeline_tolerates_missing_markers():
    text = '12-11 10:00:00.000  1  2 I wf_dream: loading: start level=3 generation=1\n' \
           '12-11 10:00:00.500  1  2 I wf_dream: loading: progress generation=1 assets=0/0\n' \
           '12-11 10:00:01.000  1  2 I wf_dream: loading: presented generation=1\n'
    got = dict(T.stages(T.timeline(text)))
    assert got['loading: start → presented'] == pytest.approx(1.0)
    assert got['loading: start → assets=0/N'] is None      # 0/0 is not the counted phase


def test_timeline_table_renders():
    table = T.table(sorted(FIX.glob('*.logcat.txt')))
    assert table.count('\n') == len(T.STAGES) + 3


# ---------------------------------------------------------------- load_seek_replay on a made-up bundle

def toc(entries, base):
    """A one-sector TOC: (tag, absolute offset, size) relative to base."""
    mem = bytearray(S)
    struct.pack_into('<I', mem, 12, 12 * len(entries))
    for i, (tag, off, size) in enumerate(entries):
        struct.pack_into('<4sii', mem, 16 + 12 * i, tag, off - base, size)
    return bytes(mem)


def pad(b):
    return b + bytes(-len(b) % S)


def level_bytes(base, assets, asset_size):
    """Level at absolute offset base: a lead sector, RAM, TOC, ASMP, LVL, PERM of `assets` assets."""
    perm = b''.join(struct.pack('<4sII', b'TEST', asset_size + 4, 0x02000000 + i) + bytes(asset_size) for i in range(assets))
    perm = b'PERM' + struct.pack('<I', len(perm)) + perm
    ram = bytearray(S)
    struct.pack_into('<I', ram, 4, 40)
    asmp = bytearray(S)
    struct.pack_into('<I', asmp, 4, 16)
    t0 = base + 2 * S
    body = pad(bytes(S)) + bytes(ram)
    body += toc([(b'ASMP', t0 + S, 16), (b'LVL ', t0 + 2 * S, 100), (b'PERM', t0 + 3 * S, len(perm))], t0)
    body += bytes(asmp) + pad(b'L' * 100) + pad(perm)
    return body


def game(contents, filler=0):
    """A GAME bundle of the given levels: TOC, shell, `filler` bytes of other content, the levels, then UIFT."""
    shell = pad(b'shell')
    entries, pos = [(b'SHEL', S, 5)], S + len(shell) + filler
    for lv in contents:
        entries.append((b'L4\0\0', pos, len(lv) - 1))
        pos += len(lv)
    return b''.join([toc(entries + [(b'UIFT', pos, 10)], 0), shell, bytes(filler), *contents, pad(b'U' * 10)])


def bundle(levels, assets=7, asset_size=3000, filler=0):
    """A GAME bundle of `levels` identical made-up levels."""
    return game([level_bytes(0, assets, asset_size)] * levels, filler)


def test_replay_finds_levels():
    data = bundle(3)
    assert R.level_count(data) == [0, 1, 2]
    assert R.replay(data, 1)['assets'] == 7


def test_current_reader_reads_perm_once_and_never_seeks_back():
    data = bundle(2, filler=40 * S)
    p = R.price(data, 1, 'a2', rate=1e6, read_rate=1e6)
    assert p['precount_rewinds'] == 0 and p['rewinds'] == 0
    assert p['stored_precount'] == pytest.approx(p['perm_bytes'] / 1e6)


def test_old_reader_rewinds_at_least_once_per_asset():
    # how many of the up-to-two seeks per asset go backwards depends on where the assets fall in sectors
    for n in (4, 7, 8):
        p = R.price(bundle(1, assets=n), 0, '5d2c651b9')
        assert n <= p['precount_rewinds'] <= 2 * n + 2, (n, p['precount_rewinds'])


def test_deflated_cost_is_offset_times_rewinds_for_the_old_reader_only():
    rate = 1e6
    front = bundle(1, filler=0)
    back = bundle(1, filler=1000 * S)        # the same level, about 2 MB further into the bundle
    old_f, old_b = (R.price(d, 0, '5d2c651b9', rate) for d in (front, back))
    extra = (old_b['level_offset'] - old_f['level_offset']) / rate
    assert old_b['deflated_precount'] - old_f['deflated_precount'] == pytest.approx(old_f['precount_rewinds'] * extra, rel=0.01)
    new_f, new_b = (R.price(d, 0, 'a2', rate) for d in (front, back))
    assert new_b['deflated_precount'] == pytest.approx(new_f['deflated_precount'])
    # the seek to the level and the UI font read still grow with the bytes in front, and the bundle
    assert new_b['seek'] - new_f['seek'] == pytest.approx(extra)
    assert new_b['font'] - new_f['font'] == pytest.approx(1000 * S / rate)


def test_sweep_prints_a_row_per_level(tmp_path, capsys):
    path = tmp_path / 'cd.iff'
    path.write_bytes(bundle(3))
    R.sweep([f'test={path}'], 77.5e6, 100e6, 2.0)
    rows = [line for line in capsys.readouterr().out.splitlines() if line.startswith('| test ')]
    assert len(rows) == 3


# ---------------------------------------------------------------- the copy matches the plan's script

ORIGINAL = ROOT / 'docs/plans/2026-12-02-icelandic-cuckoo-village/load_seek_replay.py'


@pytest.fixture(scope='module')
def clocks():
    """The committed clocks in one bundle, in the menu's order. The pack itself, wflevels/clocks-cd.iff, is a local file
    that a clean checkout does not have (since 2026-12-15), so this packs the levels it is made from."""
    menu = (ROOT / 'wflevels/clocks-menu.manifest').read_text().splitlines()
    return game([pad((ROOT / 'wflevels' / line.split()[1]).read_bytes()) for line in menu if line.startswith('level ')])


@pytest.mark.parametrize('engine', ['5d2c651b9', 'a2'])
def test_copy_replays_the_committed_clocks_like_the_original(engine, clocks):
    spec = importlib.util.spec_from_file_location('original_replay', ORIGINAL)
    orig = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(orig)
    levels = R.level_count(clocks)
    assert levels == orig.level_count(clocks) and len(levels) >= 10
    for lv in levels:
        assert R.replay(clocks, lv, engine) == orig.replay(clocks, lv, engine)


def test_current_reader_never_seeks_back_in_any_clocks_level(clocks):
    for lv in R.level_count(clocks):
        priced = R.price(clocks, lv)
        assert priced['precount_rewinds'] == 0 and priced['assets'] > 0, lv


# ---------------------------------------------------------------- loading art

def test_png_checks(tmp_path):
    data = YULE_ART.read_bytes()
    assert A.png_size(data) == (1280, 720)
    assert A.png_decodes(data)
    assert not A.png_decodes(data[:len(data) // 2] + data[-12:])
    assert A.art_problems(YULE_ART) == []
    assert A.rgb565_bytes(1280, 720) == 1_843_200
    short = tmp_path / 'short.png'
    short.write_bytes(data[:5000])
    assert A.art_problems(short)


def test_layout_matches_the_view():
    g = A.layout(1920, 1080, (1280, 720))
    assert g['unit'] == pytest.approx(2.4)
    assert g['panel_top'] == pytest.approx(1080 - 360)
    assert g['cord_y'] == pytest.approx(1080 - 56 * 2.4)
    assert g['title_px'] == pytest.approx(50.4)
    # art narrower than the screen: unit follows the fitted width, not the screen
    assert A.layout(1920, 1080, (1000, 1000))['unit'] == pytest.approx(1080 / 800)


@pytest.mark.skipif(not Path(A.BOLD).exists(), reason='needs DejaVu fonts')
def test_title_contrast_on_yule_lads_cove():
    from PIL import Image
    med, p5, lo = A.title_contrast(Image.open(YULE_ART), "Yule Lads' Cove")
    assert med == pytest.approx(7.0, abs=0.3)
    assert p5 == pytest.approx(4.8, abs=0.3)
    assert lo < 3


@pytest.mark.skipif(not (ROOT / 'docs/plans/2026-12-02-icelandic-cuckoo-village/build_loading_mock.py').exists(),
                    reason='needs the plan mock')
def test_background_matches_the_plan_mock():
    import numpy as np
    from PIL import Image
    spec = importlib.util.spec_from_file_location('plan_mock', ROOT / 'docs/plans/2026-12-02-icelandic-cuckoo-village/build_loading_mock.py')
    mock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mock)
    theirs, _ = mock.background(1920, 1080)
    ours, _ = A.background(Image.open(YULE_ART), 1920, 1080)
    assert np.array_equal(np.asarray(theirs), np.asarray(ours))


# ---------------------------------------------------------------- what the sub-HOWTO says about the code

def test_host_facts():
    view = (JAVA / 'GompaLoadingView.java').read_text()
    assert 'Bitmap.Config.RGB_565' in view
    assert 'imageWidth / 800f' in view
    assert 'imageRect.bottom - 150 * unit' in view
    assert 'postDelayed(this, 67)' in view
    assert '"loading/" + levelId' in view
    assert 'name + context.getString(R.string.loading_art_suffix)' in view
    clocks = ROOT / 'android/screensaver/src/clocks/res/values/loading.xml'
    assert '>.jpg</string>' in clocks.read_text()
    assert 'artwork drawn uptime-ms=' in view and 'completed indicator drawn; draws=' in view
    ind = (JAVA / 'LoadingIndicator.java').read_text()
    assert 'enum Style { BAR, PRAYER_FLAGS, LAVA_HALO }' in ind
    assert 'return style == null ? Style.LAVA_HALO : style;' in ind
    prog = (JAVA / 'LoadingProgress.java').read_text()
    assert 'filled = Math.max(filled, Math.min(.99f,' in prog    # never moves backwards; the last 1 % waits for the first frame
    assert 'nextStage < stage) return filled;' in prog           # nor does a late report of an earlier stage


def test_build_and_engine_facts():
    gradle = (ROOT / 'android/screensaver/build.gradle.kts').read_text()
    assert 'noCompress += ".iff"' in gradle
    assert 'val clocksLoadingArt = listOf(' in gradle
    assert 'noCompress += ".iff"' in (ROOT / 'android/app/build.gradle.kts').read_text()
    host = (ROOT / 'android/screensaver/src/main/cpp/dream_host.cc').read_text()
    for line in ('loading: start level=%d generation=%llu', 'loading: progress generation=%llu stage=%d done=%llu total=%llu',
                 'loading: presented generation=%llu', '"start level %d"'):
        assert line in host
    perm = (ROOT / 'wfsource/source/asset/permread.hp').read_text()
    assert 'inline bool ReadPermanentAssets' in perm and 'file.SeekRandom(offset);' in perm
    assert 'PermanentAssets = 1' in (ROOT / 'wfsource/source/game/loading_events.h').read_text()   # load_timeline's stage=1
    assert '_hasSeeked' not in (ROOT / 'wfsource/source/hal/dfhd.cc').read_text()
    mac = (ROOT / 'wfsource/source/hal/macos/window_macos.mm').read_text()
    assert 'WF_LOADING_TEST_HOLD_MS' in mac and 'holdMs <= 5000' in mac
    assert 'WF_LOADING_TEST_HOLD_MS' not in host
