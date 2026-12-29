package cobol;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** The functions on numbers. A calculated number is a Dec; a size known at compile time is an int. */
public final class Numbers {
    private Numbers() { }

    // -- literals
    public static Dec dec(long v) { return Dec.of(v, 0); }
    public static Dec dec(String s) {
        int dot = s.indexOf('.');
        if (s.length() <= 18) {
            long n = 0;
            int minus = s.startsWith("-") ? 1 : 0;
            for (int i = minus; i < s.length(); i++) if (i != dot) n = n * 10 + s.charAt(i) - '0';
            return Dec.of(minus == 1 ? -n : n, dot < 0 ? 0 : s.length() - dot - 1);
        }
        return dot < 0 ? Dec.of(new BigInteger(s), 0)
            : Dec.of(new BigInteger(s.substring(0, dot) + s.substring(dot + 1)), s.length() - dot - 1);
    }

    // -- arithmetic
    public static Dec div(Dec a, Dec b) { return Dec.div(a, b); }
    public static Dec div(Dec a, int b) { return div(a, dec(b)); }
    /**
     * A division in the argument of a FUNCTION: 0 by zero. `results`: 1 if `a` is itself the result of an operation, plus 2 if
     * `b` is; such an operand first loses the zeros that end its decimals.
     */
    public static Dec argumentQuotient(Dec a, Dec b, int results) {
        if (b.isZero()) return dec(0);
        return div(results % 2 == 1 ? CoboleanNumber.inArgument(a) : a, results >= 2 ? CoboleanNumber.inArgument(b) : b);
    }
    public static Dec argumentQuotient(Dec a, int b, int results) { return argumentQuotient(a, dec(b), results); }
    /** DIVIDE ... REMAINDER. */
    public static Dec remainder(Dec a, Dec b, int scale) { return CoboleanNumber.remainder(a, b, scale); }
    public static Dec remainder(Dec a, int b, int scale) { return remainder(a, dec(b), scale); }

    public static Dec power(Dec a, Dec b) { return CoboleanNumber.power(a, b); }
    public static Dec power(Dec a, int b) { return power(a, dec(b)); }

    // -- functions
    public static Dec fmax(Dec... v) {
        Dec r = v[0];
        for (Dec x : v) if (x.compareTo(r) > 0) r = x;
        return r;
    }
    public static Dec fmin(Dec... v) {
        Dec r = v[0];
        for (Dec x : v) if (x.compareTo(r) < 0) r = x;
        return r;
    }
    public static Dec sqrt(Dec a) { return CoboleanNumber.sqrt(a); }

    /** EXP, EXP10, LOG, LOG10, SIN, COS, TAN, ASIN, ACOS and ATAN. */
    public static Dec realFunction(Dec a, String name) { return Real.function(a, name); }

    /** FUNCTION INTEGER: the greatest integer not above a. */
    public static Dec floor(Dec a) {
        Dec q = intpart(a);
        return a.compareTo(q) < 0 ? q.minus(1) : q;
    }
    /** FUNCTION INTEGER-PART. */
    public static Dec intpart(Dec a) { return a.toScale(0, false); }
    public static Dec fabs(Dec a) { return a.abs(); }

    /**
     * How a comparison orders two numbers when one is in a floating-point field: equal within a ten-millionth of the larger one.
     * GnuCOBOL calculates this in floating point: too close to the limit, the program stops.
     */
    public static Dec floatOrder(Dec a, Dec b) {
        int s = Math.max(a.scale(), b.scale());
        BigInteger x = a.toScale(s, false).coefficient(), y = b.toScale(s, false).coefficient();
        BigInteger most = x.abs().max(y.abs()), apart = x.subtract(y).abs().multiply(BigInteger.valueOf(10_000_000));
        if (apart.signum() == 0) return Dec.of(0, 0);
        if (apart.subtract(most).abs().multiply(BigInteger.valueOf(100_000_000)).compareTo(most) <= 0)
            throw new CobolError("floating-point numbers at the limit of equality");
        return Dec.of(apart.compareTo(most) < 0 ? 0 : x.compareTo(y), 0);
    }

    /** FUNCTION MAX of two numbers when one is in a floating-point field: the first one if they are equal for `floatOrder`. */
    public static Dec floatMax(Dec a, Dec b) { return floatOrder(b, a).sign() > 0 ? b : a; }
    public static Dec floatMin(Dec a, Dec b) { return floatOrder(b, a).sign() < 0 ? b : a; }

    private static Dec rest(Dec a, Dec b, String f) {
        int s = Math.max(a.decimals(), b.decimals());
        if (b.isZero()) throw new CobolError(f + " by zero");
        return Dec.of(a.toScale(s, false).coefficient().remainder(b.toScale(s, false).coefficient()), s);
    }
    /** FUNCTION MOD: the sign of b. */
    public static Dec fmod(Dec a, Dec b) {
        Dec r = rest(a, b, "MOD");
        return CoboleanNumber.inArgument(r.sign() * b.sign() < 0 ? r.plus(b) : r);
    }
    public static Dec fmod(Dec a, int b) { return fmod(a, dec(b)); }
    /** FUNCTION REM: the sign of a. */
    public static Dec frem(Dec a, Dec b) { return CoboleanNumber.inArgument(rest(a, b, "REM")); }
    public static Dec frem(Dec a, int b) { return frem(a, dec(b)); }

