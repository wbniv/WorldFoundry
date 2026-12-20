#!/usr/bin/env python3
"""Generate the Cuckoo Village director script (zForth), Classic mode.

The director poses every moving piece each frame from WALL_HOUR, WALL_MINUTE and WALL_SECOND and
from nothing else, except that the Time of day setting gives the sky, the lights, the windows and the
candles another moment to show: no state survives a frame except scratch cells (global user mailboxes 600..699).
The formulas follow timeline.py one for one; scripts/check-cuckoo-village.py proves the engine
agrees with timeline.py.

    director_script(indices) -> str     indices: actor name -> runtime index

Audio hook: the call boundary is the moment cv-bob rises (see cv-bird); a later phase plays the
cuckoo sample there. This slice has no audio.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

import timeline as tl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clock_common"))
import time_of_day as tod  # noqa: E402
DAY_NIGHT = Path(__file__).resolve().parents[2] / "docs/howto/cuckoo-clock-village/day-night-and-sky"
if str(DAY_NIGHT) not in sys.path:
    sys.path.insert(0, str(DAY_NIGHT))
import day_night as DNS  # noqa: E402  the shared day-night module

CELLS = ["sod", "hr", "mi", "sc", "tm", "i", "hx", "f", "bow", "s", "w", "ent", "th", "lx", "ly", "cl", "hop", "vx", "vy",
         "n", "o", "bob", "k", "on", "lap", "hold", "u", "bb", "phi", "r", "h", "day", "doy", "at", "fp", "fx", "fl", "light", "warm"]
WORDS = {"sm", "frac", "mod", "sin", "cos", "wx", "wy", "wz", "wa", "wb", "wc", "ai", "fig", "figs", "bird", "win",
         "wins", "cam", "hands", "tick", "season", "candles", "flames", "flowers", "sgn", "calc", "put", "vis"}


def n(x: float) -> str:
    s = f"{x:.8f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def check_names() -> None:
    clash = set(CELLS) & WORDS
    assert not clash, f"scratch cells shadow words: {sorted(clash)}"


def _flame_words() -> List[str]:
    """The candle flicker (plan docs/plans/2026-11-22-cuckoo-village-candle-flicker.md, Option A). For each of the 24 groups of five flames (index
    i = 2 * tree + group), phase p = frac(i * PHI), drive x = sin(2 pi (F1 t + p)) + sin(2 pi (F2 t + 2 p)) with t = cv-sc, the second of the minute with its
    fraction; the group's shape 1 cell is lit x (x > 0) and its shape 2 cell lit x (x <= 0), where lit is the candles' cell times the window glow of house
    (tree mod 13), so Window lights still puts every flame out. timeline.flame_shape is the reference model."""
    c = tl.FLICKER_CELL0
    return [
        ": cv-flames  0 cv-i cv!  begin",
        f"  cv-i cv@ {n(tl.FLICKER_PHI)} * cv-frac cv-fp cv!",
        f"  cv-sc cv@ {n(tl.FLICKER_F1)} * cv-fp cv@ + sin-rev  cv-sc cv@ {n(tl.FLICKER_F2)} * cv-fp cv@ 2 * + sin-rev +  cv-fx cv!",
        "  cv-i cv@ 2 / floor 5 * 13 cv-mod 13 / cv-s cv!",
        f"  cv-sod cv@ {n(tl.DUSK_START)} cv-s cv@ {n(tl.DUSK_LEN)} * + >= cv-sod cv@ {n(tl.DAWN_START)} cv-s cv@ {n(tl.DAWN_LEN)} * + < + if 1 else 0 then",
        f"  {tl.CANDLE_CELL} cv@ * cv-i cv@ 2 / floor cv-s-trees < if 1 else 0 then * cv-s-window-lights * cv-fl cv!",
        f"  cv-fx cv@ 0 > if cv-fl cv@ else 0 then  {c} cv-i cv@ 2 * + cv!",
        f"  cv-fx cv@ 0 > if 0 else cv-fl cv@ then  {c + 1} cv-i cv@ 2 * + cv!",
        f"  cv-i cv@ 1 + dup cv-i cv! {tl.FLICKER_GROUPS} =  until ;",
    ]


def hand_words(ix: Dict[str, int]) -> List[str]:
    return [
        ": cv-hands",
        "  cv-mi cv@ cv-sc cv@ 60 / + 60 / cv-sgn * " + f"{ix['minute_hand']} cv-wb",
        "  cv-hr cv@ 12 cv-mod cv-mi cv@ 60 / + cv-sc cv@ 3600 / + 12 / cv-sgn * " + f"{ix['hour_hand']} cv-wb ;",
    ]


def clockwork_words(ix: Dict[str, int]) -> List[str]:
    """Balcony and bird for villages using the shared tower pivots."""
    A, B, CX, CY = tl.LOOP_A, tl.LOOP_B, tl.LOOP_CX, tl.LOOP_CY
    # one figure: pose of figure cv-i from cv-tm (seconds into the hour), worked out once (cv-calc) and written to the Classic figure
    # and to its Bavarian twin (cv-put): both sets are always posed, and the visibility cells show one of them
    L = [
        ": cv-calc",
        f"  cv-i cv@ {n(tl.FIG_X[1] - tl.FIG_X[0])} * {n(tl.FIG_X[3])} - cv-hx cv!",
        "  0 cv-f cv!  0 cv-bow cv!",
        "  cv-i cv@ 3 < if",
        f"    cv-tm cv@ {n(tl.SOLO_AT[0])} cv-i cv@ 1 + * - cv-s cv!",
        f"    cv-s cv@ 0 >= cv-s cv@ {n(tl.SOLO_LEN)} < & if",
        "      cv-s cv@ 1.5 / cv-sm  1 cv-s cv@ 6 - 1.5 / cv-sm -  *  cv-f cv!",
        f"      cv-s cv@ 2 - 3 / 0 max 1 min .5 * cv-sin {n(25 / 360)} * cv-bow cv!",
        "    then",
        "  then",
        "  0 cv-w cv!  0 cv-lx cv!  0 cv-ly cv!  0 cv-cl cv!  0 cv-hop cv!",
        f"  cv-tm cv@ {n(tl.PARADE_LEN)} < if",
        f"    cv-hx cv@ {n(A)} / asin-rev .75 + cv-tm cv@ {n(tl.PARADE_LOOP_START)} - 0 max {n(tl.PARADE_LOOP_SECONDS)} min "
        f"{n(tl.PARADE_RATE)} * cv-sgn * + cv-th cv!",
        f"    cv-i cv@ 3 = if 0 else cv-i cv@ {n(tl.ENTRY_AT[1] - tl.ENTRY_AT[0])} * {n(tl.ENTRY_AT[0])} + then cv-ent cv!",
        f"    cv-tm cv@ cv-ent cv@ - {n(tl.ENTRY_LEN)} / cv-sm  1 cv-tm cv@ {n(tl.PARADE_EXIT_AT)} - {n(tl.PARADE_EXIT_LEN)} / cv-sm - * cv-w cv!",
        f"    cv-th cv@ cv-cos {n(A)} * {n(CX)} + cv-lx cv!",
        f"    cv-th cv@ cv-sin {n(B)} * {n(-CY)} - cv-ly cv!",
        f"    cv-th cv@ cv-sin {n(A)} * negate cv-sgn * cv-vx cv!",
        f"    cv-th cv@ cv-cos {n(B)} * cv-sgn * cv-vy cv!",
        "    cv-vx cv@ cv-vy cv@ negate atan2-rev cv-cl cv!",
        "    cv-th cv@ 6 * cv-sin dup * .03 * cv-hop cv!",
        "  then ;",
        ": cv-put",                                  # the pose cv-calc worked out, written to the actor in cv-at
        f"  cv-hx cv@ 1 cv-w cv@ - * cv-lx cv@ cv-w cv@ * + cv-ai cv-wx",
        f"  {n(-tl.FIG_HOME_Y)} negate {n(tl.STEP_OUT)} cv-f cv@ * - 1 cv-w cv@ - * cv-ly cv@ cv-w cv@ * + cv-ai cv-wy",
        f"  {n(tl.FIG_Z0)} cv-f cv@ .5 * cv-sin .05 * + cv-w cv@ cv-hop cv@ * + cv-ai cv-wz",
        "  cv-bow cv@ 1 cv-w cv@ - * cv-ai cv-wa",
        "  cv-w cv@ cv-cl cv@ * cv-ai cv-wc ;",
    ]
    copies = [ix["tower_figure_1"]]
    if "tower_figure_b1" in ix:
        copies.append(ix["tower_figure_b1"])
    writes = "  ".join(f"{first} cv-i cv@ + cv-at cv!  cv-put" for first in copies)
    L.append(f": cv-figs  0 cv-i cv!  begin  cv-calc  {writes}  cv-i cv@ 1 + dup cv-i cv! 4 =  until ;")
    # bird and its door
    end_expr = f"cv-n cv@ 1 - {n(tl.CALL_GAP)} * {n(tl.CALL_FIRST + 1.0)} +"
    L += [
        ": cv-bird",
        "  cv-hr cv@ 12 cv-mod dup 0 = if drop 12 then cv-n cv!",
        "  0 cv-o cv!  0 cv-bob cv!",
        f"  cv-tm cv@ {n(tl.PARADE_LEN)} < if",
        f"    cv-tm cv@ {n(tl.BIRD_SHOW_AT)} - {n(tl.BIRD_EASE)} / cv-sm  1 cv-tm cv@ {end_expr} - {n(tl.BIRD_EASE)} / cv-sm - * cv-o cv!",
        f"    cv-tm cv@ {n(tl.CALL_FIRST)} - cv-k cv!",
        f"    cv-k cv@ 0 >= cv-k cv@ cv-n cv@ {n(tl.CALL_GAP)} * < & if",
        f"      cv-k cv@ {n(tl.CALL_GAP)} cv-mod {n(tl.CALL_GAP)} / .45 / 0 max 1 min .5 * cv-sin cv-bob cv!",
        "    then",
        "  then",
        f"  0 cv-on cv!  cv-o cv@ .02 > if 1 cv-on cv! then  cv-on cv@ 213 cv!",
        f"  {n(-tl.BIRD_REST[1])} negate {n(tl.BIRD_LUNGE)} cv-bob cv@ * - {ix[tl.BIRD_NAME]} cv-wy",
        f"  {n(tl.BIRD_REST[2])} .04 cv-bob cv@ * + {ix[tl.BIRD_NAME]} cv-wz",
        f"  cv-bob cv@ .06 * {ix[tl.BIRD_NAME]} cv-wa ;",
    ]
    return L


def common_words() -> List[str]:
    L: List[str] = [": cv@ read-mailbox ; : cv! write-mailbox ;"]
    for i, name in enumerate(CELLS):
        L.append(f": cv-{name} {600 + i} ;")
    L += [
        ": cv-sm 0 max 1 min dup dup * swap 2 * 3 swap - * ;",
        ": cv-frac dup floor - ;",                                    # the engine's floor (docs/forth-math-words.md)
        ": cv-mod ( a b -- r ) over over / floor * - ;",            # floored: takes the divisor's sign, unlike fmod
        ": cv-sin sin-rev ; : cv-cos cos-rev ;",
        ": cv-wx ( v actor -- ) INDEXOF_X_POS swap write-actor-mailbox ;",
        ": cv-wy ( v actor -- ) INDEXOF_Y_POS swap write-actor-mailbox ;",
        ": cv-wz ( v actor -- ) INDEXOF_Z_POS swap write-actor-mailbox ;",
        ": cv-wa ( v actor -- ) INDEXOF_ROTATION_A swap write-actor-mailbox ;",
        ": cv-wb ( v actor -- ) INDEXOF_ROTATION_B swap write-actor-mailbox ;",
        ": cv-wc ( v actor -- ) INDEXOF_ROTATION_C swap write-actor-mailbox ;",
        ": cv-ai cv-at cv@ ;",                    # the actor a figure word is writing to: a Classic figure, then its Bavarian twin
    ]
    return L


def season_words() -> List[str]:
    """cv-season ( -- 1|0 ): the Christmas candles' window, from the village's seasonal table (timeline.SEASONAL_EVENTS) by the shared
    season calendar's day-of-year generator; right from 2000 to 2099 (the 1461-day cycle)."""
    return tl.SC.doy_window_forth("cv", tl.CHRISTMAS.start, tl.CHRISTMAS.end)


