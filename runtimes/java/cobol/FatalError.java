package cobol;

/** An error that stops the COBOL program too (input-output error that nobody handles, missing program): code 1. */
public final class FatalError extends CobolError {
    public FatalError(String why) { super(why); }
}
