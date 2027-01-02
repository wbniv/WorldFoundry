"""The live settings of the seven Aquarium tanks that had only the generic LevelSettings.

Plan: docs/plans/2026-12-11-aquarium-tank-settings.md. Each tank's generator calls, in order:

    holder = tank_settings.place(bpy, REPO, 'aquarium_betta', location)   # replaces LevelSettings
    ... indices computed, scripts assembled as before ...
    tank_settings.apply(REPO, 'aquarium_betta', holder_index, player, director)

`apply` rewrites the two assembled scripts in place:

- **Speed** (Slow, Normal, Fast = 0.5, 1, 2): the Director polls the holder every frame with
  property@ and writes the factor to SPEED_CELL; the tank's one time word (fish-dt, tk-dt@, sh-dt@)
  is multiplied by it, and so is every velocity the Player writes to X/Y/ZSPEED (a read back is
  divided). That is an exact time warp of what the scripts drive. At Normal the factor is exactly 1,
  so every value the scripts compute is unchanged. The stall checks (`INDEXOF_DELTA_TIME … .2 >`)
  stay on real time on purpose.
- **Population** (Tiger Barbs, Blue Shrimp): see the per-tank rewrites below.

Every rewrite asserts how many sites it changes, so an edited Forth source stops the build instead
of silently losing a site. The shared Forth files are not edited: Jellyfish, Planted Tank, Sea
Stars and the reefs load them too, and their levels must not change.
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess

# The level-global cell (GLOBAL_USER_MAX is 1900) that carries the speed factor from the Director
# to the Player. No tank uses it: tests/test_aquarium_tank_settings.py checks every level.
SPEED_CELL = 1890
# The Population the Director read this frame (Tiger Barbs, Blue Shrimp), so the loops that test it
# make no property@ call of their own.
POPULATION_CELL = 1891
SPEED_FACTORS = (0.5, 1, 2)               # Slow, Normal, Fast: the ratios Sea Stars uses

TANKS = {
    # id: (holder type, the time word's definition, population (max, default) or None)
    'aquarium': ('ClownfishSettings', ': fish-dt INDEXOF_DELTA_TIME read-mailbox ;', None),
    'aquarium_blue_shrimp': ('BlueShrimpSettings',
                             ': sh-dt@ INDEXOF_DELTA_TIME sh@ dup .2 > if drop 0 else 0 max .05 min then ;', 23),
    'aquarium_betta': ('BettaSettings',
                       ': tk-dt@ INDEXOF_DELTA_TIME tk@ dup .2 > if drop 0 else 0 max .05 min then ;', None),
    'tm30_betta': ('BettaSettings',
                   ': tk-dt@ INDEXOF_DELTA_TIME tk@ dup .2 > if drop 0 else 0 max .05 min then ;', None),
    'aquarium_lionfish': ('LionfishSettings',
                          ': tk-dt@ INDEXOF_DELTA_TIME tk@ dup .2 > if drop 0 else 0 max .05 min then ;', None),
    'aquarium_arowana': ('ArowanaSettings', ': fish-dt INDEXOF_DELTA_TIME read-mailbox .05 min ;', None),
    'aquarium_tiger_barbs': ('TigerBarbsSettings', ': fish-dt INDEXOF_DELTA_TIME read-mailbox ;', 49),
    'aquarium_discus': ('DiscusSettings', ': fish-dt INDEXOF_DELTA_TIME read-mailbox ;', None),
}

# Blue Shrimp: one flag cell per resident, 0 = shown (the default, so a level at full population
# writes nothing), 1 = parked. Residents use 600-693, 800-1213, 1400-1472.
SHRIMP_PARKED = 1500
# Tiger Barbs: the same flags, for fish k = 1..49 at TB_PARKED + k. The 50-fish school uses
# 800-1728 (tiger_barb.mailbox_ranges).
TB_PARKED = 1740


def type_name(tank: str) -> str:
    return TANKS[tank][0]


def oad_path(repo: Path, tank: str) -> Path:
    return Path(repo) / 'wfsource/source/oas' / (type_name(tank).lower() + '.oad')


def place(bpy, repo, tank: str, location=None):
    """The tank's settings holder: an empty with the type's schema, no model, no mass (recipe step 6).
    It replaces the generic LevelSettings at the same point of the generator, so no actor index moves."""
    name = type_name(tank)
    holder = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(holder)
    holder['wf_schema_path'] = str(oad_path(repo, tank))
    holder['wf_Model Type'] = 'None'
    holder['wf_Mobility'] = 'Anchored'
    holder['wf_Mass'] = 0.0
    holder['wf_Show framerate'] = 1
    holder['wf_original_bbox'] = (-.1, -.1, -.1, .1, .1, .1)
    holder['wf_had_authored_bbox'] = True
    if location is not None:
        holder.location = location
    return holder


def fields(repo, tank: str) -> dict:
    """{field key: index} from the catalog tool (recipe step 7: never written by hand)."""
    out = subprocess.check_output([str(Path(repo) / 'wftools/wf_attr_edit/target/release/catalog'),
                                   str(oad_path(repo, tank))], text=True)
    return {f['key']: f['index'] for f in json.loads(out)['fields'] if f['width']}


# Tanks whose authored motion touches the engine's speed cap at Normal, so doubling the cap would change
# them at the default. Tiger Barbs: its player's dart reaches the scaled cap (3.6 m/s) and the engine clips
# it; with the cap doubled the trace drifts by 29 um after the dart (desktop capture, 2026-12-11), with the
# old cap it is identical to HEAD. So its cap stays, and at Fast a dart is clipped to that cap.
KEEP_CAPS = {'aquarium_tiger_barbs'}


def raise_speed_caps(player, tank: str) -> None:
    """The engine clips a body's speed at Max Air/Ground Speed; Fast doubles every velocity the
    script writes, so the caps double too, except where the authored motion already reaches the cap
    (KEEP_CAPS). Checked per tank by the plan's before/after desktop captures at the defaults."""
    if tank in KEEP_CAPS:
        return
    for key in ('wf_Max Air Speed', 'wf_Max Ground Speed'):
        assert key in player, f'{player.name}: {key} not set before tank_settings.raise_speed_caps'
        player[key] = float(player[key]) * 2


