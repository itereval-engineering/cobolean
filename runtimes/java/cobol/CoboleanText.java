package cobol;

import java.math.BigInteger;
import java.util.function.IntPredicate;

/**
 * Text functions of the COBOL runtime: edited fields, text to number, NUMVAL.
 *
 * <p>Ported from CoboleanText.lean and cobolean_text.py of the same folder, and from nothing else.
 * See SOURCES.md. "measured" marks what the manuals do not say and the compiled programs show.
 */
final class CoboleanText {
    private CoboleanText() {}

    // --- Edited fields -----------------------------------------------------------------------

    private static boolean in(String set, char c) {
        return set.indexOf(c) >= 0;
    }

    private static long count(String s, IntPredicate p) {
        return s.chars().filter(p).count();
    }

    private static boolean isDigitCell(int c) {
        return in("9Z*+-$", (char) c);
    }

    /** A fixed sign or currency symbol in the last position. */
    private static boolean closes(String cells) {
        int n = cells.length();
        return n > 1 && in("+-$", cells.charAt(n - 1)) && cells.indexOf(cells.charAt(n - 1)) == n - 1;
    }

    private static int first(String s, String set, int otherwise) {
        for (int i = 0; i < s.length(); i++) {
            if (in(set, s.charAt(i))) return i;
        }
        return otherwise;
    }

    /** Decimals that ROUNDED keeps. Measured: a floating currency symbol counts for none. */
    static int decimals(String pic) {
        String body = closes(pic) ? pic.substring(0, pic.length() - 1) : pic;
        int point = first(body, ".V", body.length());
        return (int) count(body.substring(point), c -> isDigitCell(c) && c != '$');
    }

    /** What the PICTURE and the value give before anything is printed. */
    private static final class Edited {
        final String cells;
        final char floating; // the floating symbol, or 0
        final boolean odd; // measured: a sign closing a purely floating currency string holds a digit
        final int point; // first position after the integer part
        final int[] under; // the digit under each position
        final boolean zero;
        final boolean negative;
        final int firm; // first position that prints
        final boolean[] blank; // the positions of a space, for a number with spaces: they count as digits

        /** `raw`: the bytes of a number with spaces, or null. */
        Edited(String pic, Dec v, Raw raw) {
            cells = pic.replace("V", "");
            int n = cells.length();
            blank = new boolean[n];
            char f = 0;
            for (char c : new char[] {'-', '+', '$'}) {
                if (cells.indexOf(c) != cells.lastIndexOf(c)) f = c;
            }
            floating = f;
            boolean closing = closes(cells);
            odd = closing && f == '$' && first(cells, "9Z*", -1) < 0;
            point = Math.min(first(pic, ".V", closing && !odd ? n - 1 : n), n);
            check(pic);
            under = raw == null ? spread(v) : spread(raw);
            zero = raw == null ? java.util.Arrays.stream(under).allMatch(d -> d == 0) : new String(aligned(raw), 0).chars().allMatch(c -> c == '0');
            negative = raw == null && v.coefficient().signum() < 0 && !zero;
            int i = 0;
            while (i < n && cells.charAt(i) != '9' && under[i] == 0) i++;
            firm = Math.min(i, point);
        }

        private void check(String pic) {
            int end = cells.length();
            while (end > 0 && in("+-CRDB", cells.charAt(end - 1))) end--;
            if (end > 1 && end < cells.length() && cells.charAt(end - 1) == '$'
                    && cells.indexOf('$') == end - 1
                    && count(cells.substring(0, end - 1), c -> c != '+' && c != '-') > 0) {
                throw new CobolError("PICTURE with a currency symbol before a closing sign");
            }
            if (floating != 0 && cells.indexOf(floating) >= first(pic, ".V", pic.length())) {
                throw new CobolError("PICTURE floating after the decimal point only");
            }
        }

