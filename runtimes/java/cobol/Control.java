package cobol;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Paragraphs, jumps, calls, the life of the storage, and the start and the end of the run. */
public final class Control {
    private Control() { }

    public static final Fill SPACES = new Fill(" "), ZEROS = new Fill("0"), HIGH_VALUES = new Fill("\u00ff"),
        EBCDIC_HIGH_VALUES = new Fill("\u009f"), LOW_VALUES = new Fill("\0"), QUOTES = new Fill("\"");
    public static Fill all(String s) { return new Fill(s); }

    // -- storage
    /** Gives an item of the LINKAGE SECTION the address of an argument. */
    public static void bind(Item link, Ref to) { link.st.bind(link, to); }
    /** The CALL has no argument for this item. */
    public static void unbind(Item link) { Storage.move(link, 0, -1); }
    public static void initialize(Ref r) { r.item().init(r.off(), false); }
    /** The initial values again (CANCEL, INITIAL, LOCAL-STORAGE). */
    public static void reset(Item... tops) { for (Item i : tops) i.init(i.off, true); }

    // -- calls to programs that are not here
    /** CALL of a program that was not translated: GnuCOBOL stops when it does not find it.
     *  To run the program for real, replace this call by the Java method that does the work. */
    public static void callExternal(String name) { throw new FatalError("program '" + name + "' not found"); }
    public static void callUnknown() { throw new CobolError("CALL of a program whose name is not in the source"); }

    // -- ON SIZE ERROR
    /** Runs one assignment: false, and the field is unchanged, if the value cannot be computed or does not fit. */
    public static boolean fits(Runnable assignment) {
        try { assignment.run(); return true; } catch (SizeError e) { return false; }
    }

    // -- loops
    /** True. Not a constant, so that javac accepts the statements after an endless loop. */
    public static boolean forever() { return true; }
    public static Iterable<Integer> times(Dec n) { return times(n.toIndex()); }
    public static Iterable<Integer> times(int n) {
        return () -> java.util.stream.IntStream.range(0, Math.max(0, n)).iterator();
    }

    // -- paragraphs
    private static List<Para> paras;
    private static final Map<Para, Integer> place = new HashMap<>();

    public static Para para(Runnable body) { return new Para(body); }
    public static Jump goTo(Para p) { return new Jump(p); }
    public static Jump goBack() { return Jump.BACK; }
    public static Jump stopRun() { return Jump.STOP; }

    /** Paragraphs from `first` to the end of `last`, following GO TO. */
    public static void perform(Para first, Para last) {
        int i = place.get(first);
        while (i < paras.size()) {
            Para p = paras.get(i);
            try { p.body.run(); }
            catch (Jump j) {
                if (j.target == null) throw j;
                i = place.get(j.target);
                continue;
            }
            if (p == last) return;
            i++;
        }
        throw Jump.STOP;
    }
    /** CALL: the paragraphs of another program, until GOBACK. */
    public static void call(Para first, Para last) {
        try { perform(first, last); } catch (Jump j) { if (j != Jump.BACK) throw j; }
    }

    // -- the run
    /** The statement that stopped the program: a paragraph has the name of its method. Only the program is outside a package. */
    private static String where(Throwable e) {
        for (StackTraceElement f : e.getStackTrace())
            if (f.getClassName().indexOf('.') < 0 && !f.getMethodName().contains("$"))
                return "\n  at " + f.getFileName() + ", line " + f.getLineNumber() + ", in " + f.getMethodName();
        return "";
    }

    /** For the script of a job, which needs the whole RETURN-CODE and not the 8 bits that a process returns. */
    private static boolean sayEnding(String ending) {
        String place = System.getenv("COBOLEAN_ENDING");
        if (place == null || place.isEmpty() || ending.isEmpty()) return true;
        try {
            java.nio.file.Files.writeString(java.nio.file.Path.of(place), ending);
            return true;
        } catch (java.io.IOException e) { return false; }
    }

    /** Runs the program, then exits: RETURN-CODE, 1 for an error that stops COBOL too, 77 outside the model. */
    public static void run(String[] args, Storage ws, Runnable main, Para... all) {
        int code = 0;
        String why = null, ending = "code 0";
        Run.ws = ws;
        Console.args = args;
        paras = List.of(all);
        for (Para p : paras) place.put(p, place.size());
        try {
            try {
                ws.ready();
                try { main.run(); }
                catch (Jump j) {
                    if (j.target != null) throw new CobolError("GO TO outside PERFORM");
                    if (ws.ibm && ws.files.stream().anyMatch(CobolFile::sorting)) throw new CobolError("end of the run inside a SORT");
                }
                Files.finishAll(ws);
                if (ws.returnCode() != null) {
                    int whole = ws.returnCode().ref().getInt();
                    code = whole & 255;
                    ending = "code " + whole;
                }
                Run.terminal.finish();
            } catch (FatalError e) {
                Run.terminal.finish();
                Files.finishAll(ws);
                why = "runtime error: " + e.getMessage(); code = 1; ending = "abend";
            }
        } catch (RuntimeException | Error e) {                   // CobolError, SizeError, or a defect of this library
            why = "OUT OF MODEL: " + e.getClass().getSimpleName() + " " + e.getMessage() + where(e); code = 77; ending = "";
            Run.terminal.close();
            try { Files.abandonAll(ws); } catch (RuntimeException f) { why += ", then " + f.getMessage(); }
        }
        try { Console.flush(); } catch (CobolError e) { code = 77; ending = ""; }
        if (why != null) System.err.println(why);
        if (!sayEnding(ending)) code = 77;
        System.exit(code);
    }
}
