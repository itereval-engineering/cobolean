package cobol;

import java.math.BigInteger;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

/**
 * COMP-2, or COMP-1, of GnuCOBOL: binary64 or binary32, low byte first.
 * Measured: a calculation is exact. A field gives the decimal number that it holds, and the result is cut only when it is stored.
 */
public final class Floating extends Item {
    private static final int HELD_DIGITS = 96;  // significant digits that GnuCOBOL keeps of the number that a field holds
    private boolean wide = true;

    Floating(Storage st, Group parent, String name) { super(st, parent, name, 8); }

    public Floating comp1() { wide = false; size = 4; return this; }

    public Floating occurs(int n) { occurs = n; return this; }
    public Floating redefines(Item i) { redefines = i; return this; }
    public Floating value(long v) { value = Dec.of(v, 0); return this; }
    public Floating value(Dec v) { value = v; return this; }

    private ByteBuffer bytes(int o) { return ByteBuffer.wrap(st.mem, o, size).order(ByteOrder.LITTLE_ENDIAN); }

    // -- reads

    public Dec get(Dec... ix) {
        int o = at(ix);
        double x = wide ? bytes(o).getDouble() : bytes(o).getFloat();
        if (Double.isNaN(x) || Double.isInfinite(x)) throw new CobolError("infinity in a floating-point field");
        if (x == 0) {
            if (Double.doubleToRawLongBits(x) != 0) throw new CobolError("negative zero");
            return Dec.of(0, 0);
        }
        long bits = Double.doubleToRawLongBits(Math.abs(x)), f = bits & (1L << 52) - 1;
        int e = (int) (bits >>> 52);
        long m = e == 0 ? f : f | 1L << 52;
        int power = Math.max(e, 1) - 1075, free = Long.numberOfTrailingZeros(m);
        m >>= free;
        power += free;
        int s = Math.max(-power, 0);
        BigInteger n = power >= 0 ? BigInteger.valueOf(m).shiftLeft(power) : BigInteger.valueOf(m).multiply(BigInteger.valueOf(5).pow(s));
        int over = digits(n) - HELD_DIGITS;
        if (over == 1 && s > 0) throw new CobolError("floating-point number halfway between two decimal numbers");
        if (over > 0) {
            BigInteger unit = Dec.pow10(over);
            n = n.shiftLeft(1).add(unit).divide(unit.shiftLeft(1));
            if (over > s) n = n.multiply(Dec.pow10(over - s));
            s = Math.max(s - over, 0);
            for (BigInteger[] q; s > 0 && (q = n.divideAndRemainder(BigInteger.TEN))[1].signum() == 0; s--) n = q[0];
        }
        return Dec.of(x < 0 ? n.negate() : n, s);
    }

    private static int digits(BigInteger n) { return n.toString().length(); }

    /** What DISPLAY prints: 16 significant digits, or 8 for COMP-1, without the zeros that end the decimals. DECIMAL-POINT IS COMMA has no effect. */
    public String show(Dec... ix) {
        Dec v = get(ix);
        if (v.isZero()) return "0";
        int most = wide ? 16 : 8;
        BigInteger n = v.coefficient().abs();
        String d = n.toString();
        int e = d.length() - 1 - v.scale();
        if (d.length() > most) {
            BigInteger unit = Dec.pow10(d.length() - most);
            BigInteger[] q = n.divideAndRemainder(unit);
            int half = q[1].shiftLeft(1).compareTo(unit);
            d = (half > 0 || half == 0 && q[0].testBit(0) ? q[0].add(BigInteger.ONE) : q[0]).toString();
            if (d.length() > most) { e++; d = d.substring(0, most); }
        }
        d += "0".repeat(most - d.length());
        String whole = "0", decimals = d, power = "";
        if (e < -4 || e >= most) {
            whole = d.substring(0, 1);
            decimals = d.substring(1);
            power = "E" + (e < 0 ? "" : "+") + e;
        }
        else if (e < 0) decimals = "0".repeat(-e - 1) + d;
        else {
            whole = d.substring(0, e + 1);
            decimals = d.substring(e + 1);
        }
        int end = decimals.length();
        while (end > 0 && decimals.charAt(end - 1) == '0') end--;
        return (v.sign() < 0 ? "-" : "") + whole + (end > 0 ? "." : "") + decimals.substring(0, end) + power;
    }

    // -- writes

    public void set(Dec v, Dec... ix) { store(v, at(ix)); }
    public void set(long v, Dec... ix) { set(Dec.of(v, 0), ix); }
    public void setRounded(Dec v, Dec... ix) { store(rounded(v), at(ix)); }
    public void setRounded(long v, Dec... ix) { setRounded(Dec.of(v, 0), ix); }
    public void setChecked(Dec v, Dec... ix) { set(v, ix); }
    public void setChecked(long v, Dec... ix) { set(v, ix); }
    public void setCheckedRounded(Dec v, Dec... ix) { setRounded(v, ix); }
    public void setCheckedRounded(long v, Dec... ix) { setRounded(v, ix); }

    /** ROUNDED: 5 is added just after the decimal 17, or 8 for COMP-1, and the rest is cut. */
    private Dec rounded(Dec v) {
        int kept = wide ? 18 : 9;
        if (v.decimals() < kept || v.isZero()) return v;
        BigInteger unit = Dec.pow10(v.decimals() - kept);
        BigInteger n = CoboleanNumber.full(v).abs().divide(unit).add(BigInteger.valueOf(5));
        return Dec.of(v.sign() < 0 ? n.negate() : n, kept);
    }

    /** Cut to binary64, then the nearest binary32 for COMP-1. */
    private void store(Dec v, int o) {
        if (Raw.settled(v) instanceof Raw) throw new CobolError("invalid digits");
        double x = v.isZero() ? 0 : cut(v.coefficient().abs(), Dec.pow10(Math.max(v.scale(), 0)));
        double held = wide ? x : (float) x;
        if (!v.isZero() && (Double.isInfinite(held) || held < (wide ? Double.MIN_NORMAL : Float.MIN_NORMAL)))
            throw new CobolError("result too large or too small for a floating-point field");
        if (v.sign() < 0) x = -x;
        if (wide) bytes(o).putDouble(x); else bytes(o).putFloat((float) x);
    }

    /** n / d cut to 53 bits; 0 or infinity out of the range of binary64. */
    private static double cut(BigInteger n, BigInteger d) {
        int e = n.bitLength() - d.bitLength() - 53;
        BigInteger q = e > 0 ? n.divide(d.shiftLeft(e)) : n.shiftLeft(-e).divide(d);
        if (q.bitLength() > 53) { q = q.shiftRight(1); e++; }
        return e > 971 ? Double.POSITIVE_INFINITY : e < -1074 ? 0 : Math.scalb((double) q.longValue(), e);
    }

    @Override void initial(int o) { store((Dec) value, o); }
    @Override void blank(int o) { store(Dec.of(0, 0), o); }
}
