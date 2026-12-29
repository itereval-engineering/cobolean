package cobol;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.TreeSet;

/**
 * An unsigned DISPLAY number whose bytes are not all digits, such as spaces. GnuCOBOL goes on, and the number that it reads depends on
 * the statement (lean/Cobol/Raw.lean). As a Dec it is the number that a calculation reads: plus, minus, times and negate need nothing
 * else. The comparisons and MOVE have rules of their own, and whatever else reads the number stops.
 *
 * If its bytes are digits, it is a COMP-3 field whose sign is 0, as in a field full of bytes 00 or of spaces: a MOVE can copy that
 * sign, and ADD leave it. Everything else reads the number (settled).
 */
final class Raw extends Dec {
    static final int LONGEST = 18;
    private static final BigInteger WORD = BigInteger.ONE.shiftLeft(64);
    final byte[] b;
    final int decimals;
    final boolean signed;

    Raw(byte[] b, int scale, boolean signed) { super(calculated(b), scale); this.b = b; decimals = scale; this.signed = signed; }

    /** Can this field be raw, and is it? With a sign, only spaces and digits. */
    static boolean at(Num k, byte[] m, int o) {
        if (k.format != GnuFormats.DISPLAY || k.digits > LONGEST || k.scale > k.digits) return false;
        boolean raw = false;
        for (int i = o; i < o + k.size; i++) {
            if (digit(m[i])) continue;
            if (k.signed && m[i] != ' ') return false;
            raw = true;
        }
        return raw;
    }

    /** The digits of a COMP-3 field whose sign is 0; else null. */
    static byte[] unsignedPacked(Num k, byte[] m, int o) {
        int extra = k.size * 2 - 1 - k.digits;
        if (k.format != GnuFormats.COMP3 || k.digits > LONGEST || k.scale > k.digits || (m[o + k.size - 1] & 15) != 0) return null;
        byte[] t = new byte[k.digits];
        for (int i = 0; i < k.size * 2 - 1; i++) {
            int half = m[o + i / 2] >> (i % 2 == 0 ? 4 : 0) & 15;
            if (half > (i < extra ? 0 : 9)) return null;
            if (i >= extra) t[i - extra] = (byte) ('0' + half);
        }
        return t;
    }

    private boolean packed() {
        for (byte c : b) if (!digit(c)) return false;
        return true;
    }

    /** The number, if it is a COMP-3 field without a sign; else the same Raw. */
    static Dec settled(Dec v) { return v instanceof Raw r && r.packed() ? r.calculated() : v; }

