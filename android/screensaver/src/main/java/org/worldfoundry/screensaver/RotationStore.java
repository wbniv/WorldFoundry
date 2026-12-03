package org.worldfoundry.screensaver;

import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** One atomic saved cycle per application package, independent of the selected level. */
final class RotationStore {
    // The Dream is a separate Android process: do not share a preferences file
    // with the settings provider, which could overwrite its cached contents.
    private static final String PREFS = "random_rotation_state";
    private static final String KEY = "random_rotation_queue";
    private final SharedPreferences prefs;

    RotationStore(Context context) {
        prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    RotationQueue load(List<String> roster, Random rng) {
        String json = prefs.getString(KEY, null);
        if (json != null) {
            try {
                JSONObject saved = new JSONObject(json);
                JSONArray entries = saved.getJSONArray("order");
                List<String> order = new ArrayList<>();
                for (int i = 0; i < entries.length(); i++) order.add(entries.getString(i));
                return RotationQueue.restore(order, saved.getInt("position")).reconcile(roster, rng);
            } catch (JSONException | IllegalArgumentException error) {
                // Invalid or obsolete state cannot prevent a Dream from starting.
            }
        }
        return RotationQueue.start(roster, rng);
    }

    boolean save(RotationQueue state) {
        try {
            JSONObject saved = new JSONObject().put("order", new JSONArray(state.order()))
                    .put("position", state.position());
            return prefs.edit().putString(KEY, saved.toString()).commit();
        } catch (JSONException error) {
            throw new IllegalStateException(error);
        }
    }
}
