import com.sun.source.tree.*;
import com.sun.source.util.JavacTask;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;
import javax.lang.model.element.Modifier;
import javax.tools.*;

/**
 * Java text -> Lean term `Java.Program`, through javac's own parser. TRUSTED: it says which Java program the
 * theorem talks about. Anything unexpected is an error, never skipped. The class must also compile with javac
 * against the library `cobol`: that is what gives each name and overload its type.
 */
public final class Java2Lean {
    static final Map<String, String> FIG = Map.of("SPACES", " ", "ZEROS", "0", "HIGH_VALUES", "\u00ff", "EBCDIC_HIGH_VALUES", "\u009f",
        "LOW_VALUES", "\0", "QUOTES", "\"");
    static final Map<String, String> GET = Map.of(
        "get", "value", "text", "text", "show", "show", "zoned", "zoned", "digits", "digits", "filled", "filled", "calculated", "calculated", "ref", "ref");
    static final Map<String, String> SET = Map.of("set", "move", "setRaw", "raw", "setRounded", "round", "setChecked", "check", "setCheckedRounded", "checkround");
    static final Map<String, String> OP = Map.of("plus", "plus", "minus", "minus", "times", "times");
    static final Set<String> CMP = Set.of("eq", "ne", "lt", "le", "gt", "ge");
    /** The methods of Num that choose a format: usage in the model, for GnuCOBOL and for IBM. */
    static final Map<String, List<String>> USAGE = Map.of("", List.of("disp", "zdisp"), "leading", List.of("lead", "zlead"),
        "separateTrailing", List.of("sepT", "sepT"), "separateLeading", List.of("sepL", "sepL"), "comp", List.of("comp", "zcomp"),
        "comp3", List.of("comp3", "zcomp3"), "comp5", List.of("comp5", "zcomp5"), "compx", List.of("compx", "compx"), "index", List.of("index", "index"));
    static final Set<String> LIBRARY = Set.of("Control", "Numbers", "Texts", "Dates", "Console", "Files", "Sorts", "Ibm", "Outside", "Routines");
    /** The functions that change something, and those that only give a value. */
    static final Set<String> EFFECTS = names("""
        bind unbind initialize reset callExternal callUnknown draw stringInto stringIntoPart unstring inspectTally
        inspectReplace inspectReplacePart inspectConvert inspectConvertPart display displayNoAdvancing
        displayError accept hasEnvironment setEnvironment acceptOmitted acceptArgument argumentPosition sleep runCommand systemRoutine openInput openOutput openExtend
        openIo close closeLock closeNoRewind closeUnit read readAtEnd readPrevious readKey start write writeOr
        writeAfter writeBefore rewrite delete fileError severalFiles sortBegin release sortFile sortOrdered returnRecord
        sortUsing sortGiving sortEnd sortTable acceptRaw pastEnd exchange
        """);
    static final Set<String> PURE = names("""
        div argumentQuotient power remainder fmax fmin floatMax floatMin floatOrder floor intpart fabs fmod frem sqrt realFunction drawn asPicture asPictureRounded roundTo within wholeWithin isNumericField moved compare part overlay
        upper lower reverse trim trimLeft trimRight length ord char_ concatenate isNumeric isAlpha isUpper
        isLower isClass editText textToNum unedit uneditAs numval numvalC numvalCError testNumval testDate integerOfDate integerOfDay
        dateOfInteger clock currentDate environment commandLine argumentCount atEnd invalidKey failed openedAs
        quotient cut floatError settled certain positiveRoot compareEbcdic ordEbcdic charEbcdic
        """);
    static final Set<String> CONTROL = names("""
        perform call goTo goBack stopRun fits forever times para run dec all by byAll into counting replacing ascending descending program main
        """);
    static final Map<String, String> RENAMED = Map.of("ord", "ord_", "char_", "char", "returnRecord", "return_");
    static Set<String> names(String s) { return Set.of(s.strip().split("\\s+")); }

    static final class Bad extends RuntimeException { Bad(String m, Object t) { super(m + ": " + t); } }
    static void need(boolean ok, String m, Object t) { if (!ok) throw new Bad(m, t); }

