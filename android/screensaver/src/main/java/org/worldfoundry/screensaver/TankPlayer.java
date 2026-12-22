package org.worldfoundry.screensaver;

import android.content.Context;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.os.Process;
import android.view.MotionEvent;
import android.view.Display;
import android.graphics.Point;
import android.hardware.display.DisplayManager;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.Surface;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import android.view.View;
import android.widget.FrameLayout;
import java.io.File;
import java.io.IOException;

/** Surface and render thread shared by the Dream, the preview and the TV launcher's tank menu. */
final class TankPlayer implements SurfaceHolder.Callback {
    static { System.loadLibrary("wf_dream"); }

    /**
     * The level index that runs the launcher's tank menu instead of one tank: the playable menu
     * bundle (assets/menu-cd.iff) with the engine's own level menu. dream_host.cc's kMenuLevel.
     * docs/plans/2026-11-21-one-aquarium-app.md.
     */
    static final int MENU = -1;

    private final SurfaceView view;
    private final FrameLayout contentView;
    private Thread thread;
    private volatile boolean started;
    private boolean remoteInput;
    private int level;
    private String configureLine;
    private String[] launchOverrideTriples = new String[0];
    private Runnable onEngineExit;
    private RotationController rotation;
    private volatile boolean engineExited;
    private final boolean tvDevice;
    private int requestedWidth;
    private int requestedHeight;
    /** True when this player shows the screensaver's content outside a DreamService (the preview activity). */
    private boolean screensaver;
    private GompaLoadingView gompaLoading;
    private GompaLoadingView loadedTitle;
    private final LoadingGeneration loadingGeneration = new LoadingGeneration();
    private volatile long loadingEpoch;
    private volatile boolean loadingFailure;

    private static native void nativeRun(android.content.res.AssetManager assets, Surface surface,
                                         int level, String logPath, RotationController rotation, TankPlayer player,
                                         boolean remoteInput);
    private static native void nativeConfigure(String line);
    static native void nativeLaunchOverride(String schema, String key, String value);
    private static native void nativePrepare();
    private static native void nativeStop();
    private static native boolean nativeKey(int keyCode, boolean down);
    private static native void nativeTouchConfigure(boolean enabled, float density);
    private static native void nativeLevelGestures(boolean on);
    private static native boolean nativeStick(float x, float y, float hatX, float hatY);
    private static native boolean nativeTouch(int action, int actionIndex, int viewWidth, int viewHeight,
                                              int[] ids, float[] xs, float[] ys);
    private static native void nativeBack();

