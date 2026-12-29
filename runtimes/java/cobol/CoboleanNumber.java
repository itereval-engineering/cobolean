package cobol;

import java.math.BigInteger;
import java.util.ArrayList;
import java.util.List;

/**
 * Number rules of the Cobolean run-time library.
 *
 * <p>Ported from nombres.py, written from public manuals and from measurements made by running
 * cobc 3.1.2 as an external program. See SOURCES.md. The declared decimals of a result are part
 * of it, because a later division sees them.
 */
final class CoboleanNumber {
    private static final int QUOTIENT_DECIMALS = 38;
    private static final int ROOT_DIGITS = 96;
    private static final int ROOT_WORDS = 6;
    private static final int WORD = 64;
    private static final int MAX_EXPONENT = 9999;
    private static final long RAND_MAX = (1L << 31) - 1;
    private static final int INDEX_WIDTH = 9;

    private static final BigInteger[] TENS = new BigInteger[128];
    private static final long[] SMALL_TENS = new long[19];

    static {
        TENS[0] = BigInteger.ONE;
        for (int i = 1; i < TENS.length; i++) TENS[i] = TENS[i - 1].multiply(BigInteger.TEN);
        for (int i = 0; i < SMALL_TENS.length; i++) SMALL_TENS[i] = TENS[i].longValueExact();
    }

    private CoboleanNumber() {}

    // --- helpers ---

    private static BigInteger ten(int k) {
        return k < TENS.length ? TENS[k] : BigInteger.TEN.pow(k);
    }

    private static BigInteger shift(BigInteger n, int k) {
        return k == 0 ? n : n.multiply(ten(k));
    }

    /** The coefficient of v at its declared decimals. */
    static BigInteger full(Dec v) {
        return shift(v.coefficient(), v.decimals() - v.scale());
    }

    /** n / 10^s at its smallest scale. */
    private static Dec tidy(BigInteger n, int s) {
        if (n.signum() == 0) return Dec.of(0L, 0);
        while (s > 0) {
            BigInteger[] q = n.divideAndRemainder(BigInteger.TEN);
            if (q[1].signum() != 0) break;
            n = q[0];
            s--;
        }
        return Dec.of(n, s);
    }

    /** n / d to the nearest whole number, ties up; n and d positive. */
    private static BigInteger near(BigInteger n, BigInteger d) {
        return n.shiftLeft(1).add(d).divide(d.shiftLeft(1));
    }

    /** An intermediate result inside the argument of a FUNCTION loses its trailing zeros. */
    static Dec inArgument(Dec v) {
        return tidy(v.coefficient(), v.scale());
    }

    // --- arithmetic ---

    static int quotientDecimals(Dec a, Dec b) {
        return QUOTIENT_DECIMALS + Math.max(0, a.decimals() - b.decimals());
    }

    /** Quotient cut at 38 decimals, plus one for each decimal the dividend has over the divisor. */
    static Dec div(Dec a, Dec b) {
        BigInteger m = full(b);
        BigInteger n = full(a);
        if (m.signum() == 0) throw new SizeError();
        if (n.signum() == 0) return Dec.of(0L, 0);
        int s = a.decimals();
        int t = b.decimals();
        int scale = quotientDecimals(a, b);
        return Dec.of(shift(n, scale + t - s).divide(m), scale);
    }

    /** REMAINDER of DIVIDE: a - q * b, with q cut to the decimals of the quotient field. */
    static Dec remainder(Dec a, Dec b, int scale) {
        Dec quotient = div(a, b);
        BigInteger q = full(quotient);
        int u = quotient.decimals();
        if (u > scale) {
            q = q.divide(ten(u - scale));
            u = scale;
        }
        int out = Math.max(a.decimals(), u + b.decimals());
        BigInteger rest = shift(full(a), out - a.decimals())
                .subtract(shift(q.multiply(full(b)), out - u - b.decimals()));
        return Dec.of(rest, out);
    }

    /** a ** b, exact, for a whole exponent from 0 to 9999. */
    static Dec power(Dec a, Dec b) {
        if (a.coefficient().signum() == 0 && b.coefficient().signum() != 0) {
            return Dec.of(0L, 0); // even for a negative or fractional exponent
        }
        Dec whole = inArgument(b);
        BigInteger e = whole.coefficient();
        if (whole.scale() != 0 || e.signum() < 0 || e.compareTo(BigInteger.valueOf(MAX_EXPONENT)) > 0) {
            throw new CobolError("exponent outside 0..9999 or not whole");
        }
        int k = e.intValue();
        Dec base = inArgument(a);
        if (k == 0) {
            if (base.coefficient().signum() == 0) throw new CobolError("0 ** 0");
            return Dec.of(1L, 0);
        }
        return Dec.of(base.coefficient().pow(k), base.scale() * k);
    }

