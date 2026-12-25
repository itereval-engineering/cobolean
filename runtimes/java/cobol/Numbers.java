package cobol;

import java.math.BigInteger;

/** The functions on numbers. A calculated number is a Dec; a size known at compile time is an int. */
public final class Numbers {
    private Numbers() { }

    // -- literals
    public static Dec dec(long v) { return Dec.of(v, 0); }
    public static Dec dec(String s) {
        int dot = s.indexOf('.');
        return dot < 0 ? Dec.of(new BigInteger(s), 0)
            : Dec.of(new BigInteger(s.substring(0, dot) + s.substring(dot + 1)), s.length() - dot - 1);
    }

    // -- arithmetic
    public static Dec div(Dec a, Dec b) { return Dec.div(a, b); }
    public static Dec div(Dec a, int b) { return div(a, dec(b)); }
    /** DIVIDE ... REMAINDER. */
    public static Dec remainder(Dec a, Dec b, int scale) { return CoboleanNumber.remainder(a, b, scale); }
    public static Dec remainder(Dec a, int b, int scale) { return remainder(a, dec(b), scale); }

    public static Dec power(Dec a, Dec b) { return CoboleanNumber.power(a, b); }
    public static Dec power(Dec a, int b) { return power(a, dec(b)); }

    // -- functions
    public static Dec fmax(Dec... v) {
        Dec r = v[0];
        for (Dec x : v) if (x.gt(r)) r = x;
        return r;
    }
    public static Dec fmin(Dec... v) {
        Dec r = v[0];
        for (Dec x : v) if (x.lt(r)) r = x;
        return r;
    }
    public static Dec sqrt(Dec a) { return CoboleanNumber.sqrt(a); }

    /** FUNCTION INTEGER: the greatest integer not above a. */
    public static Dec floor(Dec a) {
        Dec q = intpart(a);
        return a.lt(q) ? q.minus(1) : q;
    }
    /** FUNCTION INTEGER-PART. */
    public static Dec intpart(Dec a) { return a.toScale(0, false); }
    public static Dec fabs(Dec a) { return a.abs(); }

    private static Dec whole(Dec a, Dec b, String f) {
        if (!a.isInteger() || !b.isInteger()) throw new CobolError(f + " of decimals");
        if (b.isZero()) throw new CobolError(f + " by zero");
        return Dec.of(a.coefficient().remainder(b.coefficient()), 0);
    }
    /** FUNCTION MOD: the sign of b. */
    public static Dec fmod(Dec a, Dec b) {
        Dec r = whole(a, b, "MOD");
        return r.sign() * b.sign() < 0 ? r.plus(b) : r;
    }
    public static Dec fmod(Dec a, int b) { return fmod(a, dec(b)); }
    /** FUNCTION REM: the sign of a. */
    public static Dec frem(Dec a, Dec b) { return whole(a, b, "REM"); }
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
        if (!a.digitsAtMost(digits + a.scale())) throw new CobolError("packed field over its PICTURE");
        return a;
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
}
