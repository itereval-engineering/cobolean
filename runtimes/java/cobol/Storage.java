package cobol;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** WORKING-STORAGE: one block of bytes, that the items read and write through their PICTURE. */
public final class Storage {
    byte[] mem = {};
    List<Item> tops = new ArrayList<>();
    private final List<Item> working = tops;
    private final List<Item> linkage = new ArrayList<>();
    final List<CobolFile> files = new ArrayList<>();

    boolean ibm, comma;

    /** The program follows IBM Enterprise COBOL: EBCDIC order and files, IBM's formats, no initial value without VALUE. */
    public Storage ibm() { ibm = true; return this; }
    /** DECIMAL-POINT IS COMMA */
    public Storage decimalComma() { comma = true; return this; }

    public Group group(String name) { tops = working; return new Group(this, null, name); }
    public Num num(String name, int digits) { return num(name, digits, 0); }
    public Num num(String name, int digits, int scale) { tops = working; return new Num(this, null, name, digits, scale); }
    public Floating floating(String name) { tops = working; return new Floating(this, null, name); }
    public Text text(String name, int size) { tops = working; return new Text(this, null, name, size); }
    public Edited edited(String name, String picture) { tops = working; return new Edited(this, null, name, picture); }

    // The items of the LINKAGE SECTION have no address until `bind`.
    public Group linkageGroup(String name) { tops = linkage; return new Group(this, null, name); }
    public Num linkageNum(String name, int digits) { return linkageNum(name, digits, 0); }
    public Num linkageNum(String name, int digits, int scale) { tops = linkage; return new Num(this, null, name, digits, scale); }
    public Floating linkageFloating(String name) { tops = linkage; return new Floating(this, null, name); }
    public Text linkageText(String name, int size) { tops = linkage; return new Text(this, null, name, size); }
    public Edited linkageEdited(String name, String picture) { tops = linkage; return new Edited(this, null, name, picture); }

    public CobolFile file(String name, String assign, Item record) { return new CobolFile(this, name, assign, record); }

    /** RETURN-CODE, if the program uses it. */
    Item returnCode() { return working.stream().filter(i -> i.name.equals("return_code")).findFirst().orElse(null); }

    void ready() {
        int n = 0;
        for (Item i : working) {
            int at = i.redefines != null ? i.redefines.off : n;
            int size = lay(i, at, new int[0], new int[0]);
            if (i.redefines == null) n += size;
        }
        mem = new byte[n];
        for (Item i : working) mark(i, i.off + i.total());
        for (Item i : linkage) lay(i, 0, new int[0], new int[0]);
        for (Item i : working)
            if (i.redefines == null && files.stream().noneMatch(f -> f.record == i)) i.init(i.off, true);
    }

    private static int measure(Item i) {
        if (i instanceof Group g) {
            g.size = 0;
            for (Item c : g.children) { measure(c); if (c.redefines == null) g.size += c.total(); }
        }
        else if (i instanceof Num n) n.size = n.format.size(n.digits);
        return i.total();
    }

    private static int lay(Item i, int off, int[] dims, int[] strides) {
        measure(i);
        i.off = off;
        if (i.occurs > 0) {
            dims = Arrays.copyOf(dims, dims.length + 1); dims[dims.length - 1] = i.occurs;
            strides = Arrays.copyOf(strides, strides.length + 1); strides[strides.length - 1] = i.size;
        }
        i.dims = dims; i.strides = strides;
        if (i instanceof Group g) {
            int o = off;
            for (Item c : g.children)
                if (c.redefines != null) lay(c, c.redefines.off, dims, strides);
                else o += lay(c, o, dims, strides);
        }
        return i.total();
    }

    private static void mark(Item i, long end) {
        i.end = end;
        if (i instanceof Group g) for (Item c : g.children) mark(c, end);
    }

    static void move(Item i, int by, long end) {
        i.off += by; i.end = end;
        if (i instanceof Group g) for (Item c : g.children) move(c, by, end);
    }

    void bind(Item link, Ref to) {
        if ((long) to.off() + link.total() > to.item().end) throw new CobolError("LINKAGE item larger than the argument");
        move(link, to.off() - link.off, to.item().end);
    }

    String chars(int off, int n) { return new String(mem, off, n, StandardCharsets.ISO_8859_1); }

    /** MOVE to a text field: cut, or padded with spaces; a figurative constant fills the field. */
    void fit(int off, int size, CharSequence w, boolean right) {
        if (w instanceof Fill f) {
            String p = f.pattern();
            if (p.length() == 1) Arrays.fill(mem, off, off + size, (byte) p.charAt(0));
            else for (int i = 0; i < size; i++) mem[off + i] = (byte) p.charAt(i % p.length());
            return;
        }
        String v = w.toString();
        int n = Math.min(size, v.length());
        if (right && v.length() < size) { Arrays.fill(mem, off, off + size - n, (byte) ' '); off += size - n; size = n; }
        else if (right) v = v.substring(v.length() - size);
        v.getBytes(0, n, mem, off);
        if (n < size) Arrays.fill(mem, off + n, off + size, (byte) ' ');
    }
}
