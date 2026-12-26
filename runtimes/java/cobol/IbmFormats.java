package cobol;

import java.math.BigInteger;

/**
 * The storage formats of numbers on IBM mainframes: sign in the EBCDIC zone of a digit (NUMPROC(NOPFD)),
 * packed decimal, big-endian binary of 2, 4 or 8 bytes (TRUNC(STD)). The storage holds Latin-1 characters,
 * see Ebcdic. Same behaviour as _get_num and _put_num of cobolrt.py, for zdisp, zlead, zcomp, zcomp3, zcomp5.
 */
final class IbmFormats {
    private IbmFormats() { }

    static final NumFormat DISPLAY = new Zoned(false), LEADING = new Zoned(true), COMP3 = new Packed(),
        COMP = new Binary(false), COMP5 = new Binary(true);

    /** The stored character of digit d with a sign zone: `{ABCDEFGHI` for +0 to +9, `}JKLMNOPQR` for -0 to -9. */
    static char zone(int d, boolean negative) {
        return negative ? d == 0 ? '}' : (char) ('J' + d - 1) : d == 0 ? '{' : (char) ('A' + d - 1);
    }

    /** A number that fits a long takes the first `store`, unless the field has more digits than a long. */
    abstract static class Format implements NumFormat {
        @Override public final void store(byte[] m, int o, Num f, Dec n) {
            if (n.fitsLong() && f.digits <= 18 && n.asLong() != Long.MIN_VALUE) store(m, o, f, n.asLong());
            else store(m, o, f, n.coefficient());
        }
        abstract void store(byte[] m, int o, Num f, long n);
        abstract void store(byte[] m, int o, Num f, BigInteger n);
    }

    /** The low-order digits that a field keeps, without sign. */
    private static BigInteger low(BigInteger n, Num f) { return n.abs().mod(Dec.pow10(f.digits)); }
    private static long low(long n, Num f) { return Math.abs(n) % Dec.P[f.digits]; }

    /** SIGN TRAILING or LEADING, not separate. */
    private static final class Zoned extends Format {
        private final boolean leading;
        Zoned(boolean leading) { this.leading = leading; }

        @Override public int size(int digits) { return digits; }
        @Override public boolean zoned() { return true; }

        @Override public Dec load(byte[] m, int o, Num f) {
            int n = f.digits, at = leading ? 0 : n - 1;
            boolean negative = false;
            long v = 0;
            BigInteger high = null;             // the digits before the group of 18 that `v` holds, for a longer number
            for (int i = 0; i < n; i++) {
                int c = m[o + i] & 255, d = c - '0';
                if (i == at && f.signed && (d < 0 || d > 9)) {
                    if (c == '{') d = 0;
                    else if (c >= 'A' && c <= 'I') d = c - 'A' + 1;
                    else if (c == '}') { d = 0; negative = true; }
                    else if (c >= 'J' && c <= 'R') { d = c - 'J' + 1; negative = true; }
                }
                if (d < 0 || d > 9) throw new CobolError("invalid digits");
                if (i > 0 && i % 18 == 0) { high = joined(high, v, 18); v = 0; }
                v = v * 10 + d;
            }
            return number(high, v, n, negative, f.scale);
        }

        @Override void store(byte[] m, int o, Num f, long n) {
            long a = low(n, f);
            boolean negative = n < 0 && a != 0;
            for (int i = f.digits - 1; i >= 0; i--) { m[o + i] = (byte) ('0' + a % 10); a /= 10; }
            sign(m, o, f, negative);
        }

        @Override void store(byte[] m, int o, Num f, BigInteger n) {
            BigInteger a = low(n, f);
            String s = a.toString();
            int pad = f.digits - s.length();
            for (int i = 0; i < f.digits; i++) m[o + i] = (byte) (i < pad ? '0' : s.charAt(i - pad));
            sign(m, o, f, n.signum() < 0 && a.signum() != 0);
        }

        private void sign(byte[] m, int o, Num f, boolean negative) {
            if (!f.signed) return;
            int at = o + (leading ? 0 : f.digits - 1);
            m[at] = (byte) zone(m[at] - '0', negative);
        }
    }

    /** The digits of `high`, if there are some, then the `count` digits of `v`. */
    private static BigInteger joined(BigInteger high, long v, int count) {
        BigInteger low = BigInteger.valueOf(v);
        return high == null ? low : high.multiply(Dec.pow10(count)).add(low);
    }

    /** The value of the digits read: `v` holds the last ones, those that follow a multiple of 18, if `high` is there. */
    private static Dec number(BigInteger high, long v, int digits, boolean negative, int scale) {
        if (high == null) return Dec.of(negative ? -v : v, scale);
        BigInteger b = joined(high, v, (digits - 1) % 18 + 1);
        return Dec.of(negative ? b.negate() : b, scale);
    }