        private int[] spread(Dec v) {
            int places = decimals();
            BigInteger rest = v.coefficient().abs().multiply(BigInteger.TEN.pow(places))
                    .divide(BigInteger.TEN.pow(v.scale()));
            int[] ds = new int[cells.length()];
            for (int i = cells.length() - 1; i >= 0; i--) {
                if (!isDigitCell(cells.charAt(i))) continue;
                BigInteger[] qr = rest.divideAndRemainder(BigInteger.TEN);
                ds[i] = qr[1].intValue();
                rest = qr[0];
            }
            return ds;
        }

        private int decimals() { return (int) count(cells.substring(point), CoboleanText::isDigitCell); }

        private byte[] aligned(Raw raw) { return raw.aligned((int) count(cells, CoboleanText::isDigitCell) - decimals(), decimals()); }

        private int[] spread(Raw raw) {
            byte[] t = aligned(raw);
            int places = decimals();
            int[] ds = new int[cells.length()];
            for (int i = 0, k = 0; i < cells.length(); i++) {
                if (!isDigitCell(cells.charAt(i))) continue;
                blank[i] = t[k] == ' ' && k < t.length - places;
                ds[i] = blank[i] ? 1 : t[k] == ' ' ? 0 : t[k] - '0';
                k++;
            }
            return ds;
        }

        /** What an editing symbol prints. */
        char printed(char c) {
            if (c == '$') return '$';
            if (c == '+') return negative ? '-' : '+';
            return negative ? c : ' ';
        }

        /** An insertion character B or comma. */
        private char inserted(int i, char c) {
            if (i < firm) return cells.indexOf('*') >= 0 && i > first(cells, "Z*9", i) ? '*' : ' ';
            boolean late = i >= point && cells.substring(0, i).indexOf('9') < 0;
            for (int j = 0; j < i; j++) late &= under[j] == 0;
            return late ? '0' : c == 'B' ? ' ' : ',';
        }

        /** One position, before the floating symbol is dropped in. */
        char cell(int i) {
            char c = cells.charAt(i);
            boolean quiet = i < firm;
            char digit = (char) ('0' + under[i]);
            if (in("CRD", c) || c == 'B' && i > 0 && cells.charAt(i - 1) == 'D') return printed(c);
            if (in("0/.", c)) return c;
            if (in("B,", c)) return inserted(i, c);
            if (in("9Z*", c)) return !quiet ? digit : c == '*' ? '*' : ' ';
            if (i == 0 || i == cells.length() - 1 && c != floating && !odd) return printed(c);
            if (c == floating || odd) return quiet ? ' ' : digit;
            return quiet ? printed(c) : '\0'; // measured: a digit falls on the currency sign
        }

        /** The floating symbol of a number with spaces before the point: on the last space. */
        private void dropOnSpace(char[] out) {
            if (odd || cells.charAt(0) != floating) throw new CobolError("spaces in a PICTURE with a floating symbol");
            out[0] = ' ';
            int spot = point - 1;
            while (out[spot] != ' ') spot--;
            out[spot] = printed(floating);
        }

        private boolean hasBlank() {
            for (boolean x : blank) if (x) return true;
            return false;
        }

        /** Drop the floating symbol next to the first printed position. */
        void dropFloat(char[] out) {
            if (hasBlank()) { dropOnSpace(out); return; }
            int start = cells.indexOf(floating);
            char head = cells.charAt(0);
            if (start == 0 && firm > 1) out[0] = ' ';
            int spot = Math.max(firm - 1, 0);
            while (spot > 0 && in("0/", cells.charAt(spot))) spot--;
            if (odd) {
                int last = start;
                while (cells.charAt(last + 1) == '$') last++;
                out[last] = '$';
                if (spot == last) spot = Math.max(spot - 1, 0);
            }
            if (spot >= start) out[spot] = printed(floating);
            else if (spot > 0 && out[spot] == ' ' && in("+-$", head)) out[spot] = printed(head); // measured
            if (floating == '$' && in("+-", head) && spot > 0) out[0] = head; // measured
        }
    }

    static String edit(String pic, boolean bwz, Dec v) {
        return edit(new Edited(pic, v, null), bwz);
    }

    /**
     * MOVE of digits and spaces. Before the point a space is printed as it is, and it stops the suppression of the zeros; after the point
     * it is a 0. A floating symbol falls on the last space before the point.
     */
    static String editSpaces(String pic, boolean bwz, Raw v) {
        if (!v.spacesAndDigits()) throw new CobolError("invalid digits");
        return edit(new Edited(pic, null, v), bwz);
    }

