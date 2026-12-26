identification division.
program-id. p.
environment division.
input-output section.
file-control.
 select f assign "f.dat" organization sequential file status st.
data division.
file section.
fd f record varying from 3 to 12 depending on size-of-it.
01 r.
 05 h pic x(2).
 05 e pic x occurs 1 to 10 depending on n.
working-storage section.
01 st pic xx.
01 n pic 99 value 1.
01 size-of-it pic 99.
procedure division.
 open output f.
 perform varying n from 1 by 3 until n > 10
  move all "abcdefgh" to r
  compute size-of-it = 2 + n
  write r display st
 end-perform
 close f open input f
 perform until st = "10"
  move 10 to n move spaces to r
  read f at end display "end" not at end display size-of-it " " r end-read
 end-perform
 close f stop run.
