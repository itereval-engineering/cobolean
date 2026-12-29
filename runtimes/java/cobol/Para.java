package cobol;

/** A paragraph: a method that GO TO or PERFORM ... THRU can name. */
public final class Para {
    final Runnable body;
    /** The GO TO that names it: always the same object, since it holds nothing else. */
    final Jump jump = new Jump(this);
    /** Its rank in the program. */
    int place;
    Para(Runnable body) { this.body = body; }
}
