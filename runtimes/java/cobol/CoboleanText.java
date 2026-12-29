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

    /** What the PICTURE alone decides: read once for each field, then used for every number. */
    static final class Shape {
        private final String cells;
        private final char floating; // the floating symbol, or 0
        private final boolean odd; // measured: a sign closing a purely floating currency string holds a digit
        private final int point; // first position after the integer part
        private final boolean[] digit; // the positions that take a digit
        private final int digits; // how many they are
        private final int decimals; // and how many after the point
        private final int start; // first position of 9, Z or *, or the length
        private final int nine; // first position of 9, or the length
        private final boolean star;
        private final String wrong; // why no number can be edited, or null

        Shape(String pic) {
            cells = pic.replace("V", "");
            int n = cells.length();
            char f = 0;
            for (char c : new char[] {'-', '+', '$'}) {
                if (cells.indexOf(c) != cells.lastIndexOf(c)) f = c;
            }
            floating = f;
            boolean closing = closes(cells);
            odd = closing && f == '$' && first(cells, "9Z*", -1) < 0;
            point = Math.min(first(pic, ".V", closing && !odd ? n - 1 : n), n);
            digit = new boolean[n];
            int all = 0;
            int after = 0;
            for (int i = 0; i < n; i++) {
                digit[i] = isDigitCell(cells.charAt(i));
                if (digit[i]) all++;
                if (digit[i] && i >= point) after++;
            }
            digits = all;
            decimals = after;
            start = first(cells, "Z*9", n);
            nine = first(cells, "9", n);
            star = cells.indexOf('*') >= 0;
            wrong = wrong(pic);
        }

        private String wrong(String pic) {
            int end = cells.length();
            while (end > 0 && in("+-CRDB", cells.charAt(end - 1))) end--;
            if (end > 1 && end < cells.length() && cells.charAt(end - 1) == '$'
                    && cells.indexOf('$') == end - 1
                    && count(cells.substring(0, end - 1), c -> c != '+' && c != '-') > 0) {
                return "PICTURE with a currency symbol before a closing sign";
            }
            if (floating != 0 && cells.indexOf(floating) >= first(pic, ".V", pic.length())) {
                return "PICTURE floating after the decimal point only";
            }
            return null;
        }
    }

    /** What the PICTURE and the value give before anything is printed. */
    private static final class Edited {
        final Shape shape;
        final String cells;
        final char floating;
        final boolean odd;
        final int point;
        final int[] under; // the digit under each position
        final boolean zero;
        final boolean negative;
        final int firm; // first position that prints
        final Character[] copied; // the byte printed as it is there, for a number whose bytes are not all digits: it counts as a digit; or null

        /** `raw`: the bytes of a number whose bytes are not all digits, or null. */
        Edited(Shape shape, Dec v, Raw raw) {
            this.shape = shape;
            cells = shape.cells;
            floating = shape.floating;
            odd = shape.odd;
            point = shape.point;
            int n = cells.length();
            if (shape.wrong != null) throw new CobolError(shape.wrong);
            copied = raw == null ? null : new Character[n];
            under = new int[n];
            zero = raw == null ? spread(v) : spread(raw);
            negative = raw == null && v.sign() < 0 && !zero;
            int i = 0;
            while (i < n && cells.charAt(i) != '9' && under[i] == 0) i++;
            firm = Math.min(i, point);
        }

        /** The digits of |v|, cut to the decimals of the PICTURE. Are they all zeros? */
        private boolean spread(Dec v) {
            int more = shape.decimals - v.scale();
            if (!v.fitsLong() || v.asLong() == Long.MIN_VALUE || v.scale() < 0 || more > 18) return spreadLarge(v);
            long rest = Math.abs(v.asLong());
            if (more > 0) {
                if (rest > Long.MAX_VALUE / Dec.P[more]) return spreadLarge(v);
                rest *= Dec.P[more];
            } else if (more < 0) rest = more < -18 ? 0 : rest / Dec.P[-more];
            boolean none = true;
            for (int i = under.length - 1; i >= 0 && rest != 0; i--) {
                if (!shape.digit[i]) continue;
                long q = rest / 10;
                under[i] = (int) (rest - q * 10);
                none &= under[i] == 0;
                rest = q;
            }
            return none;
        }

        private boolean spreadLarge(Dec v) {
            BigInteger rest = v.coefficient().abs().multiply(BigInteger.TEN.pow(shape.decimals))
                    .divide(BigInteger.TEN.pow(v.scale()));
            boolean none = true;
            for (int i = under.length - 1; i >= 0; i--) {
                if (!shape.digit[i]) continue;
                BigInteger[] qr = rest.divideAndRemainder(BigInteger.TEN);
                under[i] = qr[1].intValue();
                none &= under[i] == 0;
                rest = qr[0];
            }
            return none;
        }

        /** The same for the bytes of a number whose bytes are not all digits. */
        private boolean spread(Raw raw) {
            int whole = shape.digits - shape.decimals;
            String t = new String(raw.aligned(whole, shape.decimals), java.nio.charset.StandardCharsets.ISO_8859_1);
            if (floating != 0 && !raw.spacesAndDigits()) throw new CobolError("invalid digits");
            if (shape.star && t.replaceFirst("^0+", "").startsWith("B")) throw new CobolError("letter B under an asterisk");
            for (int i = 0, k = 0; i < under.length; i++) {
                if (!shape.digit[i]) continue;
                char c = t.charAt(k);
                if (isDigit(c)) under[i] = c - '0';
                else if (k < whole || in("B+-,/", c)) {
                    under[i] = 1;
                    copied[i] = c == 'B' ? ' ' : c;
                }
                k++;
            }
            return t.chars().allMatch(c -> c == '0');
        }

        /** What an editing symbol prints. */
        char printed(char c) {
            if (c == '$') return '$';
            if (c == '+') return negative ? '-' : '+';
            return negative ? c : ' ';
        }

        /** An insertion character B or comma. */
        private char inserted(int i, char c) {
            if (i < firm) return shape.star && i > shape.start ? '*' : ' ';
            boolean late = i >= point && shape.nine >= i;
            for (int j = 0; j < i && late; j++) late = under[j] == 0;
            return late ? '0' : c == 'B' ? ' ' : ',';
        }

        /** One position, before the floating symbol is dropped in. */
        char cell(int i) {
            char c = cells.charAt(i);
            boolean quiet = i < firm;
            char digit = (char) ('0' + under[i]);
            switch (c) {
                case 'C', 'R', 'D': return printed(c);
                case '0', '/', '.': return c;
                case 'B', ',': return c == 'B' && i > 0 && cells.charAt(i - 1) == 'D' ? printed(c) : inserted(i, c);
                case '9', 'Z', '*': return !quiet ? digit : c == '*' ? '*' : ' ';
                default: break;
            }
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

        private boolean hasCopied() { return copied != null && java.util.Arrays.stream(copied).anyMatch(java.util.Objects::nonNull); }

        /** Drop the floating symbol next to the first printed position. */
        void dropFloat(char[] out) {
            if (hasCopied()) { dropOnSpace(out); return; }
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

    /** For a Shape used once. */
    static String edit(String pic, boolean bwz, Dec v) {
        return new String(edit(new Shape(pic), bwz, v));
    }

    static char[] edit(Shape shape, boolean bwz, Dec v) {
        return edit(new Edited(shape, v, null), bwz);
    }

    /**
     * MOVE of bytes that are not all digits. Before the point such a byte is printed as it is, and it stops the suppression of the zeros;
     * after the point it is a 0, but for `B+-,/`. `B` is a space. A floating symbol falls on the last space before the point.
     */
    static char[] editBytes(Shape shape, boolean bwz, Raw v) {
        return edit(new Edited(shape, null, v), bwz);
    }

    private static char[] edit(Edited e, boolean bwz) {
        char[] out = e.cells.toCharArray();
        if (e.zero && (bwz || e.shape.nine == out.length)) {
            for (int i = 0; i < out.length; i++) out[i] = !e.shape.star ? ' ' : out[i] == '.' ? '.' : '*';
            return out;
        }
        for (int i = 0; i < out.length; i++) {
            out[i] = e.copied != null && e.copied[i] != null && (in("9Z*", out[i]) || out[i] == e.floating) ? e.copied[i] : e.cell(i);
        }
        char head = e.cells.charAt(0);
        int currency = e.cells.indexOf('$');
        if (e.floating != 0) e.dropFloat(out);
        else if (in("+-", head) && currency >= 0 && currency < out.length - 1) out[0] = head;
        return out;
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
        int place = whole;
        for (int i = 0; i < (point < 0 ? text.length() : point); i++) if (isDigit(text.charAt(i))) place--;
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
        if (room > 18) return new BigInteger(new String(field));
        long n = 0;
        for (char c : field) n = n * 10 + c - '0';
        return BigInteger.valueOf(n);
    }

    /** Is {@code s} a minus sign with a value of zero, for a field of these positions? Then: is it made of digits otherwise? */
    static java.util.Optional<Boolean> minusText(String s, int intDigits, int scale) {
        String text = s.substring(skipSpaces(s));
        if (!text.startsWith("-") || fill(text.substring(1), intDigits, scale).signum() != 0) return java.util.Optional.empty();
        return java.util.Optional.of(plain(text.substring(1)));
    }

    private static int skipSpaces(String text) {
        int start = 0;
        while (start < text.length() && isSpace(text.charAt(start))) start++;
        return start;
    }

    /** The number that a text gives to an edited field: 0 if anything but its sign is not made of digits. */
    static Dec numberToEdit(String s) {
        String text = s.substring(skipSpaces(s));
        boolean negative = text.startsWith("-");
        if (negative || text.startsWith("+")) text = text.substring(1);
        if (count(text, CoboleanText::isDigit) > 38) throw new CobolError("more than 38 digits into an edited field");
        if (!plain(text)) return Dec.of(0, 0);
        int point = text.indexOf('.');
        return signed(negative, number(text), point < 0 ? 0 : (int) count(text.substring(point), CoboleanText::isDigit));
    }

    /** Digits, spaces, commas and one point at most. */
    private static boolean plain(String text) {
        return text.indexOf('.') == text.lastIndexOf('.') && text.chars().allMatch(c -> isDigit(c) || isSpace(c) || c == ',' || c == '.');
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
        text = text.substring(skipSpaces(text));
        boolean negative = text.startsWith("-");
        if (negative || text.startsWith("+")) text = text.substring(1);
        BigInteger value = fill(text, intDigits, scale);
        if (negative && value.signum() == 0) throw new CobolError("negative zero");
        if (intDigits + scale != 38 || ibm) return signed(negative, value, scale);
        int point = text.indexOf('.');
        if (plain(text)) {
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
