package cobol;

/** The address of a field, for the statements that write into it. */
public record Ref(Item item, int off) {
    int size() { return item.size; }

    /** The characters of the field, whatever its PICTURE. */
    String text() { return item.st.chars(off, item.size); }

    /** MOVE of characters to any elementary field or group (_put_text). */
    void putText(String s) {
        switch (item) {
            case Group g -> g.st.fit(off, g.size, s, false);
            case Text t -> t.st.fit(off, t.size, s, t.right);
            case Num n -> n.putText(off, s);
            case Floating f -> throw new CobolError("text into a floating-point field");
            case Edited e -> e.putText(off, s);
        }
    }

    /** The characters as they are, padded with spaces or cut. */
    void putRaw(CharSequence s) { item.st.fit(off, item.size, s, false); }

    /** A counter (_put_int). GnuCOBOL and IBM do not say, or not alike, what is left of one that is too large. */
    void putInt(long n) {
        if (item instanceof Num f && !f.format.fits(f, Dec.of(n, 0).toScale(f.scale, false))) throw new CobolError("counter over its PICTURE");
        switch (item) {
            case Num x -> x.store(Dec.of(n, 0), false, false, off, true);
            case Edited e -> e.store(Dec.of(n, 0), false, off);
            default -> throw new CobolError("number into a text");
        }
    }

    /** The end of a command, cut to the digits of the field as by MOVE (_put_end). */
    void putEnd(long n) {
        if (item instanceof Num f && f.format != GnuFormats.COMP5 && f.format != GnuFormats.INDEX) f.store(Dec.of(n, 0), false, false, off, true);
        else putInt(n);
    }

    /** The value of a counter (_get_int). */
    int getInt() {
        if (item instanceof Num n) {
            Dec v = n.load(off);
            if (v.isInteger() && (v.ge(1L << 31) || v.le(-(1L << 31)))) throw new CobolError("counter over 2^31");
            return v.toIndex();
        }
        throw new CobolError("number expected");
    }
}
