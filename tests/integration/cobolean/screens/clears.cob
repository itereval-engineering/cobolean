identification division.
program-id. clears.
*> KEYS: ENTER ENTER ENTER ENTER
*> ERASE SCREEN and ERASE LINE clear from the cursor to the end; an entry can clear without showing anything.
data division.
working-storage section.
01 answer pic x.
screen section.
01 page-of-text.
   05 line 1 col 1 value "first line of the page".
   05 line 2 col 1 value "second line of the page".
   05 line 3 col 1 value "third line of the page".
   05 line 4 col 1 value "fourth line of the page".
01 end-of-line.
   05 line 2 col 8 erase line.
   05 line 3 col 7 value "cut" erase eol.
01 whole-line.
   05 line 1 blank line.
   05 line 1 col 3 value "new".
01 end-of-screen.
   05 line 2 col 4 erase screen.
   05 line 6 col 1 value "last".
procedure division.
main-program.
    display page-of-text. accept answer at 1001.
    display end-of-line. accept answer at 1001.
    display whole-line. accept answer at 1001.
    display end-of-screen. accept answer at 1001.
    goback.
