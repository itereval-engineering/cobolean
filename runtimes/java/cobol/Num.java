package cobol;

import java.util.Arrays;

/** PIC 9: a number of fixed size, in one of the storage formats (NumFormat). In an IBM program, the same words give IBM's formats. */
public final class Num extends Item {
    final int digits, scale;
    boolean signed;
    NumFormat format;

    Num(Storage st, Group parent, String name, int digits, int scale) {
        super(st, parent, name, 0); this.digits = digits; this.scale = scale;
        as(st.ibm ? IbmFormats.DISPLAY : GnuFormats.DISPLAY);
    }
    private Num as(NumFormat f) {
        boolean known = digits >= 1 && digits <= (f.binary() ? 18 : 38) && scale >= 0 && scale <= 38;
        format = known ? f : NumFormat.outside(f, name);
        return this;
    }

    public Num signed() { signed = true; return this; }
    /** SIGN LEADING */
    public Num leading() { return as(st.ibm ? IbmFormats.LEADING : GnuFormats.LEADING); }
    /** SIGN TRAILING SEPARATE */
    public Num separateTrailing() { return as(GnuFormats.SEPARATE_TRAILING); }
    /** SIGN LEADING SEPARATE */
    public Num separateLeading() { return as(GnuFormats.SEPARATE_LEADING); }
    /** Big-endian binary. */
    public Num comp() { return as(st.ibm ? IbmFormats.COMP : GnuFormats.COMP); }
    /** Packed decimal. */
    public Num comp3() { return as(st.ibm ? IbmFormats.COMP3 : GnuFormats.COMP3); }
    /** Binary of the machine. */
    public Num comp5() { return as(st.ibm ? IbmFormats.COMP5 : GnuFormats.COMP5); }
    /** Big-endian binary that uses all its bytes. */
    public Num compx() { return as(GnuFormats.COMPX); }
    /** USAGE INDEX */
    public Num index() { return as(GnuFormats.INDEX); }
    public Num occurs(int n) { occurs = n; return this; }
    public Num redefines(Item i) { redefines = i; return this; }
    public Num value(long v) { value = Dec.of(v, 0); return this; }
    public Num value(Dec v) { value = v; return this; }
    public Num value(CharSequence v) { value = v; return this; }

    // -- reads

    Dec load(int o) { return format.load(st.mem, o, this); }

    public Dec get(Dec... ix) {
        int o = at(ix);
        try { return load(o); } catch (CobolError e) { return raw(o, e); }
    }

    /** What GnuCOBOL reads in bytes that are not digits; the program stops where that is not known. */
    private Raw raw(int o, CobolError e) {
        if (Raw.at(this, st.mem, o)) return new Raw(Arrays.copyOfRange(st.mem, o, o + size), scale, signed);
        if (Raw.unsignedPacked(this, st.mem, o) instanceof byte[] digits) return new Raw(digits, scale, signed);
        throw e;
    }

    /** The number, where each byte that is not a digit counts as 0: the operand of ADD A TO B. */
    public Dec filled(Dec... ix) { Dec v = get(ix); return v instanceof Raw r ? r.filled() : v; }

    /** The number that a calculation reads: the lone operand of COMPUTE. */
    public Dec calculated(Dec... ix) { Dec v = get(ix); return v instanceof Raw r ? r.calculated() : v; }

    /** The number as DISPLAY shows it. */
    public String show(Dec... ix) {
        int o = at(ix);
        if (spaces(o)) {
            String s = st.chars(o, size);
            return dress(s.substring(0, size - scale) + s.substring(size - scale).replace(' ', '0'), false);
        }
        try { return pointed(CoboleanNumber.show(this, load(o))); } catch (CobolError e) {
            return pointed(Raw.settled(raw(o, e)) instanceof Dec v && !(v instanceof Raw) ? CoboleanNumber.show(this, v) : raw(o, e).shown(st.comma));
        }
    }

    private String dress(String digits, boolean neg) { return pointed(CoboleanNumber.dress(this, digits, neg)); }

    private String pointed(String s) { return st.comma ? s.replace('.', ',') : s; }

