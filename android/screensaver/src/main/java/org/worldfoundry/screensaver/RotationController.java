package org.worldfoundry.screensaver;

import android.content.Context;
import android.util.Log;
import java.util.Random;

/** Called on the engine thread; a prepared queue position is saved only on load. */
final class RotationController {
    private final LevelCatalog catalog;
    private final Context context;
    private final RotationStore store;
    private final Random random;
    private final int intervalSeconds;
    private RotationQueue current;
    private RotationQueue prepared;

    RotationController(Context context) {
        this.context = context.getApplicationContext();
        catalog = TankChoice.catalog(context);
        store = new RotationStore(context);
        random = TankChoice.rng();
        intervalSeconds = RotationSettings.load(context) * 60;
    }

    int intervalSeconds() { return intervalSeconds; }

    int nextLevel() {
        if (prepared == null) {
            prepared = current == null ? store.load(catalog.ids(), random) : current.next(random);
        }
        if (LevelSettings.SEA_STARS_TANK.equals(prepared.current())) {
            LevelSettings settings = LevelSettings.seaStars(context);
            for (java.util.Map.Entry<String, String> entry : settings.overrides().entrySet()) {
                TankPlayer.nativeLaunchOverride(settings.schema(), entry.getKey(), entry.getValue());
            }
        }
        return catalog.indexOf(prepared.current());
    }

    boolean levelLoaded(int index) {
        if (prepared == null || catalog.indexOf(prepared.current()) != index || !store.save(prepared)) return false;
        current = prepared;
        prepared = null;
        Log.i("DreamRotation", "loaded=" + current.current() + " position=" + current.position()
                + " count=" + current.order().size() + " intervalSeconds=" + intervalSeconds);
        return true;
    }
}
