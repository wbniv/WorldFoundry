package org.worldfoundry.screensaver;

/** Validation and conversion shared by the settings provider and Dream controller. */
final class RotationInterval {
    static final int DEFAULT_MINUTES = 1;
    static final int MIN_MINUTES = 1;
    static final int MAX_MINUTES = 60;

    private RotationInterval() { }

    static int validOrDefault(int minutes) {
        return minutes >= MIN_MINUTES && minutes <= MAX_MINUTES ? minutes : DEFAULT_MINUTES;
    }

    static int parse(String value) {
        final int minutes;
        try { minutes = Integer.parseInt(value); }
        catch (NumberFormatException error) { throw new IllegalArgumentException("Invalid interval", error); }
        if (minutes < MIN_MINUTES || minutes > MAX_MINUTES) throw new IllegalArgumentException("Invalid interval");
        return minutes;
    }

    static long millis(int minutes) { return validOrDefault(minutes) * 60_000L; }
}
