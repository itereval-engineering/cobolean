package cobol;

import java.util.ArrayList;
import java.util.List;

/** A group: its characters are those of its children. */
public final class Group extends Item {
    final List<Item> children = new ArrayList<>();

    Group(Storage st, Group parent, String name) { super(st, parent, name, 0); }

    public Group group(String name) { return new Group(st, this, name); }
    public Num num(String name, int digits) { return new Num(st, this, name, digits, 0); }
    public Num num(String name, int digits, int scale) { return new Num(st, this, name, digits, scale); }
    public Floating floating(String name) { return new Floating(st, this, name); }
    public Text text(String name, int size) { return new Text(st, this, name, size); }
    public Edited edited(String name, String picture) { return new Edited(st, this, name, picture); }

    public Group occurs(int n) { occurs = n; return this; }
    public Group redefines(Item i) { redefines = i; return this; }
    public Group value(CharSequence v) { value = v; return this; }

    @Override void init(int o, boolean values) {
        if (values && value != null) { initial(o); return; }
        for (Item c : children) {
            if (c.redefines != null) continue;
            for (int k = 0; k < Math.max(1, c.occurs); k++) { c.init(o, values); o += c.size; }
        }
    }
    @Override void initial(int o) { st.fit(o, size, (CharSequence) value, false); }
    @Override void blank(int o) { throw new AssertionError(); }
}
