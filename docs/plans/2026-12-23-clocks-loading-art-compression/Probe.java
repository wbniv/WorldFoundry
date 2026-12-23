package org.worldfoundry.artprobe;
import android.app.Activity;
import android.content.res.AssetManager;
import android.graphics.*;
import android.os.*;
import android.widget.TextView;
import android.util.Log;
import java.io.InputStream;
import java.util.Arrays;

public class Probe extends Activity implements Runnable {
    static { System.loadLibrary("artprobe"); }
    static native boolean unpack(AssetManager assets, String path, Bitmap image, int kind);
    final String[] names = {"walden_pond", "tide_harbour", "midnight_painters"};
    final String[] suffix = {"", ".90.jpg", ".92.webp", ".raw", ".rgb565", ".rgb565-up"};
    final int[][][] times = new int[3][6][6];
    int step;
    TextView view;
    Bitmap raw;
    public void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        view = new TextView(this);
        view.setTypeface(Typeface.MONOSPACE);
        view.setTextSize(16);
        view.setPadding(48,48,48,48);
        view.setText("Loading art • testing six formats");
        setContentView(view);
        view.postDelayed(this, 500);
    }
    Bitmap load(int scene, int kind) throws Exception {
        String path = names[scene] + ".png" + suffix[kind];
        if (kind < 3) {
            BitmapFactory.Options opts = new BitmapFactory.Options();
            opts.inPreferredConfig = Bitmap.Config.RGB_565;
            try (InputStream input = getAssets().open(path)) {
                return BitmapFactory.decodeStream(input, null, opts);
            }
        }
        Bitmap b = Bitmap.createBitmap(scene == 1 ? 1280 : 1672, scene == 1 ? 720 : 941, Bitmap.Config.RGB_565);
        if (!unpack(getAssets(), path, b, kind)) throw new IllegalStateException(path);
        return b;
    }
    public void run() {
        int round = step / 18, scene = (step / 6) % 3, kind = (step + round) % 6;
        try {
            long cpu = Debug.threadCpuTimeNanos();
            long start = System.nanoTime();
            Bitmap b = load(scene, kind);
            long ns = System.nanoTime() - start;
            cpu = Debug.threadCpuTimeNanos() - cpu;
            int lines = (int)Math.round(ns * 0.0000675);
            Log.i("WFArtProbe", "sample," + scene + "," + kind + "," + round + "," + ns + "," + cpu + "," + b.getAllocationByteCount() + "," + b.getConfig());
            if (round > 0) times[scene][kind][round-1] = lines;
            if (round == 0 && kind == 3) raw = b;
            else {
                if (round == 0 && kind > 3 && !raw.sameAs(b)) throw new IllegalStateException("pixel mismatch");
                b.recycle();
                if (round == 0 && kind == 5) { raw.recycle(); raw = null; }
            }
            if (++step < 126) { view.postDelayed(this, 35); return; }
            String result = "Cast1 • bitmap ready • median scanlines (60 Hz, 1125)\n\n                     PNG   JPG90  WebP92  Raw565    LZSS   LZ+Up\n";
            for (int i = 0; i < 3; ++i) {
                result += String.format("%-18s", names[i]);
                for (int[] v : times[i]) {
                    Arrays.sort(v);
                    result += String.format("%7d", (v[2]+v[3])/2);
                }
                result += "\n";
            }
            view.setText(result);
            Log.i("WFArtProbe", "complete");
        } catch (Exception ex) { view.setText(ex.toString()); Log.e("WFArtProbe", "failed", ex); }
    }
}
