       >>SOURCE FORMAT FREE
identification division.
program-id. ca.
data division.
working-storage section.
01 id1 pic x(8) value "sub1".
01 r pic 99.
01 e1 pic zz9.99.
01 e2 pic $9(4),999.
01 e3 pic 9b99.
01 e4 pic -(5)9.
procedure division.
s1 section.
p1. 
 call "sub1" using r. call "sub1" using r. display "1 " r.
 perform pa. go to pb.
pa. display "pa of s1".
pb. display "pb of s1".
s2 section.
p2. cancel id1. call "sub1" using r. display "2 " r.
 move "sub2" to id1. cancel id1. call "sub1" using r. call "sub2" using r. display "3 " r.
 cancel id1 "sub1". call "sub1" using r. display "4 " r. call "sub2" using r. display "5 " r.
 perform pa. go to pb.
 display "not here".
pa. display "pa of s2".
pb. display "pb of s2".
 move "1.50" to e1 e2 e3 e4. display e1 "|" e2 "|" e3 "|" e4 "|".
 move "  27.25" to e1 e2 e3 e4. display e1 "|" e2 "|" e3 "|" e4 "|".
 move "123456789" to e1 e2 e3 e4. display e1 "|" e2 "|" e3 "|" e4 "|".
 move "12" to e1 e2 e3 e4. display e1 "|" e2 "|" e3 "|" e4 "|".
 stop run.
identification division.
program-id. sub1.
data division.
working-storage section.
01 n pic 99 value 0.
linkage section.
01 r pic 99.
procedure division using r.
 add 1 to n. move n to r. goback.
end program sub1.
identification division.
program-id. sub2.
data division.
working-storage section.
01 n pic 99 value 10.
linkage section.
01 r pic 99.
procedure division using r.
 add 1 to n. move n to r. goback.
end program sub2.
end program ca.
