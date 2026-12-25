package cobol;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.*;

/** Replays the scripts of fuzz_files.py on the Java library: script, results. */
public final class FilesDriver {
    static Storage ws;
    static Map<String, CobolFile> files;
    static Map<String, Item> items;
    static List<CobolFile> all;
    static byte[] unhex(String s) { return s.equals(".") ? new byte[0] : HexFormat.of().parseHex(s); }
    static String latin(String s) { return new String(unhex(s), StandardCharsets.ISO_8859_1); }

    static String rec(String a) {                       // rec:<item>:<length>
        String[] p = a.split(":");
        return items.get(p[1]).text().substring(0, Integer.parseInt(p[2]));
    }
    static Sorts.SortKey[] keys(String[] w, int from, boolean table) {
        List<Sorts.SortKey> r = new ArrayList<>();
        for (int i = from; i < w.length; i += 2) {
            Item it = items.get(w[i + 1].substring(4));
            Ref f = table ? it.ref(Dec.of(1, 0)) : it.ref();
            r.add(w[i].equals("s:desc") ? Sorts.descending(f) : Sorts.ascending(f));
        }
        return r.toArray(new Sorts.SortKey[0]);
    }
    static int n(String a) { return Integer.parseInt(a.substring(2)); }

    static boolean call(String[] w) {
        String name = w[1];
        if (name.equals("sort_table")) { Sorts.sortTable(items.get(w[2].substring(4)).ref(Dec.of(1, 0)), n(w[3]), keys(w, 4, true)); return true; }
        CobolFile f = files.get(w[2].substring(2));
        CobolFile[] more = name.equals("sort_using") || name.equals("sort_giving")
            ? Arrays.stream(w, 3, w.length).map(x -> files.get(x.substring(2))).toArray(CobolFile[]::new) : null;
        switch (name) {
            case "open_input": Files.openInput(f, n(w[3])); return true;
            case "open_output": Files.openOutput(f, n(w[3])); return true;
            case "open_extend": Files.openExtend(f, n(w[3])); return true;
            case "open_io": Files.openIo(f, n(w[3])); return true;
            case "close": Files.close(f, n(w[3])); return true;
            case "close_lock": Files.closeLock(f, n(w[3])); return true;
            case "close_no_rewind": Files.closeNoRewind(f, n(w[3])); return true;
            case "close_unit": Files.closeUnit(f, n(w[3])); return true;
            case "read": return Files.read(f);
            case "read_at_end": return Files.readAtEnd(f);
            case "read_previous": return Files.readPrevious(f, n(w[3]));
            case "read_key": return Files.readKey(f, n(w[3]), n(w[4]));
            case "start": return Files.start(f, w[3].substring(2), n(w[4]), n(w[5]), n(w[6]));
            case "write": return Files.write(f, rec(w[3]));
            case "write_or": return Files.writeOr(f, rec(w[3]));
            case "write_after": return w[4].equals("s:PAGE") ? Files.writeAfter(f, rec(w[3]), "PAGE") : Files.writeAfter(f, rec(w[3]), n(w[4]));
            case "write_before": return w[4].equals("s:PAGE") ? Files.writeBefore(f, rec(w[3]), "PAGE") : Files.writeBefore(f, rec(w[3]), Dec.of(n(w[4]), 0));
            case "rewrite": return Files.rewrite(f, rec(w[3]), n(w[4]));
            case "delete": return Files.delete(f, n(w[3]));
            case "sort_begin": Sorts.sortBegin(f); return true;
            case "release": Sorts.release(f, rec(w[3])); return true;
            case "sort_file": Sorts.sortFile(f, keys(w, 3, false)); return true;
            case "return_": return Sorts.returnRecord(f);
            case "sort_using": Sorts.sortUsing(f, more); return true;
            case "sort_giving": Sorts.sortGiving(f, more); return true;
            case "sort_end": Sorts.sortEnd(f); return true;
            default: throw new IllegalStateException(name);
        }
    }

    static Num kind(Num x, String k) { return k.equals("D") ? x : k.equals("S") ? x.signed() : k.equals("B") ? x.signed().comp() : x.signed().comp3(); }

    static void field(Group g, String name, String k, int size) {
        items.put(name, k.equals("T") ? g.text(name, size) : kind(g.num(name, size), k));
    }

    static String state(boolean verbose) {
        StringBuilder s = new StringBuilder();
        for (CobolFile f : all) if (!f.assign.equals("SORTWK")) s.append(' ').append(f.code());
        long h = 7;
        for (byte b : ws.mem) h = (h * 31 + (b & 255)) & 0xffffffffL;
        s.append(' ').append(h);
        if (verbose) s.append(' ').append(HexFormat.of().formatHex(ws.mem));
        return s.toString();
    }

