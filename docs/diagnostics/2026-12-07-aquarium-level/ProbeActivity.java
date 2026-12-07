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
        Log.i("AquariumKeys", "synthetic key=" + key + " down=" + down + " handled=" + handled + " uptime=" + t);
    }
    private void hold(long at, int key, long duration) {
        handler.postDelayed(() -> send(key,true),at);
        handler.postDelayed(() -> send(key,false),at+duration);
    }
    private void capture(long at, String label) {
        handler.postDelayed(() -> {
            SurfaceView surface = findSurface(getWindow().getDecorView());
            if (surface == null || surface.getWidth() < 1 || surface.getHeight() < 1) {
                Log.e("AquariumSnapshot", label + " surface unavailable"); return;
            }
            Bitmap frame = Bitmap.createBitmap(surface.getWidth(),surface.getHeight(),Bitmap.Config.ARGB_8888);
            PixelCopy.request(surface,frame,result -> {
                if (result != PixelCopy.SUCCESS) { Log.e("AquariumSnapshot", label + " PixelCopy=" + result); frame.recycle(); return; }
                Bitmap small = Bitmap.createScaledBitmap(frame,960,540,true);
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                small.compress(Bitmap.CompressFormat.JPEG,45,bytes);
                String encoded = Base64.encodeToString(bytes.toByteArray(),Base64.NO_WRAP);
                int count = (encoded.length()+1799)/1800;
                for (int i=0;i<count;i++) Log.i("AquariumSnapshot",label+" "+i+"/"+count+" "+encoded.substring(i*1800,Math.min((i+1)*1800,encoded.length())));
                small.recycle();frame.recycle();
            },handler);
        },at);
    }
    private void captureWindow(long at, String label) {
        handler.postDelayed(() -> {
            View decor = getWindow().getDecorView();
            if (decor.getWidth() < 1 || decor.getHeight() < 1) return;
            Bitmap frame = Bitmap.createBitmap(decor.getWidth(), decor.getHeight(), Bitmap.Config.ARGB_8888);
            PixelCopy.request(getWindow(), frame, result -> {
                if (result != PixelCopy.SUCCESS) { Log.e("AquariumSnapshot",label+" PixelCopy="+result); frame.recycle(); return; }
                Bitmap small=Bitmap.createScaledBitmap(frame,960,540,true); ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                small.compress(Bitmap.CompressFormat.JPEG,45,bytes); String encoded=Base64.encodeToString(bytes.toByteArray(),Base64.NO_WRAP); int count=(encoded.length()+1799)/1800;
                for(int i=0;i<count;i++) Log.i("AquariumSnapshot",label+" "+i+"/"+count+" "+encoded.substring(i*1800,Math.min((i+1)*1800,encoded.length())));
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
                Log.i("AquariumProbe", label + " " + in.readLine());
            } catch (Exception e) { Log.e("AquariumProbe", label + " failed", e); }
        }).start(), at);
    }
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (!scheduled.compareAndSet(false,true)) return;
        captureWindow(4500,"title-menu");
        hold(6500,KeyEvent.KEYCODE_DPAD_CENTER,150);
        captureWindow(6800,"title-transition-early"); captureWindow(7400,"title-transition-late");
        probe(11000,"before");
        hold(14000,KeyEvent.KEYCODE_DPAD_CENTER,1700);
        probe(18000,"paused-early"); probe(24000,"paused-late");
        hold(26000,KeyEvent.KEYCODE_DPAD_LEFT,150); capture(27500,"fps-off-form");
        hold(29000,KeyEvent.KEYCODE_BACK,100); probe(31500,"resumed");
        hold(34000,KeyEvent.KEYCODE_DPAD_CENTER,1700); capture(37000,"reopened");
        hold(39000,KeyEvent.KEYCODE_DPAD_RIGHT,150); capture(40000,"fps-on-form");
        hold(42000,KeyEvent.KEYCODE_BACK,100); capture(45000,"fps-on-scene");
    }
}
