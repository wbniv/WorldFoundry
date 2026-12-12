package org.worldfoundry.screensaver;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/**
 * The Dream's saved choices for one level's settings object, driven by the capabilities asset
 * that scripts/gen-settings-capabilities.py generates from the object's OAD. Not specific to any
 * level: {@link LevelSettingsRegistry} names, per catalogue id, the asset, the SharedPreferences
 * file, the wire prefix and the title (Sea Stars, Tide Harbour, Anamorphic Shards, Yule Lads'
 * Cove). The phone and coordinator list and set the fields of every level whose asset the flavor
 * ships through {@link #appendCapabilities} and {@link #handleSet} (TankSettingsProvider in the
 * Aquarium, ClocksSettingsProvider in WF Clocks); when a level starts, {@link LevelLaunch} or
 * {@link RotationController} sends that level's {@link #overrides()} as the engine's launch
 * overrides (schema + OAD field key + value), which it applies when the level loads.
 *
 * <p>Precedence: only what the user changed is saved and sent. A saved value wins over the level's
 * OAD default; choosing the default again clears the saved value; every field never changed stays
 * at the level's own default and cannot drift from it. Values are read when a level starts: a value
 * set while a Dream runs reaches the engine the next time that Dream process starts the level.
 */
final class LevelSettings {
    /** Sea Stars' names, unchanged since it was the only user (its row in {@link LevelSettingsRegistry}). */
    static final String SEA_STARS_TANK = "aquarium_sea_stars";
    static final String SEA_STARS_ASSET = "sea-stars-settings.json";
    static final String SEA_STARS_PREFS = "sea-stars";
    static final String SEA_STARS_PREFIX = "sea-stars.";

    private final String schema;
    private final String prefix;
    private final String title;
    private final List<LevelSettingField> fields;
    private final SharedPreferences prefs;
    private final boolean present;

    private LevelSettings(String schema, String prefix, String title, List<LevelSettingField> fields,
                          SharedPreferences prefs, boolean present) {
        this.schema = schema;
        this.prefix = prefix;
        this.title = title;
        this.fields = Collections.unmodifiableList(fields);
        this.prefs = prefs;
        this.present = present;
    }

    /**
     * The settings of the level with this catalogue id, or null when it has no registry row. A row
     * whose asset this flavor does not ship gives an object with no fields ({@link #present()} false).
     * A shipped asset that does not parse is a build error and throws.
     */
    static LevelSettings forTank(Context context, String tank) {
        LevelSettingsRegistry.Entry entry = LevelSettingsRegistry.forTank(tank);
        return entry == null ? null : load(context, entry);
    }

    /** Sea Stars' settings; empty (no fields) in a flavor whose APK carries no asset. */
    static LevelSettings seaStars(Context context) { return forTank(context, SEA_STARS_TANK); }

    private static LevelSettings load(Context context, LevelSettingsRegistry.Entry entry) {
        SharedPreferences prefs = context.getSharedPreferences(entry.prefs(), Context.MODE_PRIVATE);
        String text;
        try {
            text = readAsset(context, entry.asset());
        } catch (IOException absent) {
            return new LevelSettings("", entry.prefix(), entry.title, new ArrayList<LevelSettingField>(), prefs, false);
        }
        try {
            JSONObject owner = new JSONObject(text).getJSONArray("objects").getJSONObject(0);
            return new LevelSettings(owner.getString("type"), entry.prefix(), entry.title,
                    parse(owner.getJSONArray("settings")), prefs, true);
        } catch (JSONException malformed) {
            throw new IllegalStateException(entry.asset() + ": " + malformed.getMessage(), malformed);
        }
    }

    /** The launch overrides of the level with this catalogue id; null when it has no settings in this flavor. */
    static LevelOverrides.Values overridesFor(Context context, String tank) {
        LevelSettings settings = forTank(context, tank);
        return settings == null || !settings.present ? null : new LevelOverrides.Values(settings.schema, settings.overrides());
    }

    /** Appends the fields of every level whose asset this flavor ships, in registry order. */
    static void appendCapabilities(Context context, JSONArray settings) throws JSONException {
        for (LevelSettingsRegistry.Entry entry : LevelSettingsRegistry.ENTRIES) {
            JSONArray entries = load(context, entry).capabilityEntries();
            for (int i = 0; i < entries.length(); i++) settings.put(entries.get(i));
        }
    }

