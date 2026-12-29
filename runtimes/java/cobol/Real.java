package cobol;

import java.math.BigInteger;

/**
 * EXP, LOG and the functions of an angle, as GnuCOBOL gives them (lean/Cobol/Real.lean): the true value, cut to six 64-bit words as a
 * square root is, then rounded to 96 digits. A number is a whole number of 2 ** -1280, and each step is cut to it.
 */
final class Real {
    private static final int WORD = 64, WORDS = 6, BITS = 20 * WORD, DIGITS = 96;
    private static final BigInteger ONE = BigInteger.ONE.shiftLeft(BITS), ZERO = BigInteger.ZERO;
    /** EXP and EXP10: the largest power of e that was compared. */
    private static final BigInteger LARGEST = BigInteger.valueOf(200).shiftLeft(BITS);
    /** Units of the last word; 5 were seen. */
    private static final BigInteger DOUBT = BigInteger.valueOf(16);
    private static final BigInteger PI = pi(), LOG_10 = log(BigInteger.TEN.shiftLeft(BITS));

    private Real() {}

    /** 0 where the function has no value. */
    static Dec function(Dec a, String name) {
        BigInteger x = a.coefficient().shiftLeft(BITS).divide(BigInteger.TEN.pow(a.scale()));
        boolean inside = x.abs().compareTo(ONE) <= 0;
        return switch (name) {
            case "EXP" -> power(x);
            case "EXP10" -> power(product(x, LOG_10));
            case "LOG" -> x.signum() <= 0 ? digits(ZERO) : digits(log(x));
            case "LOG10" -> x.signum() <= 0 ? digits(ZERO) : digits(ratio(log(x), LOG_10));
            case "SIN" -> digits(sinCos(x)[0]);
            case "COS" -> digits(sinCos(x)[1]);
            case "TAN" -> { BigInteger[] t = sinCos(x); yield digits(ratio(t[0], t[1])); }
            case "ATAN" -> digits(signed(x, atan(x.abs())));
            case "ASIN" -> inside ? digits(arc(x)) : digits(ZERO);
            case "ACOS" -> inside ? digits(PI.shiftRight(1).subtract(arc(x))) : digits(ZERO);
            default -> throw new CobolError("unknown function");
        };
    }

    // -- numbers with a sign, cut toward zero

    private static BigInteger product(BigInteger x, BigInteger y) { return signed(x, x.abs().multiply(y).shiftRight(BITS)); }

    private static BigInteger ratio(BigInteger x, BigInteger y) { return x.shiftLeft(BITS).divide(y); }

    /** y with the sign of x. */
    private static BigInteger signed(BigInteger x, BigInteger y) { return x.signum() < 0 ? y.negate() : y; }

    private static BigInteger whole(long n) { return BigInteger.valueOf(n); }

    // -- series

    /** x - x ** 3 / 3 + x ** 5 / 5 ..., or with + only. */
    private static BigInteger atanSeries(BigInteger x, boolean alternate) {
        BigInteger square = product(x, x), total = x, term = x;
        boolean minus = false;
        for (long n = 3; term.signum() != 0; n += 2) {
            term = product(term, square);
            minus = alternate && !minus;
            BigInteger part = term.divide(whole(n));
            total = minus ? total.subtract(part) : total.add(part);
        }
        return total;
    }

    private static BigInteger pi() {
        BigInteger a = atanSeries(ONE.divide(whole(5)), true), b = atanSeries(ONE.divide(whole(239)), true);
        return a.multiply(whole(16)).subtract(b.multiply(whole(4)));
    }

    /** The logarithm of x > 0: x is 2 ** k (1 - z) / (1 + z). */
    private static BigInteger log(BigInteger x) {
        int k = x.bitLength() - BITS;
        BigInteger m = x.shiftRight(Math.max(k, 0)).shiftLeft(Math.max(-k, 0));
        BigInteger z = ratio(ONE.subtract(m), ONE.add(m));
        BigInteger halfLog2 = atanSeries(ONE.divide(whole(3)), false);
        return halfLog2.multiply(whole(2L * k)).subtract(atanSeries(z, false).shiftLeft(1));
    }

