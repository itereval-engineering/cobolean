package cobol;

import java.math.BigInteger;

/**
 * Characters: comparisons, reference modification, text functions, conversions between texts and
 * numbers, STRING, UNSTRING and INSPECT. Twin of the text part of cobolrt.py and Cobol/Runtime.lean.
 *
 * TRUSTED: not proved, only tested (tests/). A text is a String whose characters are bytes (0 to 255).
 */
public final class Texts {
    private Texts() { }

    // -- comparisons

    /** Compares characters, the shorter side padded with spaces: -1, 0 or 1. A figurative constant takes
     *  the size of the other side. */
    public static int compare(CharSequence a, CharSequence b) {
        if (a instanceof Fill f) {
            if (b instanceof Fill) throw new CobolError("two figurative constants");
            return -compare(b.toString(), f);
        }
        if (b instanceof Fill f) return compare(a.toString(), f);
        String x = a.toString(), y = b.toString();
        int m = x.length(), n = y.length();
        for (int i = 0; i < m || i < n; i++) {
            char c = i < m ? x.charAt(i) : ' ', d = i < n ? y.charAt(i) : ' ';
            if (c != d) return c < d ? -1 : 1;
        }
        return 0;
    }
    private static int compare(String a, Fill b) {
        String p = b.pattern();
        for (int i = 0, k = 0; i < a.length(); i++) {
            char c = a.charAt(i), d = p.charAt(k);
            if (c != d) return c < d ? -1 : 1;
            if (++k == p.length()) k = 0;
        }
        return 0;
    }

    // -- reference modification

    /** s(start:length); start and length are both Dec, or both int. */
    public static String part(CharSequence s, Dec start, Dec length) { return part(s, start.toIndex(), length.toIndex()); }
    public static String part(CharSequence s, int start, int length) {
        String t = s.toString();
        check(t, start, length);
        return t.substring(start - 1, start - 1 + length);
    }

    /** s, with s(start:length) replaced by v, cut or padded to that length. */
    public static String overlay(CharSequence s, Dec start, Dec length, CharSequence v) { return overlay(s, start.toIndex(), length.toIndex(), v); }
    public static String overlay(CharSequence s, int start, int length, CharSequence v) {
        String t = s.toString();
        check(t, start, length);
        return t.substring(0, start - 1) + fit(v, length) + t.substring(start - 1 + length);
    }

    /** GnuCOBOL touches no character if the length is 0. */
    private static void check(String s, int start, int length) {
        if (start < 1 || length < (Run.ws.ibm ? 1 : 0) || start - 1L + length > s.length()) throw new CobolError("reference modification out of range");
    }

    /** The n characters that v gives to a field of size n. */
    static String fit(CharSequence t, int n) {
        if (t instanceof Fill f) return f.times(n);
        String v = t.toString();
        return v.length() >= n ? v.substring(0, n) : v + " ".repeat(n - v.length());
    }

    /** An integer, brought back to the nearest long if it is larger. */
    static long integer(Dec n) {
        if (!n.isInteger()) throw new CobolError("integer expected");
        return n.fitsLong() ? n.asLong() : n.sign() < 0 ? Long.MIN_VALUE : Long.MAX_VALUE;
    }

    /** A case where GnuCOBOL 3.1.2 does not do what cobolrt.py and the Lean model say: stop rather than choose. The translator refuses
     *  most of these programs. */
    private static CobolError differs(String what) { return new CobolError("GnuCOBOL differs: " + what); }

    // -- functions of a text

    /** The result of a function on a figurative constant is still a figurative constant in GnuCOBOL. */
    private static String plain(CharSequence t) {
        if (t instanceof Fill f && !f.pattern().equals(" ")) throw differs("text function of a figurative constant");
        return t.toString();
    }