    static String ls(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            need(c < 256, "character beyond Latin-1", s);
            if (c == '\\' || c == '"') b.append('\\').append(c); else if (c >= 32 && c < 127) b.append(c); else b.append(String.format("\\x%02x", (int) c));
        }
        return b.append('"').toString();
    }
    static String li(java.math.BigInteger n) { return n.signum() >= 0 ? "(.ofNat " + n + ")" : "(.negSucc " + n.negate().subtract(java.math.BigInteger.ONE) + ")"; }
    static String lst(Stream<String> s) { return s.collect(Collectors.joining(", ", "[", "]")); }
    /** The name in the model. */
    static String snake(String s) { return RENAMED.containsKey(s) ? RENAMED.get(s) : s.replaceAll("([A-Z])", "_$1").toLowerCase(); }

    static final class Node {
        String name, kind, redefines = "", value = ".none", usage = "", picture = ""; long d, s, occurs; boolean signed, right, blank, comma, comp1;
        final List<Node> kids = new ArrayList<>();
        String lean() {
            String k = switch (kind) {
                case "group" -> ".group";
                case "num" -> "(.num " + d + " " + s + " " + signed + " ." + usage + ")";
                case "floating" -> "(.float " + !comp1 + ")";
                case "edited" -> "(.edited " + ls(picture) + " " + blank + " " + comma + ")";
                default -> "(.text " + d + " " + right + ")";
            };
            return ".mk " + ls(name) + " " + k + " " + occurs + " " + ls(redefines) + " " + value + " " + lst(kids.stream().map(Node::lean));
        }
    }

    final Map<String, Node> items = new LinkedHashMap<>();
    final Map<String, String> files = new LinkedHashMap<>();      // identifier -> file name
    final List<Node> working = new ArrayList<>(), linkage = new ArrayList<>();
    final List<String> fileTerms = new ArrayList<>();
    final Map<String, String> paraConst = new HashMap<>();        // P_X -> method
    final Map<String, MethodTree> methods = new LinkedHashMap<>();
    final Map<String, Integer> index = new HashMap<>();
    final Map<String, MethodTree> pieces = new HashMap<>();       // private methods: parts of a long paragraph
    final Set<String> open = new HashSet<>();                     // the pieces being read
    boolean ibm, comma, storage;
    String cls;

    /** The modifiers that Cobolean writes, and nothing else: an annotation, `synchronized` or a missing `static` is an error. */
    static void written(ModifiersTree m, Object at, Modifier... wanted) {
        need(m.getAnnotations().isEmpty() && m.getFlags().equals(Set.of(wanted)), "modifiers", at);
    }
    /** What a declaration may hold beside the parts that are read below. */
    static void method(MethodTree m) {
        String n = m.getName().toString();
        need(m.getThrows().isEmpty() && m.getTypeParameters().isEmpty() && m.getReceiverParameter() == null && m.getDefaultValue() == null
            && m.getBody() != null && String.valueOf(m.getReturnType()).equals("void"), "method", n);
        if (n.equals("main")) {
            written(m.getModifiers(), n, Modifier.PUBLIC, Modifier.STATIC);
            need(m.getParameters().size() == 1 && m.getParameters().get(0).toString().equals("String[] args"), "parameters", n);
            return;
        }
        need(m.getParameters().isEmpty(), "parameters", n);
        if (m.getModifiers().getFlags().contains(Modifier.PRIVATE)) written(m.getModifiers(), n, Modifier.PRIVATE, Modifier.STATIC);
        else written(m.getModifiers(), n, Modifier.STATIC);
    }

    // -- helpers on trees
    static String id(Tree t) { need(t instanceof IdentifierTree, "name expected", t); return ((IdentifierTree) t).getName().toString(); }
    static Object lit(Tree t) {
        if (t instanceof UnaryTree u && u.getKind() == Tree.Kind.UNARY_MINUS && u.getExpression() instanceof LiteralTree l && l.getValue() instanceof Integer i) return -i;
        need(t instanceof LiteralTree, "literal expected", t); return ((LiteralTree) t).getValue();
    }
    static long num(Tree t) { Object v = lit(t); need(v instanceof Integer, "integer expected", t); return (Integer) v; }
    static String str(Tree t) { Object v = lit(t); need(v instanceof String, "text expected", t); return (String) v; }
    static MethodInvocationTree inv(Tree t) { need(t instanceof MethodInvocationTree m && m.getTypeArguments().isEmpty(), "call expected", t); return (MethodInvocationTree) t; }
    static String plain(MethodInvocationTree m) { return m.getMethodSelect() instanceof IdentifierTree i ? i.getName().toString() : null; }

    static String decimal(String t) {
        need(t.matches("-?\\d+(\\.\\d+)?"), "decimal expected", t);
        int p = t.indexOf('.');
        return li(new java.math.BigInteger(t.replace(".", ""))) + " " + (p < 0 ? 0 : t.length() - p - 1);
    }

    // -- expressions
    String expr(Tree t) {
        if (t instanceof LiteralTree l && l.getValue() == null) return ".null";
        if (t instanceof LiteralTree l && l.getValue() instanceof String s) return "(.str " + ls(s) + ")";
        if (t instanceof LiteralTree || t instanceof UnaryTree) return "(.num " + li(java.math.BigInteger.valueOf(num(t))) + " 0)";
        if (t instanceof IdentifierTree) { need(FIG.containsKey(id(t)), "unknown name", t); return "(.all " + ls(FIG.get(id(t))) + ")"; }
        MethodInvocationTree m = inv(t);
        List<? extends ExpressionTree> a = m.getArguments();
        String f = plain(m);
        if (f != null) {
            if (f.equals("dec")) { need(a.size() == 1, "dec", t); Object v = lit(a.get(0)); return "(.num " + decimal(v.toString()) + ")"; }
            if (f.equals("all")) { need(a.size() == 1, "all", t); return "(.all " + ls(str(a.get(0))) + ")"; }
            need(PURE.contains(f), "unknown function", t);
            return "(.call " + ls(snake(f)) + " " + args(f, a) + ")";
        }
        MemberSelectTree s = (MemberSelectTree) m.getMethodSelect();
        String op = s.getIdentifier().toString();
        if (s.getExpression() instanceof IdentifierTree x && items.containsKey(id(x))) {
            need(GET.containsKey(op), "unknown method", t);
            return "(.read ." + GET.get(op) + " " + ls(items.get(id(x)).name) + " " + exprs(a) + ")";
        }
        if (op.equals("negate")) { need(a.isEmpty(), "negate", t); return "(.negate " + expr(s.getExpression()) + ")"; }
        need(OP.containsKey(op) && a.size() == 1, "unknown method", t);
        return "(." + OP.get(op) + " " + expr(s.getExpression()) + " " + expr(a.get(0)) + ")";
    }
    String exprs(List<? extends Tree> a) { return lst(a.stream().map(this::expr)); }
    /** Files and LINKAGE items are passed as objects: the model names them. */
    String arg(Tree x) {
        if (x instanceof IdentifierTree i && files.containsKey(id(i))) return "(.str " + ls(files.get(id(i))) + ")";
        if (x instanceof IdentifierTree i && items.containsKey(id(i))) return "(.str " + ls(items.get(id(i)).name) + ")";
        return expr(x);
    }
    /** The model has flat lists where the library has small objects. */
    String args(String f, List<? extends Tree> a) {
        List<String> r = new ArrayList<>();
        int delimiters = 0;
        for (Tree x : a) {
            String g = x instanceof MethodInvocationTree m ? plain(m) : null;
            List<? extends Tree> b = g == null ? List.of() : ((MethodInvocationTree) x).getArguments();
            switch (g == null ? "" : g) {
                case "by", "byAll" -> {
                    need(f.equals("unstring") && r.size() == 3 + 2 * delimiters && b.size() == 1, "delimiter", x);
                    delimiters++;
                    r.add("(.num (.ofNat " + (g.equals("byAll") ? 1 : 0) + ") 0)"); r.add(expr(b.get(0)));
                }
                case "into" -> { need(f.equals("unstring") && b.size() == 3, g, x); for (Tree y : b) r.add(expr(y)); }
                case "counting" -> { need(f.equals("inspectTally") && b.size() == 5, g, x); for (Tree y : b) r.add(expr(y)); }
                case "replacing" -> { need(f.startsWith("inspectReplace") && b.size() == 5, g, x); for (Tree y : b) r.add(expr(y)); }
                case "ascending", "descending" -> {
                    need(f.equals("sortFile") || f.equals("sortOrdered") || f.equals("sortTable"), g, x);
                    need(b.size() == 1, g, x);
                    r.add("(.str " + ls(g.equals("ascending") ? "asc" : "desc") + ")"); r.add(expr(b.get(0)));
                }
                default -> r.add(arg(x));
            }
        }
        if (f.equals("unstring")) r.add(3, "(.num (.ofNat " + delimiters + ") 0)");
        return "[" + String.join(", ", r) + "]";
    }

    String cond(Tree t) {
        if (t instanceof ParenthesizedTree p) return cond(p.getExpression());
        if (t instanceof UnaryTree u) { need(u.getKind() == Tree.Kind.LOGICAL_COMPLEMENT, "condition", t); return "(.not " + cond(u.getExpression()) + ")"; }
        if (t instanceof BinaryTree b) {
            String l = switch (b.getKind()) { case CONDITIONAL_AND -> "and"; case CONDITIONAL_OR -> "or"; default -> null; };
            if (l != null) return "(." + l + " " + cond(b.getLeftOperand()) + " " + cond(b.getRightOperand()) + ")";
            String c = switch (b.getKind()) { case EQUAL_TO -> "eq"; case NOT_EQUAL_TO -> "ne"; case LESS_THAN -> "lt"; case LESS_THAN_EQUAL -> "le";
                case GREATER_THAN -> "gt"; case GREATER_THAN_EQUAL -> "ge"; default -> throw new Bad("operator", t); };
            need(Set.of("compare", "compareEbcdic").contains(String.valueOf(plain(inv(b.getLeftOperand())))) && num(b.getRightOperand()) == 0, "native comparison", t);
            return "(.cmp ." + c + " " + expr(b.getLeftOperand()) + " (.num (.ofNat 0) 0))";
        }
        MethodInvocationTree m = inv(t);
        if ("forever".equals(plain(m))) return ".forever";
        if (plain(m) == null && m.getMethodSelect() instanceof MemberSelectTree s && CMP.contains(s.getIdentifier().toString())) {
            need(m.getArguments().size() == 1, "comparison", t);
            return "(.cmp ." + s.getIdentifier() + " " + expr(s.getExpression()) + " " + expr(m.getArguments().get(0)) + ")";
        }
        return "(.test " + expr(t) + ")";
    }

    // -- statements
    int para(Tree t) { String n = id(t); need(paraConst.containsKey(n), "paragraph expected", t); return index.get(paraConst.get(n)); }
    String block(Tree t) {
        if (t == null) return "[]";
        need(t instanceof BlockTree, "block expected", t);
        return "[" + String.join(", ", statements((BlockTree) t)) + "]";
    }
    /** A part of a long paragraph is read in place: it has no `return`, and javac refuses a `break` that leaves it. */
    List<String> statements(BlockTree t) {
        List<String> r = new ArrayList<>();
        for (StatementTree s : t.getStatements()) {
            String f = s instanceof ExpressionStatementTree e && e.getExpression() instanceof MethodInvocationTree m ? plain(m) : null;
            if (f == null || !pieces.containsKey(f)) { r.add(stmt(s)); continue; }
            need(((MethodInvocationTree) ((ExpressionStatementTree) s).getExpression()).getArguments().isEmpty(), "arguments", s);
            need(open.add(f), "recursive part", f);
            r.addAll(statements(pieces.get(f).getBody()));
            open.remove(f);
        }
        return r;
    }
    String orElse(Tree t) { return t instanceof IfTree ? "[" + stmt(t) + "]" : block(t); }

    String stmt(StatementTree t) { return stmt((Tree) t); }
    String stmt(Tree t) {
        switch (t) {
            case BreakTree b -> { need(b.getLabel() == null, "label", t); return ".break_"; }
            case ContinueTree c -> { need(c.getLabel() == null, "label", t); return ".continue_"; }
            case ReturnTree r -> { need(r.getExpression() == null && open.isEmpty(), "return", t); return ".return_"; }
            case WhileLoopTree w -> { return ".while_ " + cond(w.getCondition()) + " " + block(w.getStatement()); }
            case EnhancedForLoopTree f -> {
                MethodInvocationTree n = inv(f.getExpression());
                need("times".equals(plain(n)) && n.getArguments().size() == 1 && f.getVariable().getName().toString().matches("k\\d+")
                    && f.getVariable().getModifiers().getAnnotations().isEmpty() && f.getVariable().getModifiers().getFlags().isEmpty(), "for", t);
                return ".forTimes " + expr(n.getArguments().get(0)) + " " + block(f.getStatement());
            }
            case ThrowTree w -> {
                MethodInvocationTree m = inv(w.getExpression());
                String f = String.valueOf(plain(m));
                if (f.equals("goTo")) { need(m.getArguments().size() == 1, "goTo", t); return ".throwGoto " + para(m.getArguments().get(0)); }
                need(m.getArguments().isEmpty(), "throw", t);
                return switch (f) { case "stopRun" -> ".throwStop"; case "goBack" -> ".throwBack"; default -> throw new Bad("throw", t); };
            }
            case IfTree i -> { return if_(i); }
            case ExpressionStatementTree e -> { return call(inv(e.getExpression())); }
            default -> throw new Bad("unexpected statement", t);
        }
    }

    String if_(IfTree i) {
        ExpressionTree c = ((ParenthesizedTree) i.getCondition()).getExpression();
        String a = block(i.getThenStatement()), b = i.getElseStatement() == null ? "[]" : orElse(i.getElseStatement());
        boolean no = c instanceof UnaryTree u && u.getKind() == Tree.Kind.LOGICAL_COMPLEMENT;
        ExpressionTree d = no ? ((UnaryTree) c).getExpression() : c;
        if (d instanceof MethodInvocationTree m) {
            if (tries(m)) {
                String r = attempt(m);
                if (no) need(i.getElseStatement() == null, "else", i);
                return r + (no ? " [] " + a : " " + a + " " + b);
            }
            if (no && plain(m) != null && EFFECTS.contains(plain(m))) {          // the effect, then only what follows a failure
                need(i.getElseStatement() == null, "else", i);
                return ".effIf " + ls(snake(plain(m))) + " " + args(plain(m), m.getArguments()) + " [] " + a;
            }
            if (plain(m) != null && EFFECTS.contains(plain(m))) return ".effIf " + ls(snake(plain(m))) + " " + args(plain(m), m.getArguments()) + " " + a + " " + b;
        }
        return ".ite " + cond(c) + " " + a + " " + b;
    }

    static boolean tries(MethodInvocationTree m) { return "fits".equals(plain(m)); }
    /** fits(() -> item.set(value, subscripts)) */
    String attempt(MethodInvocationTree m) {
        need(m.getArguments().size() == 1 && m.getArguments().get(0) instanceof LambdaExpressionTree l && l.getParameters().isEmpty()
            && l.getBodyKind() == LambdaExpressionTree.BodyKind.EXPRESSION, "() -> assignment expected", m);
        MethodInvocationTree set = inv(((LambdaExpressionTree) m.getArguments().get(0)).getBody());
        need(plain(set) == null, "assignment expected", m);
        return ".ifFits" + call(set).substring(".set".length());
    }

    String call(MethodInvocationTree m) {
        if (tries(m)) return attempt(m) + " [] []";
        String f = plain(m);
        List<? extends ExpressionTree> a = m.getArguments();
        if (f == null) {
            MemberSelectTree s = (MemberSelectTree) m.getMethodSelect();
            need(SET.containsKey(s.getIdentifier().toString()) && items.containsKey(id(s.getExpression())) && !a.isEmpty(), "setter expected", m);
            return ".set ." + SET.get(s.getIdentifier().toString()) + " " + ls(items.get(id(s.getExpression())).name) + " " + exprs(a.subList(1, a.size())) + " " + expr(a.get(0));
        }
        if (index.containsKey(f)) { need(a.isEmpty(), "arguments", m); return ".callPara " + index.get(f); }
        if (f.equals("perform") || f.equals("call")) { need(a.size() == 2, f, m); return (f.equals("call") ? ".callProg " : ".perform ") + para(a.get(0)) + " " + para(a.get(1)); }
        need(EFFECTS.contains(f), "unknown function", m);
        return ".eff " + ls(snake(f)) + " " + args(f, a);
    }

    // -- data: static final T x = parent.make(...).option(...)...;
    void field(VariableTree v) {
        String n = v.getName().toString(), type = v.getType().toString();
        written(v.getModifiers(), v, Modifier.STATIC, Modifier.FINAL);
        need(!items.containsKey(n) && !files.containsKey(n) && !FIG.containsKey(n), "duplicate name", v);
        if (type.equals("Storage")) {
            String t = v.getInitializer().toString();
            need(n.equals("ws") && !storage && items.isEmpty() && t.matches("new Storage\\(\\)(\\.ibm\\(\\))?(\\.decimalComma\\(\\))?"), "storage", v);
            storage = true; ibm = t.contains(".ibm"); comma = t.contains(".decimalComma");
            return;
        }
        if (type.equals("Para")) { paraConst.put(n, method(v.getInitializer())); return; }
        Deque<MethodInvocationTree> chain = new ArrayDeque<>();
        Tree t = v.getInitializer();
        while (t instanceof MethodInvocationTree m) { chain.push(m); t = ((MemberSelectTree) m.getMethodSelect()).getExpression(); }
        String parent = id(t);
        MethodInvocationTree make = chain.pop();
        String mk = ((MemberSelectTree) make.getMethodSelect()).getIdentifier().toString();
        List<? extends ExpressionTree> a = make.getArguments();
        if (mk.equals("file")) { need(parent.equals("ws") && a.size() == 3, "file", v); file(n, a, chain); return; }
        Node x = new Node();
        x.name = str(a.get(0));
        need(items.values().stream().noneMatch(y -> y.name.equals(x.name)), "duplicate item", v);
        boolean link = mk.startsWith("linkage");
        x.kind = (link ? mk.substring(7) : mk).toLowerCase();
        need(Set.of("Group", "Num", "Text", "Edited", "Floating").contains(type) && x.kind.equals(type.toLowerCase()), "item", v);
        boolean named = Set.of("group", "floating").contains(x.kind);
        need(a.size() == (named ? 1 : 2) || x.kind.equals("num") && a.size() == 3, "item", v);
        if (x.kind.equals("edited")) x.picture = str(a.get(1)); else if (!named) x.d = num(a.get(1));
        if (a.size() == 3) x.s = num(a.get(2));
        Set<String> seen = new HashSet<>();
        for (MethodInvocationTree o : chain) {
            String k = ((MemberSelectTree) o.getMethodSelect()).getIdentifier().toString();
            need(seen.add(k), "option twice", o);
            need(o.getArguments().size() == (Set.of("occurs", "redefines", "value").contains(k) ? 1 : 0), "option", o);
            switch (k) {
                case "signed" -> x.signed = true;
                case "right" -> x.right = true;
                case "comp1" -> { need(x.kind.equals("floating"), "option", o); x.comp1 = true; }
                case "blankWhenZero" -> x.blank = true;
                case "comma" -> x.comma = true;
                case "occurs" -> x.occurs = num(o.getArguments().get(0));
                case "redefines" -> x.redefines = items.get(id(o.getArguments().get(0))).name;
                case "value" -> x.value = expr(o.getArguments().get(0)).replaceFirst("^\\(\\.all ", "(.fill ");
                default -> { need(USAGE.containsKey(k) && x.usage.isEmpty(), "option", o); x.usage = k; }
            }
        }
        // an unsigned DISPLAY number is the same in both dialects: the model calls it `disp`
        x.usage = x.usage.isEmpty() && !x.signed ? "disp" : USAGE.get(x.usage).get(ibm ? 1 : 0);
        items.put(n, x);
        if (parent.equals("ws")) (link ? linkage : working).add(x);
        else { need(items.containsKey(parent) && items.get(parent).kind.equals("group") && !link, "parent", v); items.get(parent).kids.add(x); }
    }

    void file(String n, List<? extends ExpressionTree> a, Deque<MethodInvocationTree> chain) {
        String name = str(a.get(0)), org = "sequential", access = "sequential", key = "", status = "", depending = "", assignTo = "";
        boolean optional = false, declared = false;
        long varying = 0;
        List<String> alt = new ArrayList<>();
        for (MethodInvocationTree o : chain) {
            String k = ((MemberSelectTree) o.getMethodSelect()).getIdentifier().toString();
            List<? extends ExpressionTree> b = o.getArguments();
            boolean alone = Set.of("line", "indexed", "random", "dynamic", "optional", "declared").contains(k);
            need(b.size() == (alone ? 0 : 1), "option", o);
            String x = alone || k.equals("varying") ? "" : items.get(id(b.get(0))).name;
            switch (k) {
                case "line", "indexed" -> { need(org.equals("sequential"), "option twice", o); org = k; }
                case "random", "dynamic" -> { need(access.equals("sequential"), "option twice", o); access = k; }
                case "key" -> { need(key.isEmpty(), "option twice", o); key = x; }
                case "status" -> { need(status.isEmpty(), "option twice", o); status = x; }
                case "depending" -> { need(depending.isEmpty(), "option twice", o); depending = x; }
                case "assignTo" -> { need(assignTo.isEmpty(), "option twice", o); assignTo = x; }
                case "varying" -> { need(varying == 0, "option twice", o); varying = num(b.get(0)); }
                case "optional" -> optional = true;
                case "declared" -> declared = true;
                case "alternateKey" -> alt.add("(" + ls(x) + ", false)");
                case "alternateKeyWithDuplicates" -> alt.add("(" + ls(x) + ", true)");
                default -> throw new Bad("option", o);
            }
        }
        files.put(n, name);
        fileTerms.add("⟨" + ls(name) + ", " + ls(str(a.get(1))) + ", " + ls(items.get(id(a.get(2))).name) + ", ." + org + ", ." + access + ", " + ls(key) + ", ["
            + String.join(", ", alt) + "], " + varying + ", " + ls(depending) + ", " + ls(status) + ", " + ls(assignTo) + ", " + optional + ", " + declared + "⟩");
    }

    /** `para(Cls::method)` -> method */
    String method(Tree t) {
        MethodInvocationTree m = inv(t);
        need("para".equals(plain(m)) && m.getArguments().size() == 1 && m.getArguments().get(0) instanceof MemberReferenceTree, "para(...)", t);
        return ref(m.getArguments().get(0));
    }
    String ref(Tree t) { MemberReferenceTree r = (MemberReferenceTree) t; need(id(r.getQualifierExpression()).equals(cls), "class", t); return r.getName().toString(); }

    String program(CompilationUnitTree u) {
        need(u.getPackage() == null, "package", "");
        for (ImportTree t : u.getImports()) {
            String q = t.getQualifiedIdentifier().toString();
            need(t.isStatic() ? q.startsWith("cobol.") && q.endsWith(".*") && LIBRARY.contains(q.substring(6, q.length() - 2)) : q.equals("cobol.*"), "import", t);
        }
        // the classes before the last one only hold fields: each extends the one before
        String above = null;
        List<? extends Tree> classes = u.getTypeDecls();
        for (Tree k : classes) {
            need(k instanceof ClassTree, "class", k);
            ClassTree c = (ClassTree) k;
            boolean last = k == classes.get(classes.size() - 1);
            need(Objects.equals(c.getExtendsClause() == null ? null : c.getExtendsClause().toString(), above) && c.getImplementsClause().isEmpty()
                && c.getKind() == Tree.Kind.CLASS && c.getTypeParameters().isEmpty() && c.getPermitsClause().isEmpty(), "class", c.getSimpleName());
            if (last) written(c.getModifiers(), c.getSimpleName(), Modifier.PUBLIC, Modifier.FINAL); else written(c.getModifiers(), c.getSimpleName(), Modifier.ABSTRACT);
            cls = above = c.getSimpleName().toString();
            for (Tree t : c.getMembers()) {
                if (t instanceof VariableTree v) { field(v); continue; }
                need(last && t instanceof MethodTree, "member", t);
                MethodTree m = (MethodTree) t;
                method(m);
                boolean piece = m.getModifiers().getFlags().contains(Modifier.PRIVATE);
                need((piece ? pieces : methods).put(m.getName().toString(), m) == null, "overload", m.getName());
            }
        }
        need(storage, "storage", "");
        for (String m : pieces.keySet()) need(!methods.containsKey(m) && !EFFECTS.contains(m) && !PURE.contains(m) && !CONTROL.contains(m), "method hides another", m);
        MethodTree main = methods.remove("main"), prog = methods.remove("program");
        MethodInvocationTree run = inv(((ExpressionStatementTree) main.getBody().getStatements().get(0)).getExpression());
        need(main.getBody().getStatements().size() == 1 && "run".equals(plain(run)) && id(run.getArguments().get(0)).equals(main.getParameters().get(0).getName().toString())
            && id(run.getArguments().get(1)).equals("ws") && ref(run.getArguments().get(2)).equals("program"), "main", main);
        List<String> order = new ArrayList<>();
        for (Tree t : run.getArguments().subList(3, run.getArguments().size())) order.add(t instanceof IdentifierTree ? paraConst.get(id(t)) : method(t));
        need(new HashSet<>(order).equals(methods.keySet()) && order.size() == methods.size(), "every method must be listed once", order);
        for (String m : order) {
            need(!EFFECTS.contains(m) && !PURE.contains(m) && !CONTROL.contains(m) && methods.get(m).getParameters().isEmpty(), "method hides the library", m);
            index.put(m, index.size());
        }
        StringBuilder b = new StringBuilder();
        for (String m : order)
            b.append("/-- ").append(m).append(" -/\ndef Prog.j").append(index.get(m)).append(" : List Java.Stmt :=\n  ").append(block(methods.get(m).getBody())).append("\n");
        b.append("def Prog.java : Java.Program where\n  data := {\n  items :=\n  ").append(working.stream().map(Node::lean).collect(Collectors.joining(",\n   ", "[", "]")))
            .append("\n  linkage := ").append(lst(linkage.stream().map(Node::lean))).append("\n  files := [").append(String.join(", ", fileTerms))
            .append("]\n  comma := ").append(comma).append("\n  ibm := ").append(ibm).append(" }\n  funcs := ").append(lst(order.stream().map(m -> "Prog.j" + index.get(m)))).append("\n  main := ").append(block(prog.getBody())).append("\n");
        return b.toString();
    }

    public static void main(String[] a) throws Exception {
        JavaCompiler jc = ToolProvider.getSystemJavaCompiler();
        DiagnosticCollector<JavaFileObject> d = new DiagnosticCollector<>();
        StandardJavaFileManager fm = jc.getStandardFileManager(d, null, null);
        JavacTask task = (JavacTask) jc.getTask(null, fm, d, List.of("-sourcepath", a[1], "-proc:none"), null, fm.getJavaFileObjects(Path.of(a[0])));
        CompilationUnitTree u = task.parse().iterator().next();
        String lean = new Java2Lean().program(u);               // before javac adds its own nodes
        task.analyze();                                         // names, overloads and types, checked by javac itself
        for (var x : d.getDiagnostics()) need(x.getKind() != Diagnostic.Kind.ERROR, "javac", x);
        System.out.write(lean.getBytes("UTF-8")); System.out.flush();
    }
}
