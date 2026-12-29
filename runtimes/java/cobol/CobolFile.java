package cobol;

import java.io.IOException;
import java.nio.file.AccessDeniedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * A file of the FILE SECTION: its SELECT and FD clauses, then its state during the run.
 *
 * <p>Same behaviour as cobolrt.py, itself the twin of Cobol/Runtime.lean, which decides in case of doubt. What the
 * model does not describe throws {@link CobolError} (exit code 77).
 */
public final class CobolFile {
    enum Org { LINE, SEQUENTIAL, INDEXED, RELATIVE }
    enum Access { SEQUENTIAL, RANDOM, DYNAMIC }
    enum Mode { INPUT, OUTPUT, EXTEND, IO, LOCKED }

    /** The class of errors that a statement handles: none, AT END, INVALID KEY, or all of them. */
    enum Handled {
        NONE, END, KEY, ALL;
        boolean covers(char c) { return this == ALL || this == END && c == '1' || this == KEY && c == '2'; }
    }

    static final String STDIN = "<stdin>", STDOUT = "<stdout>";

    // -- description
    final Storage st;
    final String name, assign;
    final Item record;
    Org org = Org.SEQUENTIAL;
    private Access access = Access.SEQUENTIAL;
    private Item key, status, assignTo;
    private final List<Item> alternates = new ArrayList<>();
    private final List<Boolean> duplicates = new ArrayList<>();
    private int varying;                        // smallest record size, 0 if all records have the same
    private Item depending;
    private boolean optional, declared;

    // -- state
    Mode mode, opened;                          // null: closed; mode of the last OPEN, successful or not
    String code = "00";
    boolean eof, bof;
    int first;                                  // 2: just opened, 1: positioned by START, 0: something was read
    byte[] lastKey;                             // last record key written
    private boolean lost;                       // a START or READ KEY has failed since the last known position
    private boolean done, absent, newline;      // newline: WRITE ADVANCING left an unfinished line
    private int length;                         // of the last record read
    private Path place;                         // name of the last file opened, normalized
    private Object identity;                    // of the file on disk, while it is open
    private DiskFile disk;
    private IndexedFile index;
    private SortFile sort;

    CobolFile(Storage st, String name, String assign, Item record) {
        this.st = st; this.name = name; this.assign = assign; this.record = record;
        st.files.add(this);
    }

    public CobolFile line() { org = Org.LINE; return this; }
    public CobolFile indexed() { org = Org.INDEXED; return this; }
    /** ORGANIZATION RELATIVE is not modelled: OPEN stops the program. */
    public CobolFile relative() { org = Org.RELATIVE; return this; }
    public CobolFile random() { access = Access.RANDOM; return this; }
    public CobolFile dynamic() { access = Access.DYNAMIC; return this; }
    /** RECORD KEY */
    public CobolFile key(Item k) { key = k; return this; }
    /** ALTERNATE RECORD KEY. The k-th one that is declared is the key number k; RECORD KEY is the key 0. */
    public CobolFile alternateKey(Item k) { alternates.add(k); duplicates.add(false); return this; }
    /** ALTERNATE RECORD KEY WITH DUPLICATES */
    public CobolFile alternateKeyWithDuplicates(Item k) { alternates.add(k); duplicates.add(true); return this; }
    /** Records of several sizes, the smallest being `min`. */
    public CobolFile varying(int min) { varying = min; return this; }
    /** RECORD VARYING DEPENDING ON */
    public CobolFile depending(Item size) { depending = size; return this; }
    /** FILE STATUS */
    public CobolFile status(Item s) { status = s; return this; }
    /** ASSIGN TO a field that holds the file name. */
    public CobolFile assignTo(Item i) { assignTo = i; return this; }
    public CobolFile optional() { optional = true; return this; }
    /** A USE procedure handles the errors of this file. */
    public CobolFile declared() { declared = true; return this; }

    String code() { return code; }
    boolean sequential() { return access == Access.SEQUENTIAL; }
    /** The status when the system refuses the access. */
    private String denied() { return org == Org.INDEXED ? "30" : "37"; }

    private boolean special() { return assign.startsWith("<"); }
    boolean isOpen() { return mode != null && mode != Mode.LOCKED; }
    boolean isOpenAt(Path path) { return isOpen() && path.normalize().equals(place); }

    // -- FILE STATUS