    /** COMP-3. */
    private static final class Packed extends Format {
        @Override public int size(int digits) { return digits / 2 + 1; }

        @Override public Dec load(byte[] m, int o, Num f) {
            int size = f.digits / 2 + 1, n = 2 * size - 1;         // digits in the bytes: one more if `digits` is even
            long v = 0;
            BigInteger high = null;
            int sign = 0;
            for (int i = 0; i < size; i++) {
                int b = Ebcdic.to(m[o + i]);
                for (int half = 0; half < 2; half++) {
                    int d = half == 0 ? b >> 4 : b & 15, at = 2 * i + half;
                    if (at == n) { sign = d; break; }
                    if (d > 9 || at == 0 && d != 0 && f.digits % 2 == 0) throw new CobolError("invalid packed data");
                    if (at > 0 && at % 18 == 0) { high = joined(high, v, 18); v = 0; }
                    v = v * 10 + d;
                }
            }
            if (sign != 12 && sign != 13 && sign != 15) throw new CobolError("invalid packed data");
            if (sign == 13 && !f.signed) throw new CobolError("negative packed data without S");
            return number(high, v, n, sign == 13, f.scale);
        }

        @Override void store(byte[] m, int o, Num f, long n) {
            long a = low(n, f);
            int at = o + f.digits / 2;
            m[at] = Ebcdic.of((int) (a % 10) << 4 | sign(f, n < 0 && a != 0));
            a /= 10;
            while (--at >= o) {
                int t = (int) (a % 100);
                m[at] = Ebcdic.of(t / 10 << 4 | t % 10);
                a /= 100;
            }
        }

        @Override void store(byte[] m, int o, Num f, BigInteger n) {
            BigInteger a = low(n, f);
            int size = f.digits / 2 + 1;
            String s = a.toString();
            s = "0".repeat(2 * size - 1 - s.length()) + s;
            for (int i = 0; i < size; i++) {
                int l = i == size - 1 ? sign(f, n.signum() < 0 && a.signum() != 0) : s.charAt(2 * i + 1) - '0';
                m[o + i] = Ebcdic.of(s.charAt(2 * i) - '0' << 4 | l);
            }
        }

        private static int sign(Num f, boolean negative) { return !f.signed ? 15 : negative ? 13 : 12; }
    }

    /** COMP and COMP-5 (`whole`: the field holds any value of its bytes, not only those of its PICTURE). */
    private static final class Binary extends Format {
        private final boolean whole;
        Binary(boolean whole) { this.whole = whole; }

        @Override public int size(int digits) { return digits <= 4 ? 2 : digits <= 9 ? 4 : 8; }
        @Override public boolean wholeBytes() { return whole; }
        @Override public boolean binary() { return true; }

        @Override public Dec load(byte[] m, int o, Num f) {
            int size = size(f.digits), first = Ebcdic.to(m[o]);
            long v = f.signed ? (byte) first : first;
            for (int i = 1; i < size; i++) v = v << 8 | Ebcdic.to(m[o + i]);
            BigInteger big = !f.signed && v < 0 ? new BigInteger(Long.toUnsignedString(v)) : null;
            // TRUNC(STD) does not say what is read when the field exceeds its PICTURE
            if (!whole && (big != null ? big : BigInteger.valueOf(v)).abs().compareTo(Dec.pow10(f.digits)) >= 0)
                throw new CobolError("binary field over its PICTURE");
            return big != null ? Dec.of(big, f.scale) : Dec.of(v, f.scale);
        }

        @Override void store(byte[] m, int o, Num f, long n) {
            long v = f.signed ? n : Math.abs(n);
            put(m, o, size(f.digits), whole ? v : v % Dec.P[f.digits]);
        }

        @Override void store(byte[] m, int o, Num f, BigInteger n) {
            BigInteger v = f.signed ? n : n.abs();
            put(m, o, size(f.digits), (whole ? v : v.remainder(Dec.pow10(f.digits))).longValue());     // the low-order bytes
        }

        private static void put(byte[] m, int o, int size, long v) {
            for (int i = size - 1; i >= 0; i--) { m[o + i] = Ebcdic.of((int) v & 255); v >>= 8; }
        }

        @Override public boolean fits(Num f, Dec n) {
            if (!whole) return super.fits(f, n);
            BigInteger a = n.coefficient();
            // cobolrt._fits looks at the absolute value: the lowest value of a signed field is a size error too
            return a.abs().bitLength() <= 8 * size(f.digits) - (f.signed ? 1 : 0);
        }
    }
}
