package cobol;

import cobol.CobolFile.Handled;
import cobol.CobolFile.Mode;

/**
 * The statements on files that the translated programs call. Same names and arguments as in cobolrt.py.
 *
 * <p>`check`: 0 if the errors of this OPEN or CLOSE are ignored, because a later statement checks them.
 * `handled`: 1 if the statement has the AT END or INVALID KEY phrase. The result says whether it succeeded.
 */
public final class Files {
    private Files() { }

    private static final byte[] NOTHING = {}, NEWLINE = {'\n'};

    private static Handled end(int handled) { return handled != 0 ? Handled.END : Handled.NONE; }
    private static Handled key(int handled) { return handled != 0 ? Handled.KEY : Handled.NONE; }

    // -- results of the last statement
    public static boolean atEnd(CobolFile f) { return f.code.charAt(0) == '1'; }
    public static boolean invalidKey(CobolFile f) { return f.code.charAt(0) == '2'; }
    public static boolean failed(CobolFile f) { return f.code.charAt(0) != '0'; }
    /** Was the last OPEN in the mode "input", "output", "extend" or "io"? */
    public static boolean openedAs(CobolFile f, String mode) { return f.opened == Mode.valueOf(mode.toUpperCase(java.util.Locale.ROOT)); }
    public static void fileError(CobolFile f) { f.fileError(); }
    /** An error on the last file of OPEN or CLOSE a b c, with USE procedures. */
    public static void severalFiles() { throw new CobolError("error on a statement about several files"); }

    // -- OPEN and CLOSE
    public static void openInput(CobolFile f, int check) { f.open(Mode.INPUT, check != 0); }
    public static void openOutput(CobolFile f, int check) { f.open(Mode.OUTPUT, check != 0); }
    public static void openExtend(CobolFile f, int check) { f.open(Mode.EXTEND, check != 0); }
    public static void openIo(CobolFile f, int check) { f.open(Mode.IO, check != 0); }

    public static void close(CobolFile f) { close(f, 1); }
    public static void close(CobolFile f, int check) { f.close(check != 0, "00", false, false); }
    /** CLOSE ... LOCK: the program cannot open the file again. */
    public static void closeLock(CobolFile f) { closeLock(f, 1); }
    public static void closeLock(CobolFile f, int check) { f.close(check != 0, "00", true, false); }
    public static void closeNoRewind(CobolFile f) { closeNoRewind(f, 1); }
    public static void closeNoRewind(CobolFile f, int check) { f.closeNoRewind(check != 0); }
    /** CLOSE ... UNIT: nothing to change on a disk, the file stays open. */
    public static void closeUnit(CobolFile f) { closeUnit(f, 1); }
    public static void closeUnit(CobolFile f, int check) { f.close(check != 0, "07", false, true); }

    // -- READ and START
    public static boolean read(CobolFile f) { return f.read(false, Handled.NONE); }
    public static boolean readAtEnd(CobolFile f) { return f.read(false, Handled.END); }
    public static boolean readPrevious(CobolFile f, int handled) { return f.read(true, end(handled)); }
    /** READ ... KEY IS the k-th key (0: RECORD KEY) of an indexed file. */
    public static boolean readKey(CobolFile f, int k, int handled) { return f.readKey(k, key(handled)); }
    /** `op`: eq, lt, le, gt or ge; `size`: the bytes of the key that count. */
    public static boolean start(CobolFile f, String op, int k, int size, int handled) { return f.start(op, k, size, key(handled)); }

    // -- WRITE, REWRITE and DELETE
    public static boolean write(CobolFile f, CharSequence rec) {
        boolean line = f.org == CobolFile.Org.LINE;
        if (line) f.unfinished(false);
        return f.write(rec.toString(), NOTHING, line ? NEWLINE : NOTHING, Handled.NONE);
    }
    /** WRITE ... INVALID KEY */
    public static boolean writeOr(CobolFile f, CharSequence rec) { return f.write(rec.toString(), NOTHING, NOTHING, Handled.KEY); }

    public static boolean writeAfter(CobolFile f, CharSequence rec, int lines) { return after(f, rec, feed(lines)); }
    public static boolean writeAfter(CobolFile f, CharSequence rec, Dec lines) { return after(f, rec, feed(lines)); }
    /** `page`: "PAGE" */
    public static boolean writeAfter(CobolFile f, CharSequence rec, String page) { return after(f, rec, feed(page)); }
    public static boolean writeBefore(CobolFile f, CharSequence rec, int lines) { return before(f, rec, feed(lines)); }
    public static boolean writeBefore(CobolFile f, CharSequence rec, Dec lines) { return before(f, rec, feed(lines)); }
    public static boolean writeBefore(CobolFile f, CharSequence rec, String page) { return before(f, rec, feed(page)); }

    private static boolean after(CobolFile f, CharSequence rec, byte[] feed) {
        f.unfinished(true);
        return f.write(rec.toString(), feed, NOTHING, Handled.NONE);
    }
    private static boolean before(CobolFile f, CharSequence rec, byte[] feed) {
        f.unfinished(false);
        return f.write(rec.toString(), NOTHING, feed, Handled.NONE);
    }
    private static byte[] feed(long n) {
        if (n < 0 || n > 65_535) throw new CobolError("ADVANCING");
        if (n == 0) return new byte[] {'\r'};
        byte[] b = new byte[(int) n];
        java.util.Arrays.fill(b, (byte) '\n');
        return b;
    }
    private static byte[] feed(Dec n) { return feed(FileHost.integer(n)); }
    private static byte[] feed(String page) {
        if (!page.equals("PAGE")) throw new CobolError("ADVANCING");
        return new byte[] {'\f'};
    }

    public static boolean rewrite(CobolFile f, CharSequence rec, int handled) { return f.rewrite(rec.toString(), key(handled)); }
    public static boolean delete(CobolFile f, int handled) { return f.delete(key(handled)); }

    // -- end of the run
    /** The run ends, normally or by a FatalError: what is still open is closed and saved. */
    static void finishAll(Storage st) {
        for (CobolFile f : st.files) f.finish();
    }
    /** A stop with code 77: what was written stays, an indexed file is not saved. */
    static void abandonAll(Storage st) { for (CobolFile f : st.files) f.abandon(); }
}
