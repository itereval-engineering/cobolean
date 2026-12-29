package cobol;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/** Full-screen DISPLAY and ACCEPT. The program sends commands (cobolean/parser/terminal.py writes them), such as
 *  <pre>
 *  SCREEN DISPLAY <0 LINE 5 COL 3 HIGHLIGHT; <1 LINE 6 COL <2
 *  SCREEN ACCEPT >0 LINE 7 COL 3 PROMPT=_; STATUS >1
 *  </pre>
 *  where `<k` is the k-th value sent and `>k` the k-th area to fill. Outside the proof, like the terminal itself: the theorem holds
 *  whatever is typed. Same behaviour as runtimes/python/terminal.py, measured on GnuCOBOL 3.1.2 in a simulated terminal. */
final class Terminal implements Outside {
    /** Keys that end an ACCEPT, with their CRT STATUS. */
    private static final Map<String, Integer> STATUS = new HashMap<>(Map.of("KEY_BTAB", 2008));
    static { for (int n = 1; n <= 64; n++) STATUS.put("KEY_F(" + n + ")", 1000 + n); }
    private static final Set<String> ENTER = Set.of("\n", "\r", "KEY_ENTER"), JUMPS = Set.of("KEY_UP", "KEY_DOWN", "KEY_HOME", "KEY_END"),
        BACKSPACE = Set.of("\177", "\b", "KEY_BACKSPACE");
    private static final Map<String, String> LOOKS = Map.of("HIGHLIGHT", ";1", "LOWLIGHT", ";2", "UNDERLINE", ";4", "BLINK", ";5", "REVERSE", ";7");
    /** The colours of COBOL, in its order, as the terminal numbers them. */
    private static final int[] COLOURS = {0, 4, 2, 6, 1, 5, 3, 7};

    private static String characters(Passed p) { return new String(p.data(), StandardCharsets.ISO_8859_1); }
    private static boolean digits(String s) { return !s.isEmpty() && s.chars().allMatch(c -> c >= '0' && c <= '9'); }

    /** One field of a command. */
    private static final class Shown {
        String text, erase, prompt, update;
        int area = -1, line, col, fg = 7, bg;       // line and col: 0 if not given
        boolean top, zero, here = true;             // a line 0 is written; a column 0; no position: after the field before
        final List<String> looks = new ArrayList<>();
        final Set<String> options = new HashSet<>();

        Shown(String[] words, List<Passed> given) {
            for (int i = 0; i < words.length; i++) {
                String w = words[i];
                if (w.matches("(>\\d+)?=?(<\\d+)?")) {
                    int from = w.indexOf('<');
                    if (w.startsWith(">")) area = Integer.parseInt(w.substring(1, w.contains("=") ? w.indexOf('=') : w.length()));
                    if (from >= 0) text = characters(given.get(Integer.parseInt(w.substring(from + 1))));
                }
                else if (w.equals("LINE")) { line = number(words[++i], given); top |= line == 0; here = false; }
                else if (w.equals("COL")) { col = number(words[++i], given); zero = true; here = false; }
                else if (w.equals("AT4") || w.equals("AT6")) {
                    int n = number(words[++i], given), part = w.equals("AT4") ? 100 : 1000;
                    line = n / part; col = n % part; zero = true; top = line == 0 && col > 0; here = false;
                }
                else if (LOOKS.containsKey(w)) looks.add(w);
                else if (w.startsWith("FG=")) fg = colour(w, given, 7);
                else if (w.startsWith("BG=")) bg = colour(w, given, 0);
                else if (w.startsWith("PROMPT=")) prompt = w.substring(7).replace("SPACE", " ");
                else if (w.startsWith("UPDATE=")) update = characters(given.get(Integer.parseInt(w.substring(8))));
                else if (w.startsWith("ERASE") || w.startsWith("BLANK")) erase = w;
                else options.add(w);
            }
        }
        /** GnuCOBOL has no colour above 7. */
        private static int colour(String word, List<Passed> given, int usual) {
            int n = number(word.substring(3), given);
            return n < 8 ? n : usual;
        }
        private static int number(String word, List<Passed> given) {
            if (!word.startsWith("<")) return Integer.parseInt(word);
            String[] w = word.substring(1).split("\\+");
            String s = characters(given.get(Integer.parseInt(w[0])));
            if (!digits(s) || s.length() > 9) throw new CobolError("a position that is not a number");
            return Integer.parseInt(s) + (w.length > 1 ? Integer.parseInt(w[1]) : 0);
        }
        boolean has(String option) { return options.contains(option); }
        boolean over(Shown b) {
            return text != null && b.text != null && !text.isEmpty() && !b.text.isEmpty()
                && line == b.line && col < b.col + b.text.length() && b.col < col + text.length();
        }
    }

