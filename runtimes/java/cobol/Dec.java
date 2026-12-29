package cobol;

import java.math.BigInteger;

/**
 * An exact, immutable decimal number: coefficient * 10^-scale. No limit on the size: a coefficient
 * lives in a {@code long} while it fits, and moves to a BigInteger when an operation overflows.
 */
public sealed class Dec permits Raw {
    static final long[] P = new long[19];
    static { P[0] = 1; for (int i = 1; i < 19; i++) P[i] = P[i - 1] * 10; }
    private static final BigInteger[] BP = new BigInteger[80];
    static { BP[0] = BigInteger.ONE; for (int i = 1; i < 80; i++) BP[i] = BP[i - 1].multiply(BigInteger.TEN); }

    private final long c;
    private final BigInteger big;       // null while the coefficient fits in c
    private final int scale;
    /**
     * The decimals that the reference (cobolrt.py) keeps: `scale`, or more when a quotient is held here without its zeros.
     * The value is the same, but the next division counts its own decimals from this number. 0: an integer (3.00 is not).
     */
    private final int decimals;

    private Dec(long c, BigInteger big, int scale, int decimals) {
        this.c = c; this.big = big; this.scale = scale; this.decimals = decimals;
    }

    /** A number that is not in the storage as digits: Raw. */
    Dec(BigInteger b, int scale) { this(b.bitLength() < 64 ? b.longValue() : 0, b.bitLength() < 64 ? null : b, scale, scale); }

    static Dec of(long c, int scale) { return new Dec(c, null, scale, scale); }

    static Dec of(BigInteger b, int scale) { return of(b, scale, scale); }

    private static Dec of(BigInteger b, int scale, int decimals) {
        return b.bitLength() < 64 ? new Dec(b.longValue(), null, scale, decimals) : new Dec(0, b, scale, decimals);
    }

    static BigInteger pow10(int n) { return n < BP.length ? BP[n] : BigInteger.TEN.pow(n); }

    int scale() { return scale; }
    int decimals() { return decimals; }
    BigInteger coefficient() { return amount(); }
    private BigInteger amount() { return big != null ? big : BigInteger.valueOf(c); }

    private BigInteger at(int s) { return s == scale ? amount() : amount().multiply(pow10(s - scale)); }

    public Dec plus(Dec o) {
        if (big == null && o.big == null) {
            int s = Math.max(scale, o.scale), d = s - scale, e = s - o.scale;
            if (d < 19 && e < 19) {
                long x = c * P[d], y = o.c * P[e], r = x + y;
                if (Math.multiplyHigh(c, P[d]) == x >> 63 && Math.multiplyHigh(o.c, P[e]) == y >> 63 && ((x ^ r) & (y ^ r)) >= 0)
                    return new Dec(r, null, s, Math.max(decimals, o.decimals));
            }
        }
        int s = Math.max(scale, o.scale);
        return of(at(s).add(o.at(s)), s, Math.max(decimals, o.decimals));
    }

    public Dec plus(long o) { return plus(of(o, 0)); }

    public Dec minus(Dec o) { return plus(o.negate()); }

    public Dec minus(long o) { return minus(of(o, 0)); }

    public Dec times(Dec o) {
        if (big == null && o.big == null) {
            long r = c * o.c;
            if (Math.multiplyHigh(c, o.c) == r >> 63) return new Dec(r, null, scale + o.scale, decimals + o.decimals);
        }
        return of(amount().multiply(o.amount()), scale + o.scale, decimals + o.decimals);
    }

    public Dec times(long o) { return times(of(o, 0)); }

    public Dec negate() {
        return big == null && c != Long.MIN_VALUE ? new Dec(-c, null, scale, decimals) : of(amount().negate(), scale, decimals);
    }

    /** The comparisons of the library: they stop on a Raw. */
    public int compareTo(Dec o) {
        if (o instanceof Raw) return o.compareTo(this);
        if (big == null && o.big == null && scale == o.scale) return Long.compare(c, o.c);
        int s = Math.max(scale, o.scale);
        return at(s).compareTo(o.at(s));
    }