    /** Records the status; true if the statement succeeded. */
    private boolean end(String c, Handled h) {
        code = c;
        if (status != null) FileHost.putStatus(status, c);
        else if (c.charAt(0) != '0' && !h.covers(c.charAt(0)) && !declared) {
            // IBM does not always stop there
            if (FileHost.ibm(st) && org == Org.INDEXED && (!isOpen() || c.equals("41"))) throw new CobolError("error on a closed VSAM file");
            throw FileHost.fatal(c);
        }
        return c.charAt(0) == '0';
    }

    /** No USE procedure for this error: it stops the program, unless the file has a FILE STATUS. */
    void fileError() { if (status == null && code.charAt(0) != '0') throw FileHost.fatal(code); }

    // -- OPEN

    /** The file that the program names. A name that ends with `/` and the devices are outside the model. */
    static String path(String s) {
        String p = CoboleanNumber.path(s);
        if (p.endsWith("/") || p.startsWith("/dev/")) throw new CobolError("file name mapping");
        return p;
    }

    void open(Mode m, boolean check) {
        Handled h = check ? Handled.NONE : Handled.ALL;
        if (mode != null) { end(mode == Mode.LOCKED ? "38" : "41", h); return; }
        if (org == Org.RELATIVE) throw new CobolError("ORGANIZATION RELATIVE");
        if (org != Org.INDEXED && !sequential()) throw new CobolError("ACCESS MODE of a sequential file");
        eof = bof = done = absent = newline = lost = false;
        first = 2; lastKey = null; opened = m;
        if (special()) {
            boolean fine = m == Mode.INPUT && assign.equals(STDIN) || m == Mode.OUTPUT && assign.equals(STDOUT);
            if (fine && org != Org.LINE) throw new CobolError("standard input or output that is not LINE SEQUENTIAL");
            if (fine) mode = m;
            end(fine ? "00" : "30", h);
            return;
        }
        String s = assign;
        if (assignTo != null) {
            s = assignTo.text();
            int n = s.length();
            while (n > 0 && (s.charAt(n - 1) == ' ' || s.charAt(n - 1) == '\0')) n--;
            s = s.substring(0, n);
        }
        if (s.isEmpty()) { end("31", h); return; }
        Path p = Path.of(path(s));
        place = p.normalize();
        if (Files.isDirectory(p)) throw new CobolError("open a directory");
        for (Path a = p.getParent(); a != null && m != Mode.OUTPUT; a = a.getParent())
            if (Files.exists(a) && !Files.isDirectory(a)) throw new CobolError("path through a file");
        boolean exists = Files.exists(p);
        if (!exists && m != Mode.OUTPUT && !optional) { end("35", h); return; }
        if (!exists && m == Mode.INPUT) { mode = m; absent = true; end("05", h); return; }
        if (m == Mode.IO && org == Org.LINE) { end("37", h); return; }
        Path dir = p.getParent();
        if (!exists && dir != null && !Files.isDirectory(dir)) {
            if (m == Mode.IO && (org != Org.INDEXED || FileHost.ibm(st))) throw new CobolError("OPEN I-O of an optional file in a missing directory");
            end("30", h);
            return;
        }
        String c = exists || m == Mode.OUTPUT && (!optional || org != Org.LINE || FileHost.ibm(st)) ? "00" : "05";
        try {
            if (exists && !(m == Mode.INPUT ? Files.isReadable(p) : Files.isWritable(p) && (m == Mode.OUTPUT || Files.isReadable(p)))) {
                end(denied(), h);
                return;
            }
            if (!exists) Files.createFile(p);
            claim(p, m);
            if (org == Org.INDEXED && m == Mode.OUTPUT)  // it stops rather than destroy a file of another kind
                new IndexedFile(p, record.size, keys(), FileHost.ibm(st), true, true);
            if (org == Org.INDEXED) index = new IndexedFile(p, record.size, keys(), FileHost.ibm(st), m != Mode.OUTPUT, m == Mode.INPUT);
            else disk = m == Mode.INPUT || m == Mode.IO ? DiskFile.reader(p.toString(), m == Mode.IO) : DiskFile.writer(p.toString(), m == Mode.EXTEND);
        } catch (AccessDeniedException e) {
            identity = null;
            end(denied(), h);
            return;
        } catch (IOException e) {
            identity = null;
            throw new CobolError("cannot open");
        }
        mode = m;
        end(c, h);
    }