    private static String edit(Edited e, boolean bwz) {
        char[] out = e.cells.toCharArray();
        if (e.zero && (bwz || e.cells.indexOf('9') < 0)) {
            boolean star = e.cells.indexOf('*') >= 0;
            for (int i = 0; i < out.length; i++) out[i] = !star ? ' ' : out[i] == '.' ? '.' : '*';
            return new String(out);
        }
        for (int i = 0; i < out.length; i++) out[i] = e.blank[i] && (in("9Z*", out[i]) || out[i] == e.floating) ? ' ' : e.cell(i);
        char head = e.cells.charAt(0);
        int currency = e.cells.indexOf('$');
        if (e.floating != 0) e.dropFloat(out);
        else if (in("+-", head) && currency >= 0 && currency < out.length - 1) out[0] = head;
        return new String(out);
    }

    // --- Value given to an edited field by an arithmetic statement ---------------------------

    static Dec asPicture(Dec a, int digits, int decimals, boolean rounded) {
        BigInteger h = BigInteger.TEN.pow(a.scale());
        BigInteger n = a.coefficient().abs().multiply(BigInteger.TEN.pow(decimals));
        BigInteger q = rounded ? n.shiftLeft(1).add(h).divide(h.shiftLeft(1)) : n.divide(h);
        q = q.mod(BigInteger.TEN.pow(digits));
        return Dec.of(a.coefficient().signum() < 0 ? q.negate() : q, decimals);
    }

    // --- MOVE from text to a numeric field ---------------------------------------------------

    private static boolean isDigit(int c) {
        return c >= '0' && c <= '9';
    }

    private static boolean isSpace(int c) {
        return c == ' ' || c >= 9 && c <= 13;
    }

    private static BigInteger number(String s) {
        StringBuilder b = new StringBuilder("0");
        s.chars().filter(CoboleanText::isDigit).forEach(c -> b.append((char) c));
        return new BigInteger(b.toString());
    }

    private static Dec signed(boolean negative, BigInteger n, int scale) {
        return Dec.of(negative ? n.negate() : n, scale);
    }

    /**
     * The digits of a field as one integer, those before the point aligned on the units. Filling
     * ends with the last position; measured: a foreign character met on the way gives zero, one
     * met before the first position or after the last is not seen.
     */
    private static BigInteger fill(String text, int whole, int scale) {
        int point = text.indexOf('.');
        int place = whole - (int) count(point < 0 ? text : text.substring(0, point), CoboleanText::isDigit);
        int room = whole + scale;
        char[] field = new char[room + 1];
        java.util.Arrays.fill(field, '0');
        boolean pointed = false;
        for (int i = 0; i < text.length() && place < room; i++) {
            char c = text.charAt(i);
            if (isDigit(c)) {
                if (place >= 0) field[place + 1] = c;
                place++;
            } else if (c == '.' && !pointed) pointed = true;
            else if (!isSpace(c) && c != ',' && place >= 0) return BigInteger.ZERO;
        }
        return new BigInteger(new String(field));
    }

    /**
     * {@code intDigits + scale == 38} is how the caller announces a binary or packed field; any
     * other sum is a display field. In IBM mode the text must be made of digits.
     */
    static Dec textToNum(CharSequence s, int intDigits, int scale, boolean ibm) {
        String text = s.toString();
        if (ibm && (text.isEmpty() || !text.chars().allMatch(CoboleanText::isDigit))) {
            throw new CobolError("text that is not made of digits");
        }
        int start = 0;
        while (start < text.length() && isSpace(text.charAt(start))) start++;
        text = text.substring(start);
        boolean negative = text.startsWith("-");
        if (negative || text.startsWith("+")) text = text.substring(1);
        BigInteger value = fill(text, intDigits, scale);
        if (negative && value.signum() == 0) throw new CobolError("negative zero");
        if (intDigits + scale != 38 || ibm) return signed(negative, value, scale);
        int point = text.indexOf('.');
        boolean plain = point == text.lastIndexOf('.')
                && text.chars().allMatch(c -> isDigit(c) || isSpace(c) || c == ',' || c == '.');
        if (plain) {
            BigInteger all = number(point < 0 ? text : text.substring(0, point)).multiply(BigInteger.TEN.pow(scale));
            if (all.bitLength() > 63) throw new CobolError("more digits than a binary field reads exactly");
        } else if (value.signum() != 0) {
            throw new CobolError("text that a binary field may read as zero");
        }
        return signed(negative, value, scale);
    }

