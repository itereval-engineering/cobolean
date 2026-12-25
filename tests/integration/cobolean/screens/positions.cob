identification division.
program-id. positions.
*> KEYS: abc BACKSPACE x ENTER 1 2 LEFT 5 ENTER F2 pw ENTER ENTER ENTER
environment division.
configuration section.
special-names. crt status is pressed.
data division.
working-storage section.
01 pressed pic 9(4).
01 name pic x(8).
01 quantity pic 9(4) value 7.
01 price pic s9(3)v99 value 12.5.
01 secret pic x(4).
01 column-of-total pic 99 value 30.
01 total pic zzz,zz9.99.
01 place pic 9(4) value 0903.
procedure division.
    display "ORDER" line 1 col 30 with highlight "customer" line 3 col 3 with underline
    display "quantity" at 0403 with reverse-video.
    accept name line 3 col 15 with prompt.
    display "[" at 0315 name "]".
    accept quantity at 0415 with update.
    display quantity at 0415.
    accept omitted.
    display "key " line 6 col 3 pressed.
    accept secret line 7 col 3 with secure.
    compute total = quantity * price.
    display total line 4 col column-of-total.
    add 12 to column-of-total.
    display "euros" line 4 col column-of-total.
    display secret at place.
    display "over" "two" quantity.
    stop "waiting".
    display "last" no advancing.
    display "x" with blink.
    display "gone" line 9 col 40.
    display "then" at 1000 with erase eol.
    stop run.
