package org.worldfoundry.screensaver;

/** Run with javac/java; no Android or JUnit dependencies. */
public final class LoadingGenerationTest {
    private static int checks;

    private static void check(boolean condition) {
        checks++;
        if (!condition) throw new AssertionError("check " + checks);
    }

    public static void main(String[] args) {
        LoadingGeneration gate = new LoadingGeneration();
        check(!gate.accepts(1));
        check(gate.start(1));
        check(!gate.start(1));
        check(gate.accepts(1));
        check(gate.start(2));
        check(!gate.accepts(1));
        check(!gate.finish(1));
        check(gate.accepts(2));
        check(gate.finish(2));
        check(!gate.accepts(2));
        check(gate.isLatest(2)); // completion-frame removal may follow finish
        check(!gate.start(2));
        check(gate.start(3));
        check(!gate.isLatest(2)); // a delayed removal must not clear the next load
        gate.cancel();
        check(!gate.accepts(3));
        check(!gate.finish(3));
        check(gate.start(4));
        check(!gate.start(1));
        System.out.println("LoadingGeneration: " + checks + " checks passed");
    }
}
