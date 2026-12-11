#!/usr/bin/env python3
"""Build the Yule Lads' Cove progress-bar investigation.

Writes, from the one table below:
  ../2026-12-11-yule-lads-cove-progress-bars.md   the write-up with the 50 options
  gallery.html                                    a self-contained animated gallery (inline CSS and JS)

Usage: python3 build_gallery.py        (no arguments; -h shows this text)
"""
import html
import json
import sys
from pathlib import Path

if len(sys.argv) > 1:
    print(__doc__)
    sys.exit(0)

HERE = Path(__file__).resolve().parent
MD = HERE.parent / "2026-12-11-yule-lads-cove-progress-bars.md"

# Theme palette (the scene's own colours: turf, basalt, sea, aurora, lava, candle light, wool, snow).
C = dict(
    turf=("#26341f", "#6fae45", "#d8f0a8"),
    basalt=("#25272d", "#5b6070", "#c9cfdd"),
    sea=("#10293d", "#2f8fc8", "#bfe6ff"),
    aurora=("#12202b", "#3ddc97", "#a78bfa"),
    lava=("#2a1410", "#ff6a1a", "#ffd27a"),
    candle=("#2a2012", "#ffcf5a", "#fff3c2"),
    wool=("#2d2a26", "#efe6d2", "#c9a46a"),
    snow=("#1b2230", "#f4f8ff", "#9ec5ff"),
    lupine=("#241a33", "#8d5fe0", "#e2c8ff"),
    house=("#2b1512", "#c4392c", "#ffd9a0"),
    wood=("#241a12", "#a8713a", "#f1d39a"),
    milk=("#1b2630", "#f2f6fa", "#9fc2e8"),
    rune=("#1e1b16", "#d9b45a", "#fff0b8"),
    gold=("#15161a", "#e0b84e", "#fff1b0"),
)

# (group, name, mech, glyph, palette, n, ambient/idea note, theme basis, cost)
# mech: bar seg ring steps wave trail stitch grow fuse dial
A, B, Cc, D, E = ("The thirteen Lads", "Village and place", "Christmas craft and food",
                  "Folklore and weather", "Clock and runes")
