package org.worldfoundry.screensaver;

/** Run with javac/java; no Android or JUnit dependencies. */
public final class LoadingProgressTest {
    private static void equal(float actual, float expected) {
        if (Math.abs(actual - expected) > .00001f)
            throw new AssertionError(actual + " != " + expected);
    }

    public static void main(String[] args) {
        LoadingProgress progress = new LoadingProgress();
        equal(progress.filled(), 0);
        equal(progress.update(LoadingProgress.LEVEL_DATA, 0, 1), 0);
        equal(progress.update(LoadingProgress.LEVEL_DATA, 1, 1), .01f);
        equal(progress.update(LoadingProgress.PERMANENT_ASSETS, 5, 10), .20f);
        equal(progress.update(LoadingProgress.PERMANENT_ASSETS, 2, 10), .20f);
        equal(progress.update(LoadingProgress.ACTORS, 50, 100), .415f);
        if (!progress.label().equals("Building scene…")) throw new AssertionError(progress.label());
        equal(progress.update(LoadingProgress.PERMANENT_ASSETS, 10, 10), .415f);
        equal(progress.update(LoadingProgress.FINALIZE, 0, 0), .44f);
        equal(progress.update(LoadingProgress.FINALIZE, 3, 3), .61f);
        equal(progress.update(LoadingProgress.PREWARM, 1, 1), .62f);
        equal(progress.update(LoadingProgress.FIRST_FRAME, 500, 1000), .805f);
        equal(progress.update(LoadingProgress.FIRST_FRAME, 1000, 1000), .99f);
        equal(progress.update(LoadingProgress.FIRST_FRAME, 2000, 1000), .99f);
        progress.complete();
        equal(progress.filled(), 1);
        equal(LoadingProgress.holdMillis(0, 100, 200), 0);
        equal(LoadingProgress.holdMillis(3000, 0, 200), 3000);
        equal(LoadingProgress.holdMillis(3000, 1000, 1200), 2800);
        equal(LoadingProgress.holdMillis(3000, 1000, 9000), 0);
        System.out.println("LoadingProgress: staged checks passed");
    }
}
