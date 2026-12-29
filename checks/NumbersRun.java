package cobol;

import java.io.*;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.HexFormat;

/** Runs the cases written by numbers_vs_python.py and numbers_vs_model.py with the library, one answer per line. */
public final class NumbersRun {
    static Dec val(String s) {
        if (s.startsWith("r") || s.startsWith("R")) { int c = s.indexOf(':'); return new Raw(HexFormat.of().parseHex(s.substring(c + 1)), Integer.parseInt(s.substring(1, c)), s.startsWith("R")); }
        int i = s.indexOf('e'); return Dec.of(new BigInteger(s.substring(0, i)), Integer.parseInt(s.substring(i + 1)));
    }
    /** The value without useless zeros, and the decimals that the reference keeps: the next division depends on them. */
    static String str(Dec d) {
        if (d instanceof Raw r) return (r.signed ? "R" : "r") + r.decimals + ":" + HexFormat.of().formatHex(r.b);
        Dec t = CoboleanNumber.inArgument(d); return t.coefficient() + "e" + t.scale() + "/" + d.decimals();
    }
    static String content(String s) { return HexFormat.of().formatHex(s.getBytes(StandardCharsets.ISO_8859_1)); }

    static Num num(Storage st, String[] f, int i) {
        String usage = f[i + 3];
        if (usage.startsWith("z")) { st.ibm(); usage = usage.substring(1); }
        Num n = st.num("x", Integer.parseInt(f[i]), Integer.parseInt(f[i + 1]));
        if (f[i + 2].equals("1")) n.signed();
        switch (usage) {
            case "disp" -> { } case "lead" -> n.leading(); case "sepT" -> n.separateTrailing(); case "sepL" -> n.separateLeading();
            case "comp3" -> n.comp3(); case "comp" -> n.comp(); case "comp5" -> n.comp5(); case "compx" -> n.compx(); case "index" -> n.index();
            default -> throw new IllegalArgumentException(f[i + 3]);
        }
        return n;
    }
    interface Get { String get(); }
    static String tried(Get g) {
        try { return g.get(); } catch (SizeError e) { return "size"; } catch (CobolError e) { return "model"; }
    }
    static String sign(Dec a, Dec b) { return a.gt(b) ? "1" : a.lt(b) ? "-1" : "0"; }
    static String hex(Storage st) { return HexFormat.of().formatHex(st.mem); }

    static void store(Num x, String mode, Dec v) {
        switch (mode) {
            case "value" -> x.set(v); case "rounded" -> x.setRounded(v); case "checked" -> x.setChecked(v);
            case "checked_rounded" -> x.setCheckedRounded(v);
            default -> throw new IllegalArgumentException(mode);
        }
    }

    /** Every number from lo to hi with e decimals (W), or every content of the field (B). */
    static String all(String[] f, Storage st) {
        boolean writes = f[0].equals("W");
        Num x = num(st, f, writes ? 2 : 1); st.ready();
        long lo = Long.parseLong(f[f.length - 2]), hi = Long.parseLong(f[f.length - 1]);
        var out = new StringBuilder();
        for (long i = lo; i <= hi; i++) {
            long v = i;
            if (i > lo) out.append(' ');
            if (writes) { out.append(tried(() -> { store(x, f[1], Dec.of(v, Integer.parseInt(f[6]))); return hex(st); })); continue; }
            for (int k = st.mem.length - 1, r = 0; k >= 0; k--, r += 8) st.mem[k] = (byte) (v >> r);
            out.append(tried(() -> str(x.get()))).append(tried(() -> "" + Numbers.isNumericField(x.ref())).equals("true") ? "+" : "-");
        }
        return out.toString();
    }

    static String run(String[] f) {
        Storage st = new Storage();
        switch (f[0]) {
            case "S": {
                Num x = num(st, f, 2); st.ready();
                store(x, f[1], val(f[6]));
                return hex(st);
            }
            case "W", "B": return all(f, st);
            case "L": {
                if (f[1].equals("1")) st.decimalComma();
                Num x = num(st, f, 2); st.ready();
                st.mem = HexFormat.of().parseHex(f[6]);
                Run.ws = st;
                return tried(() -> str(x.get())) + "|" + tried(() -> content(x.show())) + "|" + tried(() -> content(x.digits())) + "|" + tried(() -> "" + Numbers.isNumericField(x.ref()))
                    + "|" + (st.ibm ? tried(() -> content(x.zoned())) : tried(() -> str(x.filled())) + "|" + tried(() -> str(x.calculated())));
            }
            case "E": {
                Edited x = st.edited("x", f[4]);
                if (f[2].equals("1")) x.blankWhenZero();
                if (f[3].equals("1")) { st.decimalComma(); x.comma(); }
                st.ready();
                if (f[1].equals("1")) x.setRounded(val(f[5])); else x.set(val(f[5]));
                return hex(st);
            }
            case "C": {                         // C rounded blank picture digits decimals number: COMPUTE of a field with + - $
                Edited x = st.edited("x", f[3]);
                if (f[2].equals("1")) x.blankWhenZero();
                st.ready();
                int digits = Integer.parseInt(f[4]), decimals = Integer.parseInt(f[5]);
                x.set(f[1].equals("1") ? Numbers.asPictureRounded(val(f[6]), digits, decimals) : Numbers.asPicture(val(f[6]), digits, decimals));
                return hex(st);
            }
            case "G": {                         // G mode digits scale signed usage function arguments
                Num x = num(st, f, 2); st.ready();
                Dec v = value(f, 6, st);
                switch (f[1]) {
                    case "value" -> x.set(v); case "rounded" -> x.setRounded(v); case "checked" -> x.setChecked(v);
                    default -> x.setCheckedRounded(v);
                }
                return hex(st);
            }
            case "cmp": {
                Dec a = val(f[1]), b = val(f[2]);
                return sign(a, b) + a.eq(b) + a.ne(b) + a.lt(b) + a.le(b) + a.gt(b) + a.ge(b);
            }
            case "cmptree": {
                int[] at = {1};
                Dec a = tree(f, at), b = tree(f, at);
                return sign(a, b);
            }
            case "draw": {
                Num x = st.num("x", 18); st.ready();
                StringBuilder s = new StringBuilder();
                Numbers.draw(x.ref(), val(f[1]));
                for (int i = 0; i < 40; i++) { s.append(str(x.get())).append(' '); Numbers.draw(x.ref(), null); }
                return s.toString();
            }
            default: return str(value(f, 0, st));
        }
    }