def _replace(script: str, old: str, new: str, count: int, what: str) -> str:
    found = script.count(old)
    assert found == count, f'tank_settings: {what}: expected {count} of {old!r}, found {found}'
    return script.replace(old, new)


def speed_words(owner: int, field: int) -> tuple[str, str]:
    """(words both scripts need, the Director's poll). property@ is ( actor field -- value valid )."""
    common = (f'\\ Speed: docs/plans/2026-12-11-aquarium-tank-settings.md\n'
              f': ts-speedf {SPEED_CELL} read-mailbox dup 0 = if drop 1 then ;\n')
    poll = (f': ts-speed@ {owner} {field} property@ if else drop 1 then ;\n'
            f': ts-speed-poll ts-speed@ dup 0 = if drop .5 else 2 = if 2 else 1 then then {SPEED_CELL} write-mailbox ;\n')
    return common, poll


def scale_time_and_velocity(script: str, tank: str, *, director: bool) -> str:
    """The Speed rewrites, on one assembled script."""
    dt = TANKS[tank][1]
    script = _replace(script, dt, dt[:-1] + 'ts-speedf * ;', 1, 'time word')
    # Velocity at the engine boundary: multiplied on the way out, divided on the way back.
    for axis in 'XYZ':
        for store in ('write-mailbox', 'tk!', 'sh!'):
            old = f'INDEXOF_{axis}SPEED {store}'
            if old in script:
                script = script.replace(old, f'ts-speedf * {old}')
        script = script.replace(f'INDEXOF_{axis}SPEED read-mailbox', f'INDEXOF_{axis}SPEED read-mailbox ts-speedf /')
    # aq-no-kick ( mailbox cell -- ): restores the remembered velocity after a collision kick. Its
    # mailbox is always X/Y/ZSPEED, so it compares and writes in engine units.
    if 'aq-no-kick' in script:
        script = _replace(script, 'over read-mailbox abs over fish@ abs 0.001 + >',
                          'over read-mailbox ts-speedf / abs over fish@ abs 0.001 + >', 1, 'aq-no-kick compare')
        script = _replace(script, 'if fish@ swap write-mailbox else 2drop then',
                          'if fish@ ts-speedf * swap write-mailbox else 2drop then', 1, 'aq-no-kick restore')
    if tank == 'aquarium_blue_shrimp':
        # The wall limit: no farther than the wall in one script step (dt × factor); the written
        # velocity is then × factor, so the engine's real step stops at the wall as before.
        script = _replace(script, 'INDEXOF_DELTA_TIME sh@ .0001 max /',
                          'INDEXOF_DELTA_TIME sh@ ts-speedf * .0001 max /', 3, 'shrimp wall limit')
    if tank == 'aquarium_lionfish' and director:
        # The goldfish auto-release countdown runs on script time too (a stall still cannot fire it).
        script = _replace(script, 'INDEXOF_DELTA_TIME tk@ 0 max gf-auto-stall min +',
                          'INDEXOF_DELTA_TIME tk@ 0 max gf-auto-stall min ts-speedf * +', 1, 'goldfish clock')
    return script


