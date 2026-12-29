package cobol;

import java.io.BufferedInputStream;
import java.io.FileDescriptor;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.Map;

/** The outside of a program: DISPLAY, ACCEPT, the clock, the environment, the command line. TRUSTED, tested. */
public final class Console {
    private Console() { }

    static final OutputStream OUT = new Buffer(new FileOutputStream(FileDescriptor.out));
    static final OutputStream ERR = new FileOutputStream(FileDescriptor.err);
    static final InputStream IN = new BufferedInputStream(new FileInputStream(FileDescriptor.in), 1 << 16);
    /** The arguments of `main`. */
    static String[] args = {};

    /** BufferedOutputStream, without its lock and its growth: one thread writes. */
    private static final class Buffer extends OutputStream {
        private final OutputStream to;
        private final byte[] buf = new byte[1 << 16];
        private int count;

        Buffer(OutputStream to) { this.to = to; }

        private void send() throws IOException {
            if (count > 0) { to.write(buf, 0, count); count = 0; }
        }
        @Override public void write(int b) throws IOException {
            if (count == buf.length) send();
            buf[count++] = (byte) b;
        }
        @Override public void write(byte[] b, int off, int n) throws IOException {
            if (n > buf.length - count) send();
            if (n > buf.length) { to.write(b, off, n); return; }
            System.arraycopy(b, off, buf, count, n);
            count += n;
        }
        @Override public void flush() throws IOException { send(); to.flush(); }
    }

    /** The next line of the standard input without its line feed, null at the end. Shared by ACCEPT and by the files on <stdin>. */
    static String readLine() { return readLine(false); }
    /** Did the last line read have its end? */
    private static boolean ended;

    /** For a file, carriage returns alone at the end of the input are no line. ACCEPT gets them. */
    static String readLine(boolean file) {
        noTerminal();
        StringBuilder s = new StringBuilder();
        try {
            int c = IN.read();
            ended = c == '\n';
            if (c < 0) return null;
            for (; c >= 0 && c != '\n'; c = IN.read()) s.append((char) c);
            ended = c == '\n';
            int last = s.length() - 1;
            // on Windows a line ends with \r\n, and the C library gives \n to a COBOL program
            if (ended && last >= 0 && s.charAt(last) == '\r' && System.lineSeparator().equals("\r\n")) s.setLength(last);
            if (file && c < 0 && s.chars().allMatch(x -> x == '\r')) return null;
        } catch (IOException e) { throw new CobolError("cannot read"); }
        return s.toString();
    }

    static void write(OutputStream o, CharSequence... v) {
        try { for (CharSequence s : v) o.write(s.toString().getBytes(StandardCharsets.ISO_8859_1)); }
        catch (IOException e) { throw new CobolError("cannot write"); }
    }
    /** The screen line in progress. As with GnuCOBOL, it only goes out at its end, or when a terminal waits for an answer:
     * a shell command run in the meantime writes before it. */
    private static final java.io.ByteArrayOutputStream LINE = new java.io.ByteArrayOutputStream();
    /** Is the start of that line still in LINE? */
    private static boolean whole = true;

    static void screen(byte[] b) throws IOException {
        noTerminal();
        int end = b.length;
        while (end > 0 && b[end - 1] != '\n') end--;
        if (end > 0) { LINE.writeTo(OUT); LINE.reset(); OUT.write(b, 0, end); whole = true; }
        LINE.write(b, end, b.length - end);
        if (LINE.size() > 1000) { LINE.writeTo(OUT); LINE.reset(); whole = false; }     // the buffer of the C library would soon be full
    }
    private static void noTerminal() {
        if (Run.terminal.open()) throw new CobolError("a statement for lines while a screen is shown");
    }
    /** Sends the finished lines out. */
    private static void flushLines() {
        try { OUT.flush(); } catch (IOException e) { throw new CobolError("cannot write"); }
    }
    /** Before the program waits for a line: a person must see the question. */
    private static void question() { if (System.console() != null) flush(); }

    static void flush() {
        try { LINE.writeTo(OUT); LINE.reset(); OUT.flush(); } catch (IOException e) { throw new CobolError("cannot write"); }
    }

    // -- DISPLAY

    private static void screen(CharSequence... v) {
        try { screen(String.join("", v).getBytes(StandardCharsets.ISO_8859_1)); }
        catch (IOException e) { throw new CobolError("cannot write"); }
    }
    /** The line is finished: all of it goes out. */
    public static void display(CharSequence... v) {
        noTerminal();
        try {
            if (LINE.size() > 0) { LINE.writeTo(OUT); LINE.reset(); }
            for (CharSequence s : v) OUT.write(s.toString().getBytes(StandardCharsets.ISO_8859_1));
            OUT.write('\n');
        } catch (IOException e) { throw new CobolError("cannot write"); }
        whole = true;
    }
    public static void displayNoAdvancing(CharSequence... v) { screen(v); }
    public static void displayError(CharSequence... v) {
        noTerminal();
        flushLines();
        write(ERR, String.join("", v) + "\n");
    }

    // -- ACCEPT

    /** False if the input ends before the end of the line. */
    public static boolean accept(Ref r) {
        question();
        String s = readLine();
        if (s == null) s = " ";
        if (r.item() instanceof Num n && n.format.zoned() && s.length() > n.size) s = s.substring(0, n.size);
        r.putText(s);
        return ended;
    }

    /** ACCEPT OMITTED: waits for the end of a line. */
    public static void acceptOmitted() { question(); readLine(); }

    // -- environment and command line

    private static int argument;          // the last argument that ACCEPT ... FROM ARGUMENT-VALUE gave

