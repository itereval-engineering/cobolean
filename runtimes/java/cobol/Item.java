package cobol;

/** A data item of the DATA DIVISION: a name, a place in the storage and a PICTURE. */
public abstract sealed class Item permits Group, Num, Text, Edited, Floating {
    final Storage st;
    final Group parent;
    final String name;
    int size, occurs, off;
    long end = -1;                              // end of the memory it may use; -1: LINKAGE item without address
    Item redefines;
    Object value;                               // Dec, String or Fill
    int[] dims = {}, strides = {};

    Item(Storage st, Group parent, String name, int size) {
        this.st = st; this.parent = parent; this.name = name; this.size = size;
        (parent == null ? st.tops : parent.children).add(this);
    }

    final int total() { return size * Math.max(1, occurs); }

    /** The address of one occurrence, checked. */
    final int at(Dec... ix) {
        if (end < 0) throw new CobolError("LINKAGE item without address");
        if (ix.length != dims.length) throw new CobolError("number of subscripts");
        int o = off;
        for (int k = 0; k < ix.length; k++) {
            int i = ix[k].toIndex();
            if (i < 1 || i > dims[k]) throw new CobolError("subscript out of range");
            o += (i - 1) * strides[k];
        }
        return o;
    }

    /** The characters of the item, whatever its PICTURE. */
    public final String text(Dec... ix) { return st.chars(at(ix), size); }

    /** The address of the item, for the statements that write into it. */
    public final Ref ref(Dec... ix) { return new Ref(this, at(ix)); }

    /** MOVE to a group: the characters, without conversion. */
    public final void setRaw(CharSequence v, Dec... ix) { st.fit(at(ix), size, v, false); }

    /** The initial value (values = true), or INITIALIZE. */
    void init(int o, boolean values) {
        if (values && value != null) initial(o);
        else if (values && st.ibm) return;                      // IBM: no VALUE, no initial value
        else if (values || !name.startsWith("filler_")) blank(o);
    }
    /** Stores the VALUE clause. */
    abstract void initial(int o);
    /** Zero or spaces. */
    abstract void blank(int o);
}