def _split(script: str) -> tuple[str, str, str]:
    """(opening marker, definitions, per-frame body). The zForth host compiles up to the last `;` once
    and runs what follows every frame; a leading `\\ wf` line stays first."""
    marker = '\\ wf\n' if script.startswith('\\ wf\n') else ''
    script = script[len(marker):]
    end = script.rstrip().rfind(';') + 1
    body = script[end:]
    assert end and body.strip() and ';' not in body and ':' not in body, 'tank_settings: no per-frame body'
    return marker, script[:end] + '\n', body.strip()


def population_words(tank: str, owner: int, field: int) -> str:
    """Defined first in the Director: the school's loops, compiled before the rig, use ts-live."""
    maximum = TANKS[tank][2]
    words = (f': ts-pop@ {owner} {field} property@ if else drop {maximum} then 0 max {maximum} min ;\n'
             f': ts-pop-poll ts-pop@ {POPULATION_CELL} write-mailbox ;\n'
             f': ts-pop {POPULATION_CELL} read-mailbox ;\n')
    if tank == 'aquarium_tiger_barbs':
        words += ': ts-live ts-pop 1 + ;\n'           # the leader (fish 0) and the live followers
    return words


def shrimp_population(director: str, maximum: int) -> str:
    """Residents k = 0..22 are live while their rank (k × 10 mod 23, a permutation since 23 is prime)
    is below Population, so a smaller colony thins across the whole tank. A parked resident is not
    routed and its five parts are hidden; unparking restores the row's size (table cell 13)."""
    assert maximum == 23
    live = 'i 10 * 23 mod ts-pop <'
    director = _replace(director, '    sh-count 0 do\n      i 3 mod sh-parity sh@ = if i sh-slot sh! sh-route then\n',
                        f'    sh-count 0 do\n      i 3 mod sh-parity sh@ = {live} & if i sh-slot sh! sh-route then\n',
                        1, 'shrimp resident loop')
    # Hide or show the five parts of resident slot k (sh-slot is set) at scale s.
    words = (': ts-shrimp-scale ( s -- ) 5 0 do dup INDEXOF_X_SCALE i sh-cell write-actor-mailbox\n'
             '    dup INDEXOF_Y_SCALE i sh-cell write-actor-mailbox dup INDEXOF_Z_SCALE i sh-cell write-actor-mailbox loop drop ;\n'
             f': ts-shrimp-park sh-count 0 do i sh-slot sh!\n'
             f'    {live} {SHRIMP_PARKED} i + sh@ 0 = <> if\n'
             f'      {live} if 13 sh-cell ts-shrimp-scale 0 else .001 ts-shrimp-scale 1 then {SHRIMP_PARKED} i + sh!\n'
             '    then loop ;\n')
    director = _replace(director, ': sh-director-tick\n', words + ': sh-director-tick\n', 1, 'shrimp park words')
    director = _replace(director, ': sh-director-tick\n  sh-init sh@ 0 = if sh-setup 1 sh-init sh! then\n',
                        ': sh-director-tick\n  sh-init sh@ 0 = if sh-setup 1 sh-init sh! then\n  ts-shrimp-park\n',
                        1, 'shrimp park call')
    return director


