package org.worldfoundry.screensaver;

/** Rejects stale, duplicate and already-finished callbacks on the UI thread. */
final class LoadingGeneration {
    private long latest = -1;
    private boolean active;

    boolean start(long generation) {
        if (generation <= latest) return false;
        latest = generation;
        active = true;
        return true;
    }

    boolean accepts(long generation) {
        return active && latest == generation;
    }

    boolean isLatest(long generation) { return latest == generation; }

    boolean finish(long generation) {
        if (!accepts(generation)) return false;
        active = false;
        return true;
    }

    void cancel() { active = false; }
}
