"""Regression guard for the one-app-per-game Android split: smb, snowgoons and qbert (beside aquarium and condo).

Plan: docs/plans/2026-10-01-split-cd-iff-one-app-per-game.md (the pattern is tests/test_condo_android.py).
Static only (no device, no display):

  * each game's committed cd.iff (task build-cd-iff-<game>) is shell.fth + today's standalone levels, in TOC order, byte for byte.
  * the audit: the only writes to LEVEL_TO_RUN (mailbox 5000) are SMB's flag/axe ActBoxes (1, 2, 3, 0), every target is a
    level inside the same bundle, and snowgoons and Q*bert write none, so no bundle can jump to a missing or foreign level.
  * the desktop's multi-level wfsource/source/game/cd.iff is still exactly what task build-cd-iff packs.

    python3 -m pytest tests/test_game_apps_android.py -v
"""

from __future__ import annotations

import re
import struct

import pytest
import yaml

from test_aquarium_android import REPO, SECTOR, SHELL, read_game_toc

LEVELS = REPO / "wflevels"
# game -> (bundle, standalone levels in TOC order)
GAMES = {
    "smb": ("smb-cd.iff", ["smb_w1_1", "smb_w1_2", "smb_w1_3", "smb_w1_4"]),
    "snowgoons": ("snowgoons-cd.iff", ["snowgoons"]),
    "qbert": ("qbert-cd.iff", ["qbert_practice"]),
}
LEVEL_TO_RUN = 5000                     # wfsource/source/mailbox/mailbox.inc: MAILBOXENTRY( LEVEL_TO_RUN, 5000 )
# The audit (plan § The audit): level -> the LEVEL_TO_RUN values its ActBoxes write.
WRITES = {"smb_w1_1": [1], "smb_w1_2": [2], "smb_w1_3": [3], "smb_w1_4": [0], "snowgoons": [], "qbert_practice": []}


def standalone(level):
    return LEVELS / f"{level}-standalone.iff"


UI_FONT = REPO / "wfsource" / "source" / "game" / "ui-font.wfga"


