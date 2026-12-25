package cobol;

/** How a number is kept in the storage: one object per USAGE. GnuFormats has those of GnuCOBOL, IbmFormats those of IBM. */
interface NumFormat {
    /** Bytes of a field of that many digits. */
    int size(int digits);

    /** The value of the field at address o. CobolError if the bytes are not a number of this format. */
    Dec load(byte[] m, int o, Num f);

    /** Stores n, already at the scale of the field; the digits that do not fit are dropped. */
    void store(byte[] m, int o, Num f, Dec n);

    /** ON SIZE ERROR: does n, at the scale of the field, fit? */
    default boolean fits(Num f, Dec n) { return n.digitsAtMost(f.digits); }

    /** Digits kept as characters (disp, lead, sepT, sepL and their IBM forms). */
    default boolean zoned() { return false; }

    /** Binary: no "negative zero" (comp, comp5, index and their IBM forms). */
    default boolean binary() { return false; }

    /** Binary whose capacity is that of its bytes, not of its PICTURE (comp5, index). */
    default boolean wholeBytes() { return false; }

    /** A size that the model does not know: the program stops when it uses the field. */
    static NumFormat outside(NumFormat f, String field) {
        return new NumFormat() {
            private CobolError why() { return new CobolError("PICTURE outside the model: " + field); }
            @Override public int size(int digits) { return f.size(digits); }
            @Override public Dec load(byte[] m, int o, Num k) { throw why(); }
            @Override public void store(byte[] m, int o, Num k, Dec n) { throw why(); }
        };
    }
}
