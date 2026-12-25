package cobol;

/** A paragraph: a method that GO TO or PERFORM ... THRU can name. */
public final class Para {
    final Runnable body;
    Para(Runnable body) { this.body = body; }
}
