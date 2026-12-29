package cobol;

import java.math.BigInteger;
import java.util.Arrays;

/** The storage formats of GnuCOBOL. */
final class GnuFormats {
    private GnuFormats() { }

    /** |n| without the digits that the field cannot hold. */
    private static long low(Num k, long n) { return k.digits <= 18 ? Math.abs(n) % Dec.P[k.digits] : Math.abs(n); }
    private static BigInteger low(Num k, BigInteger n) { return n.abs().remainder(Dec.pow10(k.digits)); }

    /** The two ways to store: with a long, or with a BigInteger when the number is too large. */
    private abstract static class Format implements NumFormat {
        @Override public void store(byte[] m, int o, Num k, Dec n) {
            if (n.fitsLong() && n.asLong() != Long.MIN_VALUE) store(m, o, k, n.asLong()); else store(m, o, k, n.coefficient());
        }
        abstract void store(byte[] m, int o, Num k, long n);
        abstract void store(byte[] m, int o, Num k, BigInteger n);
    }

    static final NumFormat DISPLAY = new Zoned(false, false), LEADING = new Zoned(true, false),
        SEPARATE_TRAILING = new Zoned(false, true), SEPARATE_LEADING = new Zoned(true, true),
        COMP3 = new Packed(), COMP = new Binary(false, false), COMP5 = new Binary(true, true), COMPX = new Binary(true, false),
        INDEX = new Binary(true, true);

    private static final class Zoned extends Format {
        private final boolean leading, separate;
        Zoned(boolean leading, boolean separate) { this.leading = leading; this.separate = separate; }

        @Override public int size(int digits) { return separate ? digits + 1 : digits; }
        @Override public boolean zoned() { return true; }

        @Override public Dec load(byte[] m, int o, Num k) {
            boolean neg = false;
            int from = o, to = o + k.size, sign = leading ? from : to - 1;
            if (separate) {
                if (m[sign] != '+' && m[sign] != '-') throw new CobolError("invalid sign");
                neg = m[sign] == '-';
                if (leading) from++; else to--;
            }
            long v = 0;
            int first = to;                             // the first digit that is not zero
            for (int i = from; i < to; i++) {
                int d = m[i] - '0';
                if (i == sign && k.signed && d >= 0x40 && d <= 0x49) { neg = true; d -= 0x40; }
                if (d < 0 || d > 9) throw new CobolError("invalid digits");
                if (d != 0 && first == to) first = i;
                v = v * 10 + d;
            }
            if (to - first <= 18) return Dec.of(neg ? -v : v, k.scale);
            char[] s = new char[to - first];            // v has overflowed
            for (int i = first; i < to; i++) s[i - first] = (char) ('0' + (m[i] & 15));
            BigInteger b = new BigInteger(new String(s));
            return Dec.of(neg ? b.negate() : b, k.scale);
        }

        @Override void store(byte[] m, int o, Num k, long n) {
            long a = low(k, n);
            boolean neg = n < 0 && a != 0;
            int from = separate && leading ? o + 1 : o;
            for (int i = from + k.digits - 1; i >= from; i--) { m[i] = (byte) ('0' + a % 10); a /= 10; }
            sign(m, o, k, neg);
        }

        @Override void store(byte[] m, int o, Num k, BigInteger n) {
            BigInteger a = low(k, n);
            String s = a.toString();
            int from = separate && leading ? o + 1 : o, to = from + k.digits;
            Arrays.fill(m, from, to - s.length(), (byte) '0');
            s.getBytes(0, s.length(), m, to - s.length());
            sign(m, o, k, n.signum() < 0 && a.signum() != 0);
        }

        private void sign(byte[] m, int o, Num k, boolean neg) {
            int i = leading ? o : o + k.size - 1;
            if (separate) m[i] = (byte) (neg && k.signed ? '-' : '+');
            else if (neg && k.signed) m[i] += 0x40;
        }
    }

    /** Zero with a minus sign, which no calculation gives; null for a binary field. */
    static String minusZero(Num k) {
        String zeros = "0".repeat(k.size - 1);
        if (k.format == DISPLAY) return zeros + "p";
        if (k.format == LEADING) return "p" + zeros;
        if (k.format == SEPARATE_TRAILING) return zeros + "-";
        if (k.format == SEPARATE_LEADING) return "-" + zeros;
        return k.format == COMP3 ? "\0".repeat(k.size - 1) + "\r" : null;
    }

    /** IS NUMERIC of a COMP-3: digits, then the sign C or D of a field with S, F of a field without. The half byte that is not used counts as a digit. */
    static boolean numericPacked(Num k, int o) {
        byte[] m = k.st.mem;
        int end = o + k.size - 1, sign = m[end] & 15;
        for (int i = o; i <= end; i++) if ((m[i] >> 4 & 15) > 9 || i < end && (m[i] & 15) > 9) return false;
        return k.signed ? sign == 12 || sign == 13 : sign == 15;
    }