    /** Two open files on the same data, one of them being written: not modelled. */
    private void claim(Path p, Mode m) throws IOException {
        Object id = Files.readAttributes(p, java.nio.file.attribute.BasicFileAttributes.class).fileKey();
        if (id == null) id = p.toRealPath();
        for (CobolFile f : st.files)
            if (f != this && f.isOpen() && id.equals(f.identity) && (m != Mode.INPUT || f.mode != Mode.INPUT))
                throw new CobolError("file opened twice");
        identity = id;
    }

    private IndexedFile.Key[] keys() {
        if (key == null) throw new CobolError("indexed file without RECORD KEY");
        IndexedFile.Key[] k = new IndexedFile.Key[alternates.size() + 1];
        k[0] = new IndexedFile.Key(key.off - record.off, key.size, false);
        for (int i = 1; i < k.length; i++) {
            Item a = alternates.get(i - 1);
            k[i] = new IndexedFile.Key(a.off - record.off, a.size, duplicates.get(i - 1));
        }
        return k;
    }

    // -- CLOSE

    /** Writes what is waiting and closes, without FILE STATUS: end of the run, or CLOSE. */
    void finish() {
        if (!isOpen()) return;
        try {
            if (index != null && mode != Mode.INPUT) index.save();
            if (disk != null) {
                if (newline) disk.write(new byte[] {'\n'});
                disk.close();
            }
        } catch (IOException e) { throw new CobolError("cannot close"); }
        finally { disk = null; index = null; identity = null; mode = null; }
    }

    /** The run stops outside the model: what was written in sequence stays, an indexed file is not saved. */
    void abandon() {
        try { if (disk != null) disk.close(); }
        catch (IOException e) { mode = null; }          // the run already fails
        finally { disk = null; index = null; identity = null; mode = null; }
    }

    void closeNoRewind(boolean check) {
        if (org == Org.INDEXED && FileHost.ibm(st)) throw new CobolError("CLOSE WITH NO REWIND of an indexed file");
        close(check, org == Org.INDEXED ? "00" : "07", false, false);
    }

    void close(boolean check, String c, boolean lock, boolean stays) {
        done = false;
        if (mode == Mode.LOCKED) throw new CobolError("CLOSE of a locked file");
        if (mode == null) { end("42", check ? Handled.NONE : Handled.ALL); return; }
        boolean plain = !special() && !absent;
        if (!stays || !plain) {
            finish();
            if (lock && !special()) mode = Mode.LOCKED;
        }
        end(plain ? c : "00", Handled.NONE);
    }

    // -- READ and START

    private byte[] area() { return java.util.Arrays.copyOfRange(st.mem, record.off, record.off + record.size); }

    /** A record is in the area: `n` is its length. */
    private void received(byte[] r, int n) {
        System.arraycopy(r, 0, st.mem, record.off, r.length);
        first = 0; done = true; eof = bof = lost = false; length = n;
    }

    /** READ NEXT, or PREVIOUS if `back`. */
    boolean read(boolean back, Handled h) {
        done = false;
        if (mode != Mode.INPUT && mode != Mode.IO) return end("47", h);
        if (absent) {
            boolean again = first == 0;
            first = 0;
            return end(again ? "46" : "10", h);
        }
        if (back ? bof : eof) return end("46", h);
        if (org == Org.INDEXED) {
            // the position is then not the one of GnuCOBOL
            if (lost) throw new CobolError("READ NEXT after a START or a READ that did not find its key");
            if (first == 2 && index.changed() && (back || bof)) throw new CobolError("READ PREVIOUS and an update just after OPEN");
            byte[] r = index.next(this, back);
            if (r != null) { received(r, r.length); return end("00", h); }
        } else {
            if (back) throw new CobolError("READ PREVIOUS of a sequential file");
            try { if (org == Org.LINE ? nextLine() : nextRecord()) return end(cut ? "04" : "00", h); }
            catch (IOException e) { throw new CobolError("cannot read"); }
        }
        if (back) bof = true; else eof = true;
        return end("10", h);
    }

    /** The end of the file cuts the last record: the end of the record area keeps what it had. */
    private boolean cut;

