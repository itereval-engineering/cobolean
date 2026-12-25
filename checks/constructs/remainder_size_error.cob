       identification division.
       program-id. remaind.
       data division.
       working-storage section.
       01 a pic s9(5) value 12345. 01 b pic s9(3) value 7.
       01 q pic s9(3) value 0. 01 r pic s9(3) value 0.
       01 q2 pic s9(5)v9 value 0. 01 r2 pic 9 value 0.
       procedure division.
           perform try-it. move 0 to b. perform try-it.
           move 999 to b. perform try-it. move -50 to b. perform try-it.
           move -77 to a. perform try-it. move 7 to b. perform try-it.
           stop run.
       try-it.
           divide a by b giving q remainder r on size error
             display "se" not on size error display "ok" end-divide
           display q " " r.
           divide b into a giving q2 remainder r2 size error
             display "se" end-divide
           display q2 " " r2.
           divide a by b giving q remainder r not size error
             display "ok" end-divide
           display q " " r.