    /** Digits and at least one space: GnuCOBOL shows them as they are before the point. */
    private boolean spaces(int o) {
        if (format != GnuFormats.DISPLAY) return false;
        boolean found = false;
        for (int i = o; i < o + size; i++) {
            byte c = st.mem[i];
            if (c == ' ') found = true; else if (c < '0' || c > '9') return false;
        }
        return found;
    }

    /** The number as DISPLAY shows it on IBM. */
    public String zoned(Dec... ix) { return Ibm.zoned(this, at(ix)); }

    /** The digits, without sign or decimal point. */
    public String digits(Dec... ix) {
        int o = at(ix);
        if (Raw.at(this, st.mem, o) || !signed && spaces(o)) return st.chars(o, size);
        Dec v = load(o);
        if (format.wholeBytes() && format != GnuFormats.COMPX) throw new CobolError("COMP-5 as text");
        if ((format == GnuFormats.COMP || format == GnuFormats.COMPX) && !v.digitsAtMost(digits)) throw new CobolError("binary field over its PICTURE");
        return padded(v, digits);
    }

    private static String padded(Dec v, int width) {
        String s = v.coefficient().abs().toString();
        return s.length() >= width ? s : "0".repeat(width - s.length()) + s;
    }

    // -- writes

    public void set(Dec v, Dec... ix) { store(v, false, false, at(ix), true); }
    public void set(long v, Dec... ix) { set(Dec.of(v, 0), ix); }
    public void setRounded(Dec v, Dec... ix) { store(v, true, false, at(ix), false); }
    public void setRounded(long v, Dec... ix) { setRounded(Dec.of(v, 0), ix); }
    public void setChecked(Dec v, Dec... ix) { store(v, false, true, at(ix), false); }
    public void setChecked(long v, Dec... ix) { setChecked(Dec.of(v, 0), ix); }
    public void setCheckedRounded(Dec v, Dec... ix) { store(v, true, true, at(ix), false); }
    public void setCheckedRounded(long v, Dec... ix) { setCheckedRounded(Dec.of(v, 0), ix); }

    void store(Dec number, boolean rounded, boolean checked, int o, boolean move) {
        Dec v = Raw.takenBy(this, number);
        if (v instanceof Raw r) {
            if (rounded || checked) throw new CobolError("invalid digits");
            System.arraycopy(r.moved(this), 0, st.mem, o, size);
            return;
        }
        Dec d = v.toScale(scale, rounded);
        if (checked && !format.fits(this, d)) throw new SizeError();
        // GnuCOBOL keeps the sign of a negative number whose digits are all lost; the model stops
        if (!checked && v.sign() < 0 && signed && !format.binary() && (move || !d.isZero()) && d.lowDigitsZero(digits))
            throw new CobolError("negative zero");
        if (move && (format == GnuFormats.COMP || format == GnuFormats.COMPX) && !d.fitsLong() && d.coefficient().abs().bitLength() > 64) throw new CobolError("binary overflow");
        format.store(st.mem, o, this, d);
    }

    /** MOVE of characters. A zero keeps the minus sign of the text, in a field that can hold it. */
    void putText(int o, String s) {
        String t = s.isEmpty() ? st.ibm && format.zoned() ? "0" : " " : s;
        int whole = (format.zoned() ? digits : 38) - scale;
        var typed = st.ibm ? java.util.Optional.<Boolean>empty() : CoboleanText.minusText(Texts.pointed(t), whole, scale);
        String zero = typed.isPresent() && signed ? GnuFormats.minusZero(this) : null;
        if (typed.isEmpty()) store(Texts.textToNum(t, whole, scale), false, false, o, true);
        else if (zero == null) store(Dec.of(0, 0), false, false, o, true);
        else if (typed.get()) System.arraycopy(zero.getBytes(java.nio.charset.StandardCharsets.ISO_8859_1), 0, st.mem, o, size);
        else throw new CobolError("negative zero");
    }

    @Override void initial(int o) {
        if (value instanceof Dec d) store(d, false, false, o, true); else throw new CobolError("text VALUE of a number");
    }
    @Override void blank(int o) { store(Dec.of(0, 0), false, false, o, true); }
}