    public static String upper(CharSequence text) {
        String s = plain(text);
        char[] c = s.toCharArray();
        for (int i = 0; i < c.length; i++) if (c[i] >= 'a' && c[i] <= 'z') c[i] -= 32;
        return new String(c);
    }
    public static String lower(CharSequence text) {
        String s = plain(text);
        char[] c = s.toCharArray();
        for (int i = 0; i < c.length; i++) if (c[i] >= 'A' && c[i] <= 'Z') c[i] += 32;
        return new String(c);
    }
    public static String reverse(CharSequence text) {
        String s = plain(text);
        int n = s.length();
        char[] c = new char[n];
        for (int i = 0; i < n; i++) c[i] = s.charAt(n - 1 - i);
        return new String(c);
    }
    public static String trimLeft(CharSequence text) {
        String s = plain(text);
        int i = 0;
        while (i < s.length() && s.charAt(i) == ' ') i++;
        return s.substring(i);
    }
    public static String trimRight(CharSequence text) {
        String s = plain(text);
        int n = s.length();
        while (n > 0 && s.charAt(n - 1) == ' ') n--;
        return s.substring(0, n);
    }
    public static String trim(CharSequence text) { return trimLeft(trimRight(text)); }
    public static String concatenate(CharSequence... parts) {
        StringBuilder b = new StringBuilder();
        for (CharSequence p : parts) b.append(p.toString());
        return b.toString();
    }
    /** SPECIAL-NAMES CLASS: all the characters are among `chars`. */
    public static boolean isClass(CharSequence s, String chars) {
        for (int i = 0; i < s.length(); i++) if (chars.indexOf(s.charAt(i)) < 0) return false;
        return true;
    }

    /** MOVE to an alphanumeric-edited field: `mask` is its picture, where B, 0 and / are inserted. */
    public static String editText(CharSequence v, String mask) {
        int places = 0;
        for (int i = 0; i < mask.length(); i++) if ("B0/".indexOf(mask.charAt(i)) < 0) places++;
        String s = v instanceof Fill f ? f.times(places) : v.toString();
        StringBuilder b = new StringBuilder(mask.length());
        for (int i = 0, k = 0; i < mask.length(); i++) {
            char c = mask.charAt(i);
            if (c == 'B') b.append(' ');
            else if (c == '0' || c == '/') b.append(c);
            else { b.append(k < s.length() ? s.charAt(k) : ' '); k++; }
        }
        return b.toString();
    }

    public static Dec length(CharSequence text) { return Dec.of(text.length(), 0); }
    public static Dec ord(CharSequence text) {
        if (text.isEmpty()) throw new CobolError("ORD of no character");  // GnuCOBOL reads the character that stands there
        return Dec.of(text.charAt(0) + 1, 0);
    }
    /** FUNCTION CHAR: the character of rank n, NUL outside 1 to 256. */
    public static String char_(Dec n) {
        long k = integer(n);
        return String.valueOf(k >= 1 && k <= 256 ? (char) (k - 1) : '\0');
    }

