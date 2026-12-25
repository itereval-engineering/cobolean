       identification division.
       program-id. classes.
       environment division.
       configuration section.
       special-names.
           class hexa is "0" thru "9" "A" thru "F" "abcdef"
           class sign-char "+-"
           .
       data division.
       working-storage section.
       01 a pic x(4) value "0AfF".
       01 b pic x(4) value "0A F".
       01 n pic 9(3) value 123.
       01 s pic s9(3) value -123.
       01 g.
          05 g1 pic x value "+".
          05 g2 pic x value "-".
       procedure division.
           if a is hexa display "a1" else display "a0".
           if a is not hexa display "a1" else display "a0".
           if b hexa display "b1" else display "b0".
           if b(1:2) is hexa display "b1" else display "b0".
           if n is hexa display "n1" else display "n0".
           if s is hexa display "s1" else display "s0".
           if g is sign-char display "g1" else display "g0".
           if not g sign-char or a hexa display "o1" else display "o0".
           move -120 to s
           if s is hexa display "s1" else display "s0".
           move "zz" to b
           perform until b hexa move "00AA" to b display b end-perform.
           stop run.
