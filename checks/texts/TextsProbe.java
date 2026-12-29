package cobol;

import java.io.*;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Runs the cases written by texts_vs_python.py, one per line, and prints each result with the memory that it leaves. */
public final class TextsProbe {
    static Item[] fields;

    static String hex(byte[] b) { return HexFormat.of().formatHex(b); }
    static String str(String h) { return new String(HexFormat.of().parseHex(h), StandardCharsets.ISO_8859_1); }

    static Object arg(String t) {
        String r = t.substring(1);
        switch (t.charAt(0)) {
            case 's': return str(r);
            case 'f': return new Fill(str(r));
            case 'm': return r;
            case 'i': return Integer.valueOf(r);
            case 'd': { int k = r.indexOf('/'); return Dec.of(new BigInteger(r.substring(0, k)), Integer.parseInt(r.substring(k + 1))); }
            case 'r': return fields[Integer.parseInt(r)].ref();
            default: return null;
        }
    }

    static Storage storage(String flags, String spec, String mem) {
        Storage st = new Storage();
        if (flags.contains("i")) st.ibm();
        if (flags.contains("c")) st.decimalComma();
        Group g = st.group("all");
        fields = new Item[spec.isEmpty() ? 0 : spec.split(";").length];
        int k = 0;
        if (!spec.isEmpty()) for (String f : spec.split(";")) {
            String[] p = f.split(",");
            String n = "f" + k;
            fields[k++] = switch (p[0]) {
                case "x" -> g.text(n, Integer.parseInt(p[1]));
                case "j" -> g.text(n, Integer.parseInt(p[1])).right();
                case "g" -> { Group h = g.group(n); h.text(n + "a", Integer.parseInt(p[1])); yield h; }
                case "e" -> { Edited e = g.edited(n, f.substring(2)); yield flags.contains("c") ? e.comma() : e; }
                default -> {
                    Num u = g.num(n, Integer.parseInt(p[1]), Integer.parseInt(p[2]));
                    if (p[3].equals("1")) u.signed();
                    yield switch (p[4]) {
                        case "lead" -> u.leading(); case "sepT" -> u.separateTrailing(); case "sepL" -> u.separateLeading();
                        case "comp" -> u.comp(); case "comp3" -> u.comp3(); case "comp5" -> u.comp5(); case "compx" -> u.compx(); case "index" -> u.index();
                        default -> u;
                    };
                }
            };
        }
        st.ready();
        byte[] m = HexFormat.of().parseHex(mem);
        if (m.length != st.mem.length) throw new IllegalStateException("layout " + m.length + " " + st.mem.length);
        st.mem = m;
        return st;
    }

