package cobol;

/** STOP RUN, GOBACK and GO TO: exceptions without stack trace, so they cost little. */
public final class Jump extends RuntimeException {
    final Para target;
    Jump(Para target) { super(null, null, false, false); this.target = target; }
    static final Jump STOP = new Jump(null), BACK = new Jump(null);
}
