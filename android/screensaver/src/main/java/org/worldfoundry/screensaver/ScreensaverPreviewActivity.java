package org.worldfoundry.screensaver;

import android.app.Activity;
import android.os.Bundle;
import android.view.WindowManager;

/** Shows the same live level as the selected Dream on demand. */
public final class ScreensaverPreviewActivity extends Activity {
    public static final String EXTRA_DREAM = "org.worldfoundry.screensaver.DREAM";
    public static final String SEAHORSE_GRID = "seahorse_grid";

    private TankPlayer player;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN,
                WindowManager.LayoutParams.FLAG_FULLSCREEN);
        DreamOrientation.apply(this, OrientationSettings.load(this));
        player = new TankPlayer(this);
        player.setScreensaver(true);
        setContentView(player.view());
    }

    @Override
    protected void onResume() {
        super.onResume();
        String dream = getIntent().getStringExtra(EXTRA_DREAM);
        if (SEAHORSE_GRID.equals(dream)) player.start(0);
        else if (!LevelLaunch.startChosen(this, player, getIntent().getStringExtra(LevelLaunch.EXTRA_LEVEL))) finish();
    }

    @Override
    protected void onPause() {
        player.stop();
        super.onPause();
        finish();
    }
}
