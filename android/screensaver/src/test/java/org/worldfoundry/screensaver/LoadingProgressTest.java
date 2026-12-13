package org.worldfoundry.screensaver;

/** Run with javac/java; no Android or JUnit dependencies. */
public final class LoadingProgressTest {
    private static void equal(float actual, float expected) {
        if (actual != expected) throw new AssertionError(actual + " != " + expected);
    }

    public static void main(String[] args) {
        LoadingProgress progress = new LoadingProgress();
        equal(progress.update(-1), -1);
        if (progress.preparingScene()) throw new AssertionError("scene preparation before assets");
        equal(progress.update(.25f), .25f);
        equal(progress.update(.1f), .25f);
        equal(progress.update(Float.NaN), -1);
        equal(progress.filled(), 0);
        if (!progress.preparingScene()) throw new AssertionError("missing scene preparation phase");
        equal(progress.update(.2f), .2f);
        equal(progress.update(.8f), .8f);
        equal(progress.update(2), 1);
        equal(progress.update(.9f), 1);
        equal(new LoadingProgress().update(0), 0);
        System.out.println("LoadingProgress: 12 checks passed");
    }
}
