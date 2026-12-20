#!/usr/bin/env python3
"""Attach a versioned About card from a clock's existing concept image."""
from pathlib import Path
import sys

import about_art

ROOT = Path(__file__).resolve().parents[1]
# Name matches the level's settings label; versions change with authored scene revisions.
CARDS = {
    "minute_machine": ("Minute Machine", "1.0.0", "docs/plans/2026-11-21-sixty-second-chain-reaction/machine.png"),
    "tide_harbour": ("Tide Harbour", "1.1.0", "docs/plans/2026-11-21-tide-harbour-clock/mahanakhon-concept.png"),
    "bamboo_tipper_pond": ("Bamboo Tipper and Pond", "1.1.0", "docs/plans/2026-11-24-bamboo-tipper-pond/concept-mockup.png"),
    "triple_axis_tourbillon": ("Triple-axis Tourbillon", "1.0.0", "docs/plans/2026-11-24-triple-axis-tourbillon/concept-mockup.png"),
    "cuckoo_village": ("Cuckoo Village", "1.1.0", "docs/plans/2026-11-21-cuckoo-village/whole-village.png"),
    "moon_lantern": ("Moon Lantern", "1.1.0", "docs/plans/2026-11-24-moon-lantern/concept-mockup.png"),
    "metronome_forest": ("Metronome Forest", "1.1.0", "docs/plans/2026-11-24-metronome-forest/concept-mockup.png"),
    "wind_orchard": ("Wind Orchard", "1.0.0", "docs/investigations/2026-12-20-wind-orchard/day.png"),
    "lighthouse": ("Lighthouse", "1.1.0", "docs/plans/2026-11-24-lighthouse/concept-mockup.png"),
    "anamorphic_shards": ("Anamorphic Shards", "1.1.0", "docs/plans/2026-12-17-aquarium-title-concept-art/art/anamorphic_shards.png"),
    "hour_tree": ("Hour Tree", "1.1.0", "docs/plans/2026-11-23-hour-tree/concept-mockup.png"),
    "corolla_gauge": ("The Corolla Gauge", "1.1.0", "docs/plans/2026-11-24-corolla-gauge/concept-mockup.png"),
    "dutch_cuckoo_village": ("Dutch Cuckoo Village", "1.1.0", "docs/plans/2026-11-24-dutch-cuckoo-village/whole-village.png"),
    "mirror_haze": ("Mirror and Haze", "1.1.0", "docs/plans/2026-11-24-mirror-haze/concept-mockup.png"),
    "globe_sun_ring": ("Globe in a 24-hour Sun Ring", "1.1.0", "docs/plans/2026-11-23-globe-sun-ring/concept-mockup.png"),
    "lava_lamp": ("Lava lamp", "1.1.0", "docs/plans/2026-11-24-lava-lamp-digits/concept-mockup.png"),
    "lantern_bridge": ("Lantern Bridge", "1.1.0", "docs/plans/2026-12-17-aquarium-title-concept-art/art/lantern_bridge.png"),
}


def card(clock: str) -> bytes:
    name, version, art = CARDS[clock]
    width, height, rgb = about_art.cut_thumbnail(ROOT / art)
    return about_art.pack(name, version, width, height, rgb, ROOT / art)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in CARDS:
        raise SystemExit("usage: clock_about.py CLOCK LEVEL.iff OUTPUT.iff")
    source, output = map(Path, sys.argv[2:])
    output.write_bytes(about_art.attach(source.read_bytes(), card(sys.argv[1])))
