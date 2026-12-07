package org.worldfoundry.screensaver;

import android.graphics.Bitmap;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Base64;
import android.util.Log;
import android.view.KeyEvent;
import android.view.PixelCopy;
import android.view.SurfaceView;
import android.view.View;
import android.view.ViewGroup;
import java.io.ByteArrayOutputStream;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.net.Socket;
import java.util.concurrent.atomic.AtomicBoolean;

/** Test-only: exercise the app key handler and log captured surface images. */
public final class AquariumActivity extends LauncherActivity {
    private static final AtomicBoolean scheduled = new AtomicBoolean();
    private final Handler handler = new Handler(Looper.getMainLooper());
    private SurfaceView findSurface(View view) {
        if (view instanceof SurfaceView) return (SurfaceView) view;
        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                SurfaceView found = findSurface(group.getChildAt(i));
                if (found != null) return found;
            }
        }
        return null;
    }
    private void send(int key, boolean down) {
        long t = SystemClock.uptimeMillis();
        boolean handled = dispatchKeyEvent(new KeyEvent(t,t,down ? KeyEvent.ACTION_DOWN : KeyEvent.ACTION_UP,key,0));
        Log.i("ThaiAnimeKeys", "synthetic key=" + key + " down=" + down + " handled=" + handled + " uptime=" + t);
    }
    private void hold(long at, int key, long duration) {
        handler.postDelayed(() -> send(key,true),at);
        handler.postDelayed(() -> send(key,false),at+duration);
    }
    private void capture(long at, String label) {
        handler.postDelayed(() -> {
            SurfaceView surface = findSurface(getWindow().getDecorView());
            if (surface == null || surface.getWidth() < 1 || surface.getHeight() < 1) {
                Log.e("ThaiAnimeSnapshot", label + " surface unavailable"); return;
            }
            Bitmap frame = Bitmap.createBitmap(surface.getWidth(),surface.getHeight(),Bitmap.Config.ARGB_8888);
            PixelCopy.request(surface,frame,result -> {
                if (result != PixelCopy.SUCCESS) { Log.e("ThaiAnimeSnapshot", label + " PixelCopy=" + result); frame.recycle(); return; }
                Bitmap small = Bitmap.createScaledBitmap(frame,640,360,true);
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                small.compress(Bitmap.CompressFormat.JPEG,65,bytes);
                String encoded = Base64.encodeToString(bytes.toByteArray(),Base64.NO_WRAP);
                int count = (encoded.length()+1799)/1800;
                for (int i=0;i<count;i++) Log.i("ThaiAnimeSnapshot",label+" "+i+"/"+count+" "+encoded.substring(i*1800,Math.min((i+1)*1800,encoded.length())));
                small.recycle();frame.recycle();
            },handler);
        },at);
    }
    private void probe(long at, String label) {
        handler.postDelayed(() -> new Thread(() -> {
            try (Socket socket = new Socket("127.0.0.1", 7777)) {
                socket.setSoTimeout(6000);
                OutputStreamWriter out = new OutputStreamWriter(socket.getOutputStream(), "UTF-8");
                out.write("{\"v\":1,\"request\":1,\"op\":\"snapshot\",\"timeout_ms\":5000}\n");
                out.flush();
                BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream(), "UTF-8"));
                Log.i("ThaiAnimeProbe", label + " " + in.readLine());
            } catch (Exception e) { Log.e("ThaiAnimeProbe", label + " failed", e); }
        }).start(), at);
    }
    private void display(long at) {
        hold(at,KeyEvent.KEYCODE_DPAD_CENTER,1700);
        hold(at+2300,KeyEvent.KEYCODE_DPAD_DOWN,150);
        hold(at+2600,KeyEvent.KEYCODE_DPAD_DOWN,150);
        hold(at+2900,KeyEvent.KEYCODE_DPAD_DOWN,150);
        hold(at+3200,KeyEvent.KEYCODE_DPAD_LEFT,150);
        hold(at+3500,KeyEvent.KEYCODE_DPAD_DOWN,150);
        hold(at+3800,KeyEvent.KEYCODE_DPAD_RIGHT,150);
    }
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (!scheduled.compareAndSet(false,true)) return;
        probe(7000,"before");display(9000);probe(12000,"paused-early");probe(15000,"paused-late");
        hold(13200,KeyEvent.KEYCODE_DPAD_LEFT,150);capture(13600,"fps-off-form");hold(16000,KeyEvent.KEYCODE_BACK,100);
        capture(18000,"fps-off-scene");display(21000);capture(25100,"fps-off-reopened");
        hold(25500,KeyEvent.KEYCODE_DPAD_RIGHT,150);hold(26000,KeyEvent.KEYCODE_DPAD_DOWN,150);hold(26300,KeyEvent.KEYCODE_DPAD_LEFT,150);capture(26600,"mip-off-form");hold(27000,KeyEvent.KEYCODE_BACK,100);
        capture(30000,"off-first-scene");probe(31000,"off-first-start");probe(46000,"off-first-end");
        display(49000);hold(53100,KeyEvent.KEYCODE_DPAD_DOWN,150);hold(53400,KeyEvent.KEYCODE_DPAD_RIGHT,150);capture(53700,"mip-on-form");hold(54000,KeyEvent.KEYCODE_BACK,100);
        capture(57000,"on-scene");probe(58000,"on-start");probe(73000,"on-end");
        display(76000);hold(80100,KeyEvent.KEYCODE_DPAD_DOWN,150);hold(80400,KeyEvent.KEYCODE_DPAD_LEFT,150);capture(80700,"mip-off-again-form");hold(81000,KeyEvent.KEYCODE_BACK,100);
        capture(84000,"off-last-scene");probe(85000,"off-last-start");probe(100000,"off-last-end");
        display(103000);hold(107100,KeyEvent.KEYCODE_DPAD_DOWN,150);hold(107400,KeyEvent.KEYCODE_DPAD_RIGHT,150);hold(108000,KeyEvent.KEYCODE_BACK,100);probe(111000,"restored");
    }
}
