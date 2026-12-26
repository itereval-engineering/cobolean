package cobol;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

/** The terminal itself: a grid of characters, sent with the ANSI sequences, and the keys that are read. No dependency: `stty` sets it. */
final class Glass {
    /** The end of a sequence `ESC [ ...` or `ESC O ...` -> the key, with the names of curses. */
    private static final Map<String, String> KEYS = new HashMap<>(Map.of("A", "UP", "B", "DOWN", "C", "RIGHT", "D", "LEFT", "H", "HOME", "F", "END",
        "Z", "BTAB", "M", "ENTER"));
    static {
        String[] numbered = {"HOME", "IC", "DC", "END", "PPAGE", "NPAGE", "HOME", "END"};
        for (int i = 0; i < 8; i++) KEYS.put(i + 1 + "~", numbered[i]);
        for (int i = 1; i <= 4; i++) KEYS.put("" + "OPQRS".charAt(i), "F(" + i + ")");
        int[] codes = {11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 23, 24};
        for (int i = 0; i < 12; i++) KEYS.put(codes[i] + "~", "F(" + (i + 1) + ")");
    }
    private static final String PLAIN = "0";

    final int lines, cols;
    final boolean colours;
    int y, x;
    private final boolean another;                  // the terminal has a second screen for such programs
    private final String settings;                  // of the terminal, null if it is not one
    private final char[][] chars, sent;             // what the program shows, and what the terminal has
    private final String[][] looks, sentLooks;      // the numbers of a sequence `ESC [ ... m`
    private final Thread onExit = new Thread(this::restore);

    Glass() {
        String term = System.getenv("TERM");
        if (term == null || term.isEmpty() || term.equals("unknown") || term.equals("dumb"))
            throw new FatalError("Error opening terminal: " + (term == null || term.isEmpty() ? "unknown" : term) + ".");
        boolean old = term.startsWith("vt1") || term.startsWith("vt2");
        colours = !old && !term.endsWith("-m") && !term.endsWith("mono");
        another = !old && !term.startsWith("linux");
        String size = stty("size");
        String[] n = size == null || !size.matches("[1-9]\\d* [1-9]\\d*") ? new String[] {"24", "80"} : size.split(" ");
        lines = Integer.parseInt(n[0]); cols = Integer.parseInt(n[1]);
        chars = new char[lines][cols]; sent = new char[lines][cols]; looks = new String[lines][cols]; sentLooks = new String[lines][cols];
        settings = stty("-g");
        Runtime.getRuntime().addShutdownHook(onExit);
        clear(PLAIN);
        start();
    }

    /** Runs stty on the terminal of the program. Null if there is none. */
    private static String stty(String... options) {
        String[] command = new String[options.length + 1];
        command[0] = "stty";
        System.arraycopy(options, 0, command, 1, options.length);
        try {
            Process p = new ProcessBuilder(command).redirectInput(ProcessBuilder.Redirect.INHERIT).redirectError(ProcessBuilder.Redirect.DISCARD).start();
            String out = new String(p.getInputStream().readAllBytes(), StandardCharsets.ISO_8859_1).strip();
            return p.waitFor() == 0 ? out : null;
        }
        catch (IOException e) { throw new CobolError("no terminal for a full screen: the command stty is missing"); }
        catch (InterruptedException e) { throw new CobolError("interrupted"); }
    }

    private static void send(CharSequence s) {
        Console.write(Console.OUT, s);
        try { Console.OUT.flush(); } catch (IOException e) { throw new CobolError("cannot write"); }
    }

    /** Takes the terminal: at the start, and after a shell command. A key is waited for by tenths of a second, to tell Escape alone. */
    void start() {
        if (settings != null) stty("-icanon", "-echo", "-icrnl", "min", "0", "time", "1");
        send((another ? "\33[?1049h" : "") + "\33[?1h\33=\33[0m\33[H\33[2J");
        for (int i = 0; i < lines; i++) { Arrays.fill(sent[i], ' '); Arrays.fill(sentLooks[i], PLAIN); }
    }

    /** Gives it back. */
    private void restore() {
        send("\33[0m\33[" + lines + ";1H\33[?1l\33>" + (another ? "\33[?1049l" : ""));
        if (settings != null) stty(settings);
    }
    void leave() { restore(); }
    void close() {
        restore();
        try { Runtime.getRuntime().removeShutdownHook(onExit); } catch (IllegalStateException e) { return; }    // the run is ending
    }

    void move(int line, int col) { y = line; x = col; }

    /** Writes from the cursor. After the last column it goes to the next line; it stays on the last place of the screen. */
    void put(String text, String look) {
        for (int i = 0; i < text.length(); i++) {
            chars[y][x] = text.charAt(i); looks[y][x] = look;
            if (++x < cols) continue;
            if (y + 1 < lines) { x = 0; y++; } else x = cols - 1;
        }
    }
    void clear(String look) { for (int i = 0; i < lines; i++) clearLine(i, 0, look); }
    void clearLine(int line, int from, String look) {
        Arrays.fill(chars[line], from, cols, ' '); Arrays.fill(looks[line], from, cols, look);
    }

    /** Sends what changed, and puts the cursor in its place. */
    void refresh() {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < lines; i++) {
            String look = null;                     // null: the cursor of the terminal is not here
            for (int j = 0; j < cols; j++) {
                if (chars[i][j] == sent[i][j] && looks[i][j].equals(sentLooks[i][j])) { look = null; continue; }
                if (look == null) s.append("\33[").append(i + 1).append(';').append(j + 1).append('H');
                if (!looks[i][j].equals(look)) s.append("\33[").append(look = looks[i][j]).append('m');
                s.append(sent[i][j] = chars[i][j]);
                sentLooks[i][j] = look;
            }
        }
        send(s.append("\33[0m\33[").append(y + 1).append(';').append(x + 1).append('H'));
    }

    /** The next byte; -1 if nothing comes for a tenth of a second. */
    private int read() {
        try {
            int c = Console.IN.read();
            if (c < 0 && settings == null) throw new CobolError("the keyboard is closed");
            return c;
        } catch (IOException e) { throw new CobolError("cannot read"); }
    }

    /** A character, or the name of a key ("KEY_LEFT"). */
    String key() {
        refresh();
        int c = read();
        while (c < 0) c = read();
        if (c != 27) return String.valueOf((char) c);
        for (int i = 0; i < 10 && (c = read()) < 0; i++);
        if (c != '[' && c != 'O') return "\33";
        StringBuilder s = new StringBuilder();
        do s.append((char) (c = read())); while (c >= '0' && c <= ';');
        String name = KEYS.get(s.toString());
        return name == null ? "\33" : "KEY_" + name;
    }
}
