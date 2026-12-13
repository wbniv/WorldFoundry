package org.worldfoundry.screensaver;

import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Plain-Java checks of LevelSettingsRegistry and LevelOverrides (JUnit is not in the offline Gradle
 * cache): the per-level asset and prefix lookup, setSetting routing, Sea Stars' unchanged names, no
 * overrides for a level without settings, and no carry-over between levels in a rotation. Run with:
 * javac -d out src/main/java/.../{LevelSettingField,LevelSettingsRegistry,LevelOverrides}.java \
 *     src/test/java/.../LevelOverridesTest.java
 * java -cp out org.worldfoundry.screensaver.LevelOverridesTest
 * (tests/test_level_settings_registry.py runs it.)
 */
public final class LevelOverridesTest {
    private static int checks;
    private static int failures;

    private static void check(boolean ok, String what) {
        checks++;
        if (!ok) {
            failures++;
            System.out.println("FAIL " + what);
        }
    }

    private static LevelSettingField integer(String key, String def, long min, long max) {
        List<String> none = Collections.emptyList();
        return new LevelSettingField(key, key, "integer", def, min, max, none, none);
    }

    private static LevelSettingField bool(String key, String def) {
        List<String> none = Collections.emptyList();
        return new LevelSettingField(key, key, "boolean", def, 0, 0, none, none);
    }

    private static LevelSettingField choice(String key, String def, String... ids) {
        return new LevelSettingField(key, key, "choice", def, 0, 0, Arrays.asList(ids), Arrays.asList(ids));
    }

    private static Map<String, String> map(String... pairs) {
        Map<String, String> out = new LinkedHashMap<>();
        for (int i = 0; i + 1 < pairs.length; i += 2) out.put(pairs[i], pairs[i + 1]);
        return out;
    }