    /**
     * Handles {@code setSetting <wire id>:<value>} for any registered level: false when the id has no
     * registered prefix (the caller tries its other settings). An unknown field, a level whose asset
     * this flavor does not ship, or an invalid value throws IllegalArgumentException and saves nothing.
     */
    static boolean handleSet(Context context, String arg, Bundle result) {
        LevelSettingsRegistry.Entry entry = LevelSettingsRegistry.forWireId(arg);
        if (entry == null) return false;
        int colon = arg.indexOf(':');
        if (colon < 0) throw new IllegalArgumentException("setSetting needs id:value");
        String id = arg.substring(0, colon);
        LevelSettings settings = load(context, entry);
        result.putBoolean("saved", settings.set(id, arg.substring(colon + 1)));
        result.putString("key", id);
        result.putString("value", settings.currentValue(id));
        return true;
    }

    private static List<LevelSettingField> parse(JSONArray settings) throws JSONException {
        List<LevelSettingField> out = new ArrayList<>();
        for (int i = 0; i < settings.length(); i++) {
            JSONObject s = settings.getJSONObject(i);
            if (s.getBoolean("readonly")) continue;      // read-only fields are never offered
            List<String> ids = new ArrayList<>();
            List<String> labels = new ArrayList<>();
            JSONArray options = s.optJSONArray("options");
            for (int n = 0; options != null && n < options.length(); n++) {
                ids.add(options.getJSONObject(n).getString("id"));
                labels.add(options.getJSONObject(n).getString("label"));
            }
            out.add(new LevelSettingField(s.getString("key"), s.getString("label"), s.getString("type"),
                    s.getString("value"),
                    s.has("minimum") ? Long.parseLong(s.getString("minimum")) : 0L,
                    s.has("maximum") ? Long.parseLong(s.getString("maximum")) : 0L, ids, labels,
                    s.has("stepUp") ? Long.parseLong(s.getString("stepUp")) : 1L,
                    s.has("stepDown") ? Long.parseLong(s.getString("stepDown")) : 1L));
        }
        return out;
    }

    private static String readAsset(Context context, String name) throws IOException {
        try (InputStream in = context.getAssets().open(name)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[4096];
            for (int n; (n = in.read(buffer)) > 0; ) out.write(buffer, 0, n);
            return new String(out.toByteArray(), StandardCharsets.UTF_8);
        }
    }

    String schema() { return schema; }
    /** False when the flavor does not ship this level's asset (no fields). */
    boolean present() { return present; }
    List<LevelSettingField> fields() { return fields; }

    /** The saved choice, or the level's own default. */
    String valueOf(LevelSettingField field) {
        String saved = prefs.getString(field.key, null);
        return saved == null ? field.defaultValue : saved;
    }

    private LevelSettingField byWireId(String wireId) {
        for (LevelSettingField field : fields) {
            if (field.wireId(prefix).equals(wireId)) return field;
        }
        throw new IllegalArgumentException("Unknown setting " + wireId);
    }

    /** The current value of the field with this wire id (saved choice or default). */
    String currentValue(String wireId) { return valueOf(byWireId(wireId)); }

    /** True for the ids this object serves (the provider routes on it). */
    boolean owns(String wireId) { return wireId != null && wireId.startsWith(prefix); }

    /** Validate and save one value; IllegalArgumentException saves nothing. Choosing the level's own default clears the choice. */
    boolean set(String wireId, String requested) {
        LevelSettingField field = byWireId(wireId);
        String value = field.validate(requested);
        SharedPreferences.Editor editor = prefs.edit();
        if (value.equals(field.defaultValue)) editor.remove(field.key);
        else editor.putString(field.key, value);
        return editor.commit();
    }

    boolean reset() { return prefs.edit().clear().commit(); }

    /** The user's changed values by OAD field key: what the engine's launch overrides take. */
    Map<String, String> overrides() { return LevelOverrides.changed(fields, prefs.getAll()); }

    /** The provider's entries (schema 1 shape: id, type, label, value, options or range). */
    JSONArray capabilityEntries() throws JSONException {
        JSONArray out = new JSONArray();
        for (LevelSettingField field : fields) {
            JSONObject entry = new JSONObject().put("id", field.wireId(prefix))
                    .put("type", field.type).put("label", title + ": " + field.label)
                    .put("value", valueOf(field));
            if (LevelSettingField.CHOICE.equals(field.type)) {
                JSONArray options = new JSONArray();
                for (int i = 0; i < field.optionIds.size(); i++) {
                    options.put(new JSONObject().put("id", field.optionIds.get(i))
                            .put("label", field.optionLabels.get(i)));
                }
                entry.put("options", options);
            } else if (LevelSettingField.INTEGER.equals(field.type)) {
                entry.put("minimum", Long.toString(field.minimum)).put("maximum", Long.toString(field.maximum));
            }   // a boolean has neither options nor a range
            // Slider steps pass through only when given (not 1), like the capabilities asset.
            if (field.stepUp != 1) entry.put("stepUp", Long.toString(field.stepUp));
            if (field.stepDown != 1) entry.put("stepDown", Long.toString(field.stepDown));
            out.put(entry);
        }
        return out;
    }
}
