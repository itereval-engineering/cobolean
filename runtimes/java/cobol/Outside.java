package cobol;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** What answers EXEC SQL and EXEC CICS: a class named by the environment variable COBOLEAN_OUTSIDE. */
public interface Outside {
    /** An argument of a command: its bytes, and the field they come from (null for a literal or an expression). */
    record Passed(byte[] data, Item field) { }
    /** `ends`: the program ends there. `areas`: the new content of each field that the command fills, or null. */
    record Answer(boolean ends, List<byte[]> areas) { }

    Answer ask(String command, List<Passed> given, List<Item> areas);

    /** Sends a command with its n first arguments (Ref, CharSequence or Dec), and fills the others (Ref) with the answer. */
    static boolean exchange(String command, int n, Object... args) {
        List<Passed> given = new ArrayList<>();
        List<Item> into = new ArrayList<>();
        for (int i = 0; i < args.length; i++)
            if (i >= n) into.add(((Ref) args[i]).item());
            else given.add(switch (args[i]) {
                case Ref r -> new Passed(r.text().getBytes(StandardCharsets.ISO_8859_1), r.item());
                case CharSequence s -> new Passed(s.toString().getBytes(StandardCharsets.ISO_8859_1), null);
                case Dec d when d.isInteger() -> new Passed(d.coefficient().toString().getBytes(StandardCharsets.ISO_8859_1), null);
                case Integer d -> new Passed(d.toString().getBytes(StandardCharsets.ISO_8859_1), null);
                default -> throw new CobolError("argument of a command");
            });
        boolean screen = command.startsWith("SCREEN "), details = command.equals("FILE DETAILS");
        if (!screen && !details && Run.outside == null) {
            String name = System.getenv("COBOLEAN_OUTSIDE");
            if (name == null || name.isEmpty()) throw new CobolError("no answer to a command");
            try { Run.outside = (Outside) Class.forName(name).getDeclaredConstructor().newInstance(); }
            catch (ReflectiveOperationException e) { throw new CobolError("COBOLEAN_OUTSIDE: " + e); }
        }
        Answer a = (screen ? Run.terminal : details ? new FileDetails() : Run.outside).ask(command, given, into);
        if (a.areas().size() != into.size()) throw new CobolError("answer to a command");
        for (int i = 0; i < into.size(); i++) {
            byte[] b = a.areas().get(i);
            Ref r = (Ref) args[n + i];
            if (b == null) continue;
            if (b.length > r.size()) throw new CobolError("answer longer than the field");
            System.arraycopy(b, 0, Run.ws.mem, r.off(), b.length);
        }
        return a.ends();
    }
}
