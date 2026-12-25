package cobol;

import java.io.*;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.HexFormat;

/** Answers the questions of tests/ibm_unit.py, one per line, by calling the IBM mode directly. */
public final class IbmProbe {
    private static NumFormat format(String u) {
        return switch (u) {
            case "zdisp" -> IbmFormats.DISPLAY; case "zlead" -> IbmFormats.LEADING; case "zcomp3" -> IbmFormats.COMP3;
            case "zcomp" -> IbmFormats.COMP; case "zcomp5" -> IbmFormats.COMP5; default -> throw new IllegalArgumentException(u);
        };
    }
    private static Num num(String[] a) {
        Num k = new Storage().ibm().num("x", Integer.parseInt(a[2]), Integer.parseInt(a[3]));
        return a[4].equals("1") ? k.signed() : k;
    }
    private static Dec dec(String s) { String[] p = s.split("e"); return Dec.of(new BigInteger(p[0]), Integer.parseInt(p[1])); }
    private static String show(Dec d) { return d.coefficient() + "e" + d.scale(); }
    private static String text(String hex) { return new String(HexFormat.of().parseHex(hex), StandardCharsets.ISO_8859_1); }

    private static String answer(String[] a) {
        switch (a[0]) {
            case "load": return show(format(a[1]).load(HexFormat.of().parseHex("ff" + a[5]), 1, num(a)));
            case "store": {
                IbmFormats.Format f = (IbmFormats.Format) format(a[1]);
                Num k = num(a);
                int size = f.size(k.digits);
                BigInteger n = new BigInteger(a[5]);
                byte[] m = new byte[size + 2], w = new byte[size + 2];
                f.store(m, 1, k, n);
                if (n.bitLength() < 64 && n.longValue() != Long.MIN_VALUE && k.digits <= 18) {
                    f.store(w, 1, k, n.longValue());
                    if (!java.util.Arrays.equals(m, w)) return "long and BigInteger differ";
                }
                if (m[0] != 0 || m[size + 1] != 0) return "outside of the field";
                return HexFormat.of().formatHex(m, 1, size + 1) + " " + f.fits(k, Dec.of(n, k.scale));
            }
            case "zoned": case "putint": case "getint": {
                Storage ws = new Storage().ibm();
                Num k = ws.num("x", Integer.parseInt(a[2]), Integer.parseInt(a[3]));
                if (a[4].equals("1")) k.signed();
                switch (a[1]) { case "zlead" -> k.leading(); case "zcomp3" -> k.comp3(); case "zcomp" -> k.comp(); case "zcomp5" -> k.comp5(); case "sepT" -> k.separateTrailing(); case "sepL" -> k.separateLeading(); default -> { } }
                Run.ws = ws;
                ws.ready();
                if (a[0].equals("putint")) { k.ref().putInt(Long.parseLong(a[5])); return HexFormat.of().formatHex(ws.mem); }
                System.arraycopy(HexFormat.of().parseHex(a[5]), 0, ws.mem, 0, ws.mem.length);
                return a[0].equals("getint") ? "" + k.ref().getInt() : k.zoned();
            }
            case "edit": return IbmEdit.edit(a[1], a[2].equals("1"), new BigInteger(a[3]), Integer.parseInt(a[4]));
            case "quotient": return show(Ibm.quotient(dec(a[1]), dec(a[2]), Integer.parseInt(a[3])));
            case "cut": return show(Ibm.cut(dec(a[1]), Integer.parseInt(a[2]), Integer.parseInt(a[3])));
            case "compare": return "" + Ibm.compareEbcdic(text(a[1]), text(a[2]));
            case "comparefill": return Ibm.compareEbcdic(text(a[1]), new Fill(text(a[2]))) + " " + Ibm.compareEbcdic(new Fill(text(a[2])), text(a[1]));
            case "ord": return show(Ibm.ordEbcdic(text(a[1])));
            case "char": return "" + (int) Ibm.charEbcdic(Dec.of(Long.parseLong(a[1]), 0)).charAt(0);
            case "numval": case "numvalc": case "numvalcerror": case "testnumval": {
                Run.ws = new Storage().ibm();
                String t = text(a[1]);
                return show(switch (a[0]) {
                    case "numval" -> Texts.numval(t); case "numvalc" -> Texts.numvalC(t);
                    case "numvalcerror" -> Texts.numvalCError(t); default -> Texts.testNumval(t);
                });
            }
            default: throw new IllegalArgumentException(a[0]);
        }
    }

    public static void main(String[] args) throws IOException {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.ISO_8859_1));
        PrintWriter out = new PrintWriter(new OutputStreamWriter(System.out, StandardCharsets.ISO_8859_1));
        for (String s; (s = in.readLine()) != null; ) {
            String r;
            try { r = answer(s.split("\t", -1)); }
            catch (SizeError e) { r = "SizeError"; }
            catch (CobolError e) { r = "CobolError " + e.getMessage(); }
            out.println(r);
        }
        out.flush();
    }
}
