package org.worldfoundry.screensaver;

/** Run with javac/java; no Android or JUnit dependencies. */
public final class LoadingIndicatorTest {
    private static int checks;

    private static void equal(Object actual, Object expected) {
        if (!actual.equals(expected)) throw new AssertionError(actual + " != " + expected);
        ++checks;
    }

    public static void main(String[] args) {
        equal(LoadingIndicator.forLevel("iceland_cuckoo_village"), LoadingIndicator.Style.LAVA_HALO);
        equal(LoadingIndicator.forLevel("monastery_village"), LoadingIndicator.Style.PRAYER_FLAGS);
        for (String other : new String[]{"minute_machine", "cuckoo_village", "dutch_cuckoo_village", "lantern_bridge", "", "unknown"})
            equal(LoadingIndicator.forLevel(other), LoadingIndicator.Style.LAVA_HALO);   // the Night halo for every other level
        equal(LoadingIndicator.forLevel(null), LoadingIndicator.Style.LAVA_HALO);
        equal(LoadingIndicator.shownIn(false), true);    // the app shows the loading screen
        equal(LoadingIndicator.shownIn(true), false);    // a screensaver shows none
        equal(LoadingIndicator.STYLES.size(), 2);
        // CSS hsl(): red, orange and the variation's three stops at phase 0 and 1.
        equal(LoadingIndicator.hsl(0, 1, .5f), 0xffff0000);
        equal(LoadingIndicator.hsl(30, 1, .5f), 0xffff8000);
        equal(LoadingIndicator.hsl(360 + 120, 1, .5f), 0xff00ff00);
        int[] low = LoadingIndicator.lavaStops(0), high = LoadingIndicator.lavaStops(1);
        equal(low[0], LoadingIndicator.hsl(4, .9f, .28f));
        equal(low[2], LoadingIndicator.hsl(40, 1, .62f));
        equal(high[1], LoadingIndicator.hsl(34, 1, .5f));
        equal(high[2], LoadingIndicator.hsl(58, 1, .62f));
        equal(LoadingIndicator.phase(0), .5f);
        equal(Math.abs(LoadingIndicator.phase((float) (Math.PI / 2 / LoadingIndicator.CYCLE_RATE)) - 1) < 1e-6, true);
        System.out.println("LoadingIndicator: " + checks + " checks passed");
    }
}