    /** What SET ENVIRONMENT gave: Java cannot change its own environment. */
    private static final Map<String, String> CHANGED = new HashMap<>();

    static String variable(String name) { return CHANGED.getOrDefault(name, System.getenv(name)); }

    public static String environment(CharSequence name) { return outside(variable(Texts.trimRight(name))); }

    public static boolean hasEnvironment(CharSequence name) { return variable(Texts.trimRight(name)) != null; }

    /** SET ENVIRONMENT. The names that begin with COB set how GnuCOBOL runs, and TZ its clock. */
    public static void setEnvironment(CharSequence name, CharSequence value) {
        String n = Texts.trimRight(name), v = Texts.trimRight(value);
        if (n.isEmpty() || !(n + v).chars().allMatch(c -> ' ' <= c && c <= '~') || n.contains("=") || n.startsWith("COB") || n.equals("TZ"))
            throw new CobolError("value of an environment variable");
        CHANGED.put(n, v);
    }

    /** A text given by the system: only ASCII is sure to be the same bytes in COBOL. A space if it is empty. */
    private static String outside(String s) {
        if (s == null || s.isEmpty()) return " ";
        for (int i = 0; i < s.length(); i++) if (s.charAt(i) > 126) throw new CobolError("text of the system that is not ASCII");
        return s;
    }

    public static String commandLine() { return outside(String.join(" ", args)); }
    public static Dec argumentCount() { return Dec.of(args.length, 0); }

    /** ACCEPT ... FROM ARGUMENT-VALUE: the next argument; without any, the field is unchanged and the result is false. */
    public static boolean acceptArgument(Ref r) {
        argument++;
        if (argument <= args.length) r.putText(args[argument - 1].isEmpty() ? "" : outside(args[argument - 1]));
        return argument <= args.length;
    }

    /** DISPLAY n UPON ARGUMENT-NUMBER: the argument that the next ACCEPT ... FROM ARGUMENT-VALUE gives. */
    public static void argumentPosition(Dec n) {
        long k = Texts.integer(n);
        if (k >= 0 && k <= args.length) argument = (int) k - 1;
    }

    // -- clock

    static ZonedDateTime now;

    /** The clock is read once: a run sees a single instant. */
    static ZonedDateTime now() {
        if (now == null) {
            String tz = System.getenv("TZ");        // Java ignores in silence the values that it does not know
            if (tz == null || tz.isEmpty()) now = ZonedDateTime.now(tz == null ? ZoneId.systemDefault() : ZoneId.of("UTC"));
            else try { now = ZonedDateTime.now(ZoneId.of(tz.startsWith(":") ? tz.substring(1) : tz)); }
            catch (DateTimeException e) { throw new CobolError("time zone " + tz); }
        }
        return now;
    }

    private static String time(String format) { return now().format(DateTimeFormatter.ofPattern(format)); }

    /** ACCEPT ... FROM DATE, DAY, TIME, DAY-OF-WEEK. */
    public static String clock(String what) {
        return switch (what) {
            case "DATE8" -> time("yyyyMMdd");
            case "DATE6" -> time("yyMMdd");
            case "DAY7" -> time("yyyyDDD");
            case "DAY5" -> time("yyDDD");
            case "TIME" -> time("HHmmss") + "00";
            case "DAY-OF-WEEK" -> String.valueOf(now().getDayOfWeek().getValue());
            default -> throw new CobolError("clock " + what);
        };
    }

    public static String currentDate() { return time("yyyyMMddHHmmss") + "00" + time("xx"); }

    /** C$SLEEP, CBL_OC_NANOSLEEP: n / perSecond seconds. */
    public static void sleep(Dec n, int perSecond) {
        flushLines();
        Dec ns = n.times(1_000_000_000L).toScale(0, false);
        long t = ns.sign() <= 0 ? 0 : ns.fitsLong() ? ns.asLong() / perSecond : Long.MAX_VALUE;
        try { Thread.sleep(java.time.Duration.ofNanos(t)); }
        catch (InterruptedException e) { throw new CobolError("interrupted"); }
    }

    /** Commands that touch no file. */
    private static final java.util.Set<String> NO_FILES = java.util.Set.of("clear", "cls", "color", "echo", "pause", "printf", "sleep", "stty", "tput");

    /** CALL "SYSTEM": runs a shell command, and stores in r how it ended, as wait() says it (256 times the exit code). */
    public static void runCommand(Ref r, CharSequence command) {
        String c = command.toString().replaceAll("[ \\x00]+\\z", "");
        if (c.isEmpty()) { r.putEnd(1); return; }
        if (c.length() > 4096 || !c.chars().allMatch(x -> x > 0 && x < 127)) throw new CobolError("shell command");
        boolean free = NO_FILES.contains(c.stripLeading().split(" ")[0]) && c.chars().noneMatch(x -> "<>|&;`$()\n".indexOf(x) >= 0);
        if (!free && Run.ws.files.stream().anyMatch(CobolFile::isOpen)) throw new CobolError("shell command while a file is open");
        if (!whole) throw new CobolError("shell command in the middle of a long screen line");
        flushLines();
        Run.terminal.leave();
        int code;
        ProcessBuilder shell = new ProcessBuilder("/bin/sh", "-c", c).inheritIO();
        shell.environment().putAll(CHANGED);
        try { code = shell.start().waitFor(); }
        catch (IOException | InterruptedException e) { throw new CobolError("shell command: " + e.getMessage()); }
        Run.terminal.back();
        if (code > 128) throw new CobolError("shell command that a signal may have stopped");    // Java does not tell it from exit code 128 + n
        r.putEnd(256L * code);
    }
}
