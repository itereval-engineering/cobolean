package cobol;

import java.io.IOException;
import java.io.RandomAccessFile;
import java.util.Arrays;

/** Buffered bytes of a sequential file: read from the start, rewritten in place, or written at the end. */
final class DiskFile {
    private static final int SIZE = 1 << 16;

    private final RandomAccessFile file;
    private final boolean writing;
    private byte[] buf = new byte[SIZE];
    private int pos, end;           // reading: the bytes from pos to end are still to come; writing: end bytes wait
    private long base;              // place in the file of buf[0], when reading

    private DiskFile(RandomAccessFile file, boolean writing) { this.file = file; this.writing = writing; }

    static DiskFile reader(String path, boolean rewrite) throws IOException {
        return new DiskFile(new RandomAccessFile(path, rewrite ? "rw" : "r"), false);
    }

    static DiskFile writer(String path, boolean append) throws IOException {
        RandomAccessFile f = new RandomAccessFile(path, "rw");
        if (append) f.seek(f.length()); else f.setLength(0);
        return new DiskFile(f, true);
    }

    /** Keeps the bytes from pos and reads more; false at the end of the file. */
    private boolean more() throws IOException {
        if (pos > 0) {
            System.arraycopy(buf, pos, buf, 0, end - pos);
            base += pos; end -= pos; pos = 0;
        }
        if (end == buf.length) buf = Arrays.copyOf(buf, 2 * end);
        file.seek(base + end);
        int n = file.read(buf, end, buf.length - end);
        if (n <= 0) return false;
        end += n;
        return true;
    }

    /** The next n bytes, or fewer at the end of the file. */
    byte[] read(int n) throws IOException {
        while (end - pos < n && more()) { }
        int k = Math.min(n, end - pos);
        byte[] r = Arrays.copyOfRange(buf, pos, pos + k);
        pos += k;
        return r;
    }

    /** The next line without its end, or null at the end of the file. */
    byte[] readLine() throws IOException {
        int i = 0;
        while (true) {
            for (; pos + i < end; i++)
                if (buf[pos + i] == '\n') {
                    byte[] r = Arrays.copyOfRange(buf, pos, pos + i);
                    pos += i + 1;
                    return r;
                }
            if (!more()) return onlyReturns(i) ? null : read(i);
        }
    }

    /** Carriage returns alone at the end of the file are no line. */
    private boolean onlyReturns(int n) {
        for (int i = 0; i < n; i++) if (buf[pos + i] != '\r') return false;
        return true;
    }

    /** Replaces the last bytes that were read. */
    void rewrite(byte[] b) throws IOException {
        file.seek(base + pos - b.length);
        file.write(b);
    }

    void write(byte[] b) throws IOException {
        if (b.length > buf.length - end) flush();
        if (b.length > buf.length) { file.write(b); return; }
        System.arraycopy(b, 0, buf, end, b.length);
        end += b.length;
    }

    private void flush() throws IOException { file.write(buf, 0, end); end = 0; }

    void close() throws IOException {
        try { if (writing) flush(); } finally { file.close(); }
    }
}
