package cobol;

/** PIC X(n) */
public final class Text extends Item {
    boolean right;

    Text(Storage st, Group parent, String name, int size) { super(st, parent, name, size); }

    /** JUSTIFIED RIGHT */
    public Text right() { right = true; return this; }
    public Text occurs(int n) { occurs = n; return this; }
    public Text redefines(Item i) { redefines = i; return this; }
    public Text value(CharSequence v) { value = v; return this; }

    public void set(CharSequence v, Dec... ix) { st.fit(at(ix), size, v, right); }

    @Override void initial(int o) { st.fit(o, size, (CharSequence) value, right); }
    @Override void blank(int o) { st.fit(o, size, "", false); }
}
