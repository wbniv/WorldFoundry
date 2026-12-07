package org.worldfoundry.screensaver;

/** Maintains monotonic measured progress across determinate and unknown phases. */
final class LoadingProgress {
    private float highest;
    private float current = -1;

    float filled() { return highest; }

    float update(float value) {
        if (Float.isNaN(value) || value < 0) {
            current = -1;
        } else {
            highest = Math.max(highest, Math.min(1, value));
            current = highest;
        }
        return current;
    }
}
