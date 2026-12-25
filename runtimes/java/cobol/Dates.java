package cobol;

/** FUNCTION INTEGER-OF-DATE, DATE-OF-INTEGER and TEST-DATE-YYYYMMDD. Day 1 is 1601-01-01. TRUSTED, tested. */
public final class Dates {
    private Dates() { }

    private static final long DAY0 = java.time.LocalDate.of(1600, 12, 31).toEpochDay();
    private static final long LAST = java.time.LocalDate.of(9999, 12, 31).toEpochDay() - DAY0;

    /** 0 for a date YYYYMMDD; 1, 2, 3 for a wrong year, month, day. */
    public static Dec testDate(Dec n) { return Dec.of(wrong(Texts.integer(n)), 0); }

    private static int wrong(long n) {
        long y = n / 10000, m = n / 100 % 100, d = n % 100;
        if (y < 1601 || y > 9999) return 1;
        if (m < 1 || m > 12) return 2;
        return d >= 1 && d <= java.time.YearMonth.of((int) y, (int) m).lengthOfMonth() ? 0 : 3;
    }

    /** The number of the day of a date YYYYMMDD, 0 for a wrong date. */
    public static Dec integerOfDate(Dec n) {
        long k = Texts.integer(n);
        if (wrong(k) != 0) return Dec.of(0, 0);
        return Dec.of(java.time.LocalDate.of((int) (k / 10000), (int) (k / 100 % 100), (int) (k % 100)).toEpochDay() - DAY0, 0);
    }

    /** The number of the day of a date YYYYDDD, 0 if there is no such day. */
    public static Dec integerOfDay(Dec n) {
        long k = Texts.integer(n), y = Math.floorDiv(k, 1000L), d = Math.floorMod(k, 1000L);
        if (y < 1601 || y > 9999 || d < 1 || d > java.time.Year.of((int) y).length()) return Dec.of(0, 0);
        return Dec.of(java.time.LocalDate.ofYearDay((int) y, (int) d).toEpochDay() - DAY0, 0);
    }

    /** The date YYYYMMDD of a day, 0 outside 1601 to 9999. */
    public static Dec dateOfInteger(Dec n) {
        long k = Texts.integer(n);
        if (k < 1 || k > LAST) return Dec.of(0, 0);
        java.time.LocalDate d = java.time.LocalDate.ofEpochDay(k + DAY0);
        return Dec.of(d.getYear() * 10000L + d.getMonthValue() * 100 + d.getDayOfMonth(), 0);
    }
}
