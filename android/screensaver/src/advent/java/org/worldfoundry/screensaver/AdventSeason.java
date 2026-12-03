package org.worldfoundry.screensaver;

import java.util.Calendar;

/** Local civil time determines whether Advent is available. */
final class AdventSeason {
    private AdventSeason() { }
    static boolean available() { return available(Calendar.getInstance()); }
    static boolean available(Calendar localTime) { return localTime.get(Calendar.MONTH) == Calendar.DECEMBER; }
}
