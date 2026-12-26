package cobol;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * An indexed file, in memory while it is open: one sorted map per key.
 *
 * <p>On disk, the same bytes as cobolrt.py: the records in the order of their key. If there are alternate
 * keys and at least one record, the ranks of arrival, which order equal keys, come after the last record: 4
 * big-endian bytes per record and key, then the number of alternate keys (4 bytes) and COBOLEAN. A file
 * without that mark is ranked in the order of its record key. On IBM the records are in EBCDIC.
 */
final class IndexedFile {
    private static final byte[] MARK = "COBOLEAN".getBytes(StandardCharsets.US_ASCII);
    private static final byte[] NONE = {};
    private static final long MAX_RANK = 0xffffffffL;

    /** A key: its place in the record. */
    record Key(int off, int size, boolean duplicates) { }

    /** Place of a record in the order of one key. */
    private record Entry(byte[] key, long rank, byte[] primary) implements Comparable<Entry> {
        @Override public int compareTo(Entry o) {
            int c = Arrays.compareUnsigned(key, o.key);
            if (c == 0) c = Long.compare(rank, o.rank);
            return c != 0 ? c : Arrays.compareUnsigned(primary, o.primary);
        }
    }

    private record Rec(byte[] data, long[] ranks) { }

    private final Path path;
    private final int size;
    private final Key[] keys;
    private final boolean ebcdic;
    private final List<TreeMap<Entry, Rec>> order = new ArrayList<>();
    private long count;                         // last rank given
    private int current;                        // key of reference
    private Entry last;                         // last record read
    private boolean overtaken;                  // the last record read is gone, and a new one has its key
    private boolean changed;                    // differs from the file on disk

    /** `load`: the file exists and keeps its records. `reading`: it is only read. */
    IndexedFile(Path path, int size, Key[] keys, boolean ebcdic, boolean load, boolean reading) throws IOException {
        this.path = path; this.size = size; this.keys = keys; this.ebcdic = ebcdic;
        for (int k = 0; k < keys.length; k++) order.add(new TreeMap<>());
        if (load) decode(Files.readAllBytes(path), reading); else changed = true;
        last = order.get(0).isEmpty() ? new Entry(NONE, 0, NONE) : order.get(0).firstKey();
    }

    private static long number(byte[] b, int o) {
        return (b[o] & 255L) << 24 | (b[o + 1] & 255) << 16 | (b[o + 2] & 255) << 8 | b[o + 3] & 255;
    }

    private void decode(byte[] b, boolean reading) {
        int alts = keys.length - 1, len = b.length;
        long n = len >= 12 && Arrays.equals(b, len - 8, len, MARK, 0, 8) ? number(b, len - 12) : 0;
        boolean ranked = n > 0;                 // no file is written with that mark and no rank: it can only be data
        if (ranked) len -= 12;
        if (len % (size + 4 * n) != 0) throw new CobolError("not an indexed file of cobolrt");
        if (ranked && n != alts && (alts != 0 || !reading)) throw new CobolError("indexed file with other alternate keys");
        int total = (int) (len / (size + 4 * n));
        byte[] before = null;
        for (int i = 0; i < total; i++) {
            byte[] r = Arrays.copyOfRange(b, i * size, i * size + size);
            if (ebcdic) r = FileHost.ofEbcdic(r);
            byte[] p = key(r, 0);
            // the model describes files in the order of their key: others would be read in some other order
            if (before != null && Arrays.compareUnsigned(before, p) >= 0) throw new CobolError("indexed file out of order");
            before = p;
            long[] ranks = new long[keys.length];
            for (int k = 1; k <= alts; k++)
                ranks[k] = ranked ? number(b, total * size + (int) (4 * n) * i + 4 * (k - 1)) : i + 1;
            add(r, ranks);
        }
    }

    /** Writes the file, unless nothing changed. */
    void save() throws IOException {
        if (!changed) return;
        int alts = keys.length - 1, n = order.get(0).size();
        long bytes = (long) n * (size + 4L * alts) + 12;
        if (bytes > Integer.MAX_VALUE - 16) throw new CobolError("indexed file too large");
        ByteArrayOutputStream o = new ByteArrayOutputStream((int) bytes);
        for (Rec r : order.get(0).values()) o.write(ebcdic ? FileHost.toEbcdic(r.data) : r.data, 0, size);
        if (n > 0 && alts > 0) {
            for (Rec r : order.get(0).values()) for (int k = 1; k <= alts; k++) number(o, r.ranks[k]);
            number(o, alts);
            o.write(MARK, 0, 8);
        }
        try (var f = Files.newOutputStream(path)) { o.writeTo(f); }
    }

    private static void number(ByteArrayOutputStream o, long n) {
        for (int s = 24; s >= 0; s -= 8) o.write((int) (n >> s));
    }

    private byte[] key(byte[] r, int k) {
        byte[] b = Arrays.copyOfRange(r, keys[k].off, keys[k].off + keys[k].size);
        return ebcdic ? FileHost.toEbcdic(b) : b;
    }

    private Entry entry(Rec r, int k) { return new Entry(key(r.data, k), r.ranks[k], key(r.data, 0)); }

    /** Just before the entries whose key starts with v. */
    private static Entry before(byte[] v) { return new Entry(v, -1, NONE); }

    private void add(byte[] data, long[] ranks) {
        Rec r = new Rec(data, ranks);
        for (int k = 0; k < keys.length; k++) {
            order.get(k).put(entry(r, k), r);
            count = Math.max(count, ranks[k]);
        }
    }

