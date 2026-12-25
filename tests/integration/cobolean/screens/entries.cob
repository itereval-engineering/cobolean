*> KEYS: 1 LEFT LEFT - TAB 7 0 ENTER x LEFT LEFT 4 2 0 ENTER ENTER
identification division.
program-id. entries.
data division.
working-storage section.
01 code-typed pic x(5) value "a b".
01 amount pic 9(4) value 25.
01 secret pic 9(3) value 0.
01 letter pic x value "k".
01 total pic zz9 value 8.
screen section.
01 form.
  02 blank screen.
  02 line 2 col 3 value "Amount" underline.
  02 line 2 col 12 pic 9(4) using amount.
  02 line 3 col 12 pic x(5) using code-typed.
  02 line 4 col 3 value "Total" blank line.
  02 line 4 col 12 pic zz9 from total secure.
procedure division.
  display "########" line 4 col 1.
  accept form.
  display form.
  accept letter line 6 col 3 with auto.
  display "one" line 7 col 3 with underline "two" "three" line 8 col 3.
  accept secret line 9 col 3 with secure.
  accept amount line 10 col 3 with update.
  display amount line 12 col 3 code-typed line 13 col 3 secret line 14 col 3 letter line 15 col 3.
  stop run.
