package cobol;

/** ON SIZE ERROR: division by zero, or a value that does not fit its PICTURE. */
public final class SizeError extends RuntimeException {
    SizeError() { super("size error", null, false, false); }
}