    private static boolean inserting;               // the key Insert was pressed; it lasts as long as the program

    /** A field that a person types: its characters, with a zero byte where nothing was typed yet. */
    private static class Entry {
        final Shown field;
        final char blank;
        final StringBuilder text;
        boolean number;
        int at;

        Entry(Shown field, String text, boolean number, char blank) {
            this.field = field; this.text = new StringBuilder(text); this.number = number; this.blank = blank;
        }
        final int size() { return text.length(); }
        /** The key Backspace has no effect. */
        boolean stays() { return at == 0; }
        final boolean plainNumber() { return number && !field.has("EDITED"); }

        String shown() {
            if (field.has("NOECHO")) return " ".repeat(size());
            String s = text.toString();
            boolean secure = field.has("SECURE");
            if (plainNumber()) {
                int seen = secure ? s.length() - s.replaceAll("0+\\z", "").length() : 0;    // GnuCOBOL shows these zeros
                if (seen > 0) return "*".repeat(s.length() - seen) + "0".repeat(seen);
                s = s.replace('\0', '0');
            }
            else s = s.replace('\0', ' ').replaceAll(" +\\z", "");
            return (secure ? "*".repeat(s.length()) : s) + String.valueOf(blank).repeat(size() - s.length());
        }
        void delete(int i) {
            if (number && (field.has("SECURE") || field.has("NOECHO"))) throw new CobolError("a digit deleted in a hidden number");
            for (int j = i; j < size(); j++) if (text.charAt(j) == 0) text.setCharAt(j, ' ');
            text.deleteCharAt(i).append(plainNumber() ? '0' : ' ');
        }
        /** A character typed. True if it was the last one of the field. */
        boolean type(char typed) {
            char c = field.has("UPPER") ? Character.toUpperCase(typed) : field.has("LOWER") ? Character.toLowerCase(typed) : typed;
            if (number && (c < '0' || c > '9')) return false;
            if (inserting && (c == ' ' || number && text.indexOf(" ") >= 0))
                throw new CobolError("a space inserted in a field, or a digit where others were deleted");
            char end = text.charAt(size() - 1);
            if (inserting && size() > 1 && !number && end != ' ' && end != 0) return false;             // nothing falls off the end
            if (inserting) { text.insert(at, c); text.setLength(size() - 1); } else text.setCharAt(at, c);
            boolean last = at == size() - 1;
            if (!last) at++;
            return last;
        }
        /** To the first character that is not a space, then to the start of the field. */
        void home() {
            int first = 0;
            while (first < size() && (text.charAt(first) == ' ' || text.charAt(first) == 0)) first++;
            at = first < size() && first != at ? first : 0;
        }
        /** After the last character that is not a space, then to the end of the field. */
        void end() {
            int typed = size();
            while (typed > 0 && (text.charAt(typed - 1) == ' ' || text.charAt(typed - 1) == 0)) typed--;
            if (text.substring(0, typed).indexOf(0) >= 0) throw new CobolError("the key End in a field typed from its middle");
            at = typed > 0 && at != typed && typed < size() ? typed : size() - 1;
        }
        /** The characters to store: as typed, or a number aligned on the right. */
        String value() {
            String s = text.toString().replace('\0', ' '), d = s.replace(" ", "");
            return number ? "0".repeat(s.length() - d.length()) + d : s;
        }
    }

    /** A field of the SCREEN SECTION. Its cells keep what the screen shows: a space that was typed is not a space to fill. */
    private static class FormEntry extends Entry {
        private String cells;

        FormEntry(Shown field, boolean number, char blank) { super(field, field.text, number, blank); redraw(); }

        final void redraw() { cells = number ? text.toString() : text.toString().replace(' ', blank); }

        @Override String shown() { return field.has("NOECHO") ? " ".repeat(size()) : field.has("SECURE") ? "*".repeat(size()) : cells; }

