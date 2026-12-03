package org.worldfoundry.screensaver;

import android.content.Context;
import android.os.Bundle;
import org.json.JSONException;
import org.json.JSONObject;

/** Duration of a random Dream level, stored independently by each app package. */
final class RotationSettings {
    static final String KEY = "change_after_minutes";
    private RotationSettings() { }

    static int load(Context context) {
        int value = context.getSharedPreferences("screensaver", Context.MODE_PRIVATE)
                .getInt(KEY, RotationInterval.DEFAULT_MINUTES);
        return RotationInterval.validOrDefault(value);
    }

    static JSONObject capability(Context context) throws JSONException {
        return new JSONObject().put("id", KEY).put("type", "integer")
                .put("label", "Change after (minutes)")
                .put("minimum", String.valueOf(RotationInterval.MIN_MINUTES))
                .put("maximum", String.valueOf(RotationInterval.MAX_MINUTES))
                .put("value", String.valueOf(load(context)));
    }

    static void set(Context context, Bundle result, String raw) {
        int value = RotationInterval.parse(raw);
        boolean saved = context.getSharedPreferences("screensaver", Context.MODE_PRIVATE)
                .edit().putInt(KEY, value).commit();
        result.putBoolean("saved", saved);
        result.putString(KEY, String.valueOf(load(context)));
    }
}
