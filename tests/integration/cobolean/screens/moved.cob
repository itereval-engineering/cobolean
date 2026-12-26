identification division.
program-id. moved.
data division.
working-storage section.
01 n pic 9(3) value 7.
01 p pic x(5) value "ab".
01 k pic x.
screen section.
01 s.
   05 line 3 col 5 value "abs".
   05 line plus 1 col 7 value "rel".
   05 value "next".
   05 line 9 value "nine".
01 s2.
   05 value "first".
   05 col plus 3 value "second".
   05 line plus 2 value "third".
procedure division.
    display s at 0101.
    accept k line 24 col 1.
    display s at 0510.
    accept k line 24 col 1.
    display s2 at 1220.
    accept k line 24 col 1.
    display s2 line 15 col 3.
    accept k line 24 col 1.
    stop run.
*> KEYS: ENTER ENTER ENTER ENTER
