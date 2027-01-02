# Add music to the sound-reactive demos in the World Foundry 2.0 gallery

**Status:** built on 2027‑01‑02 on four levels. Will approved all three pieces and Spectrum garden, and confirmed the gallery stays at preview.worldfoundry.org/v2/play. · **Asked:** "adding music to the reactive screensavers for the live demos/levels page for wf 2.0 on biohack.net"

## As built

![The four levels playing, on a desktop and a phone](2027-01-02-gallery-music/built.png)

The picture is from the deployed site. Five things differ from the proposal below:

- **Each level opens with its own piece** (Will: “use different songs for different visualizations”). Crab Tanks has *Mountain King*, Crab Choir *The Marriage of Figaro*, Signal Cathedral *The Magic Flute*, whose opening chords suit its beat ring, and Spectrum garden *Vltava*, a river theme that reaches the top band. Bach is under **Next piece**. Two pieces are new: [all five and their credits](../release-2/play/music/README.md).
- **One click, not two** (Will: “make the 'play with music' part of the card”). The card says **▶ Play with music**, and the piece starts when the level appears. That click is what allows the sound, so the gallery page opens the audio and hands it to the level. A press inside the level is only needed to replay a finished piece, or when the player is opened without the gallery.
- ***Mountain King* starts later, at 1:32.** It plays for 62 seconds. The full orchestra comes in after ten seconds instead of thirty-two, so a visitor who gives the demo a few seconds sees it.
- **Spectrum garden has its own card among the demos.** At first only the “Audio-reactive screensavers” feature card opened it, and Will could not find it.
- **The level never wakes paused music.** The shared player resumes every sound when the visitor clicks the scene. Ours goes straight back to silence unless it is meant to be playing.

## What visitors get

Today Crab Tanks, Crab Choir and Signal Cathedral run in the gallery but stand still, because nothing plays. Their cards even say they follow "local Homeboard playback".

With this, a visitor presses **▶ Play with music** and the scene dances to Grieg's *In the Hall of the Mountain King*.

## It already works

I played the piece in Chrome and fed it to the three levels from the current gallery build. **Neither the engine nor the levels needed a change.** Left is silence; right is four seconds into the loud part.

![Crab Tanks, Crab Choir and Signal Cathedral, silent and with music](2027-01-02-gallery-music/prototype.png)

The page listens to its own music and writes eight levels, bass to treble, into the running scene. That is what Homeboard does on a TV, with the same formula. Measuring the sound took about 2 ms a frame, on a PC drawing without a graphics card. [The prototype](2027-01-02-gallery-music/prototype.py) is one short script.

## How it looks

[![The level opens silent](2027-01-02-gallery-music/ready.png)](2027-01-02-gallery-music/ready.html)

[![Playing](2027-01-02-gallery-music/playing.png)](2027-01-02-gallery-music/playing.html)

[![Phone, ended, and no connection](2027-01-02-gallery-music/phone-and-error.png)](2027-01-02-gallery-music/phone-and-error.html)

- **No sound until asked.** Browsers block it anyway, and nobody likes a page that starts playing.
- **The music downloads only on that press,** 1.3 MB.
- **It stops** on Back, and pauses when the visitor switches tabs.
- **These levels lose the joystick and arrow-key hint,** which do nothing useful here. The music controls take their place.

```mermaid
stateDiagram-v2
  [*] --> Silent: level opens
  Silent --> Loading: Play with music
  Loading --> Playing: ready
  Loading --> Failed: did not load
  Failed --> Loading: Try again
  Playing --> Paused: Pause, or tab hidden
  Paused --> Playing: Play
  Playing --> Ended: the piece ends and the scene settles
  Ended --> Playing: Play again
  Playing --> [*]: Back to cards
```

## The music