OPTIONS = [
    # A: the thirteen Lads, one option each, from the plan's prop-and-action table
    (A, "Stekkjastaur: stiff-legged climb", "steps", "🐑", "wool", 13, "The sheep-cote Lad takes high, awkward steps up thirteen stairs.", "Crook and stiff legs", "cheap"),
    (A, "Giljagaur: the milk pail fills", "wave", "🥛", "milk", 0, "Milk rises along the pail with a rippling edge.", "Milk pail, peeks from behind it", "cheap"),
    (A, "Stúfur: the broad pan", "bar", "🍳", "wood", 0, "A short, thick bar; the pan rides the front and tips as it fills.", "Short figure with a broad pan", "cheap"),
    (A, "Þvörusleikir: the long spoon", "bar", "🥄", "wood", 0, "The spoon licks its way along the bar.", "Oversized wooden spoon", "cheap"),
    (A, "Pottasleikir: the pot rim", "ring", "🍲", "house", 0, "A ring fills like scraping round a pot; the pot sits at the head.", "Pot as wide as his middle", "cheap"),
    (A, "Askasleikir: the covered bowl", "seg", "🥣", "wood", 13, "Thirteen bowls; each lid lifts and the bowl fills.", "Covered wooden bowl", "medium"),
    (A, "Hurðaskellir: doors slam shut", "seg", "🚪", "house", 13, "Thirteen little doors swing shut one by one.", "Portable little door", "medium"),
    (A, "Skyrgámur: the skyr tub", "wave", "🍨", "milk", 0, "A skyr tub fills with a thick, slow surface.", "Big skyr tub and spoon", "cheap"),
    (A, "Bjúgnakrækir: reeling in the sausage", "bar", "🌭", "house", 0, "The sausage is reeled in along a pole toward the end.", "Curved sausage on a pole", "cheap"),
    (A, "Gluggagægir: windows light up", "seg", "🪟", "candle", 13, "Thirteen windows light as the Peeper looks through each in turn.", "Small window frame, peeks side to side", "medium"),
    (A, "Gáttaþefur: following the scent", "trail", "👃", "wool", 0, "A scent trail of dots; the long nose follows it.", "Long nose and loaf", "cheap"),
    (A, "Ketkrókur: the long hook", "bar", "🪝", "basalt", 0, "The hook raises a parcel along the bar.", "Long hook with a small parcel", "cheap"),
    (A, "Kertasníkir: thirteen candles", "seg", "🕯️", "candle", 13, "One candle per Lad lights in turn; the last is the Candle Beggar's.", "Tall candle lantern", "medium"),
    # B: village and place
    (B, "Turf-house windows", "seg", "🏡", "house", 13, "The row of thirteen turf houses lights its windows one by one, as at night in the scene.", "The cuckoo-clock village row", "medium"),
    (B, "Puffin in flight", "bar", "🐦", "sea", 0, "A puffin skims the bar, wing-beat bob, with a wake behind it.", "The puffin that calls the hour", "cheap"),
    (B, "Pufflings to the sea", "trail", "🐦", "sea", 0, "Footprints lead down the shore; the puffling waddles after them.", "Westman Islands puffling rescue", "cheap"),
    (B, "Fishing boat on the swell", "wave", "⛵", "sea", 0, "The boat rides the waterline as the swell fills the bar.", "The boat at the pier", "cheap"),
    (B, "Pier, laid continuously", "pier", "", "wood", 0, "One unbroken deck grows out over the water on pilings, with a rope rail and a lantern at the end.", "The wooden pier", "medium"),
    (B, "Waterfall", "wave", "💧", "milk", 0, "White water falls into the bar; a mist glyph hovers at the head.", "The waterfall behind the village", "cheap"),
    (B, "Basalt columns", "grow", "", "basalt", 24, "Columns of different heights rise left to right like the cliff behind the village.", "Dark basalt cliff", "medium"),
    (B, "Volcano glow", "fuse", "🌋", "lava", 0, "Lava creeps along a crack; embers drift up from the head.", "Volcano on the horizon", "medium"),
    (B, "Aurora ribbon", "bar", "✨", "aurora", 0, "A green-to-violet ribbon with a slow shimmer; good for unknown progress.", "Northern lights in the night version", "cheap"),
    (B, "Lupine meadow", "grow", "", "lupine", 18, "Lupine stems grow and bloom across the bar.", "Purple lupines in the foreground", "medium"),
    (B, "Black-sand footprints", "trail", "👣", "basalt", 0, "Footprints appear along a black beach.", "Black volcanic sand", "cheap"),
    (B, "Sheep round-up", "trail", "🐑", "turf", 0, "A flock is gathered along the path toward the fold.", "Autumn sheep round-up (réttir)", "cheap"),
    # C: Christmas craft and food
    (Cc, "Laufabrauð lace", "stitch", "🍃", "wool", 0, "A leaf-bread pattern is cut across the bar in rows.", "Leaf bread, Icelandic Christmas", "medium"),
    (Cc, "Lopapeysa yoke", "stitch", "🧶", "wool", 0, "Knitted yoke bands appear row by row.", "Icelandic wool sweater pattern", "medium"),
    (Cc, "Advent wreath", "seg", "🕯️", "candle", 4, "Four candles, lit in turn.", "Advent wreath", "cheap"),
    (Cc, "Smoked lamb", "fuse", "🍖", "wood", 0, "A smoke line runs along the rafters toward the joint.", "Hangikjöt, Christmas dish", "cheap"),
    (Cc, "Shoes on the sill", "seg", "👟", "snow", 13, "Thirteen shoes on a sill; each gets its small gift.", "Children's shoes in the window", "medium"),
    (Cc, "Book flood", "grow", "", "wood", 13, "A shelf of book spines fills in different colours.", "Jólabókaflóð, the Christmas book flood", "medium"),
    (Cc, "Lantern path", "trail", "🏮", "candle", 0, "Lanterns light along the cobbled path to the door.", "The lit cobbled path in the night art", "cheap"),
    (Cc, "Star lamps", "seg", "⭐", "candle", 24, "Twenty-four window stars light, one per hour of the dial.", "Advent star lamps", "medium"),
    # D: folklore and weather
    (D, "Grýla's cauldron", "ring", "🍲", "house", 0, "A bubbling cauldron ring; the bubbles never stop even when progress holds.", "Grýla, the Lads' mother", "cheap"),
    (D, "The Yule Cat", "trail", "🐈‍⬛", "basalt", 0, "Paw prints cross the snow; the cat follows.", "Jólakötturinn", "cheap"),
    (D, "Hidden-folk stones", "seg", "🪨", "basalt", 13, "Stones glow in turn, as the hidden folk's homes.", "Huldufólk lore", "medium"),
    (D, "Stars appear", "seg", "✨", "snow", 24, "Twenty-four stars come out in the dark.", "Long winter nights", "medium"),
    (D, "Snow drifts", "grow", "", "snow", 30, "Snow drifts build up along the ground.", "Winter at the cove", "medium"),
    (D, "Hot-spring steam", "wave", "♨️", "sea", 0, "Warm water fills the bar and steam rises from the head.", "Geothermal pools", "medium"),
    (D, "Low winter sun", "dial", "☀️", "lava", 24, "A short arc: the sun rises and sets over twenty-four ticks.", "Short December day", "cheap"),
    # E: clock and runes
    (E, "Rune dial sweep", "dial", "ᚠ", "rune", 24, "A hand sweeps a twenty-four-tick dial with a rune at its centre; it matches the dial's default style.", "Runes as the default numerals", "cheap"),
    (E, "Rune inscription", "seg", "ᚱ", "rune", 24, "Twenty-four runes light in order along a carved line.", "The 24-rune dial idea", "medium"),
    (E, "Cuckoo hand", "dial", "🕰️", "wood", 12, "A clock hand sweeps; the puffin pops out at the end.", "Cuckoo clock", "cheap"),
    (E, "Pendulum count", "steps", "⚖️", "gold", 13, "A pendulum ticks as thirteen steps are climbed.", "Clock mechanism", "cheap"),
    (E, "Thirteen chimes", "seg", "🔔", "gold", 13, "Thirteen bell strokes, one per Lad.", "The hourly procession", "medium"),
    (E, "Puffin door", "bar", "🐦", "wood", 0, "A plain bar; at the end the little door opens and the puffin pops out.", "The puffin's door above the clock", "cheap"),
    (E, "Sundial shadow", "dial", "🧭", "gold", 24, "A shadow sweeps the dial; nothing else moves.", "Time without a clock", "cheap"),
    (E, "Parade of Lads", "trail", "🧙", "house", 0, "Thirteen small figures march in a line; the leader is the progress.", "The hourly procession", "medium"),
    (E, "Lantern dial", "dial", "🏮", "candle", 24, "Twenty-four lanterns around a dial light in turn.", "Lit dial at night", "medium"),
    (E, "Plain Nordic line", "bar", "", "gold", 0, "A thin gold line on dark: the neutral control for comparison.", "Control", "cheap"),
]
assert len(OPTIONS) == 50, len(OPTIONS)

