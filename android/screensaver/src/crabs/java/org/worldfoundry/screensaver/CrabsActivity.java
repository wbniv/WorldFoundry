package org.worldfoundry.screensaver;

import android.os.Bundle;

/** Open the single shore directly, keeping the shared launcher's remote controls. */
public final class CrabsActivity extends LauncherActivity {
    @Override protected void onCreate(Bundle state) {
        if (!getIntent().hasExtra(LevelLaunch.EXTRA_LEVEL)
                && !getIntent().hasExtra(ScreensaverPreviewActivity.EXTRA_DREAM)) {
            getIntent().putExtra(LevelLaunch.EXTRA_LEVEL, "crabs");
        }
        super.onCreate(state);
    }
}