    private Rec drop(byte[] primary) {
        Rec r = order.get(0).get(new Entry(primary, 0, primary));
        for (int k = 0; k < keys.length; k++) order.get(k).remove(entry(r, k));
        return r;
    }

    private boolean has(byte[] primary) { return order.get(0).containsKey(new Entry(primary, 0, primary)); }

    private void checkSize(byte[] rec) {
        if (rec.length != size) throw new CobolError("indexed file with records of several sizes");
    }

    /** READ NEXT, or PREVIOUS if `back`: the record, or null at the end. */
    byte[] next(CobolFile f, boolean back) {
        TreeMap<Entry, Rec> x = order.get(current);
        if (overtaken) throw new CobolError("READ NEXT after another record took the key");
        if (f.first == 2 && back || x.isEmpty()) return null;
        if (current > 0 && !keys[current].duplicates && !x.containsKey(last)) {
            Entry same = x.ceilingKey(before(last.key));
            if (same != null && Arrays.equals(same.key, last.key)) throw new CobolError("READ NEXT after another record took the key");
        }
        Map.Entry<Entry, Rec> e;
        if (back) e = f.eof ? x.lastEntry() : f.first != 0 ? x.floorEntry(last) : x.lowerEntry(last);
        else e = f.bof ? x.firstEntry() : f.first != 0 ? x.ceilingEntry(last) : x.higherEntry(last);
        if (e == null) return null;
        last = e.getKey();
        return e.getValue().data;
    }

    /** Did a statement change the file since OPEN? */
    boolean changed() { return changed; }

    int keySize(int k) { return keys[k].size; }
    int keyCount() { return keys.length; }

    /** START and READ KEY: from the k-th key of `area`, on its first `n` bytes; null if there is no such record. */
    byte[] find(byte[] area, String op, int k, int n) {
        TreeMap<Entry, Rec> x = order.get(k);
        current = k;
        byte[] v = key(area, k);
        if (n < v.length) v = Arrays.copyOf(v, n);
        Map.Entry<Entry, Rec> e = x.ceilingEntry(before(v));
        boolean same = e != null && startsWith(e.getKey().key, v);
        switch (op) {
            case "eq" -> { if (!same) e = null; }
            case "ge" -> { }
            case "gt" -> { while (e != null && startsWith(e.getKey().key, v)) e = x.higherEntry(e.getKey()); }
            case "lt" -> e = x.lowerEntry(before(v));
            // the last record whose whole key is the first one that starts with v
            case "le" -> e = same ? x.lowerEntry(new Entry(e.getKey().key, Long.MAX_VALUE, NONE)) : x.lowerEntry(before(v));
            default -> throw new CobolError("START relation");
        }
        if (e == null) return null;
        last = e.getKey();
        overtaken = false;
        return e.getValue().data;
    }

    private static boolean startsWith(byte[] b, byte[] v) {
        return b.length >= v.length && Arrays.equals(b, 0, v.length, v, 0, v.length);
    }

    /** Is there a record, other than `except`, with the same value for a key without duplicates? */
    private boolean taken(byte[] rec, byte[] except) {
        for (int k = 1; k < keys.length; k++) {
            if (keys[k].duplicates) continue;
            byte[] v = key(rec, k);
            for (Entry e : order.get(k).tailMap(before(v)).keySet()) {
                if (!Arrays.equals(e.key, v)) break;
                if (except == null || !Arrays.equals(e.primary, except)) return true;
            }
        }
        return false;
    }

    /** `old`: the record that this one replaces, already removed. */
    private String put(byte[] rec, Rec old) {
        long[] ranks = new long[keys.length];
        boolean duplicate = false;
        for (int k = 0; k < keys.length; k++) {
            byte[] v = key(rec, k);
            if (old != null && Arrays.equals(key(old.data, k), v)) { ranks[k] = old.ranks[k]; continue; }
            if (k == 0 || !keys[k].duplicates) continue;
            if (count == MAX_RANK) throw new CobolError("too many records written");
            ranks[k] = ++count;
            Entry e = order.get(k).ceilingKey(before(v));
            duplicate |= e != null && Arrays.equals(e.key, v);
        }
        add(rec, ranks);
        changed = true;
        overtaken |= current > 0 && Arrays.equals(key(rec, current), last.key) && !order.get(current).containsKey(last);
        return duplicate ? "02" : "00";
    }

    String write(CobolFile f, byte[] rec) {
        checkSize(rec);
        byte[] p = key(rec, 0);
        if (f.sequential() && f.lastKey != null && Arrays.compareUnsigned(f.lastKey, p) > 0) return "21";
        f.lastKey = p;
        if (has(p) || taken(rec, null)) return f.sequential() && f.mode == CobolFile.Mode.OUTPUT ? "21" : "22";
        return put(rec, null);
    }

    String rewrite(CobolFile f, byte[] rec) {
        checkSize(rec);
        byte[] p = key(rec, 0);
        if (f.sequential() && !Arrays.equals(p, last.primary)) throw new CobolError("REWRITE with another key");
        if (f.sequential() && !ebcdic)          // GnuCOBOL 3.1.2 always fails
            for (int k = 1; k < keys.length; k++)
                if (!keys[k].duplicates) throw new CobolError("sequential REWRITE with an alternate key without duplicates");
        if (taken(rec, p)) return "22";
        if (!has(p)) return "23";
        return put(rec, drop(p));
    }

    String delete(CobolFile f, byte[] area) {
        byte[] p = f.sequential() ? last.primary : key(area, 0);
        if (!has(p)) return "23";
        drop(p);
        changed = true;
        return "00";
    }
}