        @Override void delete(int i) {
            super.delete(i);
            String before = cells.substring(0, i);  // not drawn again
            redraw();
            cells = before + cells.substring(i);
        }
        /** A number takes a sign, until the field is left. */
        @Override boolean type(char c) {
            if (inserting) throw new CobolError("a character inserted in a field of the SCREEN SECTION");
            if (number && "0123456789+-".indexOf(c) < 0) return false;
            boolean number = this.number;
            int at = this.at;
            this.number = false;
            boolean last = super.type(c);
            this.number = number;
            cells = cells.substring(0, at) + text.charAt(at) + cells.substring(at + 1);
            return last;
        }
        final boolean signed() { return number && !digits(text.toString()); }
        /** What GnuCOBOL makes of a sign, for the keys that leave the field in another way than Tab, is not known. */
        void unsigned() { if (signed()) throw new CobolError("a number left with a sign"); }

        /** A number is put back in its form: its digits, on the right. */
        void leave() {
            if (!signed()) return;
            String d = text.toString().replaceAll("[+-]", "");
            if (d.matches("[0 ]*") || d.length() < size() - 1) throw new CobolError("a number left with two signs, or with a sign and no digit but 0");
            text.replace(0, size(), "0".repeat(size() - d.length()) + d);
            redraw();
        }
        /** Where the field starts: at its end for a number, when characters are inserted. */
        void enter(boolean last, boolean start) { at = last || inserting && number && !start ? size() - 1 : 0; }

        /** REQUIRED: something is typed. FULL: nothing, or the whole field. */
        boolean complete() {
            boolean empty = text.toString().matches(number ? "[ 0]*" : " *");
            return !(field.has("REQUIRED") && empty || field.has("FULL") && !empty && text.charAt(size() - 1) == ' ');
        }
    }

    /** A number with decimals: GnuCOBOL takes its digits for a whole number each time the field is put back in its form. */
    private static final class ScaledEntry extends FormEntry {
        private final int scale;

        ScaledEntry(Shown field, int scale, char blank) { super(field, true, blank); this.scale = scale; }

        @Override void leave() {
            if (signed()) throw new CobolError("a number with decimals left with a sign");
            String s = text + "0".repeat(scale);
            text.replace(0, size(), s.substring(s.length() - size()));
            redraw();
        }
    }

    /** A field whose PICTURE holds Z, 9, commas and a point. */
    private static final class EditedEntry extends FormEntry {
        private final Edited kind;
        private final char point;
        private final int before;                   // where the point is, -1 without decimals
        private boolean right = true;

        EditedEntry(Shown field, Edited kind, char blank) {
            super(field, false, blank);
            this.kind = kind; point = kind.comma ? ',' : '.'; before = kind.picture.indexOf(point);
        }
        @Override boolean type(char c) {
            if (c == point && before >= 0) {        // what is typed so far is edited, then come the decimals
                leave();
                at = before + 1;
            }
            if ("+-".indexOf(c) >= 0 && at != before) throw new CobolError("a sign typed in an edited field");
            return c >= '0' && c <= '9' && at != before && super.type(c);
        }
        /** What is typed is edited again, unless a space is left between two digits or a comma comes first: then Enter does not leave the field. */
        @Override void leave() {
            String s = text.toString().replaceAll("^ +| +$", "");
            right = s.indexOf(' ') < 0 && !s.startsWith(kind.comma ? "." : ",");
            if (!right) return;
            int cut = s.indexOf(point);
            String whole = (cut < 0 ? s : s.substring(0, cut)).replaceAll("[.,]", ""), decimals = cut < 0 ? "" : s.substring(cut + 1).replaceAll("[.,]", "");
            Dec v = Dec.of(new java.math.BigInteger("0" + whole + decimals), decimals.length());
            text.replace(0, size(), Edited.point(CoboleanText.edit(Edited.point(kind.picture, kind.comma), false, v), kind.comma));
            redraw();
        }
        @Override boolean stays() { return super.stays() || text.charAt(at - 1) == point; }
        @Override boolean complete() { return right && super.complete(); }
    }

    private static FormEntry formEntry(Shown f, Item kind, char blank) {
        if (kind instanceof Edited e) return new EditedEntry(f, e, blank);
        if (kind instanceof Num n && n.scale > 0) return new ScaledEntry(f, n.scale, blank);
        return new FormEntry(f, kind instanceof Num, blank);
    }

    private Glass glass;                            // null until a first command opens it
    private int key;                                // how the last ACCEPT ended, as CRT STATUS says it
    private boolean shownLast, wrapped;             // the last command was a DISPLAY: the end waits for a key; it went to the next line
    private int afterLine, afterCol;                // where the last DISPLAY stopped
    private int typed;                              // the column where the last ACCEPT stopped, -1 if it is not known

