# Show off the audio-reactive screensavers with free classical music

**Status:** parked by Will 2027‑01‑02. Nothing is built. · **Asked:** "we need some way to demonstrate the audio reactive screensavers / where can we stream royalty-free music from? (classical)"

## Short answer

**Use the [Musopen collection on the Internet Archive](https://archive.org/details/MusopenCollectionAsFlac).** It has full orchestral recordings, labelled public domain, as direct MP3 and FLAC files over HTTPS.

**Use Grieg's *In the Hall of the Mountain King* as the demo piece.** It starts almost silent and ends with everything moving, in 2 minutes 34 seconds.

I suggest three steps:

1. **Now, no code:** play that file in Homeboard and start the screensaver.
2. **Then a button:** **Preview with music** in Homeboard's screensaver list, with the piece built in.
3. **Then a clip with sound** for the World Foundry 2.0 page, where the clips are silent today.

## Where the music can come from

Checked 2027‑01‑02. Every recording has its own rights, separate from the composer's, so the label that counts is the one on the recording.

| Source | What it has | Label on the recording | Use it for |
|---|---|---|---|
| [Musopen collection](https://archive.org/details/MusopenCollectionAsFlac) | 145 tracks: Beethoven, Brahms, Grieg, Mozart, Smetana, Tchaikovsky and more | Public Domain Mark | **The demo, and the video** |
| [Open Goldberg Variations](https://archive.org/details/The_Open_Goldberg_Variations-11823) | Bach on piano, Kimiko Ishizaka | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | The clearest licence; a quiet piece |
| [Musopen Chopin](https://archive.org/details/musopen-chopin) | Chopin on piano, 104 tracks | CC0 | More piano |
| [Public Domain Classical](https://radio.publicdomainproject.org/de/index.html) | A live radio station | The station says public domain | **Not usable today:** it did not answer from here, and it is listed only as `http`, which Homeboard refuses |
| Homeboard's own radio search | Thousands of stations | Licensed for listening | Trying it at home, never in a video |

- **CC0 and the Public Domain Mark differ.** CC0 is the performer giving up their rights. The Mark is a label saying the rights are already gone. Musopen [paid for these recordings in order to release them](https://archive.org/details/MusopenCollectionAsFlac), so I am comfortable with it, but CC0 is the stronger paper.
- **Musopen's own terms are unread.** [Its site](https://musopen.org/) blocks automated readers. Someone should open its terms in a browser before we publish a video.
- **YouTube may still flag it.** Its matching can mistake a free recording for a commercial one. Keep the source link to answer a claim.

## Why this piece

I ran ten recordings through Homeboard's own band formula and took each one's best minute. "Swing" is how far a band moves, from 0 to 1.

| Piece | Average swing, eight bands | Weakest band |
|---|---|---|
| **Grieg, *In the Hall of the Mountain King*** | **0.63** | **0.48** |
| Beethoven, *Egmont* Overture | 0.62 | 0.36 |
| Mozart, *Magic Flute* Overture | 0.58 | 0.37 |
| Mozart, *Marriage of Figaro* Overture | 0.54 | 0.37 |
| Bach, *Goldberg* Variation 1 (piano) | 0.34 | 0.05 |

Piano leaves the top band almost still, so one wall or one crab never moves.

[![Eight bands over the whole piece](2027-01-02-audio-reactive-demo/mountain-king.png)](2027-01-02-audio-reactive-demo/mountain-king.html)

The first 70 seconds are too quiet to show much. **The demo starts at 1:10** and runs 84 s to the end: a minute of building, then the full orchestra.

## Step 1: try it now

1. On your phone, download [the MP3, 3.3 MB](https://archive.org/download/MusopenCollectionAsFlac/Greig_PeerGynt/EdvardGrieg-PeerGyntSuiteNo.1Op.46-04-InTheHallOfTheMountainKing.mp3).
2. In the browser, open the TV's paired page and choose **Stream from phone**.
3. On the TV, skip to 1:10. Open **Home settings → Screensaver → WF Crab Tanks → Preview**.

WF Crab Choir and WF Signal Cathedral work the same way. So do Homeboard's own Aurora and Tile Echo.

## Step 2: Preview with music

Today, previewing one of these with nothing playing shows a still scene. Nothing tells you it needs sound.

[![The new button](2027-01-02-audio-reactive-demo/picker-quiet.png)](2027-01-02-audio-reactive-demo/picker-quiet.html)

[![When your own music is playing](2027-01-02-audio-reactive-demo/picker-playing.png)](2027-01-02-audio-reactive-demo/picker-playing.html)

[![The demo](2027-01-02-audio-reactive-demo/demo.png)](2027-01-02-audio-reactive-demo/demo.html)

```mermaid
flowchart TD
  A[Choose a screensaver<br/>that reacts to sound] --> B{Is Homeboard<br/>playing something?}
  B -- yes --> C[Preview<br/>reacts to your music]
  B -- no --> D[Preview<br/>quiet scene]
  B -- no --> E[Preview with music]
  E --> F[Built-in piece plays from 1:10<br/>and the scene opens]
  F --> G[Piece ends or Back:<br/>sound stops, same row again]
```

- **Built into Homeboard, not streamed.** The 84 s are about 1.3 MB at 128 kbps. It starts at once, works offline, and does not lean on the Internet Archive's servers.
- **It uses the normal player,** because the screensavers read the sound from there. The demo stays out of the queue, history and favorites.
- **It never changes the volume.** If music is muted, the scene still moves, and the line under the buttons says **Music is muted**.

```mermaid
sequenceDiagram
  participant You
  participant Picker as Homeboard picker
  participant Player as Homeboard player
  participant Scene as Screensaver app
  You->>Picker: Preview with music
  Picker->>Player: play the demo piece from 1:10
  Player-->>Picker: playing
  Picker->>Scene: open, with the audio session
  loop about every 50 ms
    Scene->>Picker: request levels
    Picker-->>Scene: eight bands
  end
  You->>Scene: Back
  Scene-->>Picker: closed
  Picker->>Player: stop and clear the demo
```

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Starting: Preview with music
  Starting --> Demo: player reports playing
  Starting --> Idle: cannot play, say so in the picker
  Demo --> Idle: Back, or the piece ends
  Demo --> Yours: a phone sends other music
  Yours --> Idle: Back, and your music keeps playing
```

**Where it goes:** `ScreensaverPicker`, the music player and `CrabChoirSession` in Homeboard. World Foundry levels do not change.

## Step 3: a clip with sound

Record each screensaver on a Chromecast playing the demo, then lay the original recording under the picture and line them up on the first loud chord. Put the clips on the World Foundry 2.0 page, silent until someone presses play, with the credit beside them.

## Design review

Filter: the workspace's Alan Cooper design filter, version 1.0.

- **Scope and baseline.** One button and one line of text in Homeboard's screensaver list. Baseline: [the picker on cast1](../diagnostics/2027-01-01-crab-tanks/verification/cast1/picker.png).
- **Primary profile (assumed, not observed).** Someone showing the TV to a guest, remote in hand. **Goal:** see the screensaver dance within seconds.
- **Scenarios.** Nothing playing, wants the show. Music already playing. TV muted. A phone sends a song mid-demo.

| Finding | Severity | Answer |
|---|---|---|
| A quiet preview looks broken | High | A button that says what it does |
| Finding and starting a song first takes about ten presses | High | One press, built in |
| Sudden sound in a quiet room | Medium | The button says it plays music; volume is never raised |
| A demo could replace someone's music | High | The button is gone while anything plays or is paused |
| A fourth button crowds the row in debug builds, which have Inspect audio | Low | It wraps to a second line |

- **Accepted when** a first-time viewer gets from the list to a moving scene in one press, and Back leaves the TV as it was.
- **Disposition:** ready for your review.

## Your call

1. **The piece:** *Mountain King*? It is the best by measurement and most people know it.
2. **Built in or streamed?** I suggest built in.
3. **How far?** I suggest steps 1 and 2 first, then the clips.

## Verification

1. Unit test: the button shows only for screensavers that react to sound, and only when nothing is playing or paused.
2. Unit test: starting and ending the demo leaves the queue, history, favorites and volume unchanged.
3. On cast1 and cast2, for each of the three World Foundry screensavers: press the button, record 90 s, and confirm all eight bands move. Back returns to the same row with no sound.
4. Send a song from a phone during the demo. The song plays, and goes on after Back.
5. Repeat step 3 with the network off.
6. Play each finished clip and confirm the picture matches the sound to within 100 ms.

### Checklist

- [ ] **Steps recorded.**
- [ ] **Tests.**
- [ ] **Regression guard.**
- [ ] **Baseline failures.**
- [ ] **Generated files fresh.**
- [ ] **Real target.**
- [ ] **Before and after evidence.**
- [ ] **Shared state restored.**
- [ ] **Docs.** Homeboard's screensaver guide, its credits and the [audio-reactive HOWTO](../howto/audio-reactive-screensavers.md).
- [ ] **TODO.**
- [ ] **Commits.**
- [ ] **Cleanup.**

**Not verified:** step 1 has not been tried on a TV. The measurements come from a copy of Homeboard's formula run on this PC, not from Homeboard. Musopen's terms page is unread.