    private boolean nextLine() throws IOException {
        byte[] b = assign.equals(STDIN) ? FileHost.inputLine() : disk.readLine();
        if (b == null) return false;
        byte[] r = new byte[record.size];
        int n = 0;
        for (int i = 0; i < b.length && n < r.length; i++) if (b[i] != '\r') r[n++] = b[i];
        java.util.Arrays.fill(r, n, r.length, (byte) ' ');
        received(r, n);
        if (depending != null) FileHost.putNumber(depending, n);
        return true;
    }

    private boolean nextRecord() throws IOException {
        int n = record.size;
        if (varying != 0) {
            byte[] d = disk.read(4);
            if (d.length == 0) return false;
            if (d.length < 4) throw new CobolError("short record");
            n = (d[0] & 255) << 8 | d[1] & 255;
            n -= descriptor();
            if (n < 0) throw new CobolError("record descriptor");
            if (n > record.size) throw new CobolError("record longer than its description");
        }
        byte[] r = disk.read(n);
        if (r.length == 0 && varying == 0) return false;
        cut = r.length < n;
        if (cut && (varying != 0 || FileHost.ibm(st))) throw new CobolError("short record");
        received(FileHost.ibm(st) ? FileHost.ofEbcdic(r) : r, n);
        done = !cut;
        if (depending != null) FileHost.putNumber(depending, n);
        return true;
    }

    /** The length before a record of variable size counts its own 4 bytes on IBM. */
    private int descriptor() { return FileHost.ibm(st) ? 4 : 0; }

    private void needIndex() { if (org != Org.INDEXED) throw new CobolError("statement for an indexed file"); }

    /** READ ... KEY IS the k-th key (0: RECORD KEY). */
    boolean readKey(int k, Handled h) {
        needIndex();
        done = false;
        if (mode != Mode.INPUT && mode != Mode.IO) return end("47", h);
        if (absent) {
            boolean again = first == 0;
            first = 0;
            return end(again ? "23" : "10", h);
        }
        if (k == index.keyCount()) return end("23", h);  // KEY IS a field that is not a key
        byte[] r = index.find(area(), "eq", k, index.keySize(k));
        if (r == null) { lost = true; return end("23", h); }
        received(r, length);
        return end("00", h);
    }

    boolean start(String op, int k, int size, Handled h) {
        needIndex();
        done = false; first = 0;
        if (mode != Mode.INPUT && mode != Mode.IO || access == Access.RANDOM) return end("47", h);
        if (absent) return end("23", h);
        boolean found = index.find(area(), op, k, size) != null;
        lost = !found; eof = lost && (eof || FileHost.ibm(st)); bof = false; first = 1;
        return end(found ? "00" : "23", h);
    }

    // -- WRITE, REWRITE and DELETE

    private boolean writable() { return mode == Mode.OUTPUT || mode == (sequential() ? Mode.EXTEND : Mode.IO); }

    /** WRITE ... ADVANCING: does the line remain unfinished? */
    void unfinished(boolean b) { if (writable()) newline = b; }

    boolean write(String rec, byte[] before, byte[] after, Handled h) {
        done = false;
        if (!writable()) return end("48", h);
        byte[] b = FileHost.bytes(rec);
        if (depending != null) {
            long n = FileHost.number(depending);
            if (n < 0) throw new CobolError("negative record size");
            if (org != Org.LINE && n < varying) return end("44", h);
            if (n < b.length) b = java.util.Arrays.copyOf(b, (int) n);
        }
        if (org == Org.INDEXED) return end(index.write(this, b), h);
        // a printed line stays readable
        if (FileHost.ibm(st) && org == Org.SEQUENTIAL && before.length + after.length == 0) b = FileHost.toEbcdic(b);
        try {
            put(before);
            if (org == Org.LINE) {
                b = java.util.Arrays.copyOf(b, withoutSpaces(b));
            } else if (varying != 0) {
                int n = b.length + descriptor();
                if (n > 0xffff) throw new CobolError("record too long");
                put(new byte[] {(byte) (n >> 8), (byte) n, 0, 0});
            }
            put(b);
            put(after);
        } catch (IOException e) { throw new CobolError("cannot write"); }
        return end("00", h);
    }

    private static final byte[] SPACES = " ".repeat(256).getBytes(java.nio.charset.StandardCharsets.ISO_8859_1);

    /** The length without the spaces at the end: by blocks first, since a line is often much shorter than its record. */
    private static int withoutSpaces(byte[] b) {
        int n = b.length;
        for (int z = SPACES.length; z > 0; z /= 4)
            while (n >= z && java.util.Arrays.equals(b, n - z, n, SPACES, 0, z)) n -= z;
        return n;
    }

