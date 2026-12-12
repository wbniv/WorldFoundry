package org.worldfoundry.screensaver;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Turns saved level settings into the engine's launch overrides (schema, OAD field key, value).
 * Plain Java (no Android types) so the plain-Java test can check it; {@link LevelSettings} supplies
 * the saved values and {@link LevelLaunch} and {@link RotationController} send the result.
 *
 * <p>Precedence: a value the user saved for a field wins over the level's OAD default; a field the
 * user never changed (or set back to its default, which clears the saved value) is not sent at all,
 * so it stays at the OAD default and cannot drift from it. A level only ever gets its own values:
 * the overrides sent when a level starts are built from that level's settings alone, and the engine
 * keys them by the holder's schema, which is unique to one registry row (two levels that share a
 * row, like the two Thai Reefs, share its values on purpose).
 */
final class LevelOverrides {
    /** One level's changed values by OAD field key, for its holder's schema. */
    static final class Values {
        final String schema;
        final Map<String, String> values;

        Values(String schema, Map<String, String> values) {
            this.schema = schema;
            this.values = Collections.unmodifiableMap(new LinkedHashMap<>(values));
        }
    }

    /** A level's values, or null when the level has no settings (no registry row, or no asset in this flavor). */
    interface Source {
        Values forLevel(String tank);
    }

    private LevelOverrides() { }

    /**
     * The fields with a saved value, as engine values by OAD field key, in field order. A saved value
     * that no longer validates (an option removed, a range narrowed, a hand edit) is dropped, so the
     * level's default applies.
     */
    static Map<String, String> changed(List<LevelSettingField> fields, Map<String, ?> saved) {
        Map<String, String> out = new LinkedHashMap<>();
        for (LevelSettingField field : fields) {
            Object value = saved.get(field.key);
            if (!(value instanceof String)) continue;
            try {
                out.put(field.key, field.engineValue(field.validate((String) value)));
            } catch (IllegalArgumentException stale) {
                // Not an option or out of range any more: the level's default applies.
            }
        }
        return out;
    }

    /** The (schema, key, value) triples to set before {@code tank} loads; empty for a level without settings. */
    static String[] triples(String tank, Source source) {
        Values level = source.forLevel(tank);
        if (level == null) return new String[0];
        String[] out = new String[level.values.size() * 3];
        int at = 0;
        for (Map.Entry<String, String> entry : level.values.entrySet()) {
            out[at++] = level.schema;
            out[at++] = entry.getKey();
            out[at++] = entry.getValue();
        }
        return out;
    }
}