    public static void main(String[] a) throws IOException {
        boolean verbose = a.length > 2;
        List<String> paths = new ArrayList<>();
        boolean ready = false, stopped = false;
        Console.IN.mark(1 << 20);
        try (BufferedReader in = new BufferedReader(new FileReader(a[0])); PrintWriter out = new PrintWriter(new BufferedWriter(new FileWriter(a[1])))) {
            for (String l; (l = in.readLine()) != null; ) {
                String[] w = l.split(" ");
                switch (w[0]) {
                    case "CASE" -> {
                        out.println(l);
                        Console.IN.reset();        // each case reads the standard input from its start
                        Console.flush();
                        Console.write(Console.OUT, "\1CASE " + w[1] + "\n");
                        ws = new Storage(); if (w[2].equals("1")) ws.ibm();
                        Run.ws = ws; ready = stopped = false; paths.clear();
                        files = new LinkedHashMap<>(); items = new HashMap<>(); all = new ArrayList<>();
                    }
                    case "DIR" -> new File(w[1]).mkdirs();
                    case "R" -> {
                        Group g = ws.group(w[1]); items.put(w[1], g);
                        for (int i = 2; i < w.length; i++) { String[] p = w[i].split(":"); field(g, w[1] + "_" + (i - 2), p[0], Integer.parseInt(p[1])); }
                    }
                    case "X" -> {
                        items.put("st" + w[1], ws.text("st" + w[1], 2).value("  "));
                        items.put("dp" + w[1], ws.num("dp" + w[1], 4).value(0));
                        items.put("nm" + w[1], ws.text("nm" + w[1], 30).value(" "));
                    }
                    case "T" -> {
                        Group g = ws.group("tab"), e = g.group("el").occurs(6); items.put("tab", g); items.put("el", e);
                        field(e, "ea", "T", 2); field(e, "eb", "S", 2); field(e, "ec", "P", 3);
                    }
                    case "F" -> {
                        // name assign record org access key alts varying dep status optional declared assignto
                        CobolFile f = ws.file(w[1], latin(w[2]), items.get(w[3]));
                        String i = w[1].substring(1);
                        if (w[4].equals("line")) f.line(); if (w[4].equals("indexed")) f.indexed();
                        if (w[5].equals("random")) f.random(); if (w[5].equals("dynamic")) f.dynamic();
                        if (!w[6].equals("-")) f.key(items.get(w[6]));
                        if (!w[7].equals("-")) for (String k : w[7].split(",")) {
                            String[] p = k.split(":");
                            if (p[1].equals("1")) f.alternateKeyWithDuplicates(items.get(p[0])); else f.alternateKey(items.get(p[0]));
                        }
                        if (!w[8].equals("0")) f.varying(Integer.parseInt(w[8]));
                        if (w[9].equals("1")) f.depending(items.get("dp" + i));
                        if (w[10].equals("1")) f.status(items.get("st" + i));
                        if (w[11].equals("1")) f.optional();
                        if (w[12].equals("1")) f.declared();
                        if (w[13].equals("1")) f.assignTo(items.get("nm" + i));
                        files.put(w[1], f); all.add(f);
                    }
                    case "I" -> { try (FileOutputStream o = new FileOutputStream(w[1])) { o.write(unhex(w[2])); } }
                    case "P" -> paths.add(w[1]);
                    case "V", "C", "END" -> {
                        if (!ready) { ws.ready(); ready = true; }
                        if (stopped) { if (w[0].equals("END")) out.println("END"); break; }
                        if (w[0].equals("V")) { items.get(w[1]).setRaw(latin(w[2])); break; }
                        boolean files = true;
                        try {
                            if (w[0].equals("C")) { out.println((call(w) ? "1" : "0") + state(verbose)); break; }
                            Files.finishAll(ws);
                        } catch (FatalError e) { stopped = true; out.println("FATAL " + e.getMessage() + state(verbose)); Files.finishAll(ws); }
                        catch (CobolError e) { stopped = true; files = false; Files.abandonAll(ws); out.println("77 " + e.getMessage()); }
                        catch (RuntimeException e) { stopped = true; files = false; Files.abandonAll(ws); out.println("BUG " + e); e.printStackTrace(); }
                        if (files) for (String p : paths) {
                            Path q = Path.of(p);
                            out.println("FILE " + p + " " + (java.nio.file.Files.exists(q) ? "=" + HexFormat.of().formatHex(java.nio.file.Files.readAllBytes(q)) : "none"));
                        }
                        if (w[0].equals("END")) out.println("END");
                    }
                    default -> throw new IllegalStateException(l);
                }
            }
        }
        Console.flush();
    }
}