    /** What a number takes of v: to the same PICTURE, MOVE copies the bytes and COMPUTE writes a sign. */
    static Dec takenBy(Num k, Dec v) {
        if (v instanceof Raw r && r.packed() && k.format == GnuFormats.COMP3 && k.digits == r.b.length && k.scale == r.decimals && k.signed == r.signed)
            throw new CobolError("packed data without a sign");
        return settled(v);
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

    /** What ADD A TO B reads: a byte that is not a digit counts as 0, but not with a sign. */
    Dec filled() {
        if (signed) return Dec.of(fold(b, 0), decimals);
        byte[] t = b.clone();
        for (int i = 0; i < t.length; i++) if (!digit(t[i])) t[i] = '0';
        return Dec.of(Long.parseLong(text(t)), decimals);
    }

    private static String text(byte[] t) { return new String(t, StandardCharsets.ISO_8859_1); }

    /** DISPLAY: before the point the bytes, without the 00; after it 0 for what is neither a digit nor one of `B+-,/`. `B` is a space. */
    String shown(boolean comma) {
        String t = text(b);
        int point = b.length - decimals;
        if (comma && hasPointOrComma()) throw new CobolError("point or comma in a number");
        return (t.substring(0, point).replace("\0", "") + (decimals == 0 ? "" : "." + t.substring(point).replaceAll("[^0-9B+,/-]", "0"))).replace('B', ' ');
    }

    boolean hasPointOrComma() { return text(b).indexOf('.') >= 0 || text(b).indexOf(',') >= 0; }

    /** ADD of 0 leaves the bytes as they are, COMPUTE does not. */
    @Override public Dec plus(Dec other) {
        Dec o = settled(other);
        if (!(o instanceof Raw) && o.isZero()) throw new CobolError("0 added to a number without digits");
        Dec added = o instanceof Raw r ? r.calculated() : o;
        if (decimals == 0 && packed() && added.toScale(0, false).compareTo(added) == 0) throw new CobolError("a whole number added to packed data without a sign");
        return super.plus(o);
    }

    /** The 0 to stop on is the one of the statement, not the number that a calculation reads in another Raw. */
    @Override public Dec minus(Dec other) {
        Dec o = settled(other);
        if (!(o instanceof Raw) && o.isZero()) throw new CobolError("0 added to a number without digits");
        return super.plus(o.negate());
    }

    // -- comparisons

    /** The orders that GnuCOBOL can find: with a constant, with a field of the same PICTURE, whose bytes are compared, or with another. */
    private TreeSet<Integer> orders(Dec o) {
        TreeSet<Integer> found = new TreeSet<>();
        int s = o.decimals();
        Dec sum = Dec.of(fold(b, 0), 0), top = Dec.of(Dec.pow10(b.length), decimals);
        if (decimals == 0) found.add(sum.compareTo(o));
        if (decimals != 0 || s != 0) found.add(calculated().compareTo(o));
        if (signed) {
            if (decimals == 0) found.add(Dec.of(sumOnTheLeft(), 0).compareTo(o));
            if (o.compareTo(top) >= 0) found.add(-1); else if (o.negate().compareTo(top) >= 0) found.add(1);
            return found;
        }
        if (decimals == s && o.sign() >= 0 && o.compareTo(top) < 0) {
            String t = o.toScale(s, false).coefficient().toString();
            found.add(bytes(b, ("0".repeat(b.length - t.length()) + t).getBytes(StandardCharsets.ISO_8859_1)));
        }
        if (o.sign() < 0) found.add(1); else if (o.compareTo(top) >= 0) found.add(-1);
        return found;
    }

    private static int bytes(byte[] a, byte[] b) { return Integer.signum(Arrays.compareUnsigned(a, b)); }

    /** The number that a comparison reads on its left: with a sign, a space in the last place counts as 0. */
    private long sumOnTheLeft() { return fold(b, 0) + (signed && b[b.length - 1] == ' ' ? '0' - ' ' : 0); }

    /** The order when one of the two has a sign. */
    private int orderSigned(Raw o) {
        if (o.decimals != 0) return calculated().compareTo(o.calculated());
        Dec x = decimals != 0 ? calculated() : Dec.of(sumOnTheLeft(), 0), y = Dec.of(fold(o.b, 0), 0);
        return !signed && x.sign() < 0 && y.sign() < 0 ? 1 : x.compareTo(y);
    }

    private TreeSet<Integer> orders(Raw o) {
        TreeSet<Integer> found = new TreeSet<>();
        if (signed || o.signed) found.add(orderSigned(o));
        else if (decimals == o.decimals && b.length == o.b.length) found.add(bytes(b, o.b));
        else if (decimals == 0 && o.decimals == 0) {
            long x = fold(b, 0), y = fold(o.b, 0);
            found.add(x < 0 && y < 0 ? 1 : Long.compare(x, y)); // two sums below 0: GnuCOBOL finds the one on the left greater
        }
        else if (decimals != 0 && o.decimals != 0) found.add(calculated().compareTo(o.calculated()));
        return found;
    }

    /** The order of the two numbers, if all the ways to compare them agree. `equal`: only whether they are equal. */
    @Override int order(Dec other, boolean equal) {
        Dec o = settled(other);
        if (packed()) return calculated().order(o, equal);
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

    /** MOVE to a number: the bytes that it receives. */
    byte[] moved(Num k) {
        boolean copied = k.format == GnuFormats.DISPLAY && !k.signed;
        if (copied && !signed && k.digits == b.length && k.scale == decimals) return b;
        if (k.format.binary() || k.digits < k.scale) throw new CobolError("number without digits in a binary field");
        byte[] t = aligned(k.digits - k.scale, k.scale);
        boolean digits = true;
        for (int i = 0; i < t.length; i++) {
            if (t[i] == ' ' || t[i] == 0 && k.format != GnuFormats.COMP3) t[i] = '0';
            digits &= digit(t[i]);
        }
        if (!digits && !copied) throw new CobolError("invalid digits");
        if (!digits) return t;
        byte[] number = new byte[k.size];
        k.format.store(number, 0, k, Dec.of(new BigInteger(text(t)), k.scale));
        return number;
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
