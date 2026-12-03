package org.worldfoundry.screensaver;

import java.util.Calendar;
import java.util.GregorianCalendar;
import java.util.TimeZone;

/** Standalone check of local calendar and year-boundary behavior. */
public final class AdventSeasonTest {
    public static void main(String[] args) {
        Calendar time = new GregorianCalendar(TimeZone.getTimeZone("UTC"));
        time.set(2026, Calendar.NOVEMBER, 30, 23, 59, 59);
        require(!AdventSeason.available(time));
        time.add(Calendar.SECOND, 1);
        require(AdventSeason.available(time));
        time.set(2026, Calendar.DECEMBER, 31, 23, 59, 59);
        require(AdventSeason.available(time));
        time.add(Calendar.SECOND, 1);
        require(!AdventSeason.available(time));
        time.setTimeZone(TimeZone.getTimeZone("America/Los_Angeles"));
        require(AdventSeason.available(time));
        System.out.println("Advent season boundary checks passed");
    }
    private static void require(boolean condition) {
        if (!condition) throw new AssertionError("Unexpected Advent season state");
    }
}