    boolean open() { return glass != null; }

    // -- commands
    @Override public Answer ask(String command, List<Passed> given, List<Item> areas) {
        String[] parts = command.substring(7).split(" ", 2);
        String verb = parts[0].replace(";", ""), rest = parts.length > 1 ? parts[1] : "";
        List<byte[]> out = new ArrayList<>(java.util.Collections.nCopies(areas.size(), null));
        if (verb.equals("ACTIVE")) return new Answer(open(), out);
        if (verb.equals("KEY")) { out.set(0, bytes("%04d".formatted(key))); return new Answer(false, out); }
        if (verb.equals("UNKNOWN")) throw new CobolError("a screen shows a field that holds no characters");
        if (glass == null) { Console.flush(); glass = new Glass(); }
        for (Passed p : given) check(p);
        List<Shown> fields = new ArrayList<>();
        Shown status = null;
        if (!rest.isEmpty() && !verb.equals("PLAIN"))
            for (String s : rest.split("; ")) {
                Shown f = new Shown(s.split(" "), given);
                if (f.has("STATUS")) status = f; else fields.add(f);
            }
        boolean shows = verb.equals("PLAIN") || verb.equals("DISPLAY");
        switch (verb) {
            case "PLAIN" -> {
                String[] words = rest.split(" ");
                for (int i = 1; i < words.length; i++) {        // each one over the one before
                    afterLine = afterCol = 0;
                    show(new Shown(new String[] {words[i]}, given));
                }
                if (words[0].equals("NEXT-LINE")) glass.move(1, 0);
            }
            case "DISPLAY" -> fields.forEach(this::show);
            case "PAUSE" -> {
                if (fields.isEmpty() || fields.get(0).here) glass.move(0, 0); else go(fields.get(0), false);
                pause();
            }
            case "ACCEPT" -> accept(fields.get(0), areas, out);
            default -> fill(fields, areas, out);
        }
        shownLast = shows;
        if (status != null) out.set(status.area, bytes("%04d".formatted(key)));
        glass.refresh();
        return new Answer(!shows && key != 0, out);
    }
    private static byte[] bytes(String s) { return s.getBytes(StandardCharsets.ISO_8859_1); }

    /** GnuCOBOL shows something else for a number whose characters are not digits. */
    private static void check(Passed p) {
        if (!(p.field() instanceof Num n) || n.format != GnuFormats.DISPLAY) return;
        String s = characters(p);
        if (!digits(n.signed ? s.substring(0, s.length() - 1) : s) && !(n.signed && s.length() == 1))
            throw new CobolError("a number that holds no digits on a screen");
    }

    /** Gives the terminal back, after an error too. */
    void close() { if (glass != null) { glass.close(); glass = null; } }
    /** Around a shell command. */
    void leave() { if (glass != null) glass.leave(); }
    void back() { if (glass != null) { glass.start(); glass.refresh(); } }

    /** The end of the program: what it showed last stays until a key is pressed. */
    void finish() {
        if (glass == null) return;
        if (shownLast) {
            glass.clearLine(glass.y, glass.x, "0");
            if (glass.y + 1 < glass.lines) {        // our own words, as wide as the message of GnuCOBOL: the cursor ends at the same place
                glass.move(glass.y + 1, 0);
                glass.put("%-43s".formatted("Program finished. Press any key to close."), colour(7, 0));
            }
            pause();
        }
        close();
    }

    // -- showing
    private String colour(int fg, int bg) { return glass.colours ? "0;3" + COLOURS[fg] + ";4" + COLOURS[bg] : "0"; }
    private String look(Shown f) { return colour(f.fg, f.bg) + f.looks.stream().map(LOOKS::get).distinct().sorted().collect(Collectors.joining()); }

    /** Moves to the position of a field: a line alone starts at column 1, a column alone is on line 1. */
    private void go(Shown f, boolean typing) {
        if (f.here || f.line == 0 && f.col == 0) { glass.move(typing ? 0 : afterLine, typing ? 0 : afterCol); return; }
        if (f.top) throw new CobolError("line 0 of the screen");
        int line = Math.max(f.line, 1), col = Math.max(f.col, 1);
        if (f.col == 0 && f.zero) {
            if (!typing && wrapped) throw new CobolError("a DISPLAY without a column after one on two lines");
            if (typing && typed < 0) throw new CobolError("an ACCEPT without a column after the ACCEPT of a screen");
            col = (typing ? typed : afterCol) + 1;
        }
        if (line > glass.lines || col > glass.cols) throw new CobolError("position outside the screen");
        glass.move(line - 1, col - 1);
    }

