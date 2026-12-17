# Slider steps up and down: Right goes up X, Left goes down Y

**Status (2026‑12‑17):** merged 2026‑12‑12 (`59f3adffe`, slider steps and held-direction repeat); TODO.md still lists it as in progress. Proposed 2026‑12‑03. One decision for Will (the anchor, [D1](#decisions)); the rest has a recommendation.

## Context

Will, 2026‑12‑03: "a new feature request for sliders: go up X (5) at a time; go down (Y) at a time (encoded in oas/oad, ofc)", and "this would be useful/applicable for prayer wheel count".

Today the TV form moves a slider by exactly 1 per press:

- `Form::change` in [`engine/runtime_property_form.cpp`](../../engine/runtime_property_form.cpp) adds ±1 to the value and clamps it to min/max.
- Input is edge-triggered (`edge = buttons & ~previous`), so holding the button does not repeat.
- A does nothing on a slider row, so the TV has no exact-value editor.

Cloudgate Gompa's **Prayer wheels** slider runs 0 to 500 with default 108 ([its plan](2026-12-03-gompa-layout-and-paths.md#prayer-wheels-and-the-prayer-wheels-setting)). Going from 108 to 500 on the TV takes **392&nbsp;presses**. Other wide sliders have the same problem on a smaller scale: Krathong count runs 0 to 70, Reveal pace 12 to 40, and Companions 0 to 50.

The touch form on a phone or tablet is fine as it is ([`runtime_property_touch.cc`](../../wfsource/source/game/runtime_property_touch.cc)): a tap or drag on the bar sets any value, and a tap elsewhere on the row opens the exact editor. This plan leaves it unchanged.

## Decisions

| # | Question | Recommendation | Alternatives |
|---|---|---|---|
| D1 | Where do the steps land? | **On a lattice anchored at the default**: Right goes to the next value `def + k·X` above the current one, Left to the next `def + k·Y` below it. min and max are always end stops. | Anchored at the minimum (0, 5, 10 …: round numbers, but 108 is never reached by stepping again). Plain `value ± step` (lands wherever the last touch left it). See [the rule](#the-rule) |
| D2 | If only `stepUp` is given | `stepDown` follows it, so `stepUp=>5` means ±5 | `stepDown` stays 1 |
| D3 | Prayer wheels | `stepUp=>5`, which makes 108 to 500 take 79&nbsp;presses | `stepUp=>10` (40&nbsp;presses), `stepUp=>25` (16&nbsp;presses) |
| D4 | Which fields can take steps | `SHOW_AS_SLIDER` fields only, INT32 or FIXED32, labelled or not. The OAD build refuses steps anywhere else | Also number fields, which Left/Right change too |
| D5 | Does the TV tell the viewer the step? | Yes: the hint line under the form reads `Left: −5   Right: +5` while a stepped field has focus. It reads `Left / right: change` otherwise, as now | No hint |
| D6 | Hold to repeat | Out of scope here. It is the other half of the same problem and gets its own TODO item | Do it in this plan |

## Approach

### The OAS line

A field asks for steps with two new named arguments to the field macros:

```
TYPEENTRYINT32(Prayer wheels,,0,500,108,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Number of prayer wheels: the courtyard gallery, the chorten and the kora first, then the village lanes",stepUp=>5)
TYPEENTRYINT32(Reveal pace,,12,40,20,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Seconds per Dream reveal",stepUp=>4,stepDown=>1)
```

prep already supports named arguments (`name=>value`, [`wftools/prep/macro.cc`](../../wftools/prep/macro.cc) line 252), though no `.oas` file uses them yet. Using names means a field passes the steps without filling the four positional parameters before them (`szEnableExpression`, `y`, `x`). It is also the only form that works across all five macro files, because their positional orders differ: `oaddef.s` has no `szEnableExpression` parameter.

prep's named-argument code has two bugs that only show up with a space around `=>`:

- The trailing-space loop on the name erases from the value instead, so it never ends until `erase` throws.
- The leading-space loop on the value erases its second character instead of its first, so it never ends on a value that starts with a space.

Phase 1 fixes both, with a test, before anything relies on named arguments.

Each of the five macro files ([`types3ds.s`](../../wfsource/source/oas/types3ds.s), `oaddef.s`, `iff.s`, `oadtypes.s`, `xml.s`) gains `stepUp=0, stepDown=0` at the end of `TYPEENTRYINT32` and `TYPEENTRYFIXED32`. prep refuses a named argument the macro does not declare, so all five must have them. Only `types3ds.s` writes the values into the OAD:

```
... help, { XDATA_IGNORE,0, "@+displayName@+", szEnableExpression, 0, stepUp, stepDown } },
```

The other four take the arguments and ignore them. `xml.s` could write them as attributes later.

### The OAD encoding

`typeDescriptor` ([`wfsource/source/oas/oad.h`](../../wfsource/source/oas/oad.h), packed) ends with a 255‑byte union. Its `xdata` member uses 201 of those bytes:

- `conversionAction` (1);
- `bRequired` (4);
- `displayName` (64);
- `szEnableExpression` (128);
- `rollUpLength` (4).

The two steps go straight after `rollUpLength`, as `int32 stepUp, stepDown`, in union bytes 201 to 208 (entry bytes 925 to 932). That leaves 46 bytes free.

- **The size does not change**: an entry stays 1,491 bytes. So levcomp-rs, iff2lvl, wf_edit's reader and the `80 + 1491·n` check in `gen-settings-capabilities.py` all read new OADs as they read old ones.
- **0 means "not given"**: a reader treats `stepUp` 0 as 1, and `stepDown` 0 as `stepUp` (D2). The macro defaults are 0, so every field without steps compiles to the same bytes as today, and every existing OAD rebuilds byte-identical (verification step 3).
- **Old OADs are already zero there.** On 2026‑12‑03, all 1,544 OADs in the tree (tracked files, `build/` and `build-docker/`) were scanned: 182,321 entries, and none has a nonzero byte anywhere in union bytes 201 to 254.

`oas2oad-rs` carries its own copy of the struct in `OAS_COMPAT_H`, which gains the same two members.

### The rule

`Form::change(direction)` computes the next value, using 64‑bit integers so that FIXED32 ranges cannot overflow:

```
up   = stepUp   ? stepUp   : 1
down = stepDown ? stepDown : up
a    = default                  (D1; the minimum under the alternative)
Right: n = a + (floorDiv(v − a, up) + 1) · up
Left:  n = a + (ceilDiv(v − a, down) − 1) · down
n = clamp(n, min, max)
```

Its properties, each one a test:

1. With no steps given it is exactly today's `v ± 1`. This is the regression guard for every existing slider.
2. Right never lowers the value and Left never raises it. At an end stop nothing changes.
3. The default is on both lattices, so stepping always returns to it exactly: 500, 498, 493 … 113, 108.
4. min and max are always reachable, as end stops: 498 and then 500.
5. A value that is off the lattice, because a touch, a saved setting or a launch override set it, moves to the next lattice point in the direction pressed. 111 goes up to 113 and down to 108.
6. FIXED32 steps are in raw 16.16 units, like that macro's min, max and default: `stepUp=>65536` is 1.0. The form converts the displayed number to raw units, steps, and converts back.
7. On a labelled slider (Growth: `Paused|1×|2×|4×`) the steps count labels.

The cost of anchoring at the default (D1) shows near the bottom of the range. With Prayer wheels the lattice runs through 108, so the values below it are 103, 98 … 3, and the first press up from 0 lands on 3, not 5. Anchoring at the minimum gives round numbers instead (0, 5, 10 … 110, 115), but from 500 back down it passes 110 and 105 and never stops on 108, the default.

| Prayer wheels, from → to | Today (±1) | Anchored at default, ±5 | Anchored at minimum, ±5 | Plain ±5 |
|---|---|---|---|---|
| 108 → 500 | 392 | 79 | 79 | 79 |
| 500 → 108 | 392 | 79 | never lands on it | never lands on it |
| 108 → 0 | 108 | 22 | 22 | 22 |
| 0 → 108 | 108 | 22 | never lands on it | never lands on it |
| 108 → 500 with `stepUp=>25` | 392 | 16 | 16 | 16 |

### What changes where

```mermaid
flowchart LR
  OAS["monasterysettings.oas<br/>stepUp, stepDown"] --> PREP["prep + types3ds.s<br/>xdata initializer"]
  PREP --> O2O["oas2oad-rs<br/>g++ and objcopy"]
  O2O --> VAL{"read back and check<br/>0 ≤ step ≤ max − min<br/>slider fields only"}
  VAL -- refused --> FAIL["build fails, naming<br/>the file and field"]
  VAL -- ok --> OAD[".oad: union bytes 201–208"]
  OAD --> CD["cd.iff"]
  CD --> SCHEMA["wf_attr_schema<br/>0 → 1, down 0 → up"]
  SCHEMA --> FFI["WfOadField<br/>step_up, step_down"]
  FFI --> ADAPT["runtime_oad_adapter.cpp"]
  ADAPT --> FIELD["wfprops::Field<br/>stepUp, stepDown"]
  FIELD --> TV["TV form<br/>Form::change and hint line"]
  FIELD --> TOUCH["touch form<br/>unchanged"]
  OAD --> CAT["catalog JSON"]
  CAT --> CAPS["capabilities asset<br/>optional keys"]
  CAPS --> DREAM["Android Dream<br/>passes them on"]
  OAD --> DUMP["oaddump-rs<br/>prints the steps"]
```

| Part | Change |
|---|---|
| `wftools/prep/macro.cc` | Fix the two trim loops; a test with spaces around `=>` (phase 1) |
| `wfsource/source/oas/oad.h` | `int32 stepUp, stepDown` after `rollUpLength` in `xdata` |
| `wftools/oas2oad-rs` | The same members in `OAS_COMPAT_H`. After `objcopy`, read the entries back and refuse a negative step, a step larger than `max − min`, or a step on a field that is not `SHOW_AS_SLIDER` |
| the five macro files | `stepUp=0, stepDown=0` on `TYPEENTRYINT32` and `TYPEENTRYFIXED32`; `types3ds.s` writes them |
| `wftools/wf_oad` | `step_up()` and `step_down()` from `union_bytes[201..209]`; its `Display` prints them when they are not 0 |
| `wftools/oaddump-rs` | Shows `Step up: 5  Step down: 5` |
| `wftools/wf_attr_schema` | Its field record carries the resolved steps (0 → 1; down 0 → up) |
| `engine/oad_field_location.h` and its Rust `repr(C)` mirror | `int32_t step_up, step_down` appended to `WfOadField`, both sides in one commit |
| `engine/runtime_properties.hpp` | `int32_t stepUp = 1, stepDown = 1` on `wfprops::Field`. Fields built in code (`runtime_options.hpp`, the diagnostics form) keep 1 |
| `engine/runtime_oad_adapter.cpp` | `visit()` copies the steps |
| `engine/runtime_property_form.cpp` | `Form::change` applies [the rule](#the-rule) |
| `wfsource/source/game/runtime_property_ui.cc` | The hint line shows `Left: −Y   Right: +X` for a stepped slider (D5) |
| `wf_attr_edit` catalog, `scripts/gen-settings-capabilities.py`, `LevelSettingField.java` | `step_up` and `step_down` in the catalog JSON. The capabilities asset adds `"stepUp"`/`"stepDown"` only when they are not 1, so existing assets are unchanged. The Dream passes them on, and nothing on Android steps yet |
| `wflevels/baseline` field types | A new `int-slider-stepped` field (0 to 100, default 7, `stepUp=>5,stepDown=>2`) in `field_types.py`, which generates `fieldtypes.oas`, as the end-to-end fixture |
| unchanged | levcomp-rs, iff2lvl and wf_edit (the entry size is the same, and levels store values, not steps), and the touch form |

### A key press on the TV

```mermaid
sequenceDiagram
  participant R as Remote
  participant I as Form::input
  participant C as Form::change
  participant L as Level (SHOW_AS_LIVE)
  participant U as Form drawing
  R->>I: Right pressed (edge)
  I->>C: change(+1) on the Prayer wheels row
  C->>C: up 5: next lattice point above 108 is 113
  C->>C: clamp to 0–500
  C->>L: edit.set("113"), live apply
  L-->>L: the next 5 wheel slots appear
  C->>U: redraw: value 113, knob, hint "Left: −5   Right: +5"
  R->>I: Right held
  I-->>I: no new edge, nothing happens (D6)
```

### Where the value can be

```mermaid
stateDiagram-v2
  [*] --> OnLattice: level loads at the default
  [*] --> OffLattice: a saved value or override off the lattice
  OnLattice --> OnLattice: Right or Left, inside the range
  OnLattice --> AtEnd: the next point is past min or max
  OffLattice --> OnLattice: Right or Left, next point in that direction
  OffLattice --> AtEnd: no lattice point before the end
  AtEnd --> AtEnd: the same direction again changes nothing
  AtEnd --> OnLattice: the other direction
  OnLattice --> OffLattice: touch, phone override or exact editor sets a value
  AtEnd --> OffLattice: touch sets a value
```

## Mockups

[`tv-form.html`](2026-12-03-slider-up-down-steps/tv-form.html) is the TV's Level Settings form at half size, with Prayer wheels at `stepUp=>5, stepDown=>5`. Press ← and →, or the buttons, to step. Outside the device you can change X, Y and the rule (D1); a table counts the presses for those settings, and the OAS line updates with them. The touch form underneath is unchanged and sets any value when dragged.

[![The TV form with Prayer wheels stepping 5 a press: 108, 113, 118, 123](2026-12-03-slider-up-down-steps/tv-form.png)](2026-12-03-slider-up-down-steps/tv-form.html)

The states:

- today, with no steps;
- the default-anchored lattice going down from 500 and up from 0;
- the minimum-anchored lattice for comparison;
- plain stepping after a touch;
- up 5 and down 1;
- the end stop at 500;
- the build error.

[![Nine states of the slider steps](2026-12-03-slider-up-down-steps/states.png)](2026-12-03-slider-up-down-steps/tv-form.html#x=5&y=5&v=0&keys=RR)

The Gompa's own mockup form ([`layout-3d.html`](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=kora&settings=1)) now steps Prayer wheels this way, and its plan's TV paragraph says what the TV does today. That paragraph used to claim the TV moves a quarter of the range per press. It does not; it moves 1.

`capture.py` in the bundle regenerates both PNGs. It goes through the page's own `window.__set()`, which resolves once the frame is drawn.

## Phases

| Phase | Work | Tier |
|---|---|---|
| 1 | prep: fix the two trim loops, and add a test that a named argument with spaces around `=>` expands under a timeout | T2: one file, the fault is located |
| 2 | Format: `oad.h`, `OAS_COMPAT_H`, the five macro files, `wf_oad` accessors, oaddump, the build-time checks, and the byte-identical rebuild of every existing OAD | T3 |
| 3 | Runtime: `wf_attr_schema`, `WfOadField` and its mirror, the adapter, `Field`, `Form::change`, the hint line, and the C++ tests in `tests/object_property_core_test.cpp` | T3 |
| 4 | Pass-through: catalog JSON, capabilities, `LevelSettingField`, and the field-types fixture | T2 |
| 5 | Prayer wheels declares `stepUp=>5` when the Gompa settings object gains the field ([its plan](2026-12-03-gompa-layout-and-paths.md)) | part of that plan |

## Out of scope

- **Hold to repeat** on the TV (D6). It needs a repeat timer in `Form::input`, which today sees only edges. It is a separate TODO item.
- **Snapping the touch bar to the step.** A tap sets the value it lands on, as now.
- **Steps on number fields** (D4). This is a one-line change to the build check if wanted later.
- **Changing any existing field's steps** apart from Prayer wheels. Each level's owner decides.

## Risks

- **The FFI struct.** `WfOadField` is shared between Rust and C++ by layout. If only one side changes, every field after the first is read wrong. Both sides go in one commit, and phase 3's test reads a field with steps through the real `wf_attr_oad_visit`.
- **Named arguments are new to the `.oas` files.** Phase 1's test and the byte-identical rebuild in step 3 cover the macro path before any level uses them.
- **Floor division with negative numbers.** C++ `/` truncates toward zero, and `v − a` is negative below the default. `floorDiv` and `ceilDiv` get their own tests at −1, −5 and −6.

## Verification

Run 2026‑12‑03 on branch `slider-steps`. The `exit N` line closing each output is the command's exit status, appended by the runner.

1. prep expands a named argument with and without spaces around `=>`, under a 10&nbsp;s timeout.

    ```
    scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q tests/test_prep_named_args.py'
    ```

    ```
    ...                                                                      [100%]
    3 passed in 1.64s
    exit 0
    ```

    **PASS** (2026‑12‑03, worktree `slider-steps`).

2. `oas2oad-rs` writes the steps into union bytes 201–208 and refuses bad ones (negative, larger than the range, on a radio-button field).

    ```
    scripts/in-linux-container.sh bash -c 'cd /src && cargo test --manifest-path wftools/oas2oad-rs/Cargo.toml steps'
    ```

    ```
        Finished `test` profile [unoptimized + debuginfo] target(s) in 0.10s
         Running unittests src/main.rs (wftools/oas2oad-rs/target/debug/deps/oas2oad-7c47c61386bfc434)

    running 0 tests

    test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

         Running tests/ht_codegen.rs (wftools/oas2oad-rs/target/debug/deps/ht_codegen-0c3652799b6f34bd)

    running 0 tests

    test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out; finished in 0.00s

         Running tests/oas_to_oad.rs (wftools/oas2oad-rs/target/debug/deps/oas_to_oad-47c7dd06a3eadfc9)
         Running tests/steps.rs (wftools/oas2oad-rs/target/debug/deps/steps-b6d225fd01a2d3f3)

    running 0 tests

    test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 2 filtered out; finished in 0.00s


    running 5 tests
    test steps_refuse_a_radio_button_field ... ok
    test steps_written_into_union_bytes_201_to_208 ... ok
    test steps_refuse_a_number_field ... ok
    test steps_refuse_a_step_larger_than_the_range ... ok
    test steps_refuse_a_negative_step ... ok

    test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.14s

    exit 0
    ```

    **PASS**.

3. Every existing OAD rebuilds byte-identical; only files that declare steps differ.

    ```
    scripts/in-linux-container.sh bash -c 'cd /src && python3 scripts/oad-rebuild-compare.py --expect-changed fieldtypes'
    ```

    Note: as written, the comparison is with the committed `.oad` files. They are already stale at the base commit `d0069369b`: `gold.oad` predates prep's quoted-argument fix (its help text was split at a comma). The same `gold` difference is there with the pre-change toolchain, as the oas2oad oracle test shows (27/70 fail there before this plan). So the byte-identity evidence is the second run, against OADs built by the base commit's own prep, `types3ds.s` and oas2oad (`git archive d0069369b` into `build-docker/oad-base`).

    ```
    changed   wfsource/source/oas/gold.oas: 53 bytes differ, first in entry 2 ('MovementClass') at byte 73
    skipped   wflevels/aquarium/anemone_settings.oas: no reference (no committed .oad beside it)
    note      --expect-changed fieldtypes: it did not change
    74 .oas compared with the committed .oad files: 1 changed, 72 same, 1 skipped
    FAIL: 1 unexpected difference(s) or build error(s)
    exit 1
    ```

    Corrected command: `scripts/in-linux-container.sh bash -c 'cd /src && python3 scripts/oad-rebuild-compare.py --expect-changed fieldtypes --reference-tree /build/oad-base'`

    ```
    expected  wflevels/baseline/field-types.oas: 50774 bytes, reference 49283 bytes
    expected  wfsource/source/oas/fieldtypes.oas: 234167 bytes, reference 232676 bytes
    74 .oas compared with OADs built from /build/oad-base: 2 expected, 72 same
    PASS: every difference is expected
    exit 0
    ```

    **PASS** (against the base build: every OAD byte-identical except the two Field types fixtures, which declare steps). The run as written is **FAIL** on `gold.oad` only, a staleness that predates this plan.

4. The rule's properties 1 to 7, plus `floorDiv`/`ceilDiv` at −1, −5 and −6, hold in the form's C++ test. A field without steps still moves by exactly 1.

    ```
    scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q tests/test_object_properties.py tests/test_runtime_property_presentation.py'
    ```

    ```
    ....................                                                     [100%]
    20 passed in 97.80s (0:01:37)
    exit 0
    ```

    **PASS**. The rule's properties, `floorDiv`/`ceilDiv` and the FFI read are in `tests/object_property_core_test.cpp` (`steps::run`).

5. The baseline field-types level shows `int-slider-stepped` stepping 7 → 12 → 17 on Right and 17 → 15 on Left, with the hint `Left: −2   Right: +5`. This runs headless on the desktop with injected key presses.

    ```
    scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q tests/test_baseline_field_types.py -k stepped'
    ```

6. The capabilities asset for a level without steps is unchanged, and the fixture's asset carries `"stepUp": "5", "stepDown": "2"`.

    ```
    scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q tests/test_clocks_screensaver_catalog.py tests/test_baseline_field_types.py -k capabilities'
    ```

    Note: `tests/test_clocks_screensaver_catalog.py` has no capabilities test, so `-k capabilities` selects the two new ones in `tests/test_baseline_field_types.py`: every committed `settings-capabilities.json` rebuilds byte for byte with no step keys, and the Field types asset carries `"stepUp":"5","stepDown":"2"` on `int-slider-stepped` only.

    ```
    ..                                                                       [100%]
    2 passed, 22 deselected in 4.53s
    exit 0
    ```

    **PASS**.

7. On cast1, the field-types level's stepped slider moves 7 → 12 → 17 with two Right presses through the coordinator's remote input, and a screenshot shows the hint line.