    /**
     * Square root rounded to 96 significant digits; 0 for a negative number.
     *
     * <p>Measured: the root is first cut to six 64-bit words, counted from the word that holds its
     * leading bit. That cut decides the last digit when it is close to a tie.
     */
    static Dec sqrt(Dec a) {
        BigInteger n = a.coefficient();
        if (n.signum() <= 0) return Dec.of(0L, 0);
        BigInteger d = ten(a.scale());
        int up = 0; // words before the binary point
        while (n.compareTo(d.shiftLeft(2 * WORD * up)) >= 0) up++;
        int down = 0; // empty words after it
        while (up == 0 && n.shiftLeft(2 * WORD * (down + 1)).compareTo(d) < 0) down++;
        int bits = WORD * Math.max(0, ROOT_WORDS + down - up);
        int coarse = WORD * Math.max(0, up - ROOT_WORDS);
        BigInteger num = n.shiftLeft(2 * bits).divide(d.shiftLeft(2 * coarse)).sqrt().shiftLeft(coarse);
        BigInteger den = BigInteger.ONE.shiftLeft(bits);
        int whole = num.shiftRight(bits).toString().length();
        if (whole > ROOT_DIGITS) {
            BigInteger unit = ten(whole - ROOT_DIGITS);
            return Dec.of(near(num, den.multiply(unit)).multiply(unit), 0);
        }
        int k = ROOT_DIGITS - whole;
        BigInteger full = shift(den, ROOT_DIGITS);
        while (shift(num, k + 1).compareTo(full) < 0) k++;
        return tidy(near(shift(num, k), den), k);
    }

    // --- ROUNDED ---

    /** Nearest, ties away from zero, at {@code scale} decimals. */
    static Dec rounded(Dec a, int scale) {
        int drop = a.scale() - scale;
        BigInteger n = a.coefficient();
        if (drop <= 0) return Dec.of(shift(n, -drop), scale);
        if (drop <= 18 && n.bitLength() < 64) {
            long v = n.longValue();
            long unit = SMALL_TENS[drop];
            long q = v / unit;
            long rest = Math.abs(v % unit);
            if (rest >= unit - rest) q += v < 0 ? -1 : 1;
            return Dec.of(q, scale);
        }
        BigInteger q = near(n.abs(), ten(drop));
        return Dec.of(n.signum() < 0 ? q.negate() : q, scale);
    }

    // --- DISPLAY ---

    private static String padded(String d, int width) {
        return d.length() >= width ? d : "0".repeat(width - d.length()) + d;
    }

    /** Digits with the decimal point and the sign that DISPLAY shows for field k. */
    static String dress(Num k, String digits, boolean neg) {
        String d = digits;
        if (k.scale > 0) {
            d = padded(d, k.scale);
            int cut = d.length() - k.scale;
            d = d.substring(0, cut) + '.' + d.substring(cut);
        }
        if (!k.signed) return d;
        char sign = neg ? '-' : '+';
        return k.format == GnuFormats.SEPARATE_TRAILING ? d + sign : sign + d;
    }

    /** The same as `show` for a number that fits in its field: digits, point and sign in their places. */
    private static String shown(Num k, long n) {
        int from = k.signed && k.format != GnuFormats.SEPARATE_TRAILING ? 1 : 0;
        int end = from + k.digits + (k.scale > 0 ? 1 : 0);
        int point = k.scale > 0 ? end - 1 - k.scale : -1;
        byte[] t = new byte[end + (k.signed ? 1 - from : 0)];
        if (k.signed) t[from == 1 ? 0 : end] = (byte) (n < 0 ? '-' : '+');
        long rest = Math.abs(n);
        for (int i = end - 1; i >= from; i--) {
            if (i == point) { t[i] = '.'; continue; }
            t[i] = (byte) ('0' + rest % 10);
            rest /= 10;
        }
        return new String(t, java.nio.charset.StandardCharsets.ISO_8859_1);
    }

