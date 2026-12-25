package cobol;

import java.util.ArrayList;
import java.util.List;

/**
 * INSPECT ... TRAILING, ported from CoboleanInspect.lean and cobolean_inspect.py of the same
 * folder, and from nothing else. See SOURCES.md.
 */
final class CoboleanInspect {
    private CoboleanInspect() {}

    /**
     * Where {@code pattern}, not empty, stands repeated at the end of {@code s} between {@code
     * start} and {@code end}. Positions already in {@code taken} are passed over, one character at
     * a time; those kept are marked in turn.
     *
     * <p>Measured: when the repeated pattern reaches the beginning of the area, the compiled
     * program compares once more, before the area, unless exactly one character is missing there.
     * What it finds depends on the neighbouring memory, so a comparison that could succeed stops.
     */
    static List<Integer> trailing(CharSequence s, boolean[] taken, CharSequence pattern, int start, int end) {
        int size = pattern.length();
        List<Integer> kept = new ArrayList<>();
        if (end - start < size) return kept;
        int at = end - size;
        while (at >= start && standsAt(s, pattern, at)) {
            if (isTaken(taken, at, size)) {
                at--;
            } else {
                kept.add(at);
                at -= size;
            }
        }
        if (at < start - 1 && standsAt(s, pattern, at)) {
            throw new CobolError("INSPECT TRAILING whose pattern fills the area");
        }
        for (int i : kept) java.util.Arrays.fill(taken, i, i + size, true);
        return kept;
    }

    private static boolean isTaken(boolean[] taken, int at, int size) {
        for (int i = at; i < at + size; i++) {
            if (taken[i]) return true;
        }
        return false;
    }

    /** The pattern stands at {@code at}; characters before the text count as equal. */
    private static boolean standsAt(CharSequence s, CharSequence pattern, int at) {
        for (int i = Math.max(0, -at); i < pattern.length(); i++) {
            if (s.charAt(at + i) != pattern.charAt(i)) return false;
        }
        return true;
    }
}