    /** The comparisons of the program. `equal`: only whether the numbers are equal. */
    int order(Dec o, boolean equal) { return o instanceof Raw ? -o.order(this, equal) : compareTo(o); }

    public boolean eq(Dec o) { return order(o, true) == 0; }
    public boolean ne(Dec o) { return order(o, true) != 0; }
    public boolean lt(Dec o) { return order(o, false) < 0; }
    public boolean le(Dec o) { return order(o, false) <= 0; }
    public boolean gt(Dec o) { return order(o, false) > 0; }
    public boolean ge(Dec o) { return order(o, false) >= 0; }
    public boolean eq(long o) { return eq(of(o, 0)); }
    public boolean ne(long o) { return ne(of(o, 0)); }
    public boolean lt(long o) { return lt(of(o, 0)); }
    public boolean le(long o) { return le(of(o, 0)); }
    public boolean gt(long o) { return gt(of(o, 0)); }
    public boolean ge(long o) { return ge(of(o, 0)); }

    /** A quotient that a long holds exactly is kept without the zeros that end its decimals. */
    static Dec div(Dec a, Dec b) {
        if (a.big == null && b.big == null && a.c != 0 && b.c != 0 && a.c != Long.MIN_VALUE && b.c != Long.MIN_VALUE) {
            long q = a.c / b.c, r = a.c % b.c;
            int s = a.scale - b.scale;
            while (r != 0 && s < 18 && Math.abs(q) < P[17] && Math.abs(r) < P[17]) { r *= 10; q = q * 10 + r / b.c; r %= b.c; s++; }
            int kept = CoboleanNumber.quotientDecimals(a, b);
            if (r == 0 && s >= 0 && s <= kept) return new Dec(q, null, s, kept);
        }
        return CoboleanNumber.div(a, b);
    }

    boolean isZero() { return big == null && c == 0; }
    boolean isInteger() { return decimals == 0; }
    int sign() { return big != null ? big.signum() : Long.signum(c); }

    /** The value of an integer. */
    long toLong() {
        if (decimals != 0 || big != null) throw new CobolError("integer expected");
        return c;
    }

    int toIndex() {
        if (decimals != 0) throw new CobolError("integer expected");
        if (big != null || c != (int) c) throw new CobolError("subscript out of range");
        return (int) c;
    }

    /** The value at the scale of a field: truncated, or rounded half away from zero. */
    Dec toScale(int s, boolean rounded) {
        if (rounded && s < scale) return CoboleanNumber.rounded(this, s);
        if (s >= scale) {
            if (s == scale) return decimals == s ? this : new Dec(c, big, s, s);
            int d = s - scale;
            if (big == null && d < 19) {
                long r = c * P[d];
                if (Math.multiplyHigh(c, P[d]) == r >> 63) return new Dec(r, null, s, s);
            }
            return of(at(s), s);
        }
        int d = scale - s;
        if (big == null && d < 19) {
            return new Dec(c / P[d], null, s, s);
        }
        return of(coefficient().divide(pow10(d)), s);
    }

    Dec abs() { return sign() < 0 ? negate() : this; }

    /** |coefficient| < 10^n */
    boolean digitsAtMost(int n) {
        if (big == null && n < 19) return c < P[n] && c > -P[n];
        return coefficient().abs().compareTo(pow10(n)) < 0;
    }

    /** The n low-order digits of the coefficient are zeros. */
    boolean lowDigitsZero(int n) {
        if (big == null) return n < 19 ? c % P[n] == 0 : c == 0;
        return big.remainder(pow10(n)).signum() == 0;
    }

    boolean fitsLong() { return big == null; }
    long asLong() { return c; }

    @Override public String toString() { return new java.math.BigDecimal(coefficient(), scale).toPlainString(); }
}