    public static boolean isNumeric(CharSequence text) {
        String s = text.toString();
        for (int i = 0; i < s.length(); i++) if (!digit(s.charAt(i))) return false;
        return !s.isEmpty() || !Run.ws.ibm;
    }
    public static boolean isAlpha(CharSequence text) { return letters(text.toString(), true, true); }
    public static boolean isUpper(CharSequence text) { return letters(text.toString(), true, false); }
    public static boolean isLower(CharSequence text) { return letters(text.toString(), false, true); }
    private static boolean letters(String s, boolean upper, boolean lower) {
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c != ' ' && !(upper && c >= 'A' && c <= 'Z') && !(lower && c >= 'a' && c <= 'z')) return false;
        }
        return true;
    }


    // -- numbers written as text

    static boolean digit(char c) { return c >= '0' && c <= '9'; }

    /** With DECIMAL-POINT IS COMMA, `.` and `,` swap roles. */
    static String pointed(String s) {
        if (!Run.ws.comma) return s;
        char[] c = s.toCharArray();
        for (int i = 0; i < c.length; i++) c[i] = c[i] == '.' ? ',' : c[i] == ',' ? '.' : c[i];
        return new String(c);
    }

    /** The number that a text gives to a numeric field. IBM only defines the result of a text made of digits. */
    public static Dec textToNum(CharSequence text, int intDigits, int scale) {
        return CoboleanText.textToNum(pointed(text.toString()), intDigits, scale, Run.ws.ibm);
    }

    /** The number that an edited field shows. */
    public static Dec unedit(CharSequence text) {
        String s = text.toString();
        if (spaces(s, 0) == s.length()) {
            if (Run.ws.ibm) throw new CobolError("edited field without digits");
            return Dec.of(0, 0);
        }
        Dec v = CoboleanText.unedit(pointed(s));
        if (!Run.ws.ibm) return v;
        if (s.chars().noneMatch(c -> digit((char) c))) throw new CobolError("edited field without digits");
        if (s.indexOf('D') < 0) return v;               // DB is a negative sign too
        if (v.isZero()) throw new CobolError("negative zero");
        return v.negate();
    }

    /** The number of an edited field whose picture is `pic`. IBM describes no result for a text that this picture cannot give. */
    public static Dec uneditAs(CharSequence text, CharSequence pic, int blankWhenZero) {
        String p = Edited.point(pic.toString(), Run.ws.comma);
        Dec v = unedit(text);
        if (p.indexOf('V') >= 0) v = Dec.of(v.coefficient(), v.scale() + Edited.ibmDecimals(p));
        if (Run.ws.ibm && !Edited.point(IbmEdit.edit(p, blankWhenZero != 0, v.coefficient(), v.scale()), Run.ws.comma).contentEquals(text))
            throw new CobolError("text that is not of the PICTURE of its edited field");
        return v;
    }

    /** FUNCTION NUMVAL */
    public static Dec numval(CharSequence text) { return CoboleanText.numval(pointed(text.toString()), Run.ws.ibm); }
    /** FUNCTION NUMVAL-C */
    public static Dec numvalC(CharSequence text) { return CoboleanText.numvalC(pointed(text.toString()), Run.ws.ibm); }
    /** FUNCTION TEST-NUMVAL-C, only compared with zero: 0 for a number, 1 otherwise. */
    public static Dec numvalCError(CharSequence text) { return CoboleanText.numvalCError(pointed(text.toString()), Run.ws.ibm); }
    /** FUNCTION TEST-NUMVAL: 0, or the position of the first error. */
    public static Dec testNumval(CharSequence text) { return CoboleanText.testNumval(pointed(text.toString()), Run.ws.ibm); }

    private static int spaces(String s, int i) {
        while (i < s.length() && s.charAt(i) == ' ') i++;
        return i;
    }

    // -- STRING

    /** STRING: `parts` are pairs, a source and its delimiter (null: BY SIZE). False if it overflows. */
    public static boolean stringInto(Ref dst, Ref ptr, CharSequence... parts) { return string(dst.off(), dst.size(), ptr, parts); }

    /** STRING ... INTO field(start:length). */
    public static boolean stringIntoPart(Ref dst, Dec start, Dec length, Ref ptr, CharSequence... parts) {
        return stringIntoPart(dst, start.toIndex(), length.toIndex(), ptr, parts);
    }
    public static boolean stringIntoPart(Ref dst, int start, int length, Ref ptr, CharSequence... parts) {
        check(dst.text(), start, length);
        if (length == 0) throw new CobolError("STRING into no character");
        return string(dst.off() + start - 1, length, ptr, parts);
    }

    private static boolean string(int at, int size, Ref ptr, CharSequence[] parts) {
        if (parts.length % 2 != 0) throw new CobolError("arguments");
        int off = pointer(ptr, size);
        if (off < 0) return false;
        boolean fits = true;
        for (int k = 0; k < parts.length && fits; k += 2) {
            String s = parts[k].toString();
            int n = parts[k + 1] == null ? -1 : s.indexOf(parts[k + 1].toString());
            if (n < 0) n = s.length();
            if (n > size - off) { n = size - off; fits = false; }
            s.getBytes(0, n, Run.ws.mem, at + off);
            off += n;
        }
        if (ptr != null) putPlace(ptr, off + 1);
        return fits;
    }

    /** The index that a POINTER designates, or -1 if it is outside 1 to `size`. */
    private static int pointer(Ref ptr, int size) {
        long p = ptr == null ? 1 : counter(ptr);
        return p < 1 || p > size ? -1 : (int) p - 1;
    }

    /** The value of a counter or a position (_get_int). */
    private static long counter(Ref r) {
        if (!(r.item() instanceof Num f)) throw new CobolError("number expected");
        Dec v = f.load(r.off());
        if (!v.isInteger()) throw new CobolError("integer expected");
        if (v.ge(1L << 31) || v.le(-(1L << 31))) throw new CobolError("counter over 2^31");
        return v.toLong();
    }

    /** Stores a counter or a position (_put_int). GnuCOBOL and IBM do not say, or not alike, what is left of one that is too large. */
    private static void put(Ref r, long n) {
        if (r.item() instanceof Num f && !f.format.fits(f, Dec.of(n, 0).toScale(f.scale, false))) throw new CobolError("counter over its PICTURE");
        r.putInt(n);
    }

    /** The place that STRING and UNSTRING reached, or the length of a piece (_put_place). GnuCOBOL cuts it to the digits of the field. */
    private static void putPlace(Ref r, long n) { if (Run.ws.ibm) put(r, n); else r.putEnd(n); }

    private static void add(Ref r, int n) { put(r, counter(r) + n); }

    // -- UNSTRING

    public sealed interface UnstringPart permits Delimiter, Receiver { }
    public record Delimiter(boolean all, String text) implements UnstringPart { }
    public record Receiver(Ref into, Ref delimiter, Ref count) implements UnstringPart { }
    public static Delimiter by(CharSequence s) { return new Delimiter(false, s.toString()); }
    public static Delimiter byAll(CharSequence s) { return new Delimiter(true, s.toString()); }
    /** INTO field DELIMITER IN delimiter COUNT IN count; null for the clauses that are absent. */
    public static Receiver into(Ref field, Ref delimiter, Ref count) { return new Receiver(field, delimiter, count); }

    /** UNSTRING: the delimiters, then the receiving fields. True if all the characters were examined (no overflow). */
    public static boolean unstring(CharSequence from, Ref ptr, Ref tally, UnstringPart... parts) {
        String src = from.toString();
        int nd = 0, end = src.length();
        while (nd < parts.length && parts[nd] instanceof Delimiter d) {
            if (d.text.isEmpty()) throw new CobolError("empty delimiter");
            nd++;
        }
        int off = pointer(ptr, end), fields = 0;
        if (off < 0) return false;
        int[] places = new int[nd];             // where each delimiter comes next, from the last place looked at
        java.util.Arrays.fill(places, -1);
        for (int k = nd; k < parts.length && off < end; k++) {
            if (!(parts[k] instanceof Receiver to)) throw new CobolError("arguments");
            int stop, next;
            Delimiter found = null;
            if (nd == 0) stop = next = off + Math.min(width(to.into), end - off);
            else {
                stop = end;
                for (int j = 0; j < nd; j++) {
                    Delimiter d = (Delimiter) parts[j];
                    if (places[j] < off) {
                        int at = src.indexOf(d.text, off);
                        places[j] = at < 0 ? end : at;
                    }
                    if (places[j] < stop) { stop = places[j]; found = d; }      // the first one declared wins
                }
                next = stop;
                if (found != null) {
                    int n = found.text.length();
                    next += n;
                    while (found.all && src.startsWith(found.text, next)) next += n;
                }
            }
            to.into.putText(src.substring(off, stop));
            fields++;
            if (to.delimiter != null) {
                if (found != null) to.delimiter.putText(found.text);
                else if (to.delimiter.item() instanceof Num) to.delimiter.putInt(0);
                else to.delimiter.putRaw(" ");
            }
            if (to.count != null) putPlace(to.count, stop - off);
            off = next;
        }
        if (tally != null) add(tally, fields);
        if (ptr != null) putPlace(ptr, off + 1);
        return off >= end;
    }

    /** The characters that a field takes without DELIMITED BY: a separate sign does not count. */
    private static int width(Ref r) { return r.item() instanceof Num n && n.format.zoned() ? n.digits : r.size(); }

    // -- INSPECT

    /** One phrase. mode: "characters", "all", "leading", "trailing" or "first"; before, after: null if absent. */
    public record Tally(Ref count, String mode, CharSequence pattern, CharSequence before, CharSequence after) { }
    public record Replacing(String mode, CharSequence pattern, CharSequence by, CharSequence before, CharSequence after) { }
    public static Tally counting(Ref count, String mode, CharSequence pattern, CharSequence before, CharSequence after) { return new Tally(count, mode, pattern, before, after); }
    public static Replacing replacing(String mode, CharSequence pattern, CharSequence by, CharSequence before, CharSequence after) { return new Replacing(mode, pattern, by, before, after); }

    public static void inspectTally(Ref field, Tally... what) { inspectTally(field.text(), what); }
    public static void inspectTally(CharSequence text, Tally... what) {
        String s = text.toString();
        boolean[] mark = new boolean[s.length()];
        for (Tally t : what) {
            int n = matches(s, mark, t.mode, t.pattern, t.before, t.after, null, null);
            if (n > 0) add(t.count, n);
        }
    }

    public static void inspectReplace(Ref field, Replacing... what) { write(field.off(), replace(field.text(), what)); }

    /** INSPECT field(start:length) REPLACING. */
    public static void inspectReplacePart(Ref field, Dec start, Dec length, Replacing... what) {
        inspectReplacePart(field, start.toIndex(), length.toIndex(), what);
    }
    public static void inspectReplacePart(Ref field, int start, int length, Replacing... what) {
        write(field.off() + start - 1, replace(part(field.text(), start, length), what));
    }

    private static void write(int at, String s) { s.getBytes(0, s.length(), Run.ws.mem, at); }

    private static String replace(String s, Replacing[] what) {
        boolean[] mark = new boolean[s.length()];
        char[] out = s.toCharArray();
        for (Replacing r : what) {
            boolean each = r.mode.equals("characters");
            int n = each ? 1 : r.pattern.length();
            String by = r.by instanceof Fill f ? f.times(n) : r.by.toString();
            if (each ? by.isEmpty() : by.length() != n) throw new CobolError("INSPECT REPLACING sizes");
            matches(s, mark, r.mode, r.pattern, r.before, r.after, out, by);
        }
        return new String(out);
    }

    /** Counts the places where the pattern is found and nothing is marked yet; marks them, and writes `by` there. */
    private static int matches(String s, boolean[] mark, String mode, CharSequence pattern, CharSequence before, CharSequence after, char[] out, String by) {
        int[] in = bounds(s, before, after);
        int a = in[0], b = in[1], count = 0;
        if (mode.equals("characters")) {
            for (int i = a; i < b; i++) if (!mark[i]) { take(mark, i, 1, out, by); count++; }
            return count;
        }
        String p = pattern.toString();
        int n = p.length();
        if (n == 0) throw new CobolError("INSPECT of an empty pattern");
        switch (mode) {
            case "all", "first" -> {
                for (int i = a; i + n <= b; i++)
                    if (s.startsWith(p, i) && free(mark, i, n)) {
                        take(mark, i, n, out, by);
                        count++;
                        if (mode.equals("first")) break;
                        i += n - 1;
                    }
            }
            case "leading" -> {
                for (int i = a; i + n <= b && s.startsWith(p, i); i++)
                    if (free(mark, i, n)) { take(mark, i, n, out, by); count++; i += n - 1; }
            }
            case "trailing" -> {
                for (int i : CoboleanInspect.trailing(s, mark, p, a, b)) { take(mark, i, n, out, by); count++; }
            }
            default -> throw new CobolError("arguments");
        }
        return count;
    }

    private static boolean free(boolean[] mark, int i, int n) {
        for (int j = i; j < i + n; j++) if (mark[j]) return false;
        return true;
    }

    private static void take(boolean[] mark, int i, int n, char[] out, String by) {
        for (int j = 0; j < n; j++) { mark[i + j] = true; if (out != null) out[i + j] = by.charAt(j); }
    }

    public static void inspectConvert(Ref field, CharSequence from, CharSequence to, CharSequence before, CharSequence after) {
        write(field.off(), convert(field.text(), from, to, before, after));
    }
    /** INSPECT field(start:length) CONVERTING. */
    public static void inspectConvertPart(Ref field, Dec start, Dec length, CharSequence from, CharSequence to, CharSequence before, CharSequence after) {
        inspectConvertPart(field, start.toIndex(), length.toIndex(), from, to, before, after);
    }
    public static void inspectConvertPart(Ref field, int start, int length, CharSequence from, CharSequence to, CharSequence before, CharSequence after) {
        write(field.off() + start - 1, convert(part(field.text(), start, length), from, to, before, after));
    }

    private static String convert(String s, CharSequence from, CharSequence to, CharSequence before, CharSequence after) {
        String x = from.toString(), y = to instanceof Fill f ? f.times(x.length()) : to.toString();
        if (y.length() != x.length()) throw new CobolError("INSPECT CONVERTING sizes");
        int[] in = bounds(s, before, after);
        char[] c = s.toCharArray();
        for (int i = in[0]; i < in[1]; i++) {
            int k = x.indexOf(c[i]);                    // the first occurrence wins
            if (k >= 0) c[i] = y.charAt(k);
        }
        return new String(c);
    }

    /** BEFORE and AFTER INITIAL: the characters inspected, from the first index to the second one excluded. */
    private static int[] bounds(String s, CharSequence before, CharSequence after) {
        int b = before == null ? -1 : s.indexOf(before.toString());
        if (b < 0) b = s.length();
        if (after == null) return new int[] {0, b};
        String t = after.toString();
        int a = s.substring(0, b).indexOf(t);
        return new int[] {a < 0 ? b : a + t.length(), b};
    }
}
