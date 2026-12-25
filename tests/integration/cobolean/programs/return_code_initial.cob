identification division.
program-id. return-code-initial.
data division.
working-storage section. 01 r pic s9(4) value 3. 01 x pic x(30). 01 t pic x(12) value "ab". 01 s pic s9(3) value -4.
procedure division.
 call "suba" returning r. display "r " r " rc " return-code. call "suba" returning r. display "r " r " rc " return-code.
 move function length(t) to x display x move length of t to x display x move function length("abc") to x display x.string "L" function length(t) length of t function length("abcd") delimited by size "." into x. display x.
 perform z1. display "main".
 call "subb".
s1 section.
z1. display "z1" exit section.
z2. display "z2".
s3 section.
z4. display "z4" exit section.
z5. display "z5". 
s5 section.
z6. display "z6". call "subb".
end program return-code-initial.
identification division.
program-id. suba initial.
procedure division. move 5 to return-code goback.
end program suba.
identification division.
program-id. subb initial.
procedure division. move 5 to return-code stop run.
end program subb.
