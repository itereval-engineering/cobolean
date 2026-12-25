       identification division.
       program-id. synch2.
       data division.
       working-storage section.
       01 g.
          05 a pic x.
          05 b pic s9(4) comp sync.
          05 c pic x.
          05 d pic s9(9) comp-5 sync.
          05 e pic 9.
          05 f pic s9(18) comp sync.
          05 h pic 9(3) comp sync.
          05 k pic 9(8) comp sync.
          05 l pic 9(8) comp sync value 3.
          05 m pic 9.
          05 n pic 9(8) comp sync.
          05 o pic x(3).
       01 g2.
          05 a2 pic x value "a".
          05 b2 pic s9(4) comp sync.
          05 c2 pic x.
          05 d2 pic s9(4) comp sync.
       01 r pic x(60).
       01 k3 pic 99.
       procedure division.
           move g to r perform show-it. move all "*" to g.
           initialize g. move g to r perform show-it.
           move g2 to r perform show-it. move all "*" to g2.
           initialize g2. move g2 to r perform show-it.
           stop run.
       show-it.
           perform varying k3 from 1 by 1 until k3 > 55
             if r(k3:1) = low-value display "." no advancing
             else if r(k3:1) < space display "+" no advancing
             else if r(k3:1) = space display "_" no advancing
             else display r(k3:1) no advancing end-if end-if end-if
           end-perform
           display " ".
