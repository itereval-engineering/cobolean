*> COL PLUS on the first field of a screen counts from column 1, and from column 0 after a BLANK SCREEN alone.
*> KEYS: ENTER ENTER
identification division.
program-id. columns.
data division.
working-storage section.
01 answer pic x.
screen section.
01 first-field.
 02 line 3 col plus 2 value "a".
 02 col plus 3 value "b".
 02 line plus 1 col plus 2 value "c".
01 after-blank.
 02 blank screen.
 02 line 5 col plus 2 value "d".
procedure division.
 display first-field.
 accept answer at 2001.
 display after-blank.
 accept answer at 2001.
 stop run.
