package cobol;

/**
 * Code page 037 of IBM mainframes.
 *
 * In the IBM mode the storage holds, for each EBCDIC byte, the Latin-1 character it stands for. The
 * correspondence is one to one: the real byte only matters for the order of characters, for binary
 * fields seen as text, and for files. The table is the one of Cobol/Runtime.lean (ebcdicTable); the
 * Cp037 charset of Java is not used, since a JRE may lack it and it maps the line ends differently.
 */
final class Ebcdic {
    private Ebcdic() { }

    /** Latin-1 character to EBCDIC byte, two hexadecimal digits each. */
    private static final String TABLE =
        "00010203372D2E2F1605250B0C0D0E0F" + "101112133C3D322618193F271C1D1E1F"
      + "405A7F7B5B6C507D4D5D5C4E6B604B61" + "F0F1F2F3F4F5F6F7F8F97A5E4C7E6E6F"
      + "7CC1C2C3C4C5C6C7C8C9D1D2D3D4D5D6" + "D7D8D9E2E3E4E5E6E7E8E9BAE0BBB06D"
      + "79818283848586878889919293949596" + "979899A2A3A4A5A6A7A8A9C04FD0A107"
      + "202122232415061728292A2B2C090A1B" + "30311A333435360838393A3B04143EFF"
      + "41AA4AB19FB26AB5BDB49A8A5FCAAFBC" + "908FEAFABEA0B6B39DDA9B8BB7B8B9AB"
      + "6465626663679E687471727378757677" + "AC69EDEEEBEFECBF80FDFEFBFCADAE59"
      + "4445424643479C485451525358555657" + "8C49CDCECBCFCCE170DDDEDBDC8D8EDF";

    private static final byte[] TO = new byte[256], OF = new byte[256];
    static {
        for (int i = 0; i < 256; i++) {
            int b = Integer.parseInt(TABLE, 2 * i, 2 * i + 2, 16);
            TO[i] = (byte) b;
            OF[b] = (byte) i;
        }
    }

    /** The EBCDIC byte (0 to 255) of a stored character. */
    static int to(int latin) { return TO[latin & 255] & 255; }

    /** The stored character of an EBCDIC byte. */
    static byte of(int ebcdic) { return OF[ebcdic & 255]; }

    /** Stored characters to real bytes: a new array. */
    static byte[] to(byte[] b) { return translate(b, TO); }

    /** Real bytes to stored characters: a new array. */
    static byte[] of(byte[] b) { return translate(b, OF); }

    private static byte[] translate(byte[] b, byte[] table) {
        byte[] r = new byte[b.length];
        for (int i = 0; i < b.length; i++) r[i] = table[b[i] & 255];
        return r;
    }
}
