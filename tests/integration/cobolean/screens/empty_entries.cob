identification division.
program-id. empty-entries.
data division.
working-storage section.
01 k pic x.
01 n pic 9(3) value 5.
screen section.
01 s.
   05 background-color 1 foreground-color 7.
   05 line 1 col 4 erase eol.
   05 line 3 col 5 value "abc".
   05 value "def" highlight.
   05 line 4 col 3.
   05 value "zz".
   05 line 5 col 3 erase eol.
   05 col plus 2 value "yy".
   05 highlight.
   05 line 6 pic 9(3) using n.
procedure division.
    display "0123456789" line 1 col 1.
    display "0123456789" line 3 col 1.
    display "0123456789" line 4 col 1.
    display "0123456789" line 5 col 1.
    display s.
    accept s.
    display n line 20 col 1.
    display s at 0101.
    accept s at 0101.
    display s at 0803.
    accept s line 8 col 3.
    display n line 20 col 1.
    accept k line 24 col 1.
    stop run.
*> KEYS: 1 ENTER 2 ENTER 3 TAB 4 ENTER ENTER
