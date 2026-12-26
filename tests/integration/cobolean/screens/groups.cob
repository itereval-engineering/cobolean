identification division.
program-id. groups.
data division.
working-storage section.
01 k pic x.
screen section.
01 s1 line 4 col 6.
   05 value "in".
   05 line 5 value "xx".
   05 value "yy".
01 s2 line 7.
   05 col 9 value "aa".
   05 col plus 2 value "bb".
   05 line plus 1 col 3 value "cc".
01 s3.
   05 value "zero".
   05 line 12 col 5.
      10 col 8 value "one".
      10 col plus 3 value "two".
   05 value "three".
   05 line 13.
      10 col 4 value "four".
      10 value "five".
      10 line 16 col 4 value "six".
   05 col 30 value "seven".
procedure division.
    display s1.
    accept k line 24 col 1.
    display s2.
    accept k line 24 col 1.
    display s3.
    accept k line 24 col 1.
    stop run.
*> KEYS: ENTER ENTER ENTER