def check_ui_font_last(data, toc, after):
    """cdpack packs the UI font last, as a UIFT chunk (2258fce5c, docs/plans/2026-10-17-settings-editor-font.md)."""
    tag, off, size = toc[-1]
    font = UI_FONT.read_bytes()
    assert (tag, off) == (b"UIFT", after)
    assert data[off:off + size] == b"UIFT" + len(font).to_bytes(4, "little") + font
    return off + -(-size // SECTOR) * SECTOR


@pytest.mark.parametrize("game", GAMES)
def test_bundle_is_shell_plus_the_current_levels(game):
    name, levels = GAMES[game]
    data = (LEVELS / name).read_bytes()
    toc = read_game_toc(data)
    bodies = [standalone(lv).read_bytes() for lv in levels]
    assert [t[0] for t in toc] == [b"SHEL"] + [b[:4] for b in bodies] + [b"UIFT"], toc
    _, shel_off, shel_len = toc[0]
    assert (shel_off, shel_len) == (SECTOR, len(SHELL.read_bytes()))
    assert data[shel_off + 8:shel_off + 8 + shel_len] == SHELL.read_bytes()
    off = 2 * SECTOR
    for (_, lv_off, lv_len), body, lv in zip(toc[1:], bodies, levels):
        assert (lv_off, lv_len) == (off, len(body)), lv
        assert data[lv_off:lv_off + lv_len] == body, f"wflevels/{name} is stale against {lv}: task build-cd-iff-{game}"
        off += -(-lv_len // SECTOR) * SECTOR
    assert len(data) == check_ui_font_last(data, toc, off)


def test_bundle_tasks():
    tasks = yaml.safe_load((REPO / "Taskfile.yml").read_text())["tasks"]
    for game, (name, levels) in GAMES.items():
        cmds = str(tasks[f"build-cd-iff-{game}"]["cmds"])
        packed = re.findall(r"wflevels/(\S+)-standalone\.iff", cmds)
        assert packed == levels, (game, packed)
        assert f'default "wflevels/{name}"' in str(tasks[f"build-cd-iff-{game}"]["vars"])


# ---- the audit: who writes the level index ------------------------------------------------------------------

def _level_to_run_writes(body: bytes) -> list[int]:
    """Values written to LEVEL_TO_RUN by ActBoxes in a shipped level: an aligned int32 5000 (wf_MailBox) followed by the value
    (wf_MailBoxValue), as wflevels/smb_common.py lays the flag ActBox out."""
    return [struct.unpack_from("<i", body, m.start() + 4)[0]
            for m in re.finditer(re.escape(struct.pack("<i", LEVEL_TO_RUN)), body) if m.start() % 4 == 0]


@pytest.mark.parametrize("level", WRITES)
def test_audit_level_to_run_writes(level):
    body = standalone(level).read_bytes()
    assert _level_to_run_writes(body) == WRITES[level], level
    # No script names the mailbox (the one "5000" in the SMB player script is the flag-height score bonus).
    assert b"LEVEL_TO_RUN" not in body
    assert not re.search(rb"5000\s+write-mailbox|write-mailbox\s+5000", body)
    assert not re.search(rb"\b60\d\d\s+write-mailbox", body), "a level writing a persistent user mailbox (6000 is the shell's)"


def test_audit_lev_sources_agree():
    """The .lev sources say the same as the binaries: one ActBox with MailBox 5000 per SMB level."""
    for level, values in WRITES.items():
        if not level.startswith("smb_"):
            continue
        lev = (LEVELS / level / f"{level}.lev").read_text(errors="replace")
        found = [int(v) for v in re.findall(
            r"'NAME' \"MailBox\" \} \{ 'DATA' 5000l \}.*?'NAME' \"MailBoxValue\" \} \{ 'DATA' (-?\d+)l", lev, re.S)]
        assert found == values, (level, found)


@pytest.mark.parametrize("game", GAMES)
def test_audit_every_target_is_inside_its_bundle(game):
    _, levels = GAMES[game]
    for level in levels:
        for target in WRITES[level]:
            assert 0 <= target < len(levels), f"{level} jumps to TOC {target}, outside the {game} bundle"
    # shell.fth boots TOC 0 on the first pass and never again; each bundle's level 0 is the game's first level.
    assert re.search(r"\b0 INDEXOF_LEVEL_TO_RUN write-mailbox\b", SHELL.read_text())


def test_desktop_cd_iff_unchanged():
    """The desktop bundle is out of scope: its first seven levels are still the original seven, in the original order.

    Since 7203249cd its levels are wflevels/main-cd.manifest's (append-only; the baseline was appended as level 7) and
    tests/test_main_cd_manifest.py checks the whole bundle against it; here, only that the games' indices hold."""
    import sys
    sys.path.insert(0, str(REPO / "scripts"))
    import cd_manifest
    data = (REPO / "wfsource" / "source" / "game" / "cd.iff").read_bytes()
    toc = read_game_toc(data)
    order = ["smb_w1_1", "smb_w1_2", "smb_w1_3", "smb_w1_4", "snowgoons", "qbert_practice", "marble-madness-3d-astra"]
    assert [lv.path.name for lv in cd_manifest.load()][:len(order)] == [standalone(lv).name for lv in order]
    for (_, off, size), level in zip(toc[1:], order):
        assert data[off:off + size] == standalone(level).read_bytes(), level


# ---- the apps ----------------------------------------------------------------------------------------------------

from test_aquarium_android import APP, DENSITIES, GRADLE, SRC  # noqa: E402

# flavor -> (applicationId suffix or None for the original id, label, the assets it ships)
FLAVORS = {
    "snowgoons": (None, "Snowgoons", ["cd.iff", "florestan-subset.sf2", "level0.mid"]),
    "smb": (".smb", "WF SMB", ["cd.iff"]),                 # the label is a placeholder (the plan's Decisions)
    "qbert": (".qbert", "WF Q*bert", ["cd.iff"]),          # placeholder too
}
# What each app ships, where it differs from GAMES' plain bundle: the smb app ships the world-select bundle
# (task build-cd-iff-smb-menu: the same four levels at the same TOC offsets, shell-menu.fth, a MENU chunk;
# docs/plans/2026-10-01-level-menu-selector.md, Phase D).
SHIPS = {"smb": "smb-menu-cd.iff"}


def shipped(flavor):
    return LEVELS / SHIPS.get(flavor, GAMES[flavor][0])


@pytest.mark.parametrize("flavor", FLAVORS)
def test_flavor_boots_its_own_game(flavor):
    """assets/cd.iff is a symlink to this game's bundle, so TOC level 0 (what shell.fth boots, or the first menu entry) is the
    game's first level, and every level sits where the plain bundle has it (the LEVEL_TO_RUN chain, the audit above)."""
    link = SRC / flavor / "assets" / "cd.iff"
    assert link.is_symlink() and link.resolve() == shipped(flavor).resolve()
    data = link.read_bytes()
    toc, plain = read_game_toc(data), read_game_toc((LEVELS / GAMES[flavor][0]).read_bytes())
    first = standalone(GAMES[flavor][1][0]).read_bytes()
    assert data[toc[1][1]:toc[1][1] + toc[1][2]] == first
    assert toc[1:1 + len(GAMES[flavor][1])] == plain[1:-1], "the levels keep the plain bundle's TOC entries (UIFT last)"
    assert sorted(p.name for p in (SRC / flavor / "assets").iterdir()) == FLAVORS[flavor][2]


@pytest.mark.parametrize("flavor", FLAVORS)
def test_flavor_id_and_no_permission(flavor):
    g = GRADLE.read_text()
    block = re.search(rf'create\("{flavor}"\) \{{(.*?)\n        \}}', g, re.S)
    assert block, flavor
    body = re.sub(r"//.*", "", block.group(1))
    suffix = FLAVORS[flavor][0]
    if suffix is None:
        assert "applicationId" not in body, "snowgoons keeps org.worldfoundry.wf_game (installs upgrade in place)"
    else:
        assert f'applicationIdSuffix = "{suffix}"' in body
    assert "externalNativeBuild" not in body
    # No phone controller and no permission: only aquarium and condo have a flavor manifest (tests/test_phone_controller_android.py).
    assert not (SRC / flavor / "AndroidManifest.xml").exists()


def test_flavor_list_is_complete():
    """Every game in GAMES is an app, and FLAVORS describes exactly those (aquarium and condo have their own tests)."""
    assert set(FLAVORS) == set(GAMES) & set(FLAVORS)
    names = set(re.findall(r'create\("(\w+)"\)', GRADLE.read_text()))
    assert set(FLAVORS) <= names, names


@pytest.mark.parametrize("flavor", [f for f in FLAVORS if f != "snowgoons"])
def test_new_flavor_art_and_label(flavor):
    """Launcher icons and TV banner override main's with the same names and sizes; the label is the flavor's own."""
    from PIL import Image
    main, res = SRC / "main" / "res", SRC / flavor / "res"
    assert Image.open(res / "drawable" / "tv_banner.png").size == Image.open(main / "drawable" / "tv_banner.png").size
    for d in DENSITIES:
        for name in ("ic_launcher.png", "ic_launcher_round.png", "ic_launcher_foreground.png"):
            assert Image.open(res / f"mipmap-{d}" / name).size == Image.open(main / f"mipmap-{d}" / name).size, (d, name)
    strings = (res / "values" / "strings.xml").read_text()
    assert re.search(rf'name="app_name">{re.escape(FLAVORS[flavor][1])}<', strings)
    assert 'name="log_viewer_label"' in strings
    assert 'name="ic_launcher_background"' in (res / "values" / "colors.xml").read_text()
    # The art is a real engine frame committed in art-src (scripts/gen-android-icons.py), not drawn.
    gen = (REPO / "scripts" / "gen-android-icons.py").read_text()
    art = re.search(rf'"{flavor}": dict\(icon=ART / "([^"]+)"', gen).group(1)
    assert (APP / "art-src" / art).exists(), art


@pytest.mark.parametrize("flavor", FLAVORS)
def test_built_release_apk(flavor):
    import zipfile
    p = APP / "build" / "outputs" / "apk" / flavor / "release" / f"worldfoundry-{flavor}-release.apk"
    if not p.exists():
        pytest.skip(f"{p.relative_to(REPO)} not built (scripts/android-gradle.sh :app:assemble{flavor.title()}Release)")
    from build_freshness import stale_reason
    stale = stale_reason(p, [shipped(flavor), *(SRC / flavor / "assets").iterdir()],
                         f"scripts/android-gradle.sh :app:assemble{flavor.title()}Release")
    if stale:
        pytest.skip(stale)
    with zipfile.ZipFile(p) as z:
        names = set(z.namelist())
        assert z.read("assets/cd.iff") == shipped(flavor).read_bytes()
        assert {"lib/arm64-v8a/libwf_game.so", "lib/armeabi-v7a/libwf_game.so"} <= names
        # every flavor also ships main's assets (runtime-property-ui.json since d77eb1c76)
        main = {f"assets/{a.name}" for a in (SRC / "main" / "assets").iterdir()}
        assert {n for n in names if n.startswith("assets/")} == {f"assets/{a}" for a in FLAVORS[flavor][2]} | main


# ---- CI, tasks and the device script know every flavor ------------------------------------------------------------

def test_ci_publishes_every_flavor():
    """codemagic.yaml builds :app:assembleDebug (every flavor) and publishes apk/*/debug/*.apk; nothing filters a flavor out."""
    text = (REPO / "codemagic.yaml").read_text()
    wf = yaml.safe_load(text)["workflows"]["android-apk-debug"]
    assert "android/app/build/outputs/apk/*/debug/*.apk" in wf["artifacts"]
    builds = [s["script"] for s in wf["scripts"] if "gradlew" in s.get("script", "")]
    assert builds and all(re.search(r"gradlew :app:assembleDebug\b", s) for s in builds), builds
    assert not re.search(r"assemble(Snowgoons|Aquarium|Condo|Smb|Qbert)", text), "a per-flavor build would skip the others"
    g = GRADLE.read_text()
    assert "variantFilter" not in g and "beforeVariants" not in g and "ignore = true" not in g
    for flavor in FLAVORS:
        assert f'create("{flavor}")' in g


def test_tasks_list_every_app():
    tasks = yaml.safe_load((REPO / "Taskfile.yml").read_text())["tasks"]
    for name in ("install-apk", "build-apk", "build-apk-debug"):
        text = str(tasks[name])
        for flavor in FLAVORS:
            assert flavor in text, (name, flavor)


def test_device_script_knows_every_app():
    import subprocess
    script = REPO / "scripts" / "android-device-run.sh"
    body = script.read_text()
    assert "smb)       PKG=org.worldfoundry.wf_game.smb ;;" in body
    assert "qbert)     PKG=org.worldfoundry.wf_game.qbert ;;" in body
    assert "snowgoons) PKG=org.worldfoundry.wf_game ;;" in body
    h = subprocess.run(["bash", str(script), "-h"], capture_output=True, text=True, timeout=30)
    assert h.returncode == 0 and "snowgoons (default), condo, smb or qbert" in h.stdout
    # An unknown --app fails before adb is touched; a known one gets past the app check (it then needs adb or a device).
    bad = subprocess.run(["bash", str(script), "--app", "marble"], capture_output=True, text=True, timeout=30)
    assert bad.returncode == 2 and "smb or qbert" in bad.stderr
    for app in ("smb", "qbert"):
        r = subprocess.run(["bash", str(script), "--app", app, "--apk", "/nonexistent.apk"], capture_output=True, text=True,
                           timeout=60, env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "ADB": "/nonexistent/adb"})
        assert "--app must be" not in r.stderr, (app, r.stderr)


def test_snowgoons_banner_is_a_level_screenshot():
    """The user (2026-10-01): the snowgoons banner is a screenshot from the snowgoons level, regenerated from a committed frame."""
    from PIL import Image
    gen = (REPO / "scripts" / "gen-android-icons.py").read_text()
    src = re.search(r'"snowgoons": dict\(icon=ART / "([^"]+)".*?banner=ART / "([^"]+)"', gen, re.S)
    assert src.group(1) == "snowgoons-snowman-1920x1080.png", "the icon stays the snowman"
    assert src.group(2) == "snowgoons-level-chromecast-1920x1080.png"
    assert Image.open(APP / "art-src" / src.group(2)).size == (1920, 1080)
    main = SRC / "main" / "res" / "drawable" / "tv_banner.png"
    assert Image.open(SRC / "snowgoons" / "res" / "drawable" / "tv_banner.png").size == Image.open(main).size


def test_every_label():
    """The user (2026-10-01): the snowgoons app is called "Snowgoons" (its id stays org.worldfoundry.wf_game); the others keep theirs."""
    expected = {"snowgoons": "Snowgoons", "smb": "WF SMB", "qbert": "WF Q*bert", "condo": "WF Condo"}
    for flavor, label in expected.items():
        strings = (SRC / flavor / "res" / "values" / "strings.xml").read_text()
        assert re.search(rf'name="app_name">{re.escape(label)}<', strings), flavor
    assert re.search(r'name="app_name">World Foundry<', (SRC / "main" / "res" / "values" / "strings.xml").read_text())


def test_snowgoons_launcher_icons_are_its_own():
    """Every density and both forms override main's old World Foundry mark, so no launcher icon falls back to it."""
    from PIL import Image
    main, sg = SRC / "main" / "res", SRC / "snowgoons" / "res"
    for d in DENSITIES:
        for name in ("ic_launcher.png", "ic_launcher_round.png", "ic_launcher_foreground.png"):
            ours, theirs = sg / f"mipmap-{d}" / name, main / f"mipmap-{d}" / name
            assert ours.exists(), ours
            assert ours.read_bytes() != theirs.read_bytes(), ours
            assert Image.open(ours).size == Image.open(theirs).size, ours
    # The adaptive icon XML in main points at @mipmap/ic_launcher_foreground, which the flavor overrides above.
    assert "@mipmap/ic_launcher_foreground" in (main / "mipmap-anydpi-v26" / "ic_launcher.xml").read_text()
