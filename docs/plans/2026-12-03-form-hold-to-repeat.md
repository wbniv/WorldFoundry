# Level Settings form: hold to repeat

**Status (2026‑12‑17):** built 2026‑12‑03 (`953f432cb`) and merged 2026‑12‑12 (`59f3adffe`); TODO.md still lists it as in progress. Proposed 2026‑12‑03 (Will: "hold to repeat in form. implement"). It goes to the slider-steps agent as phase 6, on branch `slider-steps`, once phases 1–4 of [Slider steps up and down](2026-12-03-slider-up-down-steps.md) are in. Both change `Form::input` and `tests/object_property_core_test.cpp`.

## Context

The TV form only acts when a button goes down: `edge = buttons & ~previous` in `Form::input` ([`engine/runtime_property_form.cpp`](../../engine/runtime_property_form.cpp) line 25). The Android layer keeps a D‑pad bit set from key-down to key-up ([`native_app_entry.cc`](../../wfsource/source/hal/android/native_app_entry.cc) line 535), so a held button reaches the form as a steady bit, and the form ignores it. So holding Right moves a slider one step and no more.

## The rule

- **One direction repeats at a time:** the last one pressed. A new press of any direction restarts the timing.
- **Timing:** the press acts at once. The first repeat comes 400&nbsp;ms after the press, then repeats come every 100&nbsp;ms. Once the button has been held 2&nbsp;s, they come every 50&nbsp;ms.
- **No bursts:** the form acts at most once per frame. After a slow frame, the next repeat is due one interval later.
- **What repeats:**
  - Left/Right on a value row, stopping at min/max (with the slider-steps rule);
  - Up/Down through rows, sections and an open list, stopping at the end;
  - the arrows on the number keypad.
- **What never repeats:** a mode change happens only on a real press. That covers Left into the sections, Right out of them, Left closing a list, A, Back and hold‑OK. So holding Left at a slider's minimum stays on the row.
- **A held button never starts a repeat on its own.** Repeat starts only from an edge the form saw. A button already held when the form opened (`openingButtons`) never repeats.
- **The clock:**
  - `Form::input(uint32_t buttons, uint64_t nowMs)`.
  - `propertyui::inputHost` reads `std::chrono::steady_clock` once per call: real time, not level time.
  - The `FormInput` handler type and `runtime_property_ui.cc`'s `input` gain `nowMs`.
  - `input(buttons)` stays for existing callers and tests, with no repeat.

How long holding Right takes Prayer wheels from 108 to 500 at 60&nbsp;fps: about 5&nbsp;s with `stepUp=>5`, and about 21&nbsp;s with steps of 1. The mockup's table gives 30 and 15&nbsp;fps too.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Delay: a direction pressed (acts once)
  Delay --> Slow: held 400 ms (repeat)
  Slow --> Slow: every 100 ms (repeat)
  Slow --> Fast: held 2 s
  Fast --> Fast: every 50 ms (repeat)
  Delay --> Idle: released
  Slow --> Idle: released
  Fast --> Idle: released
  Delay --> Delay: another direction pressed (acts once, timing restarts)
  Slow --> Delay: another direction pressed
  Fast --> Delay: another direction pressed
```

```mermaid
flowchart LR
  K["remote key down"] --> B["held bit<br/>native_app_entry.cc"]
  B --> M["mailbox 1909"]
  M --> H["inputHost<br/>steady_clock nowMs"]
  H --> I["Form::input(buttons, nowMs)"]
  I --> E{"edge, or a repeat due?"}
  E -- edge --> A["act: value, row,<br/>or mode change"]
  E -- repeat --> R["act: value or row only"]
  E -- neither --> N["nothing this frame"]
```

## Mockup

[`hold-repeat.html`](2026-12-03-form-hold-to-repeat/hold-repeat.html) runs the rule frame by frame. Hold an arrow key, or a Hold button, to step Prayer wheels or move through the rows. You can change the frame rate (60, 30 or 15) and the step. Under the form, a timeline marks every step the hold took, and red ticks show repeats at an end stop that changed nothing. Captures go through `window.__set('#key=R&hold=3000&fps=30')`.

[![The form while Right is held for 1.5 s, with the timeline of steps](2026-12-03-form-hold-to-repeat/hold-repeat.png)](2026-12-03-form-hold-to-repeat/hold-repeat.html)

The states are: a tap, a 1&nbsp;s hold and a 3&nbsp;s hold at 60 and 15&nbsp;fps; the end stop at 500; Left held at 0; Down held to the last row; no steps declared; and 108 to 500 with steps of 5. `capture.py` regenerates both PNGs.

[![Nine states of hold to repeat](2026-12-03-form-hold-to-repeat/states.png)](2026-12-03-form-hold-to-repeat/hold-repeat.html#key=R&hold=3000&fps=15)

## Tests and verification

1. In `tests/object_property_core_test.cpp`, using explicit times:
    - a tap acts once;
    - Right held, with inputs every 50&nbsp;ms from 0 to 1000&nbsp;ms inclusive, acts 8 times: the press, then repeats at 400, 500 … 1000. If it is released at 1000&nbsp;ms, it acts 7 times;
    - holding Left at min never sets `rail`;
    - holding Down stops at the last row;
    - a second direction restarts the timing;
    - buttons held at open never repeat;
    - with frames 200&nbsp;ms apart there is one repeat per frame and no burst.
2. Existing behaviour is unchanged: the whole existing core test passes with `input(buttons)`.
3. Headless desktop run of the field-types level: holding Right on `int-slider-stepped` for 1&nbsp;s takes 7 or 8 steps from 7 (to 42 or 47), depending on whether the release lands before the 1000&nbsp;ms repeat.
4. On cast1, through the coordinator's remote input with a long press: hold Right on Prayer wheels (or the stepped fixture), take a screenshot, and record the value.

Tier: **T3**. The design is settled here, and the work is one subsystem, done by the agent that already holds it.