    /** ERASE and BLANK, before the field is shown. */
    private void clear(Shown f) {
        String look = colour(f.fg, f.bg);
        switch (f.erase) {
            case "BLANK-SCREEN" -> glass.clear(look);
            case "ERASE-SCREEN" -> { for (int i = glass.y; i < glass.lines; i++) glass.clearLine(i, i == glass.y ? glass.x : 0, look); }
            default -> glass.clearLine(glass.y, f.erase.equals("BLANK-LINE") ? 0 : glass.x, look);
        }
    }

    private void show(Shown f) {
        go(f, false);
        if (f.erase != null) clear(f);
        boolean nothing = f.has("NOTHING");
        if (nothing && "BLANK-SCREEN".equals(f.erase)) { glass.move(0, 0); afterLine = afterCol = 0; }
        if (f.text == null || nothing) return;
        int line = glass.y;
        write(f.has("SECURE") ? "*".repeat(f.text.length()) : f.text, look(f));
        wrapped = glass.y != line; afterLine = glass.y; afterCol = glass.x;
    }

    private void write(String text, String look) {
        if (!text.chars().allMatch(c -> c >= ' ' && c <= '~')) throw new CobolError("a character that the screen shows in its own way");
        if (text.length() > (glass.lines - glass.y) * glass.cols - glass.x) throw new CobolError("text past the end of the screen");
        glass.put(text, look);
    }

    // -- typing
    private static final Map<String, Integer> PAUSES = new HashMap<>(STATUS);
    static {
        PAUSES.putAll(Map.of("\t", 2007, "KEY_LEFT", 2009, "KEY_RIGHT", 2010, "KEY_IC", 2011, "KEY_DC", 2012, "KEY_HOME", 2014, "KEY_END", 2015));
        for (String k : BACKSPACE) PAUSES.put(k, 2013);
        for (String k : ENTER) PAUSES.put(k, 0);
    }
    /** ACCEPT OMITTED, and the end of the program: until a key that ends an ACCEPT. */
    private void pause() {
        String k = glass.key();
        while (!PAUSES.containsKey(k)) k = glass.key();
        key = PAUSES.get(k);
    }

    private void draw(Entry e, int line, int col) {
        glass.move(line, col);
        write(e.shown(), look(e.field));
        glass.move(line, col + e.at);
    }
    private void draw(Entry e) { draw(e, e.field.line - 1, e.field.col - 1); }

    /** A key that changes the field, or moves inside it. True after the last character of the field. */
    private static boolean edit(Entry e, String k) {
        char c = k.charAt(0);
        if (BACKSPACE.contains(k)) { if (!e.stays()) e.delete(--e.at); }
        else if (k.length() == 1 && c >= ' ' && c <= '~') return e.type(c);
        else if (k.length() == 1) throw new CobolError("a key whose effect is not known");
        else switch (k) {
            case "KEY_LEFT" -> e.at = Math.max(e.at - 1, 0);
            case "KEY_RIGHT" -> e.at = Math.min(e.at + 1, e.size() - 1);
            case "KEY_IC" -> inserting = !inserting;
            case "KEY_DC" -> {
                if (e instanceof EditedEntry) throw new CobolError("the key Delete in an edited field");
                e.delete(e.at);
            }
            default -> { }
        }
        return false;
    }

    /** ACCEPT of one field. */
    private void accept(Shown f, List<Item> areas, List<byte[]> out) {
        int size = areas.get(f.area).size;
        boolean number = areas.get(f.area) instanceof Num, auto = f.has("AUTO");
        go(f, true);
        int line = glass.y, col = glass.x;
        if (col + size > glass.cols) throw new CobolError("a field typed on two lines");
        char blank = number && !f.has("EDITED") ? '0' : f.prompt == null || f.prompt.isEmpty() ? ' ' : f.prompt.charAt(0);
        Entry e = new Entry(f, f.update != null ? f.update : "\0".repeat(size), number, blank);
        String k;
        while (true) {
            draw(e, line, col);
            k = glass.key();
            Integer end = k.equals("\t") ? Integer.valueOf(2007) : ENTER.contains(k) ? Integer.valueOf(0) : STATUS.get(k);
            if (end == null && auto && k.equals("KEY_LEFT") && e.at == 0) end = 2009;
            if (end == null && auto && k.equals("KEY_RIGHT") && e.at == size - 1) end = 2010;
            if (end != null) { key = end; break; }
            if (k.equals("KEY_HOME")) e.home();
            else if (k.equals("KEY_END")) e.end();
            else if (edit(e, k) && auto) { key = 0; break; }
        }
        if (k.length() == 1 && k.charAt(0) >= ' ' && !BACKSPACE.contains(k)) {      // GnuCOBOL writes the last character alone
            glass.move(line, col + size - 1);
            write(f.has("NOECHO") ? " " : f.has("SECURE") ? "*" : e.text.substring(size - 1), look(f));
        }
        else draw(e, line, col);
        typed = col + size;
        out.set(f.area, bytes(e.value()));
    }