    // -- what is kept of a computed value
    /** COMPUTE of an edited field with + - $: the number at `decimals`, then its `digits` last digits. */
    public static Dec asPicture(Dec a, int digits, int decimals) { return CoboleanText.asPicture(a, digits, decimals, false); }
    public static Dec asPictureRounded(Dec a, int digits, int decimals) { return CoboleanText.asPicture(a, digits, decimals, true); }

    /** ROUNDED MODE: `a` with at most `scale` decimals. Mode: even, near-zero, away, up, down. */
    public static Dec roundTo(Dec a, int scale, String mode) {
        if (a.decimals() <= scale) return a;
        Dec kept = a.toScale(scale, false), lost = a.minus(kept).abs();
        int half = lost.plus(lost).compareTo(Dec.of(1, scale));
        boolean more = switch (mode) {
            case "even" -> half > 0 || half == 0 && kept.coefficient().testBit(0);
            case "near-zero" -> half > 0;
            case "away" -> !lost.isZero();
            case "up" -> !lost.isZero() && a.sign() > 0;
            case "down" -> !lost.isZero() && a.sign() < 0;
            default -> throw new CobolError("rounding mode");
        };
        return more ? Dec.of(kept.coefficient().add(BigInteger.valueOf(a.sign())), scale) : kept;
    }

    /** `a`, which must have at most `digits` digits before the point. */
    public static Dec within(Dec a, int digits) {
        if (!a.digitsAtMost(digits + a.scale())) throw new CobolError("number over its PICTURE, or not translated: a key of 0 in a RELATIVE file, a text not made of digits for a PICTURE with P");
        return a;
    }

    /** `a`, which must be a whole number of at most `digits` digits, and not below zero unless `negative` is 1. */
    public static Dec wholeWithin(Dec a, int digits, int negative) {
        Dec whole = intpart(a);
        if (whole.compareTo(a) != 0 || !whole.digitsAtMost(digits) || negative == 0 && whole.sign() < 0)
            throw new CobolError("number that the calculation of IBM could round");
        return whole;
    }

    // -- FUNCTION RANDOM
    /** The next integer of the series; `seed`, if not null, starts another one. */
    public static void draw(Ref r, Dec seed) { r.putInt(CoboleanNumber.next(seed)); }
    /** The value of FUNCTION RANDOM for an integer of the series. */
    public static Dec drawn(Dec n) { return CoboleanNumber.drawn(n); }

    // -- class test
    /** IF field IS NUMERIC, for a numeric field: its bytes are a number of its format. */
    public static boolean isNumericField(Ref r) {
        if (!(r.item() instanceof Num n)) throw new CobolError("number expected");
        if (n.format == GnuFormats.COMP3) return GnuFormats.numericPacked(n, r.off());
        try { n.load(r.off()); return true; } catch (CobolError e) { return false; }
    }

    // -- MOVE
    /** The bytes of target after a MOVE from source: two numbers with a sign, DISPLAY or COMP-3.
     * GnuCOBOL copies the sign apart from the digits, so that a zero can keep a minus.
     * Between two COMP-3 of other sizes it looks at the number instead, once its decimals are cut. */
    public static String moved(Ref source, Ref target) {
        if (!(target.item() instanceof Num t && source.item() instanceof Num s && t.signed && s.signed)) throw new CobolError("numbers with a sign expected");
        if (Raw.at(s, s.st.mem, source.off())) {
            byte[] b = Arrays.copyOfRange(s.st.mem, source.off(), source.off() + s.size);
            return new String(new Raw(b, s.scale, true).moved(t), StandardCharsets.ISO_8859_1);
        }
        byte[] digits = Raw.unsignedPacked(s, s.st.mem, source.off());
        if (digits != null && t.format == GnuFormats.COMP3 && t.digits == s.digits && t.scale == s.scale) return source.text();
        Dec n = digits != null ? new Raw(digits, s.scale, true).calculated() : s.load(source.off());
        boolean minus = n.sign() < 0 || source.text().equals(GnuFormats.minusZero(s));
        n = n.toScale(t.scale, false);
        if (t.format == GnuFormats.COMP3 && s.format == GnuFormats.COMP3 && (t.digits != s.digits || t.scale != s.scale)) minus = n.sign() < 0;
        if (minus && n.coefficient().remainder(Dec.pow10(t.digits)).signum() == 0 && GnuFormats.minusZero(t) instanceof String zero) return zero;
        byte[] b = new byte[t.size];
        t.format.store(b, 0, t, n);
        return new String(b, StandardCharsets.ISO_8859_1);
    }
}
