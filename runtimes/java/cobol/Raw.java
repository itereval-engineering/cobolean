package cobol;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.TreeSet;

/**
 * An unsigned DISPLAY number whose bytes are not all digits, such as spaces. GnuCOBOL goes on, and the number that it reads depends on
 * the statement (lean/Cobol/Raw.lean). As a Dec it is the number that a calculation reads: plus, minus, times and negate need nothing
 * else. The comparisons and MOVE have rules of their own, and whatever else reads the number stops.
 */
final class Raw extends Dec {
    static final int LONGEST = 18;
    private static final BigInteger WORD = BigInteger.ONE.shiftLeft(64);
    final byte[] b;
    final int decimals;

    Raw(byte[] b, int scale) { super(calculated(b), scale); this.b = b; decimals = scale; }

    /** Can this field be raw, and is it? */
    static boolean at(Num k, byte[] m, int o) {
        if (k.format != GnuFormats.DISPLAY || k.signed || k.digits > LONGEST || k.scale > k.digits) return false;
        for (int i = o; i < o + k.size; i++) if (!digit(m[i])) return true;
        return false;
    }

    private static boolean digit(byte c) { return c >= '0' && c <= '9'; }

    /** v * 10 + c - 48 for each byte, in 64 bits. */
    private static long fold(byte[] b, int from) {
        long v = 0;
        for (int i = from; i < b.length; i++) v = v * 10 + (b[i] & 255) - 48;
        return v;
    }

    private static BigInteger calculated(byte[] b) {
        if (b[0] == 0) return Dec.pow10(b.length).negate();
        if (b[0] == -1) return Dec.pow10(b.length);
        int from = 0;
        while (from < b.length - 1 && (b[from] & 15) == 0) from++;
        return new BigInteger(Long.toUnsignedString(fold(b, from)));
    }

    /** The number that a calculation reads, without its bytes. */
    Dec calculated() { return Dec.of(calculated(b), decimals); }

    /** What ADD A TO B reads: a byte that is not a digit counts as 0. */
    Dec filled() {
        byte[] t = b.clone();
        for (int i = 0; i < t.length; i++) if (!digit(t[i])) t[i] = '0';
        return Dec.of(Long.parseLong(text(t)), decimals);
    }

    private static String text(byte[] t) { return new String(t, StandardCharsets.ISO_8859_1); }

    /** DISPLAY: before the point the bytes, without the 00; after it 0 for what is neither a digit nor one of `B+-,/`. `B` is a space. */
    String shown(boolean comma) {
        String t = text(b);
        int point = b.length - decimals;
        if (comma && (t.indexOf('.') >= 0 || t.indexOf(',') >= 0)) throw new CobolError("point or comma in a number");
        return (t.substring(0, point).replace("\0", "") + (decimals == 0 ? "" : "." + t.substring(point).replaceAll("[^0-9B+,/-]", "0"))).replace('B', ' ');
    }

    /** ADD of 0 leaves the bytes as they are, COMPUTE does not. */
    @Override public Dec plus(Dec o) {
        if (!(o instanceof Raw) && o.isZero()) throw new CobolError("0 added to a number without digits");
        return super.plus(o);
    }

    // -- comparisons

    /** The orders that GnuCOBOL can find: with a constant, with a field of the same PICTURE, whose bytes are compared, or with another. */
    private TreeSet<Integer> orders(Dec o) {
        TreeSet<Integer> found = new TreeSet<>();
        int s = o.decimals();
        Dec sum = Dec.of(fold(b, 0), 0), top = Dec.of(Dec.pow10(b.length), decimals);
        if (decimals == 0) found.add(sum.compareTo(o));
        if (decimals != 0 || s != 0) found.add(calculated().compareTo(o));
        if (decimals == s && o.sign() >= 0 && o.compareTo(top) < 0) {
            String t = o.toScale(s, false).coefficient().toString();
            found.add(bytes(b, ("0".repeat(b.length - t.length()) + t).getBytes(StandardCharsets.ISO_8859_1)));
        }
        if (o.sign() < 0) found.add(1); else if (o.compareTo(top) >= 0) found.add(-1);
        return found;
    }

    private static int bytes(byte[] a, byte[] b) { return Integer.signum(Arrays.compareUnsigned(a, b)); }

    private TreeSet<Integer> orders(Raw o) {
        TreeSet<Integer> found = new TreeSet<>();
        if (decimals == o.decimals && b.length == o.b.length) found.add(bytes(b, o.b));
        else if (decimals == 0 && o.decimals == 0) {
            long x = fold(b, 0), y = fold(o.b, 0);
            found.add(x < 0 && y < 0 ? 1 : Long.compare(x, y)); // two sums below 0: GnuCOBOL finds the one on the left greater
        }
        else if (decimals != 0 && o.decimals != 0) found.add(calculated().compareTo(o.calculated()));
        return found;
    }

    /** The order of the two numbers, if all the ways to compare them agree. `equal`: only whether they are equal. */
    @Override int order(Dec o, boolean equal) {
        TreeSet<Integer> found = o instanceof Raw r ? orders(r) : orders(o);
        if (found.size() == 1 || equal && !found.isEmpty() && !found.contains(0)) return found.first();
        throw new CobolError("comparison of a number without digits");
    }

    // -- MOVE

    /** The bytes as the digits of a PICTURE with `whole` places before the point and `places` after it. */
    byte[] aligned(int whole, int places) {
        byte[] t = new byte[whole + places];
        int point = b.length - decimals;
        for (int i = 0; i < t.length; i++) {
            int j = i - whole + point;
            t[i] = j >= 0 && j < b.length ? b[j] : (byte) '0';
        }
        return t;
    }

    boolean spacesAndDigits() {
        for (byte c : b) if (c != ' ' && !digit(c)) return false;
        return true;
    }

    /** MOVE to a number. */
    void store(Num k, int o) {
        boolean copied = k.format == GnuFormats.DISPLAY && !k.signed;
        if (copied && k.digits == b.length && k.scale == decimals) { System.arraycopy(b, 0, k.st.mem, o, b.length); return; }
        if (k.format.binary() || k.digits < k.scale) throw new CobolError("number without digits in a binary field");
        byte[] t = aligned(k.digits - k.scale, k.scale);
        boolean digits = true;
        for (int i = 0; i < t.length; i++) {
            if (t[i] == ' ' || t[i] == 0 && k.format != GnuFormats.COMP3) t[i] = '0';
            digits &= digit(t[i]);
        }
        if (digits) k.format.store(k.st.mem, o, k, Dec.of(new BigInteger(text(t)), k.scale));
        else if (copied) System.arraycopy(t, 0, k.st.mem, o, t.length);
        else throw new CobolError("invalid digits");
    }

    // -- the rest stops

    private static CobolError stop() { return new CobolError("number without digits"); }

    @Override int scale() { throw stop(); }
    @Override int decimals() { throw stop(); }
    @Override BigInteger coefficient() { throw stop(); }
    @Override public int compareTo(Dec o) { throw stop(); }
    @Override boolean isZero() { throw stop(); }
    @Override boolean isInteger() { throw stop(); }
    @Override int sign() { throw stop(); }
    @Override long toLong() { throw stop(); }
    @Override int toIndex() { throw stop(); }
    @Override Dec toScale(int s, boolean rounded) { throw stop(); }
    @Override Dec abs() { throw stop(); }
    @Override boolean digitsAtMost(int n) { throw stop(); }
    @Override boolean lowDigitsZero(int n) { throw stop(); }
    @Override boolean fitsLong() { throw stop(); }
    @Override long asLong() { throw stop(); }
}
