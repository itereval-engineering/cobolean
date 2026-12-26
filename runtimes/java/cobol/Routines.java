package cobol;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/** The system routines that a program calls: CBL_RENAME_FILE and the like. */
public final class Routines {
    private Routines() {}

    /** Stores in r how the routine ended. */
    public static void systemRoutine(Ref r, CharSequence name, CharSequence a, CharSequence b) {
        String routine = name.toString();
        if (routine.equals("C$GETPID")) { r.putEnd(ProcessHandle.current().pid()); return; }
        if (Run.ws.files.stream().anyMatch(CobolFile::isOpen)) throw new CobolError("system routine while a file is open");
        File f = new File(path(a.toString()));
        r.putEnd(switch (routine) {
            case "CBL_RENAME_FILE" -> end(f.renameTo(new File(path(b.toString()))));
            case "CBL_COPY_FILE" -> copy(f, new File(path(b.toString())));
            case "DELETE FILE" -> remove(f);
            case "CBL_DELETE_FILE" -> end((!f.isDirectory() || Files.isSymbolicLink(f.toPath())) && f.delete());
            case "CBL_CREATE_DIR" -> end(f.mkdir());
            case "CBL_DELETE_DIR" -> end(f.isDirectory() && !Files.isSymbolicLink(f.toPath()) && f.delete());
            default -> throw new CobolError("system routine " + routine);
        });
    }

    private static long end(boolean done) { return done ? 0 : 128; }

    /** DELETE FILE: only a file that is not there gives an error that the program sees. */
    private static long remove(File f) {
        if (!f.exists()) return 128;
        if (f.isDirectory() || !f.delete()) throw new CobolError("file that cannot be deleted");
        return 0;
    }

    private static long copy(File a, File b) {
        if (a.equals(b) || a.isDirectory() || b.isDirectory()) throw new CobolError("copy of a file to itself, or of a directory");
        Path target = b.toPath();
        if (!a.canRead()) return -1;
        try (java.io.OutputStream out = Files.newOutputStream(target)) { Files.copy(a.toPath(), out); }
        catch (IOException e) { return -1; }
        return 0;
    }

    /** The file named in the CALL: the name ends at a zero byte, or at the spaces that end the field. */
    private static String path(String field) {
        int cut = field.indexOf('\0');
        String s = cut >= 0 ? field.substring(0, cut) : field.replaceAll(" +\\z", "");
        if (s.isEmpty() || s.length() > 255 || s.endsWith(" ") || s.chars().anyMatch(c -> "\"'\\".indexOf(c) >= 0))
            throw new CobolError("file name of a system routine");
        return CobolFile.path(s);
    }
}
