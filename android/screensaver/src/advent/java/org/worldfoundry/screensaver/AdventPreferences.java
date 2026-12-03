package org.worldfoundry.screensaver;

import android.content.Context;
import java.util.Collections;

/** Shared choice for the interactive calendar and its separate Dream process. */
final class AdventPreferences {
    private static final String FILE = "advent_settings";
    private static final String SNOW = "snowfall";
    private AdventPreferences() { }
    static boolean snow(Context context) {
        return context.getSharedPreferences(FILE, Context.MODE_PRIVATE).getBoolean(SNOW, true);
    }
    static void setSnow(Context context, boolean value) {
        context.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putBoolean(SNOW, value).apply();
    }
    static void apply(Context context, TankPlayer player) {
        player.launchOverrides("AdventSettings", Collections.singletonMap("Snowfall", snow(context) ? "1" : "0"));
    }
}
