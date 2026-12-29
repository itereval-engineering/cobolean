package cobol;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.Arrays;
import java.util.List;

/** CBL_CHECK_FILE_EXIST: how it ended, then the size of the file and when it was changed, in binary. */
final class FileDetails implements Outside {
    @Override public Answer ask(String command, List<Passed> given, List<Item> areas) {
        String name = new String(given.get(0).data(), StandardCharsets.ISO_8859_1);
        if (name.matches("(?s) *(\0.*)?")) return answer("000000035", null);
        Path path = Path.of(Routines.path(name));
        if (Run.ws.files.stream().anyMatch(f -> f.isOpenAt(path))) throw new CobolError("details of an open file");
        BasicFileAttributes found;
        try { found = Files.readAttributes(path, BasicFileAttributes.class); }
        catch (IOException e) { return answer("000000035", null); }
        LocalDateTime t = LocalDateTime.ofInstant(found.lastModifiedTime().toInstant(), ZoneId.systemDefault());
        ByteBuffer b = ByteBuffer.allocate(16).putLong(found.size()).put((byte) t.getDayOfMonth()).put((byte) t.getMonthValue());
        b.putShort((short) t.getYear()).put((byte) t.getHour()).put((byte) t.getMinute()).put((byte) t.getSecond());
        return answer("000000000", b.array());
    }

    private static Answer answer(String end, byte[] details) {
        return new Answer(false, Arrays.asList(end.getBytes(StandardCharsets.ISO_8859_1), details));
    }
}
