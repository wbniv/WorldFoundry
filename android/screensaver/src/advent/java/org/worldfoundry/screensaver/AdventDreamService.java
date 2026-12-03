package org.worldfoundry.screensaver;

import android.os.Handler;
import android.service.dreams.DreamService;

/** Automatic Advent presentation, available only during local December. */
public final class AdventDreamService extends DreamService {
    private final Handler handler = new Handler();
    private TankPlayer player;
    private boolean running;
    private final Runnable checkSeason = new Runnable() {
        @Override public void run() {
            if (!running) return;
            if (!AdventSeason.available()) { finish(); return; }
            handler.postDelayed(this, 5000);
        }
    };
    @Override public void onAttachedToWindow() {
        super.onAttachedToWindow();
        setInteractive(false);
        setFullscreen(true);
        DreamOrientation.apply(this, OrientationChoice.LANDSCAPE);
        if (!AdventSeason.available()) { finish(); return; }
        player = new TankPlayer(this);
        AdventPreferences.apply(this, player);
        setContentView(player.view());
    }
    @Override public void onDreamingStarted() {
        super.onDreamingStarted();
        if (player == null || !AdventSeason.available()) { finish(); return; }
        player.start(0);
        running = true;
        checkSeason.run();
    }
    @Override public void onDreamingStopped() {
        running = false;
        handler.removeCallbacks(checkSeason);
        if (player != null) player.stop();
        super.onDreamingStopped();
    }
    @Override public void onDetachedFromWindow() {
        running = false;
        handler.removeCallbacks(checkSeason);
        if (player != null) player.stop();
        player = null;
        super.onDetachedFromWindow();
    }
}
