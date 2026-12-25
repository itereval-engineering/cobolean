       identification division.
       program-id. synch.
       data division.
       working-storage section.
       01 g.
          05 a pic x value "a".
          05 b pic s9(4) comp sync value 1.
          05 c pic x value "c".
          05 d pic s9(9) comp-5 synchronized right value 2.
          05 e pic x value "e".
          05 f pic s9(18) comp sync left value 3.
          05 h pic 9(3) sync value 4.
          05 i pic s9(5) comp-3 sync value 5.
          05 sg.
             10 j pic x value "j".
             10 k pic 9(2) comp-5 sync value 6.
             10 l pic 9(8) binary sync value 7.
       01 r redefines g pic x(36).
       01 n pic s9(4) comp sync value 9.
       01 k2 pic 999 comp-5.
       01 k3 pic 999.
       procedure division.
           move function length(g) to k3. display k3.
           perform show-it.
           initialize g. perform show-it.
           move spaces to g. perform show-it.
           move 1 to b d f. perform show-it. display n.
           stop run.
       show-it.
           perform varying k3 from 1 by 1 until k3 > length of g
             if r(k3:1) = low-value display "." no advancing
             else if r(k3:1) < space display "+" no advancing
             else display r(k3:1) no advancing end-if end-if
           end-perform
           display " ".
