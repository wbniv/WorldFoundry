package org.worldfoundry.screensaver;

import android.app.Activity;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.Message;
import android.os.Messenger;
import android.os.RemoteException;
import android.view.WindowManager;

/** One outstanding request. Launching directly or losing the sender leaves a quiet, autonomous level. */
public final class ChoirActivity extends Activity {
    private static final String EXTRA = "org.worldfoundry.screensaver.CHOIR_V1";
    private static native void nativeBands(float[] bands, float[] walls, boolean reduced, int sequence);
    static native void nativeReport(float[] values);
    interface Inspector {
        void receive(Bundle data);
        void report(Bundle data);
        boolean key(int code);
        void stop();
    }
    private Inspector inspector;

    @Override public boolean onKeyDown(int code, android.view.KeyEvent event) {
        return (inspector != null && inspector.key(code)) || super.onKeyDown(code, event);
    }
    private TankPlayer player;
    private Messenger source;
    private final Handler handler = new Handler(Looper.getMainLooper(), this::received);
    private final Messenger replies = new Messenger(handler);

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        DreamOrientation.apply(this, OrientationSettings.load(this));
        player = new TankPlayer(this);
        player.setScreensaver(true);
        setContentView(player.view());
        String caller = getCallingPackage();
        if ("net.biohack.homeboard.debug".equals(caller) || "net.biohack.homeboard".equals(caller))
            source = getIntent().getParcelableExtra(EXTRA);
        if (source != null && "net.biohack.homeboard.debug".equals(caller)
                && getIntent().getBooleanExtra("soundCheck", false)) {
            try {
                inspector = (Inspector)Class.forName("org.worldfoundry.screensaver.ChoirMonitor")
                        .getConstructor(ChoirActivity.class).newInstance(this);
            } catch (ReflectiveOperationException absent) {
                finish();
            }
        }
    }

    @Override protected void onResume() {
        super.onResume();
        player.start(0);
        request();
    }

    private void request() {
        if (source == null) return;
        Message request = Message.obtain();
        request.what = 1;
        request.replyTo = replies;
        if (inspector != null) inspector.report(request.getData());
        try { source.send(request); }
        catch (RemoteException gone) { source = null; }
    }

    private boolean received(Message message) {
        if (source == null || message.what != 1) return true;
        float[] levels = message.getData().getFloatArray("bands");
        if (levels != null && levels.length == 8) {
            nativeBands(levels, message.getData().getFloatArray("walls"), message.arg1 != 0, inspector == null ? 0 : message.getData().getInt("seq"));
            if (inspector != null) inspector.receive(message.getData());
        }
        handler.postDelayed(this::request, 50);
        return true;
    }

    @Override protected void onPause() {
        if (inspector != null) inspector.stop();
        source = null;
        handler.removeCallbacksAndMessages(null);
        player.stop();
        super.onPause();
        finish();
    }
}