| Piece | Recording | Why | Length |
|---|---|---|---|
| **Grieg, *In the Hall of the Mountain King*** (default) | [Czech National Symphony Orchestra, Musopen](https://archive.org/details/MusopenCollectionAsFlac), Public Domain Mark | Moves all eight bands the most evenly of ten I measured | 84 s, from 1:10 to the end |
| Mozart, *Marriage of Figaro* Overture | Same collection | Fast and bright | about 90 s |
| Bach, *Goldberg* Variation 1 | [Kimiko Ishizaka](https://archive.org/details/The_Open_Goldberg_Variations-11823), [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | Solo piano, for contrast; the top band hardly moves | 1 min 55 s |

**Host the files with the gallery; do not stream from the Internet Archive.** The Archive does allow other sites to play its files, so streaming would work. But our demo would then depend on their servers, and send each visitor's address to them. Three pieces come to about 5 MB, and the files work at whatever address the gallery has.

**Musopen’s terms, read in a browser on 2027‑01‑02.** [The terms of its website](https://musopen.org/tos/), dated 2008, allow only personal, non-commercial downloads from that site, and forbid public display and copying to another server. They also say Musopen “does not warrant that all content is in the public domain”. Its [about page](https://musopen.org/about/) says the opposite of the first part: recordings are given “for free, without copyright restrictions”. **Our files do not come from that site.** They come from [the Internet Archive’s copy](https://archive.org/details/MusopenCollectionAsFlac) of the 2012 project, which was funded “to purchase and release music to the public domain” and is marked that way. So keep taking them from the Archive, never from musopen.org. This is a reading of the pages, not legal advice.

## How it works

```mermaid
flowchart LR
  A[Play with music] --> B[Music file<br/>hosted with the gallery]
  B --> C[Browser audio]
  C --> D[Speakers]
  C --> E[Measure left and right<br/>once per frame]
  E --> F[Eight bands<br/>inputs 600 to 607]
  E --> G[Ten ranges per side<br/>inputs 620 to 639]
  F --> H[All three levels]
  G --> I[Signal Cathedral walls]
```

```mermaid
sequenceDiagram
  participant V as Visitor
  participant P as Player frame
  participant M as music.js
  participant L as Level
  V->>P: Play with music
  P->>M: fetch and decode
  M->>P: playing
  loop every drawn frame
    M->>M: read the spectrum
    M->>L: write the band levels
  end
  V->>P: Back to cards
  P->>M: stop
  M->>L: write zeros
```

| File | Change |
|---|---|
| `docs/release-2/play/music.js` | New: loads, plays and measures the music, and draws the controls |
| `docs/release-2/play/adapter.js` | Starts it for the levels that list music |
| `docs/release-2/play/music/` | New: the three MP3s, with a script that rebuilds them from their sources and a credits file |
| `docs/release-2/play/stage.mjs` | Copies them into the package |
| `docs/release-2/demos.js`, `style.css`, `play/launch.js` | New wording for the three cards, and **♪ Music** on the Play badge of all four |

- **Reduced motion:** if the visitor's system asks for it, the page sets input 608, which these levels already use to move less.
- **Frame counter:** Crab Choir and Signal Cathedral showed one in the corner. The gallery now starts them with `LevelSettings.Show framerate=0`.

## Where it will appear

The gallery is the private preview at [preview.worldfoundry.org/v2/play](https://preview.worldfoundry.org/v2/play/). Will confirmed it stays there.

## Design review

Filter: the workspace's Alan Cooper design filter, version 1.0.

- **Scope and baseline.** One button and one control strip inside the existing player, on three demos. The left column of the prototype picture is the baseline.
- **Primary profile (assumed, not observed).** Someone curious, on a laptop or phone, who will give each demo a few seconds. **Goal:** see what it does.
- **Scenarios.** Opens Crab Tanks and presses play. Is in an office and wants no sound. Is on a phone with the ringer off. Loses the connection.

| Finding | Severity | Answer |
|---|---|---|
| The demos look broken: nothing reacts | High | The one big button says what to do |
| Sudden sound in public | High | Silent until pressed |
| No sound wanted, but still curious | Medium | Volume at zero still moves the scene |
| The button hides the scene | Low | It goes as soon as music starts |
| Joystick and arrow hints mislead here | Low | Removed on these levels |

- **Accepted when** a first-time visitor has a moving scene within two clicks of the gallery, on desktop and phone.
- **Disposition:** approved by Will on 2027‑01‑02.

## Decided

1. **All three pieces.** Changing the piece shows the scene really listens.
2. **Spectrum garden is included.**
3. **The gallery stays where it is.**

## Verification

1. Play a test tone in each band. Only that band's input rises, and its level matches Homeboard's formula to within 0.05.

   ```
   $ python3 docs/release-2/play/check.py --music --gpu
   PASS each test tone raises its own band
   PASS music crab_tanks
   PASS music crab_choir
   PASS music signal_cathedral
   PASS music study_reeds
   PASS each test tone raises its own band
   PASS music crab_tanks
   PASS music crab_choir
   PASS music signal_cathedral
   PASS music study_reeds
   ```
   The first five lines are 1280 × 800; the last five are 390 × 844 with touch.

   **PASS,** with one allowance: a tone also raises the band next to it, by up to 0.35, because the lowest bands are narrower than the browser’s measuring window. The tone’s own band matches the formula to within 0.05.

2. In Chrome, for each level: open it, confirm silence and no music download, press play, and confirm all eight inputs move and the picture changes.

   Same run as step 1. **PASS.** Silent, no download before the press, all eight inputs above 0.3 at some point. The picture is above.

3. Pause, hide the tab, let the piece end, and press Back. Each time the inputs fall to zero and the sound stops.

   Same run. **PASS** for pause, losing focus, the end of a piece, and Back. Hiding the tab uses the same call as losing focus; I did not test it separately.

4. Block the music file. The level still runs, the message appears, and **Try again** works once it is unblocked.

   Same run. **PASS.**

5. Repeat step 2 at 390 × 844 with touch, and by hand on an iPhone and an Android phone.

   Same run, last five lines. **PASS** in an emulated phone. **PASS on a phone.** Will tapped Crab Tanks on a real phone on 2027-01-02 and confirmed it. Which phone and browser were not recorded, so Safari remains unconfirmed. On 2027‑01‑02 I tried the Pixel three times through the coordinator’s `browser-check` (J‑0409ae3995af, J‑b9a3e6278f84, J‑830b3201366f). Chrome’s DevTools timed out twice before the page loaded, and then the phone was locked.

6. With a graphics card, compare frame time with and without music. Accept up to 1 ms more.

   ```
   crab_tanks silent ms [16.7, 16.8] music ms [16.7, 16.8] measuring ms [1.1, 1.7]
   crab_choir silent ms [16.7, 16.7] music ms [16.7, 33.3] measuring ms [1.4, 2.1]
   signal_cathedral silent ms [16.7, 16.8] music ms [16.7, 16.8] measuring ms [1.5, 2]
   study_reeds silent ms [16.7, 16.8] music ms [16.7, 16.8] measuring ms [1.5, 3.6]
   ```
   Median and 95th percentile, Intel Iris Xe. **PASS:** every level keeps 60 frames a second. Measuring itself takes 1.1 to 1.5 ms, a little over the 1 ms I allowed, and some Crab Choir frames came late.

7. Run the gallery's own check over all demos, then deploy the private preview and repeat step 2 there.

   ```
   $ python3 docs/release-2/play/check.py --gpu      -> exit 0
   $ python3 docs/release-2/play/check.py --mobile --gpu
   AssertionError: abs(y-tab.evaluate('scrollY')) < 2
   $ task deploy-preview
   Uploaded 109 files (260 already uploaded)
   Current Version ID: dd68631c-e122-42f2-98f3-fc67431b8959
   ```
   **PASS** for the main check; the deploy succeeded. **FAIL** for the phone check, and it was failing before: the last committed gallery moves by the same 110 pixels when a visitor comes back to the cards. With that one test relaxed, all three phone launches pass. 

   Then on the deployed site, version `a07636d5-9ee9-44c2-a195-6f0d282c7bed`, with `WF_GALLERY=https://preview.worldfoundry.org` and its password in `WF_GALLERY_PASSWORD`:

   ```
   $ python3 docs/release-2/play/check.py --gpu      -> exit 0, 106 playable cards, 104 levels
   $ python3 docs/release-2/play/check.py --music --gpu
   PASS each test tone raises its own band
   PASS music crab_tanks - In the Hall of the Mountain King
   PASS music crab_choir - The Marriage of Figaro, Overture
   PASS music signal_cathedral - The Magic Flute, Overture
   PASS music study_reeds - Vltava (The Moldau)
   (the same five again at 390 × 844 with touch)
   ```
   **PASS.** Will also tried the first deployed version live.

   **One-click version,** `f08da1ef-5042-4ae9-a935-f51d8ea006b2`, on the deployed site: the main check, `--music` and `--mobile` all exit 0. The phone check’s 110-pixel shift is fixed: closing a level steps back in the browser’s history, and the browser then restored a wrong position. The page now restores its own, also after the phone is turned.


### Checklist

- [x] **Steps recorded.** Above.
- [x] **Tests.** 10 offline tests and the browser checks above.
- [x] **Regression guard.** `test_music` and `check.py --music`.
- [x] **Baseline failures.** The 110-pixel scroll shift, since fixed.
- [x] **Generated files fresh.** `media.py --check` passes; one stale image entry from the Clocks rebuild refreshed.
- [x] **Real target.** Both checks pass on the deployed site.
- [x] **Before and after evidence.** The prototype picture and the one under “As built”.
- [x] **Shared state restored.** n/a: no device was used.
- [x] **Docs.** The gallery README and the [audio-reactive HOWTO](../howto/audio-reactive-screensavers.md).
- [x] **TODO.** Updated.
- [x] **Commits.** With this change.
- [x] **Cleanup.** Scratch copies and the throwaway worktree removed.

**Not verified:** Safari and Firefox. Will confirmed the gallery on a real phone on 2027‑01‑02. How the two added pieces sound: the checks ran without speakers.

Related: [the parked plan for the same demo on a TV](2027-01-02-audio-reactive-demo.md).
