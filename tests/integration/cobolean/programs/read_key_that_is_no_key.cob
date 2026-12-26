identification division.
program-id. p.
environment division.
input-output section.
file-control.
 select f assign "f.dat" organization indexed access dynamic record key k alternate record key a with duplicates file status st.
 select g assign "g.dat" organization indexed access random record key k2 file status st.
data division.
file section.
fd f.
01 r. 05 k pic 99. 05 a pic x. 05 b pic x(3).
fd g.
01 r2. 05 k2 pic 99. 05 b2 pic x(3).
working-storage section.
01 st pic xx.
01 wk pic 99 value 2.
01 i pic 99.
procedure division.
 open output f perform varying i from 1 by 1 until i > 4 move i to k move "z" to a move "abc" to b write r end-perform close f
 read f key is wk display "a" st
 open i-o f
 move 2 to k
 read f key is wk invalid key display "inv " st not invalid key display "ok" end-read
 display r
 read f next display st r
 move 2 to k read f display st r
 read f key wk display st r
 read f next display st r
 move 2 to k read f display st r
 read f key b display st r
 rewrite r display st
 delete f display st
 read f previous display st r
 read f key is a display st r
 close f
 open input f read f key wk display st close f
 open i-o g read g key k display st close g
 open output g move 1 to k2 write r2 close g open input g read g key b2 display st read g key k2 display st
 stop run.