    /** The power of e: of x / 2 ** 16, squared 16 times. */
    private static BigInteger exp(BigInteger x) {
        BigInteger y = x.abs().shiftRight(16), total = ONE, term = ONE;
        for (long k = 1; term.signum() != 0; k++) {
            term = product(term, y).divide(whole(k));
            total = total.add(term);
        }
        for (int i = 0; i < 16; i++) total = product(total, total);
        return x.signum() < 0 ? ratio(ONE, total) : total;
    }

    private static Dec power(BigInteger x) {
        if (x.abs().compareTo(LARGEST) > 0) throw new CobolError("power of e above 200");
        return digits(exp(x));
    }

    private static BigInteger[] sinCos(BigInteger x) {
        BigInteger[] turns = x.abs().divideAndRemainder(PI.shiftRight(1));
        BigInteger[] sums = {ZERO, ZERO, ZERO, ZERO}; // the terms of the power of e, by the rest of their rank by 4
        BigInteger term = ONE;
        for (int k = 0; term.signum() != 0; k++) {
            sums[k % 4] = sums[k % 4].add(term);
            term = product(term, turns[1]).divide(whole(k + 1L));
        }
        BigInteger c = sums[0].subtract(sums[2]), s = sums[1].subtract(sums[3]);
        BigInteger[] found = switch (turns[0].intValue() & 3) {
            case 0 -> new BigInteger[] {s, c};
            case 1 -> new BigInteger[] {c, s.negate()};
            case 2 -> new BigInteger[] {s.negate(), c.negate()};
            default -> new BigInteger[] {c.negate(), s};
        };
        found[0] = signed(x, found[0]);
        return found;
    }

    /** The arc tangent of x >= 0, whose half has the tangent x / (1 + sqrt(1 + x ** 2)). */
    private static BigInteger atan(BigInteger x) {
        if (x.compareTo(ONE) > 0) return PI.shiftRight(1).subtract(atan(ratio(ONE, x)));
        for (int i = 0; i < 2; i++) x = ratio(x, ONE.add(ONE.shiftLeft(BITS).add(x.multiply(x)).sqrt()));
        return atanSeries(x, true).shiftLeft(2);
    }

    /** The arc sine of x, from -1 to 1. */
    private static BigInteger arc(BigInteger x) {
        BigInteger other = ONE.shiftLeft(BITS).subtract(x.multiply(x)).sqrt();
        return signed(x, other.signum() == 0 ? PI.shiftRight(1) : atan(ratio(x.abs(), other)));
    }

    // -- the result

    /**
     * The number, to 96 digits, cut to six words before. Below 2 ** -60 and above 2 ** 127, GnuCOBOL can be a few units of the last word
     * away. This shows when the first word is nearly empty: the program then stops.
     */
    private static Dec digits(BigInteger x) {
        int size = x.abs().bitLength();
        if (size == 0) return Dec.of(0L, 0);
        int drop = ((size + WORD - 1) / WORD - WORDS) * WORD;
        if (drop < 0) throw new CobolError("result of a function too close to zero");
        int places = BITS - drop;
        BigInteger num = x.abs().shiftRight(drop), full = BigInteger.TEN.pow(DIGITS).shiftLeft(places);
        int k = DIGITS - num.shiftRight(places).toString().length(); // decimals to keep, one too few below 0.1
        while (num.multiply(BigInteger.TEN.pow(k + 1)).compareTo(full) < 0) k++;
        BigInteger kept = near(num, k, places);
        boolean sure = size > BITS - 60 && size <= BITS + 127;
        if (!sure && !near(num.subtract(DOUBT), k, places).equals(near(num.add(DOUBT), k, places))) throw new CobolError("last digit of a function");
        return CoboleanNumber.inArgument(Dec.of(signed(x, kept), k));
    }

    /** num * 10 ** k / 2 ** places to the nearest whole number, ties up. */
    private static BigInteger near(BigInteger num, int k, int places) {
        return num.multiply(BigInteger.TEN.pow(k)).shiftLeft(1).add(BigInteger.ONE.shiftLeft(places)).shiftRight(places + 1);
    }
}
