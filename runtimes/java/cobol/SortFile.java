package cobol;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** The records of a SORT or MERGE: released, then sorted, then returned. The sort is stable. */
final class SortFile {
    private final Item record;
    private final List<byte[]> recs = new ArrayList<>();
    private int next = -1;                      // -1 while the records are released

    SortFile(Item record) { this.record = record; }

    static byte[] fit(byte[] b, int size) {
        byte[] r = Arrays.copyOf(b, size);
        if (b.length < size) Arrays.fill(r, b.length, size, (byte) ' ');
        return r;
    }

    void release(byte[] rec) {
        if (next >= 0) throw new CobolError("RELEASE outside SORT");
        recs.add(fit(rec, record.size));
    }

    void sort(Storage st, Sorts.SortKey... keys) {
        sort(st, recs, record.off, keys);
        next = 0;
    }

    /** Sorts, and tells if a record moved. */
    boolean sortChanges(Storage st, Sorts.SortKey... keys) {
        List<byte[]> before = new ArrayList<>(recs);
        sort(st, keys);
        for (int i = 0; i < before.size(); i++) if (!Arrays.equals(before.get(i), recs.get(i))) return true;
        return false;
    }

    byte[] next() {
        if (next < 0) throw new CobolError("RETURN outside SORT");
        return next == recs.size() ? null : recs.get(next++);
    }

    /** The last record, null if there is none. */
    byte[] last() { return recs.isEmpty() ? null : recs.get(recs.size() - 1); }

    List<byte[]> sorted() { return recs.subList(Math.max(next, 0), recs.size()); }

    /** The keys of every record are read first, so invalid digits always stop the program. */
    private static void sort(Storage st, List<byte[]> recs, int base, Sorts.SortKey... keys) {
        record Row(byte[] data, Dec[] numbers) { }
        boolean ebcdic = FileHost.ibm(st);
        List<Row> rows = new ArrayList<>(recs.size());
        for (byte[] r : recs) {
            Dec[] v = new Dec[keys.length];
            for (int k = 0; k < v.length; k++)
                if (keys[k].field().item() instanceof Num n) v[k] = FileHost.number(n, r, keys[k].field().off() - base);
            rows.add(new Row(r, v));
        }
        rows.sort((a, b) -> {
            for (int k = 0; k < keys.length; k++) {
                int c;
                if (a.numbers[k] != null) c = a.numbers[k].compareTo(b.numbers[k]);
                else {
                    int from = keys[k].field().off() - base, to = from + keys[k].field().size();
                    c = !ebcdic && to <= a.data.length && to <= b.data.length ? Arrays.compareUnsigned(a.data, from, to, b.data, from, to)
                        : Arrays.compareUnsigned(text(a.data, from, to, ebcdic), text(b.data, from, to, ebcdic));
                }
                if (c != 0) return keys[k].descending() ? -c : c;
            }
            return 0;
        });
        for (int i = 0; i < rows.size(); i++) recs.set(i, rows.get(i).data);
    }

    private static byte[] text(byte[] data, int from, int to, boolean ebcdic) {
        byte[] b = Arrays.copyOfRange(data, from, to);
        return ebcdic ? FileHost.toEbcdic(b) : b;
    }

    /** SORT of a table of n elements; `first`: its first element. */
    static void sortTable(Ref first, int n, Sorts.SortKey... keys) {
        Storage st = first.item().st;
        int z = first.item().size, a = first.off();
        List<byte[]> rows = new ArrayList<>(n);
        for (int i = 0; i < n; i++) rows.add(Arrays.copyOfRange(st.mem, a + i * z, a + i * z + z));
        sort(st, rows, a, keys);
        for (int i = 0; i < n; i++) System.arraycopy(rows.get(i), 0, st.mem, a + i * z, z);
    }
}
