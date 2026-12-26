package cobol;

/** The program that is running: what the functions of the library share. */
final class Run {
    private Run() { }

    static Storage ws = new Storage();
    static Outside outside;
    /** What answers the full-screen statements. */
    static final Terminal terminal = new Terminal();
}