    /** ACCEPT of a screen: the fields are typed from top to bottom. */
    private void fill(List<Shown> fields, List<Item> areas, List<byte[]> out) {
        int line = afterLine, col = afterCol;
        fields.forEach(this::show);
        afterLine = line; afterCol = col;
        List<FormEntry> entries = new ArrayList<>();
        for (int i = 0; i < fields.size(); i++) {
            Shown f = fields.get(i);
            if (f.area < 0) continue;
            boolean number = areas.get(f.area) instanceof Num;
            if (number && !digits(f.text)) throw new CobolError("a screen field that is not a number");
            if (f.col - 1 + f.text.length() > glass.cols) throw new CobolError("a field typed on two lines");
            if (fields.subList(i + 1, fields.size()).stream().anyMatch(f::over))        // one before is only hidden
                throw new CobolError("fields of a screen one over the other");
            entries.add(formEntry(f, areas.get(f.area), f.prompt == null || f.prompt.isEmpty() ? '_' : f.prompt.charAt(0)));
        }
        entries.sort(Comparator.comparingInt((FormEntry e) -> e.field.line).thenComparingInt(e -> e.field.col));
        key = entries.isEmpty() ? 0 : fillEntries(entries);
        typed = -1;
        for (FormEntry e : entries) out.set(e.field.area, bytes(e.text.toString()));
    }

    private int fillEntries(List<FormEntry> entries) {
        entries.forEach(this::draw);
        int i = 0, n = entries.size();
        entries.get(0).enter(false, false);
        while (true) {
            FormEntry e = entries.get(i);
            draw(e);
            String k = glass.key();
            boolean function = STATUS.containsKey(k) && !k.equals("KEY_BTAB");
            int step = 0;
            if (JUMPS.contains(k) || function) e.unsigned();
            if (ENTER.contains(k)) {
                if (!(e instanceof EditedEntry || e instanceof ScaledEntry)) { e.leave(); draw(e); }
                if (entries.stream().allMatch(x -> { x.leave(); draw(x); return x.complete(); })) return 0;    // up to the first one refused
            }
            else if (function) return STATUS.get(k);
            else if (k.equals("KEY_BTAB") || k.equals("KEY_LEFT") && e.at == 0) step = -1;
            else if (k.equals("\t")) step = 1;
            else if (JUMPS.contains(k)) {
                e.leave();
                draw(e);
                i = jump(entries, i, k);
                entries.get(i).enter(false, k.equals("KEY_HOME") || k.equals("KEY_END"));
            }
            else if (k.equals("KEY_RIGHT") && e.at == e.size() - 1) step = 1;
            else if (edit(e, k) && e.field.has("AUTO")) {
                draw(e);
                step = 1;
                e.unsigned();
                if (i == n - 1) return 0;
            }
            if (step != 0) {
                e.leave();
                draw(e);
                i = Math.floorMod(i + step, n);
                entries.get(i).enter(k.equals("KEY_LEFT"), false);
            }
        }
    }

    /** Home and End: the first field and the last. The arrows: the first field of the next line that has one, or of the line before. */
    private static int jump(List<FormEntry> entries, int i, String k) {
        if (k.equals("KEY_HOME")) return 0;
        if (k.equals("KEY_END")) return entries.size() - 1;
        List<Integer> lines = entries.stream().map(e -> e.field.line).distinct().toList();      // they are sorted
        int line = lines.get(Math.floorMod(lines.indexOf(entries.get(i).field.line) + (k.equals("KEY_DOWN") ? 1 : -1), lines.size()));
        int j = 0;
        while (entries.get(j).field.line != line) j++;
        return j;
    }
}
