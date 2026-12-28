package cobol;

/** An edited PICTURE: ZZ9.99-, $$$,$$9.99, **9... A number goes in, characters come out (text, unedit). */
public final class Edited extends Item {
    final String picture;
    boolean blankWhenZero, comma;

    Edited(Storage st, Group parent, String name, String picture) {
        super(st, parent, name, (int) picture.chars().filter(c -> c != 'V').count());
        this.picture = picture;
    }

    public Edited blankWhenZero() { blankWhenZero = true; return this; }
    /** The program says DECIMAL-POINT IS COMMA. */
    public Edited comma() { comma = true; return this; }
    public Edited occurs(int n) { occurs = n; return this; }
    public Edited redefines(Item i) { redefines = i; return this; }
    public Edited value(CharSequence v) { value = v; return this; }
    public Edited value(long v) { value = Dec.of(v, 0); return this; }
    public Edited value(Dec v) { value = v; return this; }

    public void set(Dec v, Dec... ix) { store(v, false, at(ix)); }
    public void set(long v, Dec... ix) { set(Dec.of(v, 0), ix); }
    public void setRounded(Dec v, Dec... ix) { store(v, true, at(ix)); }
    public void setRounded(long v, Dec... ix) { setRounded(Dec.of(v, 0), ix); }
    public void setChecked(Dec v, Dec... ix) { set(v, ix); }
    public void setChecked(long v, Dec... ix) { set(v, ix); }
    public void setCheckedRounded(Dec v, Dec... ix) { setRounded(v, ix); }
    public void setCheckedRounded(long v, Dec... ix) { setRounded(v, ix); }

    /** There is no size check: the high-order digits are lost. */
    void store(Dec v, boolean rounded, int o) {
        String p = point(picture);
        if (rounded) {
            Dec r = CoboleanNumber.rounded(v, st.ibm ? ibmDecimals(p) : CoboleanText.decimals(p));
            if (st.ibm && r.isZero() && v.sign() < 0 && p.chars().anyMatch(c -> "-+CD".indexOf(c) >= 0)) throw new CobolError("negative number rounded to zero");
            v = r;
        }
        String t = st.ibm ? IbmEdit.edit(p, blankWhenZero, v.coefficient(), v.scale())
            : v instanceof Raw r ? CoboleanText.editSpaces(p, blankWhenZero, r) : CoboleanText.edit(p, blankWhenZero, v);
        t = point(t);
        if (t.length() != size) throw new CobolError("edited size");
        t.getBytes(0, size, st.mem, o);
    }

    private String point(String s) { return point(s, comma); }
    static String point(String s, boolean comma) { return comma ? swap(s) : s; }

    /** For IBM all the digit positions after the point count, also those of a floating string. */
    static int ibmDecimals(String pic) {
        int point = Math.max(pic.indexOf('.'), pic.indexOf('V'));
        return point < 0 ? 0 : (int) pic.chars().skip(point + 1)
            .filter(c -> "9Z*".indexOf(c) >= 0 || "+-$".indexOf(c) >= 0 && pic.indexOf(c) != pic.lastIndexOf(c)).count();
    }

    static String swap(String s) {
        char[] c = s.toCharArray();
        for (int i = 0; i < c.length; i++) c[i] = c[i] == '.' ? ',' : c[i] == ',' ? '.' : c[i];
        return new String(c);
    }

    @Override void initial(int o) {
        if (value instanceof Dec d) store(d, false, o); else st.fit(o, size, (CharSequence) value, false);
    }
    @Override void blank(int o) { store(Dec.of(0, 0), false, o); }
}
