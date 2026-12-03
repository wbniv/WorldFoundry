package org.worldfoundry.screensaver;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Immutable shuffled cycle; callers persist the returned state only after its level starts. */
final class RotationQueue {
    private final List<String> order;
    private final int position;

    private RotationQueue(List<String> order, int position) {
        this.order = Collections.unmodifiableList(new ArrayList<>(order));
        this.position = position;
    }

    static RotationQueue restore(List<String> order, int position) {
        if (order.isEmpty() || position < 0 || position >= order.size()
                || new HashSet<>(order).size() != order.size() || order.contains(null)) {
            throw new IllegalArgumentException("Invalid rotation queue");
        }
        return new RotationQueue(order, position);
    }

    static RotationQueue start(List<String> roster, Random rng) {
        checkRoster(roster);
        List<String> order = new ArrayList<>(roster);
        Collections.shuffle(order, rng);
        return new RotationQueue(order, 0);
    }

    String current() { return order.get(position); }
    int position() { return position; }
    List<String> order() { return order; }

    /** Prepare the next state; discarding it leaves the current cycle unchanged. */
    RotationQueue next(Random rng) {
        if (order.size() < 2) return this;
        if (position + 1 < order.size()) return new RotationQueue(order, position + 1);
        List<String> next = new ArrayList<>(order);
        // Rejection gives every permutation with a different first item equal probability.
        do { Collections.shuffle(next, rng); } while (next.get(0).equals(current()));
        return new RotationQueue(next, 0);
    }

    /** Keep played entries and shuffle new entries into the remaining queue. */
    RotationQueue reconcile(List<String> roster, Random rng) {
        checkRoster(roster);
        Set<String> available = new HashSet<>(roster);
        List<String> kept = new ArrayList<>();
        int currentPosition = -1;
        int played = 0;
        for (int i = 0; i < order.size(); i++) {
            String id = order.get(i);
            if (available.contains(id)) {
                kept.add(id);
                if (i <= position) played++;
                if (i == position) currentPosition = kept.size() - 1;
            }
        }
        List<String> added = new ArrayList<>(roster);
        added.removeAll(kept);
        if (!added.isEmpty()) {
            List<String> remaining = new ArrayList<>(kept.subList(played, kept.size()));
            remaining.addAll(added);
            Collections.shuffle(remaining, rng);
            kept.subList(played, kept.size()).clear();
            kept.addAll(remaining);
        }
        if (currentPosition < 0) {
            // The old current disappeared: start the first unplayed entry, if any.
            if (played < kept.size()) currentPosition = played;
            else return start(roster, rng);
        }
        return new RotationQueue(kept, currentPosition);
    }

    private static void checkRoster(List<String> roster) {
        if (roster.isEmpty() || roster.contains(null) || new HashSet<>(roster).size() != roster.size()) {
            throw new IllegalArgumentException("Invalid rotation roster");
        }
    }
}