data = []
for i, (grp, name, mech, glyph, pal, n, note, basis, cost) in enumerate(OPTIONS, 1):
    t, f, a = C[pal]
    data.append(dict(i=i, g=grp, name=name, mech=mech, glyph=glyph, c=[t, f, a], n=n, note=note, basis=basis, cost=cost))

# ---------------------------------------------------------------- markdown
rows = "\n".join(
    f"| {d['i']} | {d['name']} | {d['mech']} | {d['basis']} | {d['cost']} |" for d in data
)
groups = {}
for d in data:
    groups.setdefault(d["g"], []).append(d["i"])
group_lines = "\n".join(f"- **{g}**: options {v[0]} to {v[-1]}" for g, v in groups.items())

MD.write_text(f"""# Yule Lads' Cove: fifty progress-bar options

**Date:** 2026‑12‑11
**Status:** options for review, nothing built; pick one (or a short list) and it becomes a TODO item.
**Gallery:** [open the animated gallery](2026-12-11-yule-lads-cove-progress-bars/gallery.html). It shows all fifty running, with a progress slider and a simulated load that stalls, so you can see how each one behaves when progress holds still.

## What is being chosen

Yule Lads' Cove shows loading artwork from the moment it is selected until the first complete frame is presented (the concept art `village-day.png`, being wired by a separate task; see [the Gompa loading-screen plan](../plans/2026-12-06-gompa-loading-screen.md) for the mechanism). Over that art, a dark translucent panel along the lower edge carries the title and a progress indicator. Cloudgate Gompa's indicator is waving prayer flags. This note lists fifty themed alternatives for this level.

## Constraints every option has to meet

These come from the Gompa plan and from what the engine reports:

1. **Progress is not total time.** The engine reports measured permanent-asset counts when it has them, and unknown phases otherwise. A bar must not pretend a count is overall progress, so every option needs an honest form when progress is unknown.
2. **Ambient motion is independent of progress.** The Gompa wheels and flags keep moving while the value holds; so do all fifty here (a bob, a shimmer, a bubble, a flame). The gallery's "hold progress" switch shows it.
3. **Cheap to draw.** The earlier cast1 test saw the overlay's draw callbacks fall to about 15 per second with a single animation timer, and the level itself must load at the same time. All fifty are 2D shapes and glyphs; the *cost* column is my estimate (cheap: one fill and one sprite; medium: a few dozen shapes or small particles), not a measurement.
4. **Legible on the TV.** cast1 is a 1080p television; the Pixel and the tablet are close-up. Each option needs to read at a glance in a bar about 14 px of a 64 px strip at the gallery's scale, which is roughly the real proportion.
5. **Theme.** Each draws on something in the level: the thirteen Yule Lads, the turf houses, the puffin, the cliff, the sea, the aurora, Icelandic Christmas craft and food, the folklore, or the clock and its runes.

## The fifty

{group_lines}

| # | Option | Style | Theme basis | Cost |
|--:|---|---|---|---|
{rows}

*Style* is the drawing method in the gallery: `bar` (a fill with a rider), `seg` (segments lit in turn), `ring`, `steps`, `wave` (liquid edge), `trail` (dots with a walker), `stitch` (knitted rows), `grow` (columns), `fuse` (a burning line), `pier` (a continuous deck on pilings) and `dial` (ticks and a hand). Many options share a method and differ in art, so the real work in picking one is the art, not the code.

## Twenty variations on each of nine of them

Will asked on 2026‑12‑11 for twenty variations on each of: puffin in flight, pufflings to the sea, fishing boat, volcano glow (more colour cycling), aurora ribbon (more colour animation), lace, Grýla's cauldron and the rune inscription (showing the runes), and for a continuous pier. Later the same day Will asked for a ninth set, fishing boats where the water itself is the progress (no bar), and for the rune set to be redone so the runes carry the progress. They are in a second gallery: [open the 180 variations](2026-12-11-yule-lads-cove-progress-bars/variations.html).

| Idea | What varies across the twenty |
|---|---|
| Puffin in flight | A drawn puffin (wings beat) over day, dusk, night, aurora, fog, rain and snow skies; low skim, cruise, swoop, dive and loop paths; pairs, a V and a flock; wake, ribbon, feather, spray, bubble and glow trails; one with a fish |
| Pufflings to the sea | One, two or five pufflings; sand, black sand, snow and rock; footprints, glowing prints, a box carry, a torch beam, streetlights, a moon, tide and wave effects, a parent overhead, a dawn that brightens with progress |
| Fishing boat | Trawler, rowboat, longship, cutter and sailboat; day, dusk, night, storm, fog, aurora and ice; gull escort, nets, a fleet, whale spout, lighthouse beam, foghorn rings, harbour arrival, a boat towing the progress ribbon |
| Volcano glow | Fixed, oscillating, pulsing, cooling, rainbow, two-tone and blue-edged colour cycles; embers, a fountain, lava-lamp blobs, ash, smoke, halo, heat haze, crater rings, a diagonal river, basalt columns and a cinder cone |
| Aurora ribbon | Hue drift, full-spectrum cycling, curtains of rays, red and blue auroras, a wavy ribbon, layers, corona, spiral, reflection, sparkle, bands, veil, a split-colour head and neon |
| Lace | Twenty cut patterns in a leaf-bread strip: diamonds, leaves, scallops, zigzag, snowflake, fishbone, waves, hearts, stars, runes, lattice, flowers, pine, spiral, triangles, fret, crescents, braid, holly and cross-hatch; a knife cuts at the head |
| Grýla's cauldron | Stew, green and purple brews, golden broth, skyr, a stirring ladle, big bubbles, steam, roaring fire, a hanging pot, two pots, embers, overflow, sparkle, a progress ring, a fire bar, a night camp, a rune circle, the Yule Cat's eyes and thirteen bubbles |
| Rune inscription (redone) | The runes themselves are the progress, so almost none has a separate bar: gold inlay, strokes carved bottom-up, frost, ignition, a ring, a marquee past a pointer, a burned wooden staff, a growing bindrune, runes as vessels, flipping tiles, a magnifier, aurora colours, sunk stone, sand drawing, converging sparks, a comet, the 16 Younger Futhark, a constellation, a big rune with its name, and one single rune with a thin line (the only one that keeps a bar) |
| Fishing boat: the water is the progress | No bar: the sea rises, a tide floods a harbour bed, a rock pool, a lock, a porthole, a bottle, a glacier lagoon, a fjord, a dawn sweeping across the water, whitecaps spreading, ripple rings, a waterfall pour, a river, a canal staircase, tidal flats, a moon tide, a fish tank, lifting fog, melting ice and a sea cave |

The runes shown are only illustrations of the shapes. Which runes the dial itself uses is a design choice being made in the Numerals setting task (candidates need cited sources), so this gallery does not decide it.

**The pier** is redone in the main gallery as option 18: one unbroken deck that grows out over water on pilings, with a rope rail and a flickering lantern at the end, instead of separate planks.

## My view, for what it is worth

These are opinions, not measurements:

- **13 (Kertasníkir, thirteen candles)** reads in the dark, ties to the thirteen Lads, and the segment count suits a measured 13-step asset count if the level reports one. Keep an unknown-progress form (the current candle flickers) so it never claims more than it knows.
- **14 (turf-house windows)** echoes the lit windows of the night scene and costs almost nothing.
- **41 (rune dial sweep)** matches the dial's default numerals once the Numerals setting lands; it is the one that makes the loading screen and the level feel like the same object.
- **22 (aurora ribbon)** is the best-looking for unknown progress, because a shimmer is natural while a value is not moving.
- **50 (plain Nordic line)** is included as the control: if none of the others beats it on the TV, use it.

## What picking one costs

Today the host's loading view has a hard-wired prayer-flag indicator for Gompa and a generic one for other levels, so the choice needs a small host change: select the indicator by level id, with the style and palette as data, then device checks on cast1 (visibility, progress, first presented frame) as for Gompa. That is a T3 task once an option is picked. The art for options with glyphs (puffin, Lads) would be drawn in the level's own style, since the emoji in the gallery are stand-ins; a puffin or Lad sprite should be original, matching the level's models.

## Rebuild

`python3 docs/investigations/2026-12-11-yule-lads-cove-progress-bars/build_gallery.py` regenerates this table and the gallery from the one list of options in the script.
""", encoding="utf-8")

