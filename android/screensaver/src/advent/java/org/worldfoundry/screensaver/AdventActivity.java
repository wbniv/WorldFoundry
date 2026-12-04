package org.worldfoundry.screensaver;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.os.Handler;
import android.view.Gravity;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.WindowManager;
import android.widget.TextView;

/** Interactive Advent entry point, with the local December gate. */
public final class AdventActivity extends Activity {
    private final Handler handler = new Handler();
    private TankPlayer player;
    private boolean active;
    private final Runnable checkSeason = new Runnable() {
        @Override public void run() {
            if (!active) return;
            if (player != null && !AdventSeason.available()) {
                player.stop();
                finish();
                return;
            }
            if (player == null && AdventSeason.available()) startPlayer();
            handler.postDelayed(this, 5000);
        }
    };

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        DreamOrientation.apply(this, OrientationChoice.LANDSCAPE);
        if (!AdventSeason.available()) {
            TextView message = new TextView(this);
            message.setText("Available in December");
            message.setTextSize(28);
            message.setTextColor(Color.WHITE);
            message.setBackgroundColor(Color.rgb(19, 28, 53));
            message.setGravity(Gravity.CENTER);
            setContentView(message);
        }
    }

    private void startPlayer() {
        player = new TankPlayer(this);
        AdventPreferences.apply(this, player);
        player.levelGestures(true);
        player.onEngineExit(this::finish);
        setContentView(player.view());
        player.startMenu();
    }

    @Override protected void onResume() {
        super.onResume();
        active = true;
        checkSeason.run();
    }

    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if (player != null) {
            int action = event.getAction();
            if (event.getKeyCode() == KeyEvent.KEYCODE_BACK) {
                if (action == KeyEvent.ACTION_UP && !event.isCanceled()) player.back();
                return true;
            }
            if ((action == KeyEvent.ACTION_DOWN || action == KeyEvent.ACTION_UP)
                    && player.key(event.getKeyCode(), action == KeyEvent.ACTION_DOWN)) return true;
        }
        return super.dispatchKeyEvent(event);
    }

    @Override public boolean dispatchGenericMotionEvent(MotionEvent event) {
        if (player != null && (event.getSource() & InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK
                && event.getAction() == MotionEvent.ACTION_MOVE
                && player.stick(event.getAxisValue(MotionEvent.AXIS_X), event.getAxisValue(MotionEvent.AXIS_Y),
                        event.getAxisValue(MotionEvent.AXIS_HAT_X), event.getAxisValue(MotionEvent.AXIS_HAT_Y))) return true;
        return super.dispatchGenericMotionEvent(event);
    }

    @Override protected void onPause() {
        active = false;
        handler.removeCallbacks(checkSeason);
        if (player != null) { player.stop(); finish(); }
        super.onPause();
    }
}
