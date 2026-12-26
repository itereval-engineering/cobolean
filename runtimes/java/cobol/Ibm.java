package cobol;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;

/**
 * What IBM Enterprise COBOL does differently in expressions: decimals of intermediate results, order of
 * characters. Same behaviour as cobolrt.py, itself modelled by Cobol/Runtime.lean. A case that IBM does not
 * document stops the program (CobolError); it never gives a supposed result.
 */
public final class Ibm {
    private Ibm() { }

    // -- arithmetic: the numbers of digits are known at compile time (tools/ibm.py, ARITH)

    /** An intermediate quotient, truncated to `decimals` decimals. */
    public static Dec quotient(Dec a, Dec b, int decimals) {
        if (b.isZero()) throw new SizeError();
        int up = decimals + b.scale() - a.scale();
        BigInteger x = a.coefficient(), y = b.coefficient();
        if (up >= 0) x = x.multiply(Dec.pow10(up)); else y = y.multiply(Dec.pow10(-up));
        return Dec.of(x.divide(y), decimals);
    }
    public static Dec quotient(Dec a, int b, int decimals) { return quotient(a, Dec.of(b, 0), decimals); }

    /** An intermediate result, cut to `decimals` decimals. IBM drops high-order digits beyond `digits`: not modelled. */
    public static Dec cut(Dec a, int digits, int decimals) {
        Dec r = a.toScale(decimals, false);
        if (r.coefficient().abs().compareTo(Dec.pow10(digits + decimals)) >= 0)
            throw new CobolError("intermediate result too large");
        return Dec.of(r.coefficient(), decimals);
    }

    // -- floating point

    /** How far the floating-point number that stands for `a` can be from it. None for a small whole number, which it holds exactly. */
    public static Dec floatError(Dec a, int digits) {
        return a.lowDigitsZero(a.scale()) && a.digitsAtMost(a.scale() + digits + 2) ? Dec.of(0, 0) : Dec.of(a.coefficient().abs(), a.scale() + digits);
    }

    /** The floating-point result `a`, known within `error`, rounded to `scale` decimals as it is stored. */
    public static Dec settled(Dec a, Dec error, int scale) {
        Dec low = a.minus(error).toScale(scale, true);
        if (error.sign() < 0 || low.compareTo(a.plus(error).toScale(scale, true)) != 0)
            throw new CobolError("floating-point result too close to the middle of two values of the field");
        return low;
    }

    /** The floating-point result `a`, known within `error`, whose sign must be sure. */
    public static Dec certain(Dec a, Dec error) {
        if (!error.isZero() && a.abs().compareTo(error) <= 0) throw new CobolError("floating-point result too close to zero");
        return a;
    }

    /** FUNCTION SQRT, whose argument cannot be negative. */
    public static Dec positiveRoot(Dec a) {
        if (a.sign() < 0) throw new CobolError("square root of a negative number");
        return Numbers.sqrt(a);
    }

    // -- characters

    /** Compares in the EBCDIC order, the shorter side padded with spaces: -1, 0 or 1. A figurative constant has the size of the other side. */
    public static int compareEbcdic(CharSequence a, CharSequence b) {
        if (a instanceof Fill && b instanceof Fill) throw new CobolError("two figurative constants");
        int n = a instanceof Fill ? b.length() : b instanceof Fill ? a.length() : Math.max(a.length(), b.length());
        for (int i = 0; i < n; i++) {
            char x = at(a, i), y = at(b, i);
            if (x != y) return Ebcdic.to(x) < Ebcdic.to(y) ? -1 : 1;
        }
        return 0;
    }
    private static char at(CharSequence s, int i) {
        return s instanceof Fill ? s.charAt(i % s.length()) : i < s.length() ? s.charAt(i) : ' ';
    }

    /** FUNCTION ORD: the position in the EBCDIC order, from 1. */
    public static Dec ordEbcdic(CharSequence s) { return Dec.of(Ebcdic.to(s.isEmpty() ? ' ' : s.charAt(0)) + 1, 0); }

    /** FUNCTION CHAR. */
    public static String charEbcdic(Dec n) {
        if (!n.isInteger()) throw new CobolError("integer expected");
        return String.valueOf((char) (Ebcdic.of(n.ge(1) && n.le(256) ? n.toIndex() - 1 : 0) & 255));
    }

    // -- DISPLAY and ACCEPT

    /**
     * DISPLAY of a number, DISPSIGN(COMPAT): the digits without decimal point. The zone of the last digit shows a
     * negative sign, and both signs if the field is itself zoned.
     */
    static String zoned(Num f, int off) {
        Dec v = f.load(off);                                        // stops if the bytes are not a number
        if (f.format.zoned()) return new String(Run.ws.mem, off, f.size, StandardCharsets.ISO_8859_1);
        int width = !f.format.wholeBytes() ? f.digits
            : f.size == 1 ? 3 : f.size == 2 ? 5 : f.size == 4 ? 10 : f.signed ? 19 : 20;
        StringBuilder s = new StringBuilder(v.coefficient().abs().toString());
        if (s.length() < width) s.insert(0, "0".repeat(width - s.length()));
        int last = s.length() - 1;
        if (v.sign() < 0) s.setCharAt(last, IbmFormats.zone(s.charAt(last) - '0', true));
        return s.toString();
    }

    /** ACCEPT: the characters of an 80-byte record, not converted. */
    public static void acceptRaw(Ref r) {
        int size = r.size();
        if (size > 80) throw new CobolError("ACCEPT of more than 80 characters");
        String line = Console.readLine();
        for (int i = 0; i < size; i++) Run.ws.mem[r.off() + i] = (byte) (line != null && i < line.length() ? line.charAt(i) : ' ');
    }

    // -- the program

    /** A main program that runs past its last statement is terminated (IGZ0037S). */
    public static void pastEnd() { throw new FatalError("the program ran past its last statement"); }
}
