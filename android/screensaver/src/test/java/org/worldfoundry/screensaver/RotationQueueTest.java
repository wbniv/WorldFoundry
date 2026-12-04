package org.worldfoundry.screensaver;

import java.util.Arrays;
import java.util.HashSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

public final class RotationQueueTest {
    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private static void checkShuffleDistribution(boolean rollover) {
        List<String> roster = Arrays.asList("a", "b", "c");
        RotationQueue last = RotationQueue.restore(roster, 2);
        Random rng = new Random(48321);
        Map<List<String>, Integer> counts = new HashMap<>();
        int trials = 120000;
        for (int i = 0; i < trials; i++) {
            RotationQueue result = rollover ? last.next(rng) : RotationQueue.start(roster, rng);
            check(!rollover || !result.current().equals("c"), "rollover repeated current level");
            counts.merge(result.order(), 1, Integer::sum);
        }
        int possibilities = rollover ? 4 : 6;
        check(counts.size() == possibilities, "shuffle omitted an allowed order");
        int expected = trials / possibilities;
        for (int count : counts.values()) {
            check(Math.abs(count - expected) < expected / 30,
                    "shuffle distribution deviates from equal probability");
        }
    }

    public static void main(String[] args) {
        checkShuffleDistribution(false);
        checkShuffleDistribution(true);
        check(RotationInterval.parse("1") == 1, "test interval");
        check(RotationInterval.millis(RotationInterval.DEFAULT_MINUTES) == 60000, "default interval");
        check(RotationInterval.validOrDefault(0) == RotationInterval.DEFAULT_MINUTES, "invalid persisted interval");
        try { RotationInterval.parse("61"); throw new AssertionError("accepted invalid interval"); }
        catch (IllegalArgumentException expected) { /* rejected */ }
        List<String> roster = Arrays.asList("a", "b", "c", "d", "e");
        Random rng = new Random(123);
        RotationQueue state = RotationQueue.start(roster, rng);
        for (int cycle = 0; cycle < 100; cycle++) {
            HashSet<String> played = new HashSet<>();
            for (int i = 0; i < roster.size(); i++) {
                check(played.add(state.current()), "repeated within cycle");
                RotationQueue restored = RotationQueue.restore(state.order(), state.position());
                check(restored.current().equals(state.current()), "resume changed current");
                check(restored.order().equals(state.order()), "resume changed the saved order");
                if (i + 1 < roster.size()) {
                    check(restored.next(rng).current().equals(state.next(rng).current()),
                            "resume changed the next unplayed level");
                }
                if (i + 1 < roster.size()) state = state.next(rng);
            }
            String last = state.current();
            RotationQueue candidate = state.next(rng);
            check(!last.equals(candidate.current()), "repeated across cycles");
            check(last.equals(state.current()), "uncommitted candidate changed state");
            state = candidate;
        }
        RotationQueue one = RotationQueue.start(Arrays.asList("a"), rng);
        check(one.next(rng) == one, "single-entry roster should stay put");
        RotationQueue known = RotationQueue.restore(Arrays.asList("a", "b", "c"), 1);
        RotationQueue changed = known.reconcile(Arrays.asList("a", "c", "d"), rng);
        HashSet<String> remaining = new HashSet<>();
        remaining.add(changed.current());
        remaining.add(changed.next(rng).current());
        check(remaining.equals(new HashSet<>(Arrays.asList("c", "d"))),
                "unplayed and new entries must both precede a repeat");
        System.out.println("RotationQueueTest PASS");
    }
}
