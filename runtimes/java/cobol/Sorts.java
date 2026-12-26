package cobol;

/** SORT, MERGE, RELEASE and RETURN. The sorts are stable. */
public final class Sorts {
    private Sorts() { }

    /** ASCENDING or DESCENDING KEY; for a table, the field of its first element. */
    public record SortKey(boolean descending, Ref field) { }
    public static SortKey ascending(Ref field) { return new SortKey(false, field); }
    public static SortKey descending(Ref field) { return new SortKey(true, field); }

    public static void sortBegin(CobolFile f) { f.sortBegin(); }
    public static void release(CobolFile f, CharSequence rec) { f.release(FileHost.bytes(rec.toString())); }
    public static void sortFile(CobolFile f, SortKey... keys) { f.sort(keys); }
    /** IBM: MERGE needs files whose records are already in order. The same as `sortFile`, which must change nothing. */
    public static void sortOrdered(CobolFile f, SortKey... keys) { f.sortOrdered(keys); }
    /** The next record in order; false at the end. */
    public static boolean returnRecord(CobolFile f) { return f.returnRecord(); }
    public static void sortUsing(CobolFile f, CobolFile... from) { f.sortUsing(from); }
    public static void sortGiving(CobolFile f, CobolFile... to) { f.sortGiving(to); }
    public static void sortEnd(CobolFile f) { f.sortEnd(); }
    /** SORT of a table of n elements; `first`: its first element. */
    public static void sortTable(Ref first, int n, SortKey... keys) { SortFile.sortTable(first, n, keys); }
    public static void sortTable(Ref first, Dec n, SortKey... keys) { sortTable(first, n.toIndex(), keys); }
}
