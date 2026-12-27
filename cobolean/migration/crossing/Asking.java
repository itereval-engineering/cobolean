package cobol;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayOutputStream;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** The same as asking.py, for a translation to Java. */
public final class Asking implements Outside {
    private final InputStream coming;
    private final OutputStream going;

    public Asking() throws IOException {
        String[] pipes = System.getenv("COBOLEAN_CROSSING").split(",");
        coming = new BufferedInputStream(new FileInputStream("/dev/fd/" + pipes[0]));
        going = new BufferedOutputStream(new FileOutputStream("/dev/fd/" + pipes[1]));
    }

    @Override public Answer ask(String command, List<Passed> values, List<Item> areas) {
        if (command.startsWith("SQL DECLARE ")) return new Answer(false, Collections.nCopies(areas.size(), null));
        if (!command.startsWith("SQL ")) throw new CobolError("only EXEC SQL is answered here");
        byte[] text = command.replaceFirst(" RETURN-CODE=>\\d+ [\\w-]+=>\\d+$", "").getBytes(StandardCharsets.ISO_8859_1);
        try {
            send(text, values);
            String[] words = line().split(" ");
            if (!words[0].equals("A") || words.length != areas.size()) throw new CobolError("no answer to EXEC SQL");
            List<byte[]> found = new ArrayList<>();
            for (int i = 1; i < words.length; i++) found.add(words[i].equals("-") ? null : coming.readNBytes(Integer.parseInt(words[i])));
            found.add(found.size() - 1, null);      // RETURN-CODE does not change
            return new Answer(false, found);
        } catch (IOException e) { throw new CobolError("no answer to EXEC SQL: " + e); }
    }

    private void send(byte[] text, List<Passed> values) {
        StringBuilder line = new StringBuilder("T " + text.length);
        for (Passed v : values) line.append(' ').append(v.data().length);
        try {
            going.write(line.append('\n').toString().getBytes(StandardCharsets.ISO_8859_1));
            going.write(text);
            for (Passed v : values) going.write(v.data());
            going.flush();
        } catch (IOException e) { /* seen when the answer is read */ }
    }

    private String line() throws IOException {
        ByteArrayOutputStream found = new ByteArrayOutputStream();
        for (int c = coming.read(); c >= 0 && c != '\n'; c = coming.read()) found.write(c);
        return found.toString(StandardCharsets.ISO_8859_1);
    }
}