    TankPlayer(Context context) {
        view = new SurfaceView(context);
        view.getHolder().addCallback(this);
        // Enable phone touch for the chooser and settings; TVs use their remote.
        PackageManager features = context.getPackageManager();
        tvDevice = features.hasSystemFeature(PackageManager.FEATURE_LEANBACK);
        nativeTouchConfigure(features.hasSystemFeature(PackageManager.FEATURE_TOUCHSCREEN)
                && !features.hasSystemFeature(PackageManager.FEATURE_LEANBACK),
                context.getResources().getDisplayMetrics().density);
        view.setOnTouchListener((v, event) -> touch(v, event));
        contentView = new FrameLayout(context) {
            private int surfaceHeight;

            @Override protected void onMeasure(int widthSpec, int heightSpec) {
                super.onMeasure(widthSpec, heightSpec);
                int width = MeasureSpec.getSize(widthSpec);
                int height = MeasureSpec.getSize(heightSpec);
                // The tank is composed for a landscape display. Keep its full width visible
                // on a portrait phone instead of applying a narrow portrait projection.
                surfaceHeight = width < height ? Math.min(height, width * 9 / 16) : height;
                view.measure(MeasureSpec.makeMeasureSpec(width, MeasureSpec.EXACTLY),
                        MeasureSpec.makeMeasureSpec(surfaceHeight, MeasureSpec.EXACTLY));
            }

            @Override protected void onLayout(boolean changed, int left, int top, int right, int bottom) {
                super.onLayout(changed, left, top, right, bottom);
                int width = right - left;
                int height = bottom - top;
                int surfaceTop = (height - surfaceHeight) / 2;
                view.layout(0, surfaceTop, width, surfaceTop + surfaceHeight);
                updateSurfaceSize();
            }
        };
        DisplayManager displays = (DisplayManager) context.getSystemService(Context.DISPLAY_SERVICE);
        DisplayManager.DisplayListener displayListener = new DisplayManager.DisplayListener() {
            @Override public void onDisplayAdded(int id) { view.post(TankPlayer.this::updateSurfaceSize); }
            @Override public void onDisplayRemoved(int id) { view.post(TankPlayer.this::updateSurfaceSize); }
            @Override public void onDisplayChanged(int id) {
                Display active = view.getDisplay();
                if (active == null || active.getDisplayId() == id) view.post(TankPlayer.this::updateSurfaceSize);
            }
        };
        view.addOnAttachStateChangeListener(new View.OnAttachStateChangeListener() {
            @Override public void onViewAttachedToWindow(View v) {
                if (displays != null) displays.registerDisplayListener(displayListener, new Handler(Looper.getMainLooper()));
                view.post(TankPlayer.this::updateSurfaceSize);
            }
            @Override public void onViewDetachedFromWindow(View v) {
                if (displays != null) displays.unregisterDisplayListener(displayListener);
            }
        });
        contentView.setBackgroundColor(Color.BLACK);
        contentView.addView(view, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));

    }

    // A TV may composite its UI at 1080p even while outputting 4K. Request a
    // physical-size rendering buffer only when this view occupies the display.
    private void updateSurfaceSize() {
        Display display = view.getDisplay();
        int width = 0, height = 0;
        if (tvDevice && display != null && view.getWidth() > 0 && view.getHeight() > 0) {
            Point logical = new Point();
            display.getRealSize(logical);
            Display.Mode mode = display.getMode();
            int[] requested = SurfaceResolution.choose(tvDevice, view.getWidth(), view.getHeight(),
                    logical.x, logical.y, mode.getPhysicalWidth(), mode.getPhysicalHeight());
            width = requested[0]; height = requested[1];
        }
        if (width == requestedWidth && height == requestedHeight) return;
        requestedWidth = width; requestedHeight = height;
        try {
            if (width > 0) view.getHolder().setFixedSize(width, height);
            else view.getHolder().setSizeFromLayout();
            Log.i("TankPlayer", "surface requested=" + width + "x" + height);
        } catch (RuntimeException error) {
            requestedWidth = requestedHeight = 0;
            view.getHolder().setSizeFromLayout();
            Log.w("TankPlayer", "native surface request failed; using layout", error);
        }
    }

    View view() { return contentView; }

    void rotate(RotationController controller) { rotation = controller; }

    /** Enable launcher remote input before the player starts; Dreams and previews leave it disabled. */
    void remoteInput(boolean enabled) { remoteInput = enabled; }

    void start(int selectedLevel) {
        level = selectedLevel;
        ++loadingEpoch;
        loadingFailure = false;
        started = true;
        startIfReady();
    }

    private TvPicker picker;
    private boolean hasPresentation;

    void startMenu() {
        // Only bundles supplying a picker theme participate. Other shells may
        // have neither a level manifest nor an Android presentation.
        try (java.io.InputStream theme = view.getContext().getAssets().open("picker.json")) {
            hasPresentation = true;
        } catch (IOException absent) {
            hasPresentation = false;
        }
        if (hasPresentation && tvDevice && picker == null) {
            picker = new TvPicker(view.getContext());
            contentView.addView(picker);
        }
        start(MENU);
    }

    // Called on the engine thread before the menu starts. Only the registered
    // pre-launch editors can act on these exported settings schemas.
    String[] entrySchemas() {
        if (!hasPresentation) return null;
        Context context = view.getContext();
        LevelCatalog catalog = TankChoice.catalog(context);
        String[] schemas = new String[catalog.size()];
        for (int i = 0; i < schemas.length; i++) {
            LevelSettings owner = LevelSettings.forTank(context, catalog.ids().get(i));
            schemas[i] = owner == null ? "" : owner.schema();
        }
        return schemas;
    }

    int pickerCursor() { return picker == null ? -1 : picker.initialCursor(); }

    void pickerChanged(int cursor, int first, boolean settings) {
        view.post(() -> {
            if (started && picker != null) picker.show(cursor, first, settings);
        });
    }

    /**
     * Run on the main thread when the engine ends by itself while started, including launcher Back.
     * The caller finishes its activity; {@link #stop} then ends the process, as after any run.
     */
    void onEngineExit(Runnable action) { onEngineExit = action; }

    /** A launcher remote key; true when the engine uses it. */
    boolean key(int keyCode, boolean down) { return nativeKey(keyCode, down); }

    /** Camera gestures on a touchscreen: a one-finger drag turns the level's camera, a two-finger pinch dollies it. Advent only. */
    void levelGestures(boolean on) { nativeLevelGestures(on); }

    /** A hardware gamepad's left stick and hat; true when the host took them. */
    boolean stick(float x, float y, float hatX, float hatY) { return nativeStick(x, y, hatX, hatY); }

    /** One touch on the surface view, handed to the controller; true when it took the event. */
    private static boolean touch(View v, MotionEvent event) {
        int count = event.getPointerCount();
        int[] ids = new int[count];
        float[] xs = new float[count];
        float[] ys = new float[count];
        for (int i = 0; i < count; i++) {
            ids[i] = event.getPointerId(i);
            xs[i] = event.getX(i);
            ys[i] = event.getY(i);
        }
        return nativeTouch(event.getActionMasked(), event.getActionIndex(), v.getWidth(), v.getHeight(), ids, xs, ys);
    }

    /** Back released in the tank menu: closes a settings form, returns from a tank, or leaves. */
    /** A key press ends the minimum display time of a title screen whose level has already loaded. */
    void dismissTitle() {
        if (gompaLoading != null && gompaLoading == loadedTitle) clearLoadingOverlay();
    }

    void back() { if (loadingFailure) exitAfterLoadingFailure(); else nativeBack(); }

    /** Hands the engine a launch-parameter line on the next start; unset leaves other flavors untouched. */
    void configure(String line) { configureLine = line; }

    /** Engine launch overrides (schema, OAD field key, value) to set on the player thread before the level loads. */
    void launchOverrides(String[] triples) { launchOverrideTriples = triples.clone(); }

    /** As {@link #launchOverrides(String[])}, for one schema's values. */
    void launchOverrides(String schema, java.util.Map<String, String> values) {
        String[] triples = new String[values.size() * 3];
        int at = 0;
        for (java.util.Map.Entry<String, String> entry : values.entrySet()) {
            triples[at++] = schema;
            triples[at++] = entry.getKey();
            triples[at++] = entry.getValue();
        }
        launchOverrideTriples = triples;
    }

    /** The preview activity shows the Dream's content on demand: like the Dream, it draws no loading screen. */
    void setScreensaver(boolean on) {
        screensaver = on;
    }

    void stop() {
        if (picker != null) picker.dispose();
        started = false;
        ++loadingEpoch;
        loadingGeneration.cancel();
        clearLoadingOverlay();
        nativeStop();
        // The engine already ended (Back on the menu): its process-lifetime globals end with the process.
        if (engineExited) Process.killProcess(Process.myPid());
    }

    // Called by the native loading bridge on the engine thread. A generation
    // distinguishes queued UI callbacks from a later rotation or stopped run.
    void loadingStarted(final int index, final long generation) {
        final long epoch = loadingEpoch;
        view.post(() -> {
            if (!started || epoch != loadingEpoch || !loadingGeneration.start(generation)) return;
            clearLoadingOverlay();
            // A screensaver must not flash a loading screen: the display stays as it was until the level's first frame.
            if (!LoadingIndicator.shownIn(screensaver || view.getContext() instanceof android.service.dreams.DreamService)) return;
            try {
                LevelCatalog catalog = TankChoice.catalog(view.getContext());
                if (index < 0 || index >= catalog.size()) return;
                String id = catalog.ids().get(index);
                gompaLoading = new GompaLoadingView(view.getContext(), id, catalog.label(id));
                gompaLoading.setStage(LoadingProgress.LEVEL_DATA, 0, 1);
                contentView.addView(gompaLoading, new FrameLayout.LayoutParams(
                        FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
            } catch (IOException | IllegalStateException error) {
                Log.w("TankPlayer", "Could not show level loading screen", error);
                gompaLoading = null;
            }
        });
    }

    void loadingProgress(final long generation, final int stage, final long done, final long total) {
        final long epoch = loadingEpoch;
        view.post(() -> {
            if (started && epoch == loadingEpoch && loadingGeneration.accepts(generation) && gompaLoading != null)
                gompaLoading.setStage(stage, done, total);
        });
    }

    void loadingFinished(final long generation) {
        final long epoch = loadingEpoch;
        view.post(() -> {
            if (!started || epoch != loadingEpoch || !loadingGeneration.finish(generation)) return;
            final GompaLoadingView finishing = gompaLoading;
            if (finishing == null) return;
            finishing.setComplete();
            loadedTitle = finishing;
            // A tank loads in well under a second, so its title screen stays up for the package's minimum
            // (res/values loading_title_min_ms; 0 removes it on the next frame). Any key dismisses it.
            final long hold = LoadingProgress.holdMillis(
                    view.getContext().getResources().getInteger(R.integer.loading_title_min_ms),
                    finishing.firstDrawnMillis(), android.os.SystemClock.uptimeMillis());
            finishing.postOnAnimation(() -> finishing.postDelayed(() -> {
                if (started && epoch == loadingEpoch && loadingGeneration.isLatest(generation)
                        && gompaLoading == finishing) clearLoadingOverlay();
            }, hold));
        });
    }

    void loadingCancelled(final long generation) {
        final long epoch = loadingEpoch;
        view.post(() -> {
            if (epoch == loadingEpoch && loadingGeneration.finish(generation)) clearLoadingOverlay();
        });
    }

    void loadingFailed(final long generation) {
        final long epoch = loadingEpoch;
        loadingFailure = true;
        view.post(() -> {
            if (!started || epoch != loadingEpoch) return;
            if (generation >= 0 && !loadingGeneration.isLatest(generation)) { loadingFailure = false; return; }
            if (generation >= 0) loadingGeneration.finish(generation);
            if (gompaLoading == null) { exitAfterLoadingFailure(); return; }
            gompaLoading.setFailure();
            gompaLoading.setOnClickListener(v -> exitAfterLoadingFailure());
        });
    }

    private void exitAfterLoadingFailure() {
        if (onEngineExit != null) onEngineExit.run(); else stop();
    }

    private void clearLoadingOverlay() {
        if (gompaLoading != null) {
            contentView.removeView(gompaLoading);
            gompaLoading = null;
        }
    }

    private void startIfReady() {
        if (!started || thread != null || !view.getHolder().getSurface().isValid()) return;
        final Surface surface = view.getHolder().getSurface();
        final int selected = level;
        final String configure = configureLine;
        final String[] overrides = launchOverrideTriples;
        final RotationController rotationController = rotation;
        final boolean interactive = remoteInput;
        File logDirectory = view.getContext().getExternalFilesDir(null);
        final String logPath = logDirectory == null ? null : new File(logDirectory, "wf.log").getAbsolutePath();
        nativePrepare();
        thread = new Thread(() -> {
            if (started && configure != null) nativeConfigure(configure);
            for (int i = 0; started && i + 2 < overrides.length; i += 3) {
                nativeLaunchOverride(overrides[i], overrides[i + 1], overrides[i + 2]);
            }
            if (started) nativeRun(view.getContext().getAssets(), surface, selected, logPath, rotationController, this, interactive);
            // The renderer has process-lifetime globals. Both callers run in a
            // dedicated process, so ending a stopped player resets them safely.
            // engineExited is written before started is read, and stop() writes started before
            // reading engineExited, so whichever runs second ends the process.
            engineExited = true;
            if (!started) Process.killProcess(Process.myPid());
            // Still started: the engine ended by itself (Back on the tank menu). Let the activity
            // finish; its onPause calls stop(), which then ends the process.
            final Runnable exit = onEngineExit;
            if (exit != null && !loadingFailure) view.post(exit);
        }, "aquarium-player");
        thread.start();
    }

    @Override public void surfaceCreated(SurfaceHolder holder) { startIfReady(); }
    @Override public void surfaceChanged(SurfaceHolder holder, int format, int width, int height) {
        Log.i("TankPlayer", "surface actual=" + width + "x" + height);
    }
    @Override public void surfaceDestroyed(SurfaceHolder holder) {
        stop();
        if (thread != null) {
            try { thread.join(3000); }
            catch (InterruptedException error) { Thread.currentThread().interrupt(); }
        }
    }
}