def barbs_population(director: str, maximum: int) -> str:
    """Followers 1..Population are live; the rest are parked: skipped by the follow, neighbour,
    startle, round-robin and pose loops, and hidden. sd-size-scale gives a fish's size back."""
    assert maximum == 49
    # The neighbour scan inside sch-follow, startle-all and the pose loop: live fish only.
    director = _replace(director, '  sch-n 0 do\n    i over <> if i sch-pair then\n',
                        '  ts-live 0 do\n    i over <> if i sch-pair then\n', 1, 'barbs neighbour scan')
    # zForth's do runs its body at least once, so a loop over the followers is guarded: with
    # Population 0 (ts-live 1) it must not run at all.
    director = _replace(director, ': sch-startle-all ( r -- )\n  dup * MB_R2 sc!\n  sch-n 1 do\n',
                        ': sch-startle-all ( r -- )\n  dup * MB_R2 sc!\n  ts-live 1 > if ts-live 1 do\n', 1, 'barbs startle')
    director = _replace(director, '      MB_WANT 2 + sc@ MB_VZ i sch!\n    then\n  loop ;',
                        '      MB_WANT 2 + sc@ MB_VZ i sch!\n    then\n  loop then ;', 1, 'barbs startle end')
    director = _replace(director, ': sd-pose-all sch-n 1 do i sd-pose loop ;',
                        ': sd-pose-all ts-live 1 > if ts-live 1 do i sd-pose loop then ;', 1, 'barbs pose loop')
    director = _replace(director,
                        '  sd-budget sch-n 1 - min 0 do\n    sd-ptr read-mailbox 1 + sd-update\n'
                        '    sd-ptr read-mailbox 1 + sch-n 1 - mod sd-ptr write-mailbox loop ;',
                        '  ts-live 1 > if sd-budget ts-live 1 - min 0 do\n    sd-ptr read-mailbox ts-live 1 - mod 1 + sd-update\n'
                        '    sd-ptr read-mailbox 1 + ts-live 1 - mod sd-ptr write-mailbox loop then ;', 1, 'barbs round robin')
    park = (f': ts-barb-park sch-n 1 do i MB_ME sc!\n'
            f'    i ts-live < {TB_PARKED} i + read-mailbox 0 = <> if\n'
            f'      i ts-live < if i sd-size-scale 0 else .001 1 then {TB_PARKED} i + write-mailbox\n'
            '      dup INDEXOF_X_SCALE sd-write dup INDEXOF_Y_SCALE sd-write INDEXOF_Z_SCALE sd-write\n'
            '    then loop ;\n')
    director = _replace(director, ': sd-tick\n', park + ': sd-tick\n', 1, 'barbs park words')
    director = _replace(director, '  sd-flag read-mailbox 0 = if sd-setup then\n',
                        '  sd-flag read-mailbox 0 = if sd-setup then\n  ts-barb-park\n', 1, 'barbs park call')
    return director


def actor_map(tank: str, indices: dict, read) -> dict:
    """The actor map's "settings" entry for a tank with a holder; {} for any other level, so the
    actor maps of Jellyfish and Planted Tank stay byte-identical."""
    if read is None:
        return {}
    entry = dict(type=type_name(tank), owner=indices[type_name(tank)], fields=read, speed_cell=SPEED_CELL)
    if TANKS[tank][2] is not None:
        entry.update(population_cell=POPULATION_CELL, population_max=TANKS[tank][2])
    return {'settings': entry}


def apply(repo, tank: str, owner: int, player, director) -> dict:
    """Rewrite the assembled Player and Director scripts for the tank's fields; returns the field
    indices the Director reads (for the actor map and the tests)."""
    found = fields(repo, tank)
    common, poll = speed_words(owner, found['Speed'])
    p_mark, p_defs, p_body = _split(player['wf_Script'])
    d_mark, d_defs, d_body = _split(director['wf_Script'])
    p_defs = scale_time_and_velocity(common + p_defs, tank, director=False)
    d_defs = scale_time_and_velocity(common + poll + d_defs, tank, director=True)
    read = {'Speed': found['Speed']}
    polls = 'ts-speed-poll\n'
    if tank == 'aquarium_arowana':
        d_defs += ': ar-settings-poll\n'
        for cell, name in enumerate(('Turn width', 'Body bend', 'Start height'), 776):
            read[name] = found[name]
            d_defs += f' {owner} {found[name]} property@ if else drop 0 then {cell} write-mailbox\n'
        # 787 is the live switch, 788 the last synchronized value. Only a
        # browser toggle or player takeover writes back to the settings holder.
        read['Demo'] = found['Demo']
        demo = f"{owner} {found['Demo']}"
        d_defs += f' 787 read-mailbox 788 read-mailbox <> if 787 read-mailbox {demo} property! drop\n'
        d_defs += f' else {demo} property@ if 787 write-mailbox else drop then then\n'
        d_defs += ' 787 read-mailbox 788 write-mailbox\n'
        d_defs += ';\n'
        polls += 'ar-settings-poll\n'
    maximum = TANKS[tank][2]
    if maximum is not None:
        read['Population'] = found['Population']
        d_defs = population_words(tank, owner, found['Population']) + d_defs
        d_defs = (shrimp_population if tank == 'aquarium_blue_shrimp' else barbs_population)(d_defs, maximum)
        polls += 'ts-pop-poll\n'
    player['wf_Script'] = p_mark + p_defs + p_body + '\n'
    # The polls run first every frame, so the values are current before anything reads them.
    director['wf_Script'] = d_mark + d_defs + polls + d_body + '\n'
    return read
