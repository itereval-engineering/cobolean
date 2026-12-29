package cobol;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** What the files need from the rest of the runtime. The only place to change if it changes. */
final class FileHost {
    private FileHost() { }

    static boolean ibm(Storage st) { return st.ibm; }
    static byte[] toEbcdic(byte[] b) { return Ebcdic.to(b); }
    static byte[] ofEbcdic(byte[] b) { return Ebcdic.of(b); }

    static byte[] bytes(String s) { return s.getBytes(StandardCharsets.ISO_8859_1); }
    static String text(byte[] b) { return new String(b, StandardCharsets.ISO_8859_1); }

    static void putStatus(Item status, String code) { status.setRaw(code); }
    static void putNumber(Item n, long v) { num(n).set(v); }
    static long number(Item n) { return integer(num(n).get()); }
    /** The number that `n` would read at the place `off` of some other bytes. */
    static Dec number(Num n, byte[] b, int off) {
        try { return n.format.load(b, off, n); } catch (CobolError e) {
            if (Raw.at(n, b, off)) return new Raw(Arrays.copyOfRange(b, off, off + n.size), n.scale, n.signed).calculated();
            throw e;
        }
    }

    private static Num num(Item i) {
        if (i instanceof Num n) return n;
        throw new CobolError("number expected");
    }

    static long integer(Dec v) {
        if (!v.isInteger() || !v.fitsLong()) throw new CobolError("integer expected");
        return v.asLong();
    }

    static CobolError fatal(String code) { return new FatalError("file status " + code); }

    /** The next line of the standard input, null at the end. */
    static byte[] inputLine() {
        String s = Console.readLine(true);
        return s == null ? null : bytes(s);
    }
    static void print(byte[] b) throws IOException { Console.screen(b); }
}
