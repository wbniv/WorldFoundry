package org.worldfoundry.screensaver;

/** Monotonic, measured work across the engine's ordered loading stages. */
final class LoadingProgress {
    static final int LEVEL_DATA = 0;
    static final int PERMANENT_ASSETS = 1;
    static final int ACTORS = 2;
    static final int FINALIZE = 3;
    static final int PREWARM = 4;
    static final int FIRST_FRAME = 5;

    // Initial time shares from the cast1 Yule stage trace; refine from roster traces.
    // The last 1% belongs exclusively to the first successful frame swap.
    private static final float[] WEIGHTS = {.01f, .38f, .05f, .17f, .01f, .37f};
    private static final String[] LABELS = {
        "Reading level…", "Loading assets…", "Building scene…",
        "Starting scene…", "Preparing display…", "Drawing first frame…"
    };
    private int stage = -1;
    private float filled;

    float filled() { return filled; }
    String label() { return stage < 0 ? "Loading level…" : LABELS[stage]; }

    float update(int nextStage, long done, long total) {
        if (nextStage < 0 || nextStage >= WEIGHTS.length || nextStage < stage) return filled;
        if (nextStage > stage) stage = nextStage;
        float base = 0;
        for (int i = 0; i < stage; ++i) base += WEIGHTS[i];
        float part = total > 0 ? Math.min(1f, Math.max(0f, (float) done / total)) : 0f;
        filled = Math.max(filled, Math.min(.99f, base + WEIGHTS[stage] * part));
        return filled;
    }

    void complete() { filled = 1f; }

    /**
     * How much longer a finished title screen stays up so that it has been visible for {@code minimum} ms.
     * {@code firstDrawn} is 0 when the artwork has not been drawn yet; 0 minimum never holds.
     */
    static long holdMillis(long minimum, long firstDrawn, long now) {
        if (minimum <= 0) return 0;
        return firstDrawn <= 0 ? minimum : Math.max(0, minimum - (now - firstDrawn));
    }
}
