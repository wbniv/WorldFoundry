# Add music to the sound-reactive demos in the World Foundry 2.0 gallery

**Status:** proposed. A prototype works on this PC; nothing is added to the gallery. · **Asked:** "adding music to the reactive screensavers for the live demos/levels page for wf 2.0 on biohack.net"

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

**Before the gallery is public,** someone should read [Musopen's terms](https://musopen.org/) in a browser. Its site blocks automated readers. The collection's page says the recordings were paid for in order to release them to the public domain.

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
| `docs/release-2/demos.js` | New wording for the three cards, and a **♪ With music** badge |

- **Spectrum garden can join them.** It is hidden today because it needed Homeboard. It reads the same eight inputs, so it should work here too; I have not tried it.
- **Reduced motion:** if the visitor's system asks for it, the page sets input 608, which these levels already use to move less.
- **Frame counter:** Crab Choir and Signal Cathedral show one in the corner. I would turn it off in the gallery.

## Where it will appear

The gallery I found is the private preview at [preview.worldfoundry.org/v2/play](https://preview.worldfoundry.org/v2/play/). biohack.net itself only links to the older v1 levels. Everything here travels with the gallery, so it works on biohack.net too if you move it there. **Moving it is not part of this plan.**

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
- **Disposition:** ready for your review.

## Your call

1. **Three pieces, or just *Mountain King*?** I suggest all three; changing the piece shows the scene really listens.
2. **Add Spectrum garden?** I suggest yes, if it works as expected.
3. **Is biohack.net where you want the gallery to live?** I would build this in the gallery as it is, and treat a move separately.

## Verification

1. Play a test tone in each band. Only that band's input rises, and its level matches Homeboard's formula to within 0.05.
2. In Chrome, for each level: open it, confirm silence and no music download, press play, and confirm all eight inputs move and the picture changes.
3. Pause, hide the tab, let the piece end, and press Back. Each time the inputs fall to zero and the sound stops.
4. Block the music file. The level still runs, the message appears, and **Try again** works once it is unblocked.
5. Repeat step 2 at 390 × 844 with touch, and by hand on an iPhone and an Android phone.
6. With a graphics card, compare frame time with and without music. Accept up to 1 ms more.
7. Run the gallery's own check over all demos, then deploy the private preview and repeat step 2 there.

### Checklist

- [ ] **Steps recorded.**
- [ ] **Tests.**
- [ ] **Regression guard.**
- [ ] **Baseline failures.**
- [ ] **Generated files fresh.**
- [ ] **Real target.**
- [ ] **Before and after evidence.**
- [ ] **Shared state restored.**
- [ ] **Docs.** The gallery README and the [audio-reactive HOWTO](../howto/audio-reactive-screensavers.md).
- [ ] **TODO.**
- [ ] **Commits.**
- [ ] **Cleanup.**

**Not verified:** Safari, Firefox and real phones. Frame rate with a graphics card. Spectrum garden in a browser. How it sounds: the prototype ran without speakers.

Related: [the parked plan for the same demo on a TV](2027-01-02-audio-reactive-demo.md).
