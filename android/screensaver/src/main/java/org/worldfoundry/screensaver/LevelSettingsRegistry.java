package org.worldfoundry.screensaver;

import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/**
 * Which levels carry a settings object the Dream can drive, and under which names. Plain Java (no
 * Android types) so the plain-Java test can check the lookups. One row per level, keyed by the
 * level's catalogue id (the {@code levels.manifest} id, what {@link TankChoice} and the rotation
 * use); every name follows from the row's stem:
 *
 * <ul>
 *   <li>asset: {@code <stem>-settings.json} in the flavor's assets, made from the holder's OAD by
 *       scripts/gen-settings-capabilities.py. A flavor that does not ship it simply has no fields
 *       for that level ({@link LevelSettings#forTank}).</li>
 *   <li>SharedPreferences file: {@code <stem>}.</li>
 *   <li>wire prefix: {@code <stem>.}, so a field's coordinator id is {@code <stem>.<slug of key>}
 *       ({@link LevelSettingField#wireId}).</li>
 * </ul>
 *
 * Sea Stars was the first user, and its stem keeps the names it shipped with: prefs
 * {@code sea-stars}, wire ids {@code sea-stars.*}. Adding a level is one row here plus its asset.
 * No prefix may be a prefix of another (the provider routes {@code setSetting} on it).
 *
 * <p>A row may name more levels after its title: they are the same scene in another look and share
 * the row's asset, values and wire ids (both Thai Reefs, one {@code ReefSettings}). Sharing is what
 * keeps a rotation from carrying one level's values into the other, since the engine keys launch
 * overrides by the holder's schema. The Aquarium assets come from scripts/gen-aquarium-settings-assets.py.
 */
final class LevelSettingsRegistry {
    static final class Entry {
        /** The level's catalogue id. */
        final String tank;
        final String stem;
        /** Shown before each field's label in the provider's list ("Yule Lads' Cove: Houses"). */
        final String title;
        /** Other catalogue ids that read this row: the same scene in another look. Usually empty. */
        final List<String> also;

        Entry(String tank, String stem, String title, String... also) {
            this.tank = tank;
            this.stem = stem;
            this.title = title;
            this.also = Collections.unmodifiableList(Arrays.asList(also));
        }

        boolean reads(String id) { return tank.equals(id) || also.contains(id); }

        String asset() { return stem + "-settings.json"; }
        String prefs() { return stem; }
        String prefix() { return stem + "."; }
    }

    static final List<Entry> ENTRIES = Collections.unmodifiableList(Arrays.asList(
            new Entry("aquarium_sea_stars", "sea-stars", "Sea Stars"),                    // aquarium flavor
            new Entry("aquarium", "clownfish", "Clownfish"),                               // aquarium flavor
            new Entry("aquarium_blue_shrimp", "blue-shrimp", "Blue Shrimp"),               // aquarium flavor
            new Entry("aquarium_betta", "betta", "Betta"),                                 // aquarium flavor
            new Entry("aquarium_jellyfish", "jellyfish", "Jellyfish"),                     // aquarium flavor
            new Entry("aquarium_lionfish", "lionfish", "Lionfish"),                        // aquarium flavor
            new Entry("aquarium_plants", "planted-tank", "Planted Tank"),                  // aquarium flavor
            new Entry("aquarium_arowana", "arowana", "Arowana"),                           // aquarium flavor
            new Entry("aquarium_tiger_barbs", "tiger-barbs", "Tiger Barbs"),               // aquarium flavor
            new Entry("aquarium_thai_reef", "thai-reef", "Gulf of Thailand Reef",
                      "aquarium_thai_reef_anime"),                                         // aquarium flavor
            new Entry("crabs", "crabs", "Crabs"),
            new Entry("seahorse_grid", "seahorse-grid", "Seahorse Grid"),
            new Entry("aquarium_discus", "discus", "Discus"),                              // aquarium flavor
            new Entry("minute_machine", "minute-machine", "Minute Machine"),             // clocks flavor
            new Entry("tide_harbour", "tide-harbour", "Tide Harbour"),
            new Entry("train_loops", "train-loops", "Train Loops"),
            new Entry("bamboo_tipper_pond", "bamboo-tipper-pond", "Bamboo Tipper and Pond"),
            new Entry("triple_axis_tourbillon", "triple-axis-tourbillon", "Triple-axis Tourbillon"),
            new Entry("cuckoo_village", "cuckoo-village", "Cuckoo Village"),
            new Entry("moon_lantern", "moon-lantern", "Moon Lantern"),
            new Entry("metronome_forest", "metronome-forest", "Metronome Forest"),
            new Entry("lighthouse", "lighthouse", "Lighthouse"),
            new Entry("anamorphic_shards", "anamorphic-shards", "Anamorphic Shards"),
            new Entry("hour_tree", "hour-tree", "Hour Tree"),
            new Entry("corolla_gauge", "corolla-gauge", "The Corolla Gauge"),
            new Entry("dutch_cuckoo_village", "dutch-cuckoo-village", "Dutch Cuckoo Village"),
            new Entry("mirror_haze", "mirror-haze", "Mirror and Haze"),
            new Entry("globe_sun_ring", "globe-sun-ring", "Globe in a 24-hour Sun Ring"),
            new Entry("lava_lamp", "lava-lamp", "Lava lamp"),
            new Entry("monastery_village", "monastery-village", "Cloudgate Gompa"),
            new Entry("lantern_bridge", "lantern-bridge", "Lantern Bridge"),
            new Entry("iceland_cuckoo_village", "iceland-cuckoo-village", "Yule Lads' Cove"),
            new Entry("mondriaan_cuckoo_village", "mondriaan-cuckoo-village", "Pier Boogie"),
            new Entry("midnight_painters", "midnight-painters", "The Midnight Painters"),
            new Entry("shackleton_shift_cuckoo_village", "shackleton-shift-cuckoo-village", "Shackleton Shift"),
            new Entry("bruegel_winter", "bruegel-winter", "Winter on the Ice"),
            new Entry("faery_garden", "faery-garden", "Færy Garden"),
            new Entry("walden_pond", "walden-pond", "Walden Pond"),
            new Entry("gnome_cuckoo_village", "gnome-cuckoo-village", "Under the Beech"),
            new Entry("walden_ducks", "walden-ducks", "Walden Ducks"),
            new Entry("mexican_cuckoo_village", "mexican-cuckoo-village", "Marigold Plaza"))); // clocks flavor

    private LevelSettingsRegistry() { }

    /** The row for a catalogue id, or null: that level has no settings the Dream drives. */
    static Entry forTank(String tank) {
        for (Entry entry : ENTRIES) {
            if (entry.reads(tank)) return entry;
        }
        return null;
    }

    /** The row whose wire prefix starts this id (or {@code id:value} argument), or null. */
    static Entry forWireId(String wireId) {
        if (wireId == null) return null;
        for (Entry entry : ENTRIES) {
            if (wireId.startsWith(entry.prefix())) return entry;
        }
        return null;
    }
}
