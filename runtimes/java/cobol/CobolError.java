package cobol;

/** Behaviour outside the model (invalid digits, subscript out of range...): the run stops with code 77, it never guesses. */
public class CobolError extends RuntimeException {
    public CobolError(String why) { super(why); }

    /** A function of the interface that is not written yet. */
    static CobolError todo(String what) { return new CobolError("not written yet: " + what); }
}
