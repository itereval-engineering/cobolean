package cobol;

/** Figurative constant: a pattern repeated to the size of the receiving field. Elsewhere, the text of the pattern. */
public record Fill(String pattern) implements CharSequence {
    @Override public int length() { return pattern.length(); }
    @Override public char charAt(int i) { return pattern.charAt(i); }
    @Override public CharSequence subSequence(int a, int b) { return pattern.subSequence(a, b); }
    @Override public String toString() { return pattern; }

    /** The pattern repeated to n characters. */
    String times(int n) { return pattern.repeat(n / pattern.length() + 1).substring(0, n); }
}