# ---------------------------------------------------------------- gallery
PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Yule Lads' Cove: fifty progress-bar options</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{color-scheme:dark;--bg:#12151b;--panel:#1b2029;--ink:#e8ecf2;--mute:#9aa3b2;--line:#2b3340}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
header{padding:20px 24px 8px}
h1{margin:0 0 4px;font-size:22px}
header p{margin:0;color:var(--mute);max-width:70ch}
.bar{position:sticky;top:0;z-index:5;background:#0e1116ee;border-bottom:1px solid var(--line);padding:10px 24px;display:flex;flex-wrap:wrap;gap:14px;align-items:center;backdrop-filter:blur(6px)}
.bar label{display:flex;gap:8px;align-items:center;color:var(--mute)}
.bar input[type=range]{width:220px}
button{background:#263041;color:var(--ink);border:1px solid #394559;border-radius:8px;padding:6px 12px;font:inherit;cursor:pointer}
button[aria-pressed=true]{background:#3a5a8c;border-color:#5f86c0}
.num{font-variant-numeric:tabular-nums;min-width:3.5ch;text-align:right;color:var(--ink)}
.filters{display:flex;flex-wrap:wrap;gap:6px}
main{padding:16px 24px 40px;display:grid;grid-template-columns:repeat(auto-fill,minmax(380px,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 12px 10px}
.card h2{margin:0;font-size:15px;display:flex;gap:8px;align-items:baseline}
.card h2 .n{color:var(--mute);font-variant-numeric:tabular-nums;min-width:2ch}
.stage{margin:8px 0 6px;border-radius:8px;background:linear-gradient(#1a1f27,#10131a);border:1px solid #232b37;overflow:hidden}
canvas{display:block;width:100%;height:auto}
.card p{margin:0;color:var(--mute);font-size:13px}
.meta{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.chip{font-size:11px;padding:1px 7px;border-radius:999px;border:1px solid #394559;color:var(--mute)}
.hide{display:none}
</style></head><body>
<header><h1>Yule Lads' Cove: fifty progress-bar options</h1>
<p>Each bar is shown in the dark lower panel of the loading screen. Drag the slider or play the simulated load; the load stalls twice on purpose. With <b>Hold progress</b> on, the value freezes but the ambient motion should keep going, which is the rule from the Gompa loading-screen plan. Emoji are stand-ins for sprites drawn in the level's own style.</p></header>
<div class="bar">
<button id="play" aria-pressed="true">Play simulated load</button>
<label>Progress <input id="p" type="range" min="0" max="1000" value="0"><span id="pv" class="num">0%</span></label>
<button id="hold" aria-pressed="false">Hold progress</button>
<span class="filters" id="filters"></span>
</div>
<main id="grid"></main>
<script>
const OPTIONS = __DATA__;
const W = 360, H = 64, DPR = Math.min(2, window.devicePixelRatio || 1);
const FONT = '"Noto Color Emoji","Apple Color Emoji","Segoe UI Emoji","Noto Sans Runic",sans-serif';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const frac = x => x - Math.floor(x);
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
function glyph(c, g, x, y, size) { if (!g) return; c.font = size + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(g, x, y); }

const X0 = 16, TW = W - 32;
const M = {
  bar(c, s, t, p) {
    const [tr, fi, ac] = s.c, y = H / 2 - 7, h = 14, xf = X0 + TW * p;
    c.fillStyle = tr; rr(c, X0, y, TW, h, 7); c.fill();
    c.save(); rr(c, X0, y, TW, h, 7); c.clip();
    let fill = fi;
    if (s.name.startsWith('Aurora')) { const g = c.createLinearGradient(X0, 0, X0 + TW, 0); g.addColorStop(0, '#3ddc97'); g.addColorStop(.6, '#58b7ff'); g.addColorStop(1, '#a78bfa'); fill = g; }
    c.fillStyle = fill; c.fillRect(X0, y, TW * p, h);
    c.beginPath(); c.rect(X0, y, TW * p, h); c.clip(); c.fillStyle = 'rgba(255,255,255,.28)'; const sx = X0 + ((t * 90) % (TW * p + 60)) - 30; c.fillRect(sx, y, 22, h);
    c.restore();
    c.fillStyle = ac; glyph(c, s.glyph, xf, y + h / 2 - 3 + Math.sin(t * 5) * 3, 24);
    if (s.name.startsWith('Puffin door')) { const o = clamp((p - .96) / .04); c.fillStyle = '#3a2a1a'; rr(c, X0 + TW - 14, y - 22, 22, 22, 3); c.fill(); if (o > 0) { c.fillStyle = ac; glyph(c, '🐦', X0 + TW - 3, y - 11 - o * 6, 16); } }
  },
  seg(c, s, t, p) {
    const n = s.n, gap = n > 13 ? 2 : 4, y = H / 2 - 4, h = 16, sw = (TW - (n - 1) * gap) / n, cur = Math.floor(p * n);
    for (let i = 0; i < n; i++) {
      const x = X0 + i * (sw + gap), lit = i < cur || p >= 1;
      c.fillStyle = lit ? s.c[1] : s.c[0]; rr(c, x, y, sw, h, Math.min(5, sw / 2)); c.fill();
      if (lit && s.glyph && n <= 13) { c.fillStyle = s.c[2]; glyph(c, s.glyph, x + sw / 2, y + h / 2 + 1, Math.min(sw, 17)); }
      if (i === cur && p < 1) { c.globalAlpha = .45 + .45 * Math.sin(t * 6); c.fillStyle = s.c[2]; rr(c, x, y, sw, h, Math.min(5, sw / 2)); c.fill(); c.globalAlpha = 1; }
    }
    if (cur < n && p < 1) { c.fillStyle = s.c[2]; glyph(c, s.glyph, X0 + cur * (sw + gap) + sw / 2, y - 12 + Math.sin(t * 4) * 2, n > 13 ? 14 : 18); }
  },
  ring(c, s, t, p) {
    const cx = W / 2, cy = H / 2, r = 21, a0 = -Math.PI / 2;
    c.lineWidth = 7; c.lineCap = 'round'; c.strokeStyle = s.c[0]; c.beginPath(); c.arc(cx, cy, r, 0, 7); c.stroke();
    c.strokeStyle = s.c[1]; c.beginPath(); c.arc(cx, cy, r, a0, a0 + Math.PI * 2 * Math.max(p, .001)); c.stroke();
    const a = a0 + Math.PI * 2 * p; c.fillStyle = s.c[2]; glyph(c, s.glyph, cx + r * Math.cos(a), cy + r * Math.sin(a) + Math.sin(t * 6) * 1.5, 16);
    for (let i = 0; i < 4; i++) { const k = frac(t * .7 + i * .25); c.globalAlpha = 1 - k; c.fillStyle = s.c[2]; c.beginPath(); c.arc(cx - 6 + i * 4, cy + 6 - k * 22, 2.2, 0, 7); c.fill(); c.globalAlpha = 1; }
  },
  steps(c, s, t, p) {
    const n = s.n, sw = TW / n, cur = Math.floor(p * n);
    for (let i = 0; i < n; i++) { const h = 8 + i * (H - 30) / n; c.fillStyle = i <= cur && p > 0 ? s.c[1] : s.c[0]; c.fillRect(X0 + i * sw + 1, H - 6 - h, sw - 2, h); }
    c.fillStyle = s.c[2]; const i = Math.min(cur, n - 1), h = 8 + i * (H - 30) / n; glyph(c, s.glyph, X0 + i * sw + sw / 2, H - 6 - h - 10 + Math.abs(Math.sin(t * 5)) * -4, 18);
  },
  wave(c, s, t, p) {
    const y = H / 2 - 9, h = 18, xf = X0 + TW * p;
    c.fillStyle = s.c[0]; rr(c, X0, y, TW, h, 7); c.fill();
    c.save(); rr(c, X0, y, TW, h, 7); c.clip();
    c.fillStyle = s.c[1]; c.beginPath(); c.moveTo(X0, y);
    for (let yy = 0; yy <= h; yy += 2) c.lineTo(xf + Math.sin(yy * .6 - t * 6) * 3, y + yy);
    c.lineTo(X0, y + h); c.closePath(); c.fill(); c.restore();
    c.fillStyle = s.c[2]; glyph(c, s.glyph, xf, y - 1 + Math.sin(t * 3 + p * 9) * 3, 22);
  },
  trail(c, s, t, p) {
    const n = 20, sw = TW / n;
    for (let i = 0; i < n; i++) { const x = X0 + i * sw + sw / 2, y = H / 2 + (i % 2 ? 5 : -5) + 6; c.fillStyle = x < X0 + TW * p ? s.c[1] : s.c[0]; c.beginPath(); c.ellipse(x, y, 3, 2, 0, 0, 7); c.fill(); }
    c.fillStyle = s.c[2]; glyph(c, s.glyph, X0 + TW * p, H / 2 - 4 + Math.abs(Math.sin(t * 6)) * -4, 22);
  },
  stitch(c, s, t, p) {
    const xf = X0 + TW * p;
    for (let r = 0; r < 3; r++) for (let x = X0; x < X0 + TW; x += 8) {
      const y = 16 + r * 14, on = x < xf; c.strokeStyle = on ? (r % 2 ? s.c[2] : s.c[1]) : s.c[0]; c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(x, y + 6); c.lineTo(x + 4, y); c.lineTo(x + 8, y + 6); c.stroke();
    }
    c.fillStyle = s.c[2]; glyph(c, s.glyph, xf, H / 2 + Math.sin(t * 5) * 3, 20);
  },
  grow(c, s, t, p) {
    const n = s.n, gap = 2, cw = (TW - (n - 1) * gap) / n;
    for (let i = 0; i < n; i++) {
      const th = .4 + .6 * frac(Math.sin((i + 1) * 12.9898) * 43758.5453), g = clamp(p * n - i), h = (H - 16) * th * g, x = X0 + i * (cw + gap), sway = Math.sin(t * 2 + i) * .8 * g;
      c.fillStyle = s.c[0]; c.fillRect(x, H - 8, cw, 3);
      if (g > 0) { c.fillStyle = s.c[1]; c.fillRect(x + sway, H - 8 - h, cw, h); c.fillStyle = s.c[2]; c.fillRect(x + sway, H - 8 - h, cw, 2.5); }
    }
  },
  pier(c, s, t, p) {
    const dy = H / 2 - 4, xf = X0 + TW * p;
    c.fillStyle = '#10293d'; c.fillRect(X0 - 4, dy + 12, TW + 8, 14);
    c.strokeStyle = 'rgba(160,210,255,.35)'; c.lineWidth = 1;
    for (let k = 0; k < 3; k++) { c.beginPath(); for (let x = X0; x <= X0 + TW; x += 4) { const y = dy + 16 + k * 4 + Math.sin(x * .09 + t * 2 + k) * 1.2; x === X0 ? c.moveTo(x, y) : c.lineTo(x, y); } c.stroke(); }
    if (p > 0) {
      c.fillStyle = '#5a3d20'; for (let x = X0 + 10; x < xf - 4; x += 26) c.fillRect(x - 1.5, dy + 6, 3, 18);
      c.fillStyle = s.c[1]; c.fillRect(X0, dy, xf - X0, 6);
      c.fillStyle = 'rgba(0,0,0,.28)'; for (let x = X0 + 9; x < xf; x += 9) c.fillRect(x, dy, 1, 6);
      c.fillStyle = 'rgba(255,255,255,.18)'; c.fillRect(X0, dy, xf - X0, 1.4);
      c.strokeStyle = '#d9c29a'; c.lineWidth = 1.2; c.beginPath();
      for (let x = X0; x <= xf; x += 3) { const y = dy - 9 + Math.sin(x * .2 + t * 3) * .4 + (((x - X0) % 26) < 13 ? 2.5 : 0) * 0; x === X0 ? c.moveTo(x, y) : c.lineTo(x, y); } c.stroke();
      c.strokeStyle = '#7a5a30'; c.lineWidth = 1.6; for (let x = X0 + 10; x < xf - 4; x += 26) { c.beginPath(); c.moveTo(x, dy); c.lineTo(x, dy - 9); c.stroke(); }
    }
    const fl = .75 + .25 * Math.sin(t * 13), g = c.createRadialGradient(xf, dy - 12, 1, xf, dy - 12, 22);
    g.addColorStop(0, 'rgba(255,214,122,' + .8 * fl + ')'); g.addColorStop(1, 'rgba(255,214,122,0)'); c.fillStyle = g; c.fillRect(xf - 24, dy - 36, 48, 48);
    c.fillStyle = '#ffe08a'; c.fillRect(xf - 2, dy - 16, 4, 6); c.fillStyle = '#3a2a18'; c.fillRect(xf - 3, dy - 17, 6, 2); c.fillRect(xf - 3, dy - 10, 6, 1.6);
  },
  fuse(c, s, t, p) {
    const y = H / 2 + 4, xf = X0 + TW * p;
    c.lineCap = 'round'; c.lineWidth = 6; c.strokeStyle = s.c[0]; c.beginPath(); c.moveTo(X0, y); c.lineTo(X0 + TW, y); c.stroke();
    c.strokeStyle = s.c[1]; c.beginPath(); c.moveTo(X0, y); c.lineTo(xf, y); c.stroke();
    for (let i = 0; i < 6; i++) { const k = frac(t * 1.1 + i / 6); c.globalAlpha = 1 - k; c.fillStyle = s.c[2]; c.beginPath(); c.arc(xf + Math.sin(i * 5 + t * 2) * 6, y - 6 - k * 22, 2.4 * (1 - k) + .6, 0, 7); c.fill(); }
    c.globalAlpha = 1; c.fillStyle = s.c[2]; glyph(c, s.glyph, xf, y - 10 + Math.sin(t * 7) * 1.5, 20);
  },
  dial(c, s, t, p) {
    const n = s.n, cx = W / 2, cy = H / 2, r = 24;
    for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + i / n * Math.PI * 2, lit = i < p * n; c.strokeStyle = lit ? s.c[1] : s.c[0]; c.lineWidth = i % 6 === 0 ? 3.2 : 2; c.beginPath(); c.moveTo(cx + Math.cos(a) * (r - 6), cy + Math.sin(a) * (r - 6)); c.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); c.stroke(); }
    const a = -Math.PI / 2 + p * Math.PI * 2; c.strokeStyle = s.c[2]; c.lineWidth = 2.5; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * (r - 8), cy + Math.sin(a) * (r - 8)); c.stroke();
    c.fillStyle = s.c[2]; glyph(c, s.glyph, cx, cy + 1 + Math.sin(t * 3) * 1.2, 14);
    c.fillStyle = s.c[1]; c.beginPath(); c.arc(cx, cy, 2.5, 0, 7); c.fill();
  },
};

const grid = document.getElementById('grid'), cards = [];
for (const s of OPTIONS) {
  const el = document.createElement('section'); el.className = 'card'; el.dataset.g = s.g;
  el.innerHTML = '<h2><span class="n">' + s.i + '</span><span></span></h2><div class="stage"><canvas width="' + W * DPR + '" height="' + H * DPR + '"></canvas></div><p></p><div class="meta"></div>';
  el.querySelector('h2 span:last-child').textContent = s.name;
  el.querySelector('p').textContent = s.note;
  const meta = el.querySelector('.meta');
  for (const x of [s.g, s.mech, 'cost: ' + s.cost, 'basis: ' + s.basis]) { const ch = document.createElement('span'); ch.className = 'chip'; ch.textContent = x; meta.appendChild(ch); }
  grid.appendChild(el);
  const cv = el.querySelector('canvas'), ctx = cv.getContext('2d'); ctx.scale(DPR, DPR);
  cards.push({ s, el, ctx, visible: false });
}

// Filters
const fl = document.getElementById('filters'), groups = [...new Set(OPTIONS.map(o => o.g))];
['All', ...groups].forEach(g => { const b = document.createElement('button'); b.textContent = g; b.setAttribute('aria-pressed', g === 'All'); b.onclick = () => { fl.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); cards.forEach(k => k.el.classList.toggle('hide', g !== 'All' && k.s.g !== g)); }; fl.appendChild(b); });

// Simulated load: two stalls on purpose.
const KEYS = [[0, 0], [2, .25], [3.5, .25], [5, .6], [7, .6], [9, 1], [11, 1], [12, 0]];
function load(tt) { tt = tt % 12; for (let i = 1; i < KEYS.length; i++) if (tt <= KEYS[i][0]) { const [a, pa] = KEYS[i - 1], [b, pb] = KEYS[i], k = (tt - a) / (b - a); return pa + (pb - pa) * (k * k * (3 - 2 * k)); } return 0; }
const play = document.getElementById('play'), hold = document.getElementById('hold'), ps = document.getElementById('p'), pv = document.getElementById('pv');
let playing = true, holding = false, manual = 0, t0 = performance.now(), held = 0;
play.onclick = () => { playing = !playing; play.setAttribute('aria-pressed', playing); if (playing) t0 = performance.now() - 1000 * 0; };
hold.onclick = () => { holding = !holding; hold.setAttribute('aria-pressed', holding); held = parseFloat(ps.value) / 1000; };
ps.oninput = () => { playing = false; play.setAttribute('aria-pressed', false); manual = ps.value / 1000; };
function frame(now) {
  const t = (now - t0) / 1000;
  let p = playing ? load(t) : manual;
  if (holding) p = held; else if (playing) held = p;
  ps.value = Math.round(p * 1000); pv.textContent = Math.round(p * 100) + '%';
  for (const k of cards) {
    if (k.el.classList.contains('hide')) continue;
    const rc = k.el.getBoundingClientRect(); if (rc.bottom < -80 || rc.top > innerHeight + 80) continue;
    const c = k.ctx; c.clearRect(0, 0, W, H); c.save(); M[k.s.mech](c, k.s, now / 1000, p); c.restore();
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script></body></html>
"""
(HERE / "gallery.html").write_text(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False)), encoding="utf-8")
print("wrote", MD, "and", HERE / "gallery.html")