    // --- MOVE from an edited field to a numeric field ----------------------------------------

    static Dec unedit(CharSequence s) {
        String text = s.toString();
        int point = text.indexOf('.');
        int decimals = point < 0 ? 0 : (int) count(text.substring(point), CoboleanText::isDigit);
        BigInteger value = number(text);
        boolean negative = text.indexOf('-') >= 0 || text.indexOf('C') >= 0; // measured: not DB
        if (value.signum() != 0 && point >= 0 && decimals == 0) {
            throw new CobolError("point without decimals: the PICTURE would be needed");
        }
        if (negative && value.signum() == 0) throw new CobolError("negative zero");
        return signed(negative, value, decimals);
    }

    // --- NUMVAL, NUMVAL-C and their tests ----------------------------------------------------

    /** Reads a NUMVAL argument; {@code fault} is the position of the first fault, or 0. */
    private static final class Reader {
        final StringBuilder digits = new StringBuilder("0");
        final boolean money;
        final int fault;
        int decimals;
        int count;
        boolean started;
        boolean gap;
        boolean pointed;
        boolean signed;
        boolean negative;
        boolean closed;

        Reader(String s, boolean money) {
            this.money = money;
            fault = read(s);
        }

        private int read(String s) {
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);
                if ((c == 'C' || c == 'D') && started && !signed) {
                    if (i + 1 == s.length() || s.charAt(i + 1) != (c == 'C' ? 'R' : 'B')) return i + 2;
                    i++;
                    // measured: at the very end of the text the number stays positive, and the
                    // digits that follow are checked but not read
                    negative = i + 1 < s.length();
                    signed = closed = true;
                } else if (!take(c)) {
                    return i + 1;
                }
            }
            return count > 0 ? 0 : s.endsWith("$") ? s.length() : s.length() + 1;
        }

        private boolean take(char c) {
            if (c == ' ') {
                gap = started;
            } else if (isDigit(c) && !gap && count < 38) {
                count++;
                started = true;
                if (!closed) {
                    digits.append(c);
                    if (pointed) decimals++;
                }
            } else if (c == '.' && !gap && !pointed) {
                pointed = started = true;
            } else if ((c == '+' || c == '-') && !signed) {
                signed = true;
                negative = c == '-';
            } else {
                return money && (c == '$' && !started || c == ',' && count > 0 && !gap && !pointed);
            }
            return true;
        }

        Dec value() {
            return trimmed(negative, digits, decimals);
        }
    }

    /** Measured: the zeros that end the decimals are dropped. */
    private static Dec trimmed(boolean negative, StringBuilder digits, int decimals) {
        int end = digits.length();
        int scale = decimals;
        while (scale > 0 && digits.charAt(end - 1) == '0') {
            end--;
            scale--;
        }
        return signed(negative, new BigInteger(digits.substring(0, end)), scale);
    }

    /**
     * IBM mode: the two formats of the manuals, [sign] [$] number and [$] number [sign, CR or DB],
     * with spaces between the parts and commas between digits only.
     */
    private static final class IbmReader {
        private enum Phase { START, SIGNED, MONEY, WHOLE, COMMA, DECIMALS, GAP, CLOSED }

        final StringBuilder digits = new StringBuilder("0");
        final boolean money;
        final int fault;
        Phase phase = Phase.START;
        int decimals;
        int count;
        boolean signed;
        boolean negative;

        IbmReader(String s, boolean money) {
            this.money = money;
            fault = read(s);
        }

        private int read(String s) {
            for (int i = 0; i < s.length(); i++) {
                boolean credit = s.startsWith("CR", i) || s.startsWith("DB", i);
                char c = credit ? 'C' : s.charAt(i) == 'C' ? '?' : s.charAt(i);
                Phase next = after(c);
                if (next == null) {
                    if (onlyLower(s, "CR") || onlyLower(s, "DB")) {
                        throw new CobolError("CR or DB in lower case: the IBM rule was not established");
                    }
                    return i + 1;
                }
                phase = next;
                note(c);
                if (credit) i++;
            }
            if (count > 18) throw new CobolError("more digits than ARITH(COMPAT) allows");
            return count > 0 && phase != Phase.COMMA ? 0 : s.length() + 1;
        }

        private static boolean onlyLower(String s, String mark) {
            StringBuilder upper = new StringBuilder(s);
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);
                if (c >= 'a' && c <= 'z') upper.setCharAt(i, (char) (c - 32));
            }
            return upper.indexOf(mark) >= 0 && !s.contains(mark);
        }

        /** The phase after c, null when c cannot stand there. */
        private Phase after(char c) {
            boolean read = count > 0 && (phase == Phase.WHOLE || phase == Phase.DECIMALS || phase == Phase.GAP);
            boolean before = phase.compareTo(Phase.WHOLE) < 0;
            if (c == ' ') return before || phase == Phase.CLOSED ? phase : read ? Phase.GAP : null;
            if (isDigit(c)) {
                return phase == Phase.DECIMALS ? phase : phase.compareTo(Phase.DECIMALS) < 0 ? Phase.WHOLE : null;
            }
            if (c == '.') return before || phase == Phase.WHOLE ? Phase.DECIMALS : null;
            if ((c == '+' || c == '-') && phase == Phase.START) return Phase.SIGNED;
            if (c == '+' || c == '-' || c == 'C') return read && !signed ? Phase.CLOSED : null;
            if (money && c == '$') return phase == Phase.START || phase == Phase.SIGNED ? Phase.MONEY : null;
            return money && c == ',' && phase == Phase.WHOLE ? Phase.COMMA : null;
        }

        private void note(char c) {
            if (isDigit(c)) {
                count++;
                digits.append(c);
                if (phase == Phase.DECIMALS) decimals++;
            } else if (c == '+' || c == '-' || c == 'C') {
                signed = true;
                negative = c != '+';
            }
        }

        Dec number() {
            if (fault != 0) throw new CobolError("NUMVAL of a text that is not a number");
            if (count > 15) throw new CobolError("more digits than ARITH(COMPAT) converts exactly");
            return trimmed(negative, digits, decimals);
        }
    }

    /** Outside IBM mode an invalid text gives zero; in IBM mode it stops. */
    static Dec numval(CharSequence s, boolean ibm) {
        if (ibm) return new IbmReader(s.toString(), false).number();
        Reader r = new Reader(s.toString(), false);
        return r.fault != 0 ? Dec.of(0, 0) : r.value();
    }

    /** Measured: outside IBM mode an amount left blank is zero. */
    static Dec numvalC(CharSequence s, boolean ibm) {
        if (ibm) return new IbmReader(s.toString(), true).number();
        Reader r = new Reader(s.toString(), true);
        if (s.chars().allMatch(c -> c == ' ' || c == '$')) return Dec.of(0, 0);
        if (r.fault != 0) throw new CobolError("NUMVAL-C of a text that is not an amount");
        return r.value();
    }

    static Dec testNumval(CharSequence s, boolean ibm) {
        if (!ibm) return Dec.of(new Reader(s.toString(), false).fault, 0);
        int fault = new IbmReader(s.toString(), false).fault;
        // IBM, APAR PH12484: a text without any digit is reported after its end
        return Dec.of(fault != 0 && s.chars().noneMatch(CoboleanText::isDigit) ? s.length() + 1 : fault, 0);
    }

    static Dec numvalCError(CharSequence s, boolean ibm) {
        int fault = ibm ? new IbmReader(s.toString(), true).fault : new Reader(s.toString(), true).fault;
        return Dec.of(fault == 0 ? 0 : 1, 0);
    }
}
