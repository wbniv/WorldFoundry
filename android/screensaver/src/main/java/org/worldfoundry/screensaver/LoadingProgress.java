package org.worldfoundry.screensaver;

/** Tracks the measured asset phase without presenting it as whole-level progress. */
final class LoadingProgress {
    private float highest;
    private float current = -1;
    private boolean hadMeasurement;

    float filled() { return current < 0 ? 0 : current; }
    boolean preparingScene() { return current < 0 && hadMeasurement; }

    float update(float value) {
        if (Float.isNaN(value) || value < 0) {
            current = -1;
            highest = 0;
        } else {
            hadMeasurement = true;
            highest = Math.max(highest, Math.min(1, value));
            current = highest;
        }
        return current;
    }
}