    /** An expression, operators first. */
    static Dec tree(String[] f, int[] at) {
        String t = f[at[0]++];
        if (!"+-*/~q".contains(t)) return val(t);
        Dec a = tree(f, at);
        if (t.equals("~")) return a.negate();
        if (t.equals("q")) return Numbers.sqrt(a);
        Dec b = tree(f, at);
        return switch (t) { case "+" -> a.plus(b); case "-" -> a.minus(b); case "*" -> a.times(b); default -> Numbers.div(a, b); };
    }

    /** The function f[k] of the arguments that follow. */
    static Dec value(String[] f, int k, Storage st) {
        if (f[k].equals("tree")) return tree(f, new int[] {k + 1});
        if (f[k].equals("round_to")) return Numbers.roundTo(tree(f, new int[] {k + 3}), Integer.parseInt(f[k + 1]), f[k + 2]);
        if (f[k].equals("within")) return Numbers.within(tree(f, new int[] {k + 3}), Integer.parseInt(f[k + 1]));
        if (f[k].startsWith("as_picture")) {
            Dec v = tree(f, new int[] {k + 3});
            int digits = Integer.parseInt(f[k + 1]), decimals = Integer.parseInt(f[k + 2]);
            return f[k].endsWith("rounded") ? Numbers.asPictureRounded(v, digits, decimals) : Numbers.asPicture(v, digits, decimals);
        }
        Dec[] a = new Dec[f.length - k - 1];
        for (int i = 0; i < a.length; i++) a[i] = val(f[k + 1 + i]);
        return switch (f[k]) {
            case "id" -> a[0];
            case "add" -> a[0].plus(a[1]); case "sub" -> a[0].minus(a[1]); case "mul" -> a[0].times(a[1]); case "neg" -> a[0].negate();
            case "div" -> Numbers.div(a[0], a[1]); case "power" -> Numbers.power(a[0], a[1]);
            case "argument_quotient" -> Numbers.argumentQuotient(a[0], a[1], a[2].toIndex());
            case "quotient" -> Ibm.quotient(a[0], a[1], a[2].toIndex()); case "cut" -> Ibm.cut(a[0], a[1].toIndex(), a[2].toIndex());
            case "whole_within" -> Numbers.wholeWithin(a[0], a[1].toIndex(), a[2].toIndex());
            case "remainder" -> Numbers.remainder(a[0], a[1], a[2].toIndex());
            case "fmax" -> Numbers.fmax(a); case "fmin" -> Numbers.fmin(a);
            case "floor" -> Numbers.floor(a[0]); case "intpart" -> Numbers.intpart(a[0]); case "fabs" -> Numbers.fabs(a[0]);
            case "fmod" -> Numbers.fmod(a[0], a[1]); case "frem" -> Numbers.frem(a[0], a[1]);
            case "EXP", "EXP10", "LOG", "LOG10", "SIN", "COS", "TAN", "ASIN", "ACOS", "ATAN" -> Numbers.realFunction(a[0], f[0]);
            case "sqrt" -> Numbers.sqrt(a[0]); case "drawn" -> Numbers.drawn(a[0]);
            case "chain" -> Numbers.div(a[0].plus(a[1]), a[2]).times(a[3]).minus(Numbers.div(a[1], a[0]));
            case "random" -> {
                Num x = new Storage().num("x", 10); x.st.ready();
                Numbers.draw(x.ref(), a[0]);
                yield Numbers.drawn(x.get());
            }
            default -> throw new IllegalArgumentException(f[k]);
        };
    }

    public static void main(String[] args) throws IOException {
        try (var in = new BufferedReader(new FileReader(args[0], StandardCharsets.ISO_8859_1));
             var out = new PrintWriter(new BufferedWriter(new FileWriter(args[1], StandardCharsets.ISO_8859_1)))) {
            for (String l; (l = in.readLine()) != null; ) { String[] f = l.split(" "); out.print(tried(() -> run(f)) + "\n"); }
        }
    }
}