    /** What DISPLAY prints for a numeric field whose value is v. */
    static String show(Num k, Dec v) {
        if (v.fitsLong() && v.scale() == k.scale && k.scale <= k.digits && k.digits <= 18 && v.digitsAtMost(k.digits)
                && k.format != GnuFormats.INDEX && k.format != GnuFormats.COMP5) return shown(k, v.asLong());
        int move = k.scale - v.scale();
        BigInteger n = move >= 0 ? shift(v.coefficient(), move) : v.coefficient().divide(ten(-move));
        boolean neg = n.signum() < 0;
        if (k.format == GnuFormats.INDEX) {
            return (neg ? "-" : "+") + padded(n.abs().toString(), INDEX_WIDTH);
        }
        if (k.format == GnuFormats.COMP5) {
            if (k.scale > 0) throw new CobolError("DISPLAY of a COMP-5 field with decimals");
            return dress(k, padded(n.abs().toString(), comp5Width(k.size)), neg);
        }
        String d = n.abs().toString();
        if (d.length() > k.digits) {
            // Measured on COMP fields: the minus sign goes when the digit above the kept ones is
            // zero too.
            neg &= !d.endsWith("0".repeat(k.digits + 1));
            d = d.substring(d.length() - k.digits);
        }
        return dress(k, padded(d, k.digits), neg);
    }

    private static int comp5Width(int size) {
        return switch (size) {
            case 1 -> 3;
            case 2 -> 5;
            case 4 -> 10;
            case 8 -> 20;
            default -> throw new CobolError("COMP-5 field of unknown size");
        };
    }

    // --- FUNCTION RANDOM ---

    /** Last 31 terms of x[i] = x[i-3] + x[i-31] mod 2^32; null before the first number. */
    private static int[] terms;
    private static int oldest;

    private static void restart(long seed) {
        terms = new int[31];
        long v = Math.max(seed, 1);
        for (int i = 0; i < 31; i++) {
            terms[i] = (int) v;
            v = 16807 * v % RAND_MAX;
        }
        oldest = 3; // terms 3..30, then 0, 1, 2 again
        for (int i = 0; i < 310; i++) step();
    }

    private static int step() {
        int v = terms[(oldest + 28) % 31] + terms[oldest];
        terms[oldest] = v;
        oldest = (oldest + 1) % 31;
        return v;
    }

    /** Next integer of the sequence, restarted when a seed is given; seed is null without one. */
    static long next(Dec seed) {
        if (seed != null) {
            BigInteger whole = seed.coefficient().divide(ten(seed.scale())).max(BigInteger.ZERO);
            if (whole.compareTo(BigInteger.valueOf(RAND_MAX)) >= 0) {
                throw new CobolError("RANDOM seed too large");
            }
            restart(whole.longValue());
        } else if (terms == null) {
            restart(1);
        }
        return step() >>> 1;
    }

    /** n / (2^31 - 1) as the nearest binary64 number, written out exactly. */
    static Dec drawn(Dec n) {
        BigInteger m = full(n);
        if (m.signum() == 0) return Dec.of(0L, 0);
        BigInteger max = BigInteger.valueOf(RAND_MAX);
        int e = 0;
        while (m.compareTo(max.shiftLeft(52)) < 0) {
            m = m.shiftLeft(1);
            e++;
        }
        return tidy(near(m, max).multiply(BigInteger.valueOf(5).pow(e)), e);
    }

    // --- ASSIGN ---

    /**
     * File named by ASSIGN. It stops if GnuCOBOL would find the name of the file in an environment
     * variable. Two spellings of one path give the same text. A path that the model cannot place stops.
     */
    static String path(String name) {
        for (int i = 0; i < name.length(); i++) {
            if (name.charAt(i) < ' ' || name.charAt(i) > '~') {
                throw new CobolError("file name with a character outside printable ASCII");
            }
        }
        String[] all = name.replace('\\', '/').split("/", -1);
        String last = all[all.length - 1];
        if (last.isEmpty() || last.equals(".") || last.equals("..")) {
            throw new CobolError("path without a file name");
        }
        boolean rooted = all[0].isEmpty();
        String first = all[0].equals(".") || all[0].equals("..") ? "" : all[0].replace('.', '_');
        for (String v : new String[] {"DD_" + first, "dd_" + first, first, "COB_FILE_PATH"}) {
            if (rooted || first.isEmpty() && !v.equals("COB_FILE_PATH")) continue;
            String value = Console.variable(v);
            if (value != null && !value.isEmpty()) {
                throw new CobolError("the environment variable " + v + " changes the name of the file " + name);
            }
        }
        List<String> parts = new ArrayList<>();
        boolean named = false;
        for (String p : all) {
            if (p.isEmpty() || p.equals(".")) continue;
            if (p.startsWith("$")) throw new CobolError("path that an environment variable can change");
            boolean climb = p.equals("..");
            if (climb && (named || rooted)) throw new CobolError("path with .. after its start");
            named |= !climb;
            parts.add(p);
        }
        if (rooted && parts.get(0).equals("dev")) throw new CobolError("device");
        return (rooted ? "/" : "") + String.join("/", parts);
    }
}