    public static void main(String[] args) {
        // 1. Asset, prefs and prefix per level id.
        LevelSettingsRegistry.Entry iceland = LevelSettingsRegistry.forTank("iceland_cuckoo_village");
        check(iceland != null, "Yule Lads' Cove has a row");
        check(iceland != null && "iceland-cuckoo-village-settings.json".equals(iceland.asset()), "iceland asset");
        check(iceland != null && "iceland-cuckoo-village".equals(iceland.prefs()), "iceland prefs");
        check(iceland != null && "iceland-cuckoo-village.".equals(iceland.prefix()), "iceland prefix");
        check(iceland != null && "Yule Lads' Cove".equals(iceland.title), "iceland title");
        LevelSettingsRegistry.Entry tide = LevelSettingsRegistry.forTank("tide_harbour");
        check(tide != null && "tide-harbour-settings.json".equals(tide.asset()), "tide harbour asset");
        LevelSettingsRegistry.Entry shards = LevelSettingsRegistry.forTank("anamorphic_shards");
        check(shards != null && "anamorphic-shards-settings.json".equals(shards.asset()), "anamorphic shards asset");
        LevelSettingsRegistry.Entry dutch = LevelSettingsRegistry.forTank("dutch_cuckoo_village");
        check(dutch != null && "dutch-cuckoo-village-settings.json".equals(dutch.asset()), "dutch asset");
        check(dutch != null && "dutch-cuckoo-village.".equals(dutch.prefix()), "dutch prefix");
        LevelSettingsRegistry.Entry minute = LevelSettingsRegistry.forTank("minute_machine");
        check(minute != null && "minute-machine-settings.json".equals(minute.asset()), "minute machine asset");
        check(minute != null && LevelSettingsRegistry.forWireId("minute-machine.camera-drift:1") == minute,
                "minute machine setting routes to its own row");
        check(LevelSettingsRegistry.forTank("not_a_level") == null, "an unknown level has no row");
        check(LevelSettingsRegistry.forTank(null) == null, "a null id has no row");

        // 2. Sea Stars keeps the names it shipped with (saved prefs and coordinator ids must not move).
        LevelSettingsRegistry.Entry sea = LevelSettingsRegistry.forTank(LevelSettings_SEA_STARS_TANK);
        check(sea != null && "sea-stars-settings.json".equals(sea.asset()), "sea stars asset");
        check(sea != null && "sea-stars".equals(sea.prefs()), "sea stars prefs file");
        check(sea != null && "sea-stars.".equals(sea.prefix()), "sea stars wire prefix");
        check(sea != null && "Sea Stars".equals(sea.title), "sea stars title");
        check("sea-stars.speed".equals(new LevelSettingField("Speed", "Speed", "integer", "1", 0, 9,
                Collections.<String>emptyList(), Collections.<String>emptyList()).wireId(sea.prefix())),
                "sea stars wire id unchanged");

        // 3. setSetting routing by prefix.
        check(LevelSettingsRegistry.forWireId("iceland-cuckoo-village.houses:24") == iceland, "houses routes to iceland");
        check(LevelSettingsRegistry.forWireId("sea-stars.speed:3") == sea, "sea stars routes to sea stars");
        check(LevelSettingsRegistry.forWireId("tide-harbour.krathong-count:5") == tide, "krathong routes to tide");
        check(LevelSettingsRegistry.forWireId("dutch-cuckoo-village.rain:false") == dutch, "rain routes to dutch");
        for (String other : new String[]{"clock:random", "tank:aquarium", "orientation:landscape",
                "change_after_minutes:5", "level:tide_harbour", "iceland_cuckoo_village.houses:1", ""}) {
            check(LevelSettingsRegistry.forWireId(other) == null, other + " is not a level setting");
        }
        check(LevelSettingsRegistry.forWireId(null) == null, "null arg is not a level setting");
        // The Aquarium tanks (docs/plans/2026-12-11-aquarium-tank-settings.md): one row each, both Thai Reefs one row.
        LevelSettingsRegistry.Entry reef = LevelSettingsRegistry.forTank("aquarium_thai_reef");
        check(reef != null && reef == LevelSettingsRegistry.forTank("aquarium_thai_reef_anime"), "both reefs read one row");
        check(reef != null && "thai-reef-settings.json".equals(reef.asset()) && "thai-reef".equals(reef.prefs()), "reef names");
        LevelSettingsRegistry.Entry barbs = LevelSettingsRegistry.forTank("aquarium_tiger_barbs");
        check(barbs != null && LevelSettingsRegistry.forWireId("tiger-barbs.population:10") == barbs, "population routes to the barbs");
        check(LevelSettingsRegistry.forTank("aquarium") == LevelSettingsRegistry.forWireId("clownfish.speed:0"), "clownfish routes");
        check(LevelSettingsRegistry.forWireId("thai-reef-anime.layout:0") == null, "the anime reef has no prefix of its own");
        for (LevelSettingsRegistry.Entry a : LevelSettingsRegistry.ENTRIES) {
            for (String id : a.also) {
                check(LevelSettingsRegistry.forTank(id) == a, id + " reads exactly the row that names it");
                for (LevelSettingsRegistry.Entry b : LevelSettingsRegistry.ENTRIES) {
                    check(b == a || !b.reads(id), id + " is named by one row only");
                }
            }
        }
        for (LevelSettingsRegistry.Entry a : LevelSettingsRegistry.ENTRIES) {
            for (LevelSettingsRegistry.Entry b : LevelSettingsRegistry.ENTRIES) {
                if (a == b) continue;
                check(!a.prefix().startsWith(b.prefix()), a.prefix() + " is not under " + b.prefix());
                check(!a.tank.equals(b.tank) && !a.prefs().equals(b.prefs()), a.tank + " / " + b.tank + " distinct");
            }
        }

        // 4. Only changed fields are sent; defaults, unknown keys and stale values are not.
        List<LevelSettingField> fields = Arrays.asList(bool("Window lights", "true"), choice("Camera motion", "0", "0", "1"),
                integer("Houses", "13", 0, 24), bool("Seasonal events", "true"));
        Map<String, Object> saved = new HashMap<>();
        check(LevelOverrides.changed(fields, saved).isEmpty(), "nothing saved, nothing sent");
        saved.put("Houses", "24");
        saved.put("Window lights", "false");
        saved.put("Camera motion", "7");          // stale: no longer an option
        saved.put("Retired field", "1");          // a key the asset no longer has
        saved.put("Seasonal events", Boolean.TRUE);  // not a string: never written by LevelSettings
        Map<String, String> changed = LevelOverrides.changed(fields, saved);
        check(changed.equals(map("Window lights", "0", "Houses", "24")), "changed = " + changed);

        // 5. A level with no settings (no row, or no asset in this flavor) gets no overrides.
        final Map<String, LevelOverrides.Values> levels = new HashMap<>();
        levels.put("iceland_cuckoo_village", new LevelOverrides.Values("IcelandVillageSettings", map("Houses", "24")));
        levels.put("tide_harbour", new LevelOverrides.Values("TideHarbourSettings", map("Krathong count", "5", "Dial numerals", "1")));
        levels.put("anamorphic_shards", new LevelOverrides.Values("AnamorphicShardsSettings", map()));
        LevelOverrides.Source source = levels::get;   // null for every other level, as LevelSettings.overridesFor
        check(LevelOverrides.triples("minute_machine", source).length == 0, "no row: no overrides");
        check(LevelOverrides.triples("anamorphic_shards", source).length == 0, "nothing changed: no overrides");

        // 6. A rotation sends each starting level its own values only, never the previous level's.
        String[] order = {"iceland_cuckoo_village", "minute_machine", "tide_harbour", "anamorphic_shards", "iceland_cuckoo_village"};
        for (String tank : order) {
            String[] triples = LevelOverrides.triples(tank, source);
            LevelOverrides.Values own = levels.get(tank);
            int expected = own == null ? 0 : own.values.size() * 3;
            check(triples.length == expected, tank + " sends " + expected / 3 + " values, got " + triples.length / 3);
            for (int i = 0; i + 2 < triples.length; i += 3) {
                check(own != null && own.schema.equals(triples[i]), tank + " sends only its own schema, got " + triples[i]);
                check(own != null && triples[i + 2].equals(own.values.get(triples[i + 1])), tank + " " + triples[i + 1]);
            }
        }
        String[] iceland24 = LevelOverrides.triples("iceland_cuckoo_village", source);
        check(Arrays.equals(iceland24, new String[]{"IcelandVillageSettings", "Houses", "24"}),
                "Houses=24 survives the level change: " + Arrays.toString(iceland24));

        System.out.println(checks + " checks, " + failures + " failures");
        if (failures > 0) System.exit(1);
    }

    // LevelSettings itself needs Android; this mirrors its SEA_STARS_TANK, which the Python test pins to the same string.
    private static final String LevelSettings_SEA_STARS_TANK = "aquarium_sea_stars";
}
