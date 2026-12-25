identification division.
program-id. exit-section.
data division.
working-storage section. 01 i pic 9.
procedure division.
main section.
m1. move 9 to return-code. call "sub1". display "rc " return-code. move 9 to return-code. call "sub2" display "rc2 " return-code
 move 9 to return-code. call "sub3" display "rc3 " return-code. move 0 to return-code.
 perform s1. display "--". perform p2. display "after p2". perform p1 thru p2. display "end". stop run.
s1 section.
p1. display "p1" add 1 to i if i = 1 exit section end-if display "p1 end".
p2. display "p2" if i > 1 exit section end-if display "p2 end".
p3. display "p3". if i = 3 exit section end-if. display "p3 end".
s2 section.
q1. display "q1".
 if i < 5 add 1 to i go to p1 end-if.
 stop run.
end program exit-section.
identification division.
program-id. sub1 initial.
procedure division.
 display "in " return-code move 5 to return-code display "set " return-code goback.
end program sub1.
identification division.
program-id. sub2.
procedure division.
 display "in " return-code move 5 to return-code goback.
end program sub2.
identification division.
program-id. sub3 initial.
data division. working-storage section. 01 x pic 9.
procedure division. goback.
end program sub3.