    private void put(byte[] b) throws IOException {
        if (b.length == 0) return;
        if (assign.equals(STDOUT)) FileHost.print(b); else disk.write(b);
    }

    boolean rewrite(String rec, Handled h) {
        boolean read = done;
        done = false;
        if (mode != Mode.IO) return end("49", h);
        if (sequential() && !read) return end("43", h);
        byte[] b = FileHost.bytes(rec);
        if (org == Org.INDEXED) return end(index.rewrite(this, b), h);
        if (length != b.length || depending != null && FileHost.number(depending) != b.length) return end("44", h);
        try { disk.rewrite(FileHost.ibm(st) ? FileHost.toEbcdic(b) : b); }
        catch (IOException e) { throw new CobolError("cannot write"); }
        return end("00", h);
    }

    boolean delete(Handled h) {
        needIndex();
        boolean read = done;
        done = false;
        if (mode != Mode.IO) return end("49", h);
        if (sequential() && !read) return end("43", h);
        return end(index.delete(this, area()), h);
    }

    // -- SORT and MERGE

    /** Between sortBegin and sortEnd. */
    boolean sorting() { return sort != null; }

    void sortBegin() { sort = new SortFile(record); eof = false; }

    private SortFile sort() {
        if (sort == null) throw new CobolError("statement outside SORT");
        return sort;
    }

    void release(byte[] rec) { sort().release(rec); }

    void sort(Sorts.SortKey... keys) { sort().sort(st, keys); }

    void sortOrdered(Sorts.SortKey... keys) {
        if (sort().sortChanges(st, keys)) throw new CobolError("MERGE of a file whose records are not in order");
    }

    boolean returnRecord() {
        if (eof) throw new CobolError("RETURN outside SORT");
        byte[] r = sort().next();
        eof = r == null;
        code = eof ? "10" : "00";
        if (r != null) System.arraycopy(r, 0, st.mem, record.off, r.length);
        return r != null;
    }

    private void openForSort(Mode m) {
        open(m, false);
        if (FileHost.ibm(st) && code.charAt(0) != '0') throw new CobolError("SORT with a file that cannot be opened");
    }

    /** What restores FILE STATUS: GnuCOBOL leaves that of the USING and GIVING files as it was. */
    private Runnable keepStatus() {
        if (status == null || FileHost.ibm(st)) return () -> { };
        byte[] old = java.util.Arrays.copyOfRange(st.mem, status.off, status.off + status.size);
        return () -> System.arraycopy(old, 0, st.mem, status.off, old.length);
    }

    /** GnuCOBOL leaves the last record in the area of the files and of the sort. */
    private void leaveInArea(byte[] rec) {
        if (rec != null && !FileHost.ibm(st)) System.arraycopy(SortFile.fit(rec, record.size), 0, st.mem, record.off, record.size);
    }

    /** USING: the errors of the files are ignored. */
    void sortUsing(CobolFile... files) {
        for (CobolFile g : files) {
            Runnable restore = g.keepStatus();
            g.openForSort(Mode.INPUT);
            while (g.read(false, Handled.ALL)) {
                release(g.area());
                leaveInArea(sort().last());
            }
            g.close(false, "00", false, false);
            restore.run();
        }
    }

    /** GIVING: each file receives all the records. */
    void sortGiving(CobolFile... files) {
        Set<Object> written = new HashSet<>();
        byte[] last = sort().last();
        for (CobolFile g : files) {
            if (g.newline && g.mode != null) throw new CobolError("SORT GIVING to an open file after WRITE ADVANCING");
            Runnable restore = g.keepStatus();
            g.openForSort(Mode.OUTPUT);
            if (g.mode != null && (!written.add(g.place) || g.identity != null && !written.add(g.identity))) throw new CobolError("SORT GIVING twice to the same path");
            byte[] after = g.org == Org.LINE ? new byte[] {'\n'} : new byte[0];
            for (byte[] r : sort().sorted()) g.write(FileHost.text(SortFile.fit(r, g.record.size)), new byte[0], after, Handled.ALL);
            g.close(false, "00", false, false);
            restore.run();
            g.leaveInArea(last);
        }
        leaveInArea(last);
        sortEnd();
    }

    void sortEnd() { sort = null; }
}