    private static final class Packed extends Format {
        @Override public int size(int digits) { return digits / 2 + 1; }

        @Override public Dec load(byte[] m, int o, Num k) {
            int end = o + k.size - 1, sign = m[end] & 15;
            if (sign < 12 || sign == 14 || k.digits % 2 == 0 && (m[o] & 0xf0) != 0) throw new CobolError("invalid packed data");
            boolean neg = sign == 13;
            // GnuCOBOL reads a negative number in a calculation, a positive one in a MOVE
            if (neg && !k.signed) throw new CobolError("negative packed data without S");
            long v = 0;
            int zeros = 0;                              // bytes 00 at the start
            for (int i = o; i < end; i++) {
                int h = m[i] >> 4 & 15, l = m[i] & 15;
                if (h > 9 || l > 9) throw new CobolError("invalid packed data");
                if (v == 0 && m[i] == 0 && i - o == zeros) zeros++;
                v = v * 100 + h * 10 + l;
            }
            int last = m[end] >> 4 & 15;
            if (last > 9) throw new CobolError("invalid packed data");
            if (k.size - 1 - zeros <= 8) {
                v = v * 10 + last;
                return Dec.of(neg ? -v : v, k.scale);
            }
            StringBuilder s = new StringBuilder();
            for (int i = o + zeros; i < end; i++) s.append((char) ('0' + (m[i] >> 4 & 15))).append((char) ('0' + (m[i] & 15)));
            BigInteger b = new BigInteger(s.append((char) ('0' + last)).toString());
            return Dec.of(neg ? b.negate() : b, k.scale);
        }

        @Override void store(byte[] m, int o, Num k, long n) {
            long a = low(k, n);
            int end = o + k.size - 1;
            m[end] = (byte) (a % 10 << 4 | sign(k, n < 0 && a != 0));
            a /= 10;
            for (int i = end - 1; i >= o; i--) { int t = (int) (a % 100); m[i] = (byte) (t / 10 << 4 | t % 10); a /= 100; }
        }

        @Override void store(byte[] m, int o, Num k, BigInteger n) {
            BigInteger a = low(k, n);
            String s = a.toString();
            int j = s.length() - 1, end = o + k.size - 1;
            m[end] = (byte) (s.charAt(j--) - '0' << 4 | sign(k, n.signum() < 0 && a.signum() != 0));
            for (int i = end - 1; i >= o; i--) {
                int l = j >= 0 ? s.charAt(j--) - '0' : 0, h = j >= 0 ? s.charAt(j--) - '0' : 0;
                m[i] = (byte) (h << 4 | l);
            }
        }

        private static int sign(Num k, boolean neg) { return !k.signed ? 15 : neg ? 13 : 12; }
    }

    /** COMP: big-endian, keeps the digits of the PICTURE. COMP-5 and INDEX: little-endian, keeps the bytes. */
    private static final class Binary extends Format {
        private final boolean whole, little;
        Binary(boolean whole, boolean little) { this.whole = whole; this.little = little; }

        @Override public int size(int digits) { return digits <= 2 ? 1 : digits <= 4 ? 2 : digits <= 9 ? 4 : 8; }
        @Override public boolean wholeBytes() { return whole; }
        @Override public boolean binary() { return true; }

        @Override public boolean fits(Num k, Dec n) {
            return whole ? n.coefficient().abs().bitLength() <= k.size * 8 - (k.signed ? 1 : 0) : n.digitsAtMost(k.digits);
        }

        @Override public Dec load(byte[] m, int o, Num k) {
            int size = k.size, step = little ? -1 : 1, i = little ? o + size - 1 : o;
            long v = k.signed ? m[i] : m[i] & 255;
            for (int j = 1; j < size; j++) { i += step; v = v << 8 | m[i] & 255; }
            if (v < 0 && !k.signed) return Dec.of(new BigInteger(Long.toUnsignedString(v)), k.scale);
            return Dec.of(v, k.scale);
        }

        @Override void store(byte[] m, int o, Num k, long n) {
            if (whole) put(m, o, k, k.signed ? n : Math.abs(n));
            else put(m, o, k, n < 0 && k.signed ? -low(k, n) : low(k, n));
        }

        @Override void store(byte[] m, int o, Num k, BigInteger n) {
            if (whole) put(m, o, k, (k.signed ? n : n.abs()).longValue());
            else { long a = low(k, n).longValue(); put(m, o, k, n.signum() < 0 && k.signed ? -a : a); }
        }

        private void put(byte[] m, int o, Num k, long v) {
            for (int j = 0; j < k.size; j++) { m[little ? o + j : o + k.size - 1 - j] = (byte) v; v >>= 8; }
        }
    }
}
