package cobol;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayOutputStream;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** The same as crossing.py, for a translation to Java. */
public final class Crossing implements Outside {
    private static final Pattern PROGRAM = Pattern.compile("'([^']*)'");
    private final InputStream coming;
    private final OutputStream going;

    public Crossing() throws IOException {
        String[] pipes = System.getenv("COBOLEAN_CROSSING").split(",");
        coming = new BufferedInputStream(new FileInputStream("/dev/fd/" + pipes[0]));
        going = new BufferedOutputStream(new FileOutputStream("/dev/fd/" + pipes[1]));
    }

    @Override public Answer ask(String command, List<Passed> values, List<Item> areas) {
        Console.flush();        // both sides write on the same screen
        List<byte[]> given = new ArrayList<>();
        for (Passed v : values) given.add(v.data());
        List<String> called = new ArrayList<>();
        for (Matcher m = PROGRAM.matcher(command); m.find();) called.add(m.group(1));
        try {
            List<byte[]> found;
            if (command.contains("COBOLEAN_CALL(")) found = call(given);
            else if (command.contains("COBOLEAN_NEXT(")) found = next(given, called);
            else throw new CobolError("a command of SQL or CICS in a program that is half translated");
            while (found.size() < areas.size()) found.add(null);        // what is not said is not changed
            return new Answer(false, found);
        } catch (IOException e) { throw new CobolError("the COBOL part does not answer: " + e); }
    }

    private List<byte[]> call(List<byte[]> given) throws IOException {
        List<byte[]> arguments = given.subList(3, given.size());
        send("C", text(given.get(0)), arguments);
        String line = line();
        if (line == null) return new ArrayList<>(Arrays.asList(null, new byte[] {'1'}, ending()));
        String[] words = line.split(" ");
        expect(words, "R", arguments);
        List<byte[]> found = new ArrayList<>(Arrays.asList(null, null, number(Integer.parseInt(words[1]))));
        for (byte[] a : arguments) found.add(read(a.length));
        return found;
    }

    private List<byte[]> next(List<byte[]> given, List<String> called) throws IOException {
        List<byte[]> arguments = given.subList(2, given.size());
        String done = text(given.get(0));
        if (!done.isEmpty()) send("R", String.valueOf(ByteBuffer.wrap(given.get(1)).order(ByteOrder.nativeOrder()).getInt()), of(done, called, arguments));
        String line = line();
        byte[] name = new byte[given.get(0).length];
        Arrays.fill(name, (byte) ' ');
        if (line == null) return new ArrayList<>(List.of(name));
        String[] words = line.split(" ");
        List<byte[]> mine = of(words[1], called, arguments);
        expect(words, "C", mine);
        byte[] program = words[1].getBytes(StandardCharsets.ISO_8859_1);
        System.arraycopy(program, 0, name, 0, program.length);
        List<byte[]> found = new ArrayList<>(Arrays.asList(name, null));
        for (byte[] a : arguments) found.add(contains(mine, a) ? read(a.length) : null);
        return found;
    }

    /** The same array, not one with the same bytes. */
    private static boolean contains(List<byte[]> all, byte[] one) {
        for (byte[] a : all) if (a == one) return true;
        return false;
    }

    /** The arguments of one program among those of all. */
    private static List<byte[]> of(String program, List<String> called, List<byte[]> arguments) {
        int at = 0;
        for (String word : called) {
            String[] parts = word.split(" ");
            int n = Integer.parseInt(parts[1]);
            if (parts[0].equals(program)) return arguments.subList(at, at + n);
            at += n;
        }
        throw new CobolError("a call that is not the one expected");
    }

    private static void expect(String[] words, String kind, List<byte[]> arguments) {
        boolean good = words[0].equals(kind) && words.length == arguments.size() + 2;
        for (int i = 0; good && i < arguments.size(); i++) good = Integer.parseInt(words[i + 2]) == arguments.get(i).length;
        if (!good) throw new CobolError("a message that is not the one expected");
    }

    private void send(String kind, String what, List<byte[]> arguments) {
        StringBuilder line = new StringBuilder(kind + " " + what);
        for (byte[] a : arguments) line.append(' ').append(a.length);
        try {
            going.write(line.append('\n').toString().getBytes(StandardCharsets.ISO_8859_1));
            for (byte[] a : arguments) going.write(a);
            going.flush();
        } catch (IOException e) { /* the end of the other side is seen when its answer is read */ }
    }

    private String line() throws IOException {
        ByteArrayOutputStream found = new ByteArrayOutputStream();
        for (int c = coming.read(); c != '\n'; c = coming.read()) {
            if (c < 0) return null;
            found.write(c);
        }
        return found.toString(StandardCharsets.ISO_8859_1);
    }

    private byte[] read(int size) throws IOException {
        byte[] data = coming.readNBytes(size);
        if (data.length != size) throw new CobolError("the COBOL part stopped in the middle of a message");
        return data;
    }

    /** After an error of the COBOL there is no code: this side only closes its files, and together.py sees the error. */
    private static byte[] ending() throws IOException {
        Path place = Path.of(System.getenv("COBOLEAN_OTHER"));
        String told = Files.exists(place) ? Files.readString(place) : "";
        return number(told.startsWith("code ") ? Integer.parseInt(told.substring(5).strip()) : 1);
    }

    private static String text(byte[] b) { return new String(b, StandardCharsets.ISO_8859_1).strip(); }
    private static byte[] number(int n) { return ByteBuffer.allocate(4).order(ByteOrder.nativeOrder()).putInt(n).array(); }
}
