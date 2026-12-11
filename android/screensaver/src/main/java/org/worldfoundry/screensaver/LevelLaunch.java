package org.worldfoundry.screensaver;

import android.content.Context;
import android.util.Log;
import android.widget.Toast;

/**
 * Starts one level of the package, with that level's saved settings as launch overrides
 * ({@link LevelOverrides}): the saved choice (what the Dream plays), or the one-run
 * {@link #EXTRA_LEVEL} a launcher, adb or the coordinator passes. Generic: the decision is
 * {@link LevelCatalog#choose}, so any package with a LevelCatalog uses it unchanged.
 * docs/plans/2026-11-21-aquarium-menu-and-screensaver-launch.md, Phase 3.
 */
final class LevelLaunch {
    /** Intent string extra: a catalogue id or {@code random}. One run only; it is never saved. */
    static final String EXTRA_LEVEL = "org.worldfoundry.screensaver.LEVEL";
    private static final String TAG = "LevelLaunch";

    private LevelLaunch() { }

    /** Only Dreams with a random multi-level choice rotate; pinned launches remain unchanged. */
    static boolean startDream(Context context, TankPlayer player) {
        LevelCatalog catalog = TankChoice.catalog(context);
        if (TankChoice.RANDOM.equals(TankChoice.get(context)) && catalog.size() > 1) {
            player.rotate(new RotationController(context));
            player.start(0); // The rotation hook selects the actual first index.
            return true;
        }
        return startChosen(context, player, null);
    }

    /**
     * Choose the level, set its launch overrides, start it. {@code requested} is the LEVEL extra, or
     * null for the saved choice (Random is resolved once, here). An id the catalogue does not hold is
     * an error: log it, show it, start nothing, return false (the caller finishes). It never falls
     * back to the saved tank, and nothing is written to the saved choice on any path.
     */
    static boolean startChosen(Context context, TankPlayer player, String requested) {
        LevelCatalog catalog = TankChoice.catalog(context);
        String tank;
        try {
            tank = catalog.choose(requested, TankChoice.get(context), TankChoice.rng());
        } catch (IllegalArgumentException error) {
            Log.e(TAG, error.getMessage());
            Toast.makeText(context, error.getMessage(), Toast.LENGTH_LONG).show();
            return false;
        }
        // The chosen level's own saved settings (LevelSettingsRegistry); a level without any leaves
        // the player's overrides alone (the Advent flavor sets its own before this).
        final Context app = context.getApplicationContext();
        String[] overrides = LevelOverrides.triples(tank, level -> LevelSettings.overridesFor(app, level));
        if (overrides.length > 0) player.launchOverrides(overrides);
        player.start(catalog.indexOf(tank));
        return true;
    }
}
