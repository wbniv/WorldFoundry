package org.worldfoundry.screensaver;

import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import java.util.concurrent.atomic.AtomicBoolean;
import org.worldfoundry.wf_game.DropGlContextReceiver;

/** Test-only launcher: request one native context loss during a coordinator-owned run. */
public final class AquariumActivity extends LauncherActivity {
    private static final AtomicBoolean scheduled = new AtomicBoolean();
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (scheduled.compareAndSet(false, true)) {
            new Handler(Looper.getMainLooper()).postDelayed(DropGlContextReceiver::request, 25000);
        }
    }
}