    static Object run(String op, Object[] a) {
        CharSequence s = a.length > 0 && a[0] instanceof CharSequence c ? c : null;
        boolean two = a.length > 2 && a[1] instanceof Dec;
        switch (op) {
            case "compare": return Texts.compare(s, (CharSequence) a[1]);
            case "part": return two ? Texts.part(s, (Dec) a[1], (Dec) a[2]) : Texts.part(s, (int) a[1], (int) a[2]);
            case "overlay": return two ? Texts.overlay(s, (Dec) a[1], (Dec) a[2], (CharSequence) a[3]) : Texts.overlay(s, (int) a[1], (int) a[2], (CharSequence) a[3]);
            case "upper": return Texts.upper(s);
            case "lower": return Texts.lower(s);
            case "reverse": return Texts.reverse(s);
            case "trim": return Texts.trim(s);
            case "trim_left": return Texts.trimLeft(s);
            case "trim_right": return Texts.trimRight(s);
            case "length": return Texts.length(s);
            case "ord_": return Texts.ord(s);
            case "char": return Texts.char_((Dec) a[0]);
            case "concatenate": return Texts.concatenate(Arrays.copyOf(a, a.length, CharSequence[].class));
            case "is_numeric": return Texts.isNumeric(s);
            case "is_alpha": return Texts.isAlpha(s);
            case "is_upper": return Texts.isUpper(s);
            case "is_lower": return Texts.isLower(s);
            case "is_class": return Texts.isClass(s, (String) a[1]);
            case "edit_text": return Texts.editText(s, (String) a[1]);
            case "text_to_num": return Texts.textToNum(s, (int) a[1], (int) a[2]);
            case "unedit": return Texts.unedit(s);
            case "numval": return Texts.numval(s);
            case "numval_c": return Texts.numvalC(s);
            case "numval_c_error": return Texts.numvalCError(s);
            case "test_numval": return Texts.testNumval(s);
            case "test_date": return Dates.testDate((Dec) a[0]);
            case "integer_of_date": return Dates.integerOfDate((Dec) a[0]);
            case "integer_of_day": return Dates.integerOfDay((Dec) a[0]);
            case "date_of_integer": return Dates.dateOfInteger((Dec) a[0]);
            case "_put_text": ((Ref) a[0]).putText((String) a[1]); return null;
            case "string_into": return Texts.stringInto((Ref) a[0], (Ref) a[1], Arrays.copyOfRange(a, 2, a.length, CharSequence[].class));
            case "string_into_part": {
                CharSequence[] p = Arrays.copyOfRange(a, 4, a.length, CharSequence[].class);
                return two ? Texts.stringIntoPart((Ref) a[0], (Dec) a[1], (Dec) a[2], (Ref) a[3], p) : Texts.stringIntoPart((Ref) a[0], (int) a[1], (int) a[2], (Ref) a[3], p);
            }
            case "unstring": {
                List<Texts.UnstringPart> p = new ArrayList<>();
                int n = (int) a[3], k = 4;
                for (; n > 0; n--, k += 2) p.add((int) a[k] != 0 ? Texts.byAll((CharSequence) a[k + 1]) : Texts.by((CharSequence) a[k + 1]));
                for (; k < a.length; k += 3) p.add(Texts.into((Ref) a[k], (Ref) a[k + 1], (Ref) a[k + 2]));
                return Texts.unstring(s, (Ref) a[1], (Ref) a[2], p.toArray(new Texts.UnstringPart[0]));
            }
            case "inspect_tally": {
                List<Texts.Tally> p = new ArrayList<>();
                for (int k = 1; k < a.length; k += 5) p.add(Texts.counting((Ref) a[k], (String) a[k + 1], (CharSequence) a[k + 2], (CharSequence) a[k + 3], (CharSequence) a[k + 4]));
                Texts.Tally[] t = p.toArray(new Texts.Tally[0]);
                if (s != null) Texts.inspectTally(s, t); else Texts.inspectTally((Ref) a[0], t);
                return null;
            }
            case "inspect_replace": Texts.inspectReplace((Ref) a[0], replacing(a, 1)); return null;
            case "inspect_replace_part":
                if (two) Texts.inspectReplacePart((Ref) a[0], (Dec) a[1], (Dec) a[2], replacing(a, 3)); else Texts.inspectReplacePart((Ref) a[0], (int) a[1], (int) a[2], replacing(a, 3));
                return null;
            case "inspect_convert": Texts.inspectConvert((Ref) a[0], (CharSequence) a[1], (CharSequence) a[2], (CharSequence) a[3], (CharSequence) a[4]); return null;
            case "inspect_convert_part":
                if (two) Texts.inspectConvertPart((Ref) a[0], (Dec) a[1], (Dec) a[2], (CharSequence) a[3], (CharSequence) a[4], (CharSequence) a[5], (CharSequence) a[6]);
                else Texts.inspectConvertPart((Ref) a[0], (int) a[1], (int) a[2], (CharSequence) a[3], (CharSequence) a[4], (CharSequence) a[5], (CharSequence) a[6]);
                return null;
            default: throw new IllegalStateException(op);
        }
    }

    static Texts.Replacing[] replacing(Object[] a, int k) {
        List<Texts.Replacing> p = new ArrayList<>();
        for (; k < a.length; k += 5) p.add(Texts.replacing((String) a[k], (CharSequence) a[k + 1], (CharSequence) a[k + 2], (CharSequence) a[k + 3], (CharSequence) a[k + 4]));
        return p.toArray(new Texts.Replacing[0]);
    }

    static String show(Object o) {
        if (o == null) return "-";
        if (o instanceof String s) return "s" + hex(s.getBytes(StandardCharsets.ISO_8859_1));
        if (o instanceof Dec d) { int k = 0; while (d.toScale(k, false).ne(d)) k++; return "d" + d.toScale(k, false).coefficient() + "/" + k + (d.isInteger() ? "i" : ""); }
        return o.toString().toLowerCase();
    }

    public static void main(String[] args) throws IOException {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        PrintStream out = new PrintStream(new BufferedOutputStream(new FileOutputStream(FileDescriptor.out), 1 << 16));
        for (String l; (l = in.readLine()) != null; ) {
            String[] p = l.split("\t", -1);
            String r;
            try {
                Run.ws = storage(p[0], p[1], p[2]);
                Object[] a = new Object[p.length - 4];
                for (int i = 0; i < a.length; i++) a[i] = arg(p[i + 4]);
                r = show(run(p[3], a)) + "\t" + hex(Run.ws.mem);
            } catch (CobolError | SizeError e) { r = "77\t" + e.getMessage(); }
            catch (RuntimeException e) { r = "BUG\t" + e; }
            out.println(r);
        }
        out.flush();
    }
}
