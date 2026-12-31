# Make Signal Cathedral's wall spectrum easy to see

## Context

The side walls of [Signal Cathedral](../../wflevels/signal_cathedral/README.md) are an eight-band spectrum analyser: one row of glass per pitch range, bass at the bottom. Will, 2026‑12‑31: “i like that the walls are spectrum analyzers, i was just having a hard time seeing the effect”.

Three causes, read from [`level.py`](../../wflevels/signal_cathedral/level.py) and [`director.fth`](../../wflevels/signal_cathedral/director.fth):

| Cause | Now |
|---|---|
| Unlit glass is nearly as bright as lit glass | Contrast between them is 1.0–1.9 in the bass row and at most 6.9 in any row. The unlit colours are also mixed at random, so silence already looks like a lit wall. |
| Little of the wall takes part | 3 of 5 columns can light, 18% of the wall. The outer two never do. |
| Loudness has two steps, set low | The middle pane lights at a level of 0.20. [Homeboard's levels](https://github.com/wbniv/homeboard-tv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/CrabBands.java) reach that at about −48 dB, so ordinary music probably keeps most rows on. |

The [Cast2 captures of 22 December](https://github.com/wbniv/homeboard-tv/blob/main/docs/testing/2026-12-22-signal-cathedral.md) show it: the floor clearly changes with the music and the walls barely do.

## Approach

Keep the spectrum, the rows, the pitch ranges and both walls. Change four things:

1. **Unlit glass goes dark, in its own row's hue.** Lighting a pane becomes a change in brightness. Contrast is at least 5.9 in every row.
2. **Lit glass is brighter and fills its pane.** Bass becomes a clear blue.
3. **Three loudness steps instead of two:** 1, 3 or 5 panes wide, growing from the middle. The top row gets all five panes too.
4. **Higher switching levels,** so a row rests between notes. On/off: 0.30/0.22, 0.55/0.47 and 0.75/0.67. These are starting values, to be set from real music in step 3 of the verification.

The floor keeps its two lights per band and takes the new colours. Reduced motion does not change.

```mermaid
flowchart LR
    A[Music in Homeboard] --> B[Eight levels, 0 to 1<br/>mailboxes 600 to 607]
    B --> C[Smoothed level<br/>fast rise, slower fall]
    C --> D{How loud?}
    D -- quiet --> E[Row stays dark]
    D -- step 1 --> F[Middle pane]
    D -- step 2 --> G[3 panes]
    D -- step 3 --> H[All 5 panes]
```

```mermaid
stateDiagram-v2
    Dark --> One: above 0.30
    One --> Three: above 0.55
    Three --> Five: above 0.75
    Five --> Three: below 0.67
    Three --> One: below 0.47
    One --> Dark: below 0.22
```

**Files.** `level.py`: `hall()` colours the unlit panes by row and `glazing()` builds three tiers. `director.fth`: `listen` drives mailboxes 516–523 for the third. `check.py`: watches them. No engine or Homeboard change.

**Cost.** Eight more objects, and at most 704 more triangles when every row is at full. Frame rate needs care: the Cast2 captures with music read 20.6–30.2 FPS, already below the 30 FPS floor at times. The new build must not be slower than the current one in the same passage.

## Mockup

[![The hall with the same music, now on the left and proposed on the right, with one bay shown straight on and its eight levels](2026-12-31-signal-cathedral-clearer-spectrum/walls.png)](2026-12-31-signal-cathedral-clearer-spectrum/walls.html)

Both sides follow the same simulated music through the level's own smoothing. The panes, colours and switching levels on the left are the level's; the hall around them is simplified. The music is invented, so it does not show how often real songs reach each step.

**Silence.** Now the wall still looks lit. Proposed, it goes dark.

![The hall in silence: the current wall is full of colour, the proposed wall is dark](2026-12-31-signal-cathedral-clearer-spectrum/walls-silence.png)

## Design review

The [Alan Cooper design filter](../../../docs/howtos/alan-cooper-design-filter.md), applied to a scene with no controls.

- **Scope and baseline:** the side walls on a TV, at commit `30aa2372b`.
- **Primary profile and goal:** someone across the room with music playing, who wants to see the music in the hall without being told how. Evidence: Will's report above and the Cast2 captures. Assumption: other viewers have the same difficulty.
- **Scenarios:** a song with drums plays and the rows move with it; a quiet passage leaves most rows dark; the music stops and the walls go dark within a second or two; the app is opened without Homeboard and the hall is dark and still.
- **Findings:**
  - Silence looks like sound → the viewer cannot tell whether it works → unlit glass goes dark. Blocks the goal.
  - Bass is invisible → the strongest part of the music is missing → brighter blue on dark. Blocks the goal.
  - Two steps, mostly on → loud and quiet look alike → three steps, set higher. Substantial friction.
  - Colour alone could be hard to tell apart → height gives pitch and width gives loudness, so neither depends on colour. No change needed.
- **Proposed framework:** the mockup and the state diagram above. Nothing to commit, undo or configure.
- **Acceptance:** the verification steps below, ending with Will watching a song on the TV.
- **Disposition:** conditional. The switching levels and the frame rate are open until measured.

## Out of scope

Nothing. Sound travelling along the walls was considered and dropped: Will prefers the walls as they are, made clearer.

## Verification

1. Build the level in the Blender container and run `check.py` with the third step added: silence leaves all 24 lights off, and each band alone lights only its own row.
2. Compare engine pictures of silence, bass, treble and all bands, before and after. Every lit row is at least 4.5 times the contrast of its unlit panes.
3. Play three different songs through Homeboard on a Chromecast and record how often each row is at each step. Set the switching levels so that no row stays at one step for most of a song.
4. Measure frame rate on cast1 in the same musical passage, three launches of the current build and three of the new one. The new median is not lower.
5. Will watches a song on the TV and can see the walls follow it.

### Checklist

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [ ] **Tests.** `check.py` updated and run in its container.
- [ ] **Regression guard.** The contrast check in step 2 runs with the level's checks.
- [ ] **Baseline failures.** Named, if any.
- [ ] **Generated files fresh.** The level is rebuilt from a clean tree.
- [ ] **Real target.** Job IDs from the Chromecasts.
- [ ] **Before and after evidence.** Engine pictures and TV captures.
- [ ] **Shared state restored.** Both Chromecasts keep their screensaver choice.
- [ ] **Docs.** The level README, and the poster if its wording no longer fits.
- [ ] **TODO.** Item moved to Done.
- [ ] **Commits.** Only this work's files.
- [ ] **Cleanup.** Test builds and scratch removed.

**Not verified:** nothing is built yet.