def sky_words(ix: Dict[str, int]) -> List[str]:
    """Inside cv-daynight, after cv-light and cv-warm: the Shared sky's opacities, and its cells as day_night.sky draws them, times
    Sky = Shared (timeline.sky_cells is the reference). The opacities are written whichever sky is drawn, so a switch shows the right
    moment at once."""
    pre, (night, day, warm), (tn, td, tw) = tl.SHARED_SKY_PREFIX, tl.SHARED_SKY_CELLS, DNS.THRESHOLDS
    return [
        f"  cv-light cv@ {DNS.OPACITY} {ix.get(pre + 'Day', 0)} write-actor-mailbox",
        f"  cv-warm cv@ .45 * {DNS.OPACITY} {ix.get(pre + 'Warm', 0)} write-actor-mailbox",
        f"  cv-s-sky 1 = cv-light cv@ {n(tn)} < & if 1 else 0 then {night} cv!",
        f"  cv-s-sky 1 = cv-light cv@ {n(td)} > & if 1 else 0 then {day} cv!",
        f"  cv-s-sky 1 = cv-warm cv@ {n(tw)} > & if 1 else 0 then {warm} cv!",
    ]


def director_script(ix: Dict[str, int], fields: Dict[str, int] = None) -> str:
    """fields: settings label -> field index in CuckooVillageSettings (the catalog's index); None = made-up, for tests."""
    check_names()
    fields = {tod.FIELD: 129 + len(tl.SETTINGS_DEFAULTS), **(fields or {label: 129 + i for i, label in enumerate(tl.SETTINGS_DEFAULTS)})}
    L = ["\\ Cuckoo Village director (generated by wflevels/cuckoo_village/forth.py; do not edit)"] + common_words()
    # the settings object: property@ ( actor field -- value valid ); an absent overlay or field gives the default
    owner = ix.get("CuckooVillageSettings", 0)
    for label, default in tl.SETTINGS_DEFAULTS.items():
        word = "cv-s-" + label.lower().replace(" ", "-")
        L.append(f": {word} {owner} {fields[label]} property@ if else drop {default} then ;")
    L += tod.choice_word("cv", owner, fields[tod.FIELD]) + tod.seconds_word("cv", "cv-hr cv@ 3600 * cv-tm cv@ +")
    # Bavaria mode: one sign, +1 in Classic and -1 in Bavaria mode, for the dial's hands and the parade's direction
    L += [": cv-sgn cv-s-bavaria-mode if -1 else 1 then ;"]
    L += clockwork_words(ix)
    # window glow: global user cells 200..212 are the visibility mailboxes of the twelve houses and the tower
    L += [
        ": cv-win ( i -- )",
        "  dup 5 * 13 cv-mod 13 / cv-s cv!",
        "  0 cv-on cv!",
        f"  cv-sod cv@ {n(tl.DUSK_START)} cv-s cv@ {n(tl.DUSK_LEN)} * + >= if 1 cv-on cv! then",
        f"  cv-sod cv@ {n(tl.DAWN_START)} cv-s cv@ {n(tl.DAWN_LEN)} * + < if 1 cv-on cv! then",
        "  cv-on cv@ cv-s-window-lights * over cv-s-houses < if else drop 0 then swap 500 + cv! ;",
        f": cv-wins  0 cv-i cv!  begin  cv-i cv@ cv-win  cv-i cv@ 1 + dup cv-i cv! {tl.HOUSES} =  until ;",
    ]
    # Christmas candles: always lit from 1 December to 6 January; the "Candles all year" switch lights them the rest of the year. WALL_DAY counts whole local days from 2000-01-01, a leap year, and
    # between 2001 and 2099 a leap year is every fourth: a 1461-day cycle is one leap year then three common ones. The word is the
    # shared season calendar's doy_window_forth of the village's own table row (timeline.SEASONAL_EVENTS), so the Python and the Forth
    # read one pair of dates; it turns zForth's true (-1) into 1 or 0.
    L += [
        *season_words(),
        # the window boxes: the detailed flowers when the setting is On, today's blocks when it is Off (docs/plans/2026-11-22-cuckoo-village-flowers.md)
        f": cv-flowers  cv-s-detailed-flowers if 1 else 0 then dup {tl.FLOWERS_CELL} cv!  1 swap - {tl.BLOCKS_CELL} cv! ;",
        f": cv-candles  cv-season cv-s-candles-all-year + if 1 else 0 then {tl.CANDLE_CELL} cv! ;",      # season, or the switch
        # a tree's flames burn while the candles show and the glow of the house of the same stagger (index mod 13) is on, so the
        # Window lights setting dims them too (plan: "the glow of the Christmas candles")
        *_flame_words(),
    ]
    # camera: one lap is 225 s so every quarter boundary starts a lap at the front-facing tower view
    L += [
        ": cv-cam",
        f"  cv-tm cv@ {n(tl.LAP)} / floor cv-k cv!",
        f"  cv-tm cv@ cv-k cv@ {n(tl.LAP)} * - cv-lap cv!",
        f"  cv-k cv@ 0 = if {n(tl.HOLD_HOUR)} else cv-k cv@ 4 = cv-k cv@ 8 = + cv-k cv@ 12 = + if {n(tl.HOLD_QUARTER)} else 0 then then cv-hold cv!",
        f"  cv-lap cv@ cv-hold cv@ - {n(tl.LAP)} cv-hold cv@ - / cv-sm cv-u cv!",
        f"  cv-u cv@ {n(tl.RISE)} / cv-sm  1 cv-u cv@ - {n(tl.RISE)} / cv-sm  *  cv-bb cv!",
        "  cv-s-camera-motion if 0 cv-u cv! 1 cv-bb cv! then",
        "  cv-u cv@ .25 - cv-phi cv!",
        f"  {n(tl.CAM_FRONT_R)} {n(tl.CAM_FAR_R - tl.CAM_FRONT_R)} cv-bb cv@ * + cv-r cv!",
        f"  {n(tl.CAM_FRONT_H)} {n(tl.CAM_FAR_H - tl.CAM_FRONT_H)} cv-bb cv@ * + cv-h cv!",
        f"  cv-phi cv@ cv-cos cv-r cv@ * {n(tl.CAM_X_STRETCH)} * {ix['cs_wide']} cv-wx",
        f"  cv-phi cv@ cv-sin cv-r cv@ * {ix['cs_wide']} cv-wy",
        f"  cv-h cv@ {ix['cs_wide']} cv-wz",
        f"  {n(tl.LOOK_FRONT[0])} {ix['LookAt']} cv-wx",
        f"  {n(tl.LOOK_FRONT[1])} {n(tl.LOOK_FAR[1] - tl.LOOK_FRONT[1])} cv-bb cv@ * + {ix['LookAt']} cv-wy",
        f"  {n(tl.LOOK_FRONT[2])} {n(tl.LOOK_FAR[2] - tl.LOOK_FRONT[2])} cv-bb cv@ * + {ix['LookAt']} cv-wz ;",
    ]
    L += hand_words(ix)
    L += [
        # the shared day-night module's envelope, mailboxes and this village's light table (LIGHTS_GERMAN), in this
        # village's own Forth form (DNS.sky_forth writes the Dutch form); with Sky Original all three Alpine domes are drawn (cv-vis),
        # with Sky Shared the builder's mattes are drawn as the module's sky() draws them (timeline.sky_cells)
        ": cv-daynight",
        f"  cv-sod cv@ {n(DNS.DAWN)} - {n(DNS.FADE)} / cv-sm  1 cv-sod cv@ {n(DNS.DUSK)} - {n(DNS.FADE)} / cv-sm - * cv-light cv!",
        "  cv-light cv@ 1 cv-light cv@ - * 4 * cv-warm cv!",
        f"  cv-light cv@ {DNS.OPACITY} {ix.get('AlpineSkyDay', 0)} write-actor-mailbox",
        f"  cv-warm cv@ .45 * {DNS.OPACITY} {ix.get('AlpineSkyWarm', 0)} write-actor-mailbox",
        *sky_words(ix),
        *[f"  {n(base)} cv-light cv@ {n(day-base)} * + cv-warm cv@ {n(warm)} * + {cell} {ix.get(actor, 0)} write-actor-mailbox"
          for actor, base_rgb, day_rgb, warm_rgb in DNS.LIGHTS_GERMAN
          for cell, base, day, warm in zip(DNS.RGB, base_rgb, day_rgb, warm_rgb)],
        " ;",
        f": cv-vis  cv-s-bavaria-mode if 1 else 0 then {tl.BAVARIA_CELL} cv!  cv-s-bavaria-mode if 0 else 1 then {tl.CLASSIC_CELL} cv!",
        "  0 799 cv!",
        "  cv-s-sky 0 = if 1 else 0 then " + " ".join(f"dup {c} cv!" for c in tl.ALPINE_SKY_CELLS[:-1]) + f" {tl.ALPINE_SKY_CELLS[-1]} cv!",
        "  cv-s-bavaria-mode 0 = cv-hr cv@ 12 < & if 1 else 0 then 280 cv!",
        "  cv-s-bavaria-mode 0 = cv-hr cv@ 12 >= & if 1 else 0 then 281 cv!",
        "  cv-s-bavaria-mode 0 <> cv-hr cv@ 12 < & if 1 else 0 then 282 cv!",
        "  cv-s-bavaria-mode 0 <> cv-hr cv@ 12 >= & if 1 else 0 then 283 cv!",
        *[f"  {i} cv-s-houses < if 1 else 0 then dup {300+i} cv! dup cv-s-detailed-flowers * {360+i} cv! dup 1 cv-s-detailed-flowers - * {400+i} cv! cv-s-bavaria-mode * {tl.BAVARIA_HOUSE_CELL0+i} cv!" for i in range(tl.HOUSES)],
        *[f"  {i} cv-s-trees < if 1 else 0 then dup {330+i} cv! {tl.CANDLE_CELL} cv@ * {440+i} cv!" for i in range(tl.TREES)],
        " ;",
        ": cv-tick",
        "  INDEXOF_WALL_SECOND cv@ cv-sc cv!  INDEXOF_WALL_HOUR cv@ cv-hr cv!  INDEXOF_WALL_MINUTE cv@ cv-mi cv!",
        "  cv-mi cv@ 60 * cv-sc cv@ + cv-tm cv!",
        "  cv-look-sod cv-sod cv!",      # the sky, the lights, the windows and the candles; the hands read cv-hr and cv-tm
        "  cv-hands cv-figs cv-bird cv-wins cv-candles cv-flames cv-flowers cv-cam cv-vis cv-daynight ;",
        "cv-tick",
    ]
    return "\n".join(L) + "\n"


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--indices", metavar="actor-map.json", help="actor-map.json from the level build (indices: name -> index)")
    ap.add_argument("--out", metavar="FILE.fth", help="write the script here (default: stdout)")
    args = ap.parse_args(argv)
    ix = json.load(open(args.indices))["indices"] if args.indices else {
        k: 100 + j for j, k in enumerate(["tower_figure_1", "tower_figure_2", "tower_figure_3", "tower_figure_4", "tower_figure_b1", "tower_figure_b2", "tower_figure_b3", "tower_figure_b4", "tower_bird",
                                          "hour_hand", "minute_hand", "cs_wide", "LookAt"])}
    text = director_script(ix)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
