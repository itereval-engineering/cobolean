package cobol;

import java.math.BigInteger;

/** Edited numbers in the IBM mode: the PICTURE clause editing rules of the Enterprise COBOL Language Reference. */
final class IbmEdit {
    private IbmEdit() { }

    /**
     * The edited text of n * 10^-scale. `pic` has no repetition count, and `.` is its decimal point: with
     * DECIMAL-POINT IS COMMA the caller swaps `.` and `,` in the picture and in the result.
     */
    static String edit(String pic, boolean blankWhenZero, BigInteger n, int scale) {
        char floating = 0;
        for (char c : new char[] {'+', '-', '$'}) if (floating == 0 && count(pic, c) > 1) floating = c;
        int point = 0;
        while (point < pic.length() && pic.charAt(point) != '.' && pic.charAt(point) != 'V') point++;
        int whole = places(pic.substring(0, point), floating) - (floating != 0 ? 1 : 0);
        int decimals = places(pic.substring(point), floating);

        BigInteger x = n.abs();
        x = scale <= decimals ? x.multiply(Dec.pow10(decimals - scale)) : x.divide(Dec.pow10(scale - decimals));
        x = x.mod(Dec.pow10(whole + decimals));
        boolean negative = n.signum() < 0, zero = x.signum() == 0;
        if (negative && zero && any(pic, "-+CD")) throw new CobolError("negative number edited as zero");

        boolean stars = pic.indexOf('*') >= 0;
        char fill = stars ? '*' : ' ';
        if (zero && (blankWhenZero || pic.indexOf('9') < 0 && (floating != 0 || any(pic, "Z*")))) {
            StringBuilder s = new StringBuilder();
            for (char c : pic.toCharArray())
                if (c != 'V') s.append(blankWhenZero || !stars ? ' ' : c == '.' ? c : fill);
            return s.toString();
        }

        String digits = x.toString();
        digits = "0".repeat(Math.max(0, whole + decimals - digits.length())) + digits;
        StringBuilder out = new StringBuilder();
        boolean zone = false, started = false;          // zone: leading zeros are being suppressed
        int next = 0;
        for (int i = 0; i < pic.length(); i++) {
            char c = pic.charAt(i);
            boolean floats = floating != 0 && c == floating;
            if (!started && (floats || c == 'Z' || c == '*')) {
                zone = started = true;
                if (floats) { out.append(' '); continue; }
            }
            if (c == '9' || c == 'Z' || c == '*' || floats) {
                char d = digits.charAt(next++);
                if (c == '9' || d != '0') { if (zone) placeSign(out, floating, negative); zone = false; }
                out.append(zone ? fill : d);
            } else if (c == '.' || c == 'V') {
                if (zone) placeSign(out, floating, negative);
                zone = false;
                if (c == '.') out.append(c);
            } else if (c == ',' || c == '0' || c == '/' || c == 'B' && !(i > 0 && pic.charAt(i - 1) == 'D')) {
                out.append(zone ? fill : c == 'B' ? ' ' : c);
            } else if (c == '+' || c == '-' || c == '$') {
                out.append(sign(c, negative));
            } else if (c == 'C' || c == 'R' || c == 'D' || c == 'B') {
                out.append(negative ? c : ' ');
            } else throw new CobolError("PICTURE symbol " + c);
        }
        return out.toString();
    }

    /** The first significant character is reached: the floating symbol takes the place just before it. */
    private static void placeSign(StringBuilder out, char floating, boolean negative) {
        if (floating != 0) out.setCharAt(out.length() - 1, sign(floating, negative));
    }

    private static char sign(char c, boolean negative) {
        return c == '$' ? '$' : negative ? '-' : c == '+' ? '+' : ' ';
    }

    private static int count(String s, char c) { return (int) s.chars().filter(x -> x == c).count(); }

    private static int places(String part, char floating) {
        return (int) part.chars().filter(c -> c == '9' || c == 'Z' || c == '*' || floating != 0 && c == floating).count();
    }

    private static boolean any(String s, String set) { return s.chars().anyMatch(c -> set.indexOf(c) >= 0); }
}
