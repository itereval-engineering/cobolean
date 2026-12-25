       identification division.
       program-id. shell.
       environment division.
       input-output section.
       file-control.
           select f assign to "f.txt" organization line sequential
             file status fs.
       data division.
       file section.
       fd f.
       01 fr pic x(10).
       working-storage section.
       01 cm pic x(60).
       01 fs pic xx.
       01 r pic s9(9) comp-5.
       01 r2 pic 9(6).
       01 x pic x(5).
       01 n1 pic s9(4) comp.
       01 n2 pic s9(3) comp-3.
       01 n3 pic s9(4).
       01 n4 pic 9(2)v9.
       01 n5 pic s9(4) comp-5.
       01 g.
          05 g1 pic x(9) value "echo grp ".
          05 g2 pic 9(2) value 12.
       procedure division.
       main-par.
           display "one"
           call "SYSTEM" using "echo hello; exit 3"
             on exception display "never"
             not on exception display "never either"
           end-call
           display "rc " return-code
           move 5 to return-code
           move "exit 5" to cm
           call "SYSTEM" using cm returning r
           display "rc " return-code " r " r
           call "SYSTEM" using by content cm giving r2
           display "r2 " r2
           move spaces to cm
           call "SYSTEM" using cm returning r2
           display "blank " r2
           move low-values to cm
           call "SYSTEM" using cm
           display "low " return-code
           call "SYSTEM" using g
           call "system" using "echo lower; exit 2"
           display "g " return-code
           display "prompt " no advancing
           accept x
           call "SYSTEM" using "echo before the prompt"
           display "[" x "]"
           display "x" upon syserr
           open output f
           move "abc" to fr
           write fr
           call "SYSTEM" using "echo open"
           close f
           call "SYSTEM" using "echo def >> f.txt; grep -c . f.txt"
           open input f
           perform until fs not = "00"
             read f not at end display fr end-read
           end-perform
           close f
           call "SYSTEM" using "rm f.txt"
           open input f
           display "fs " fs
           move "nonexistent_cmd 2>/dev/null" to cm
           call "SYSTEM" using function trim(cm)
           display "nx " return-code
           call "SYSTEM" using cm returning n1
           call "SYSTEM" using cm returning n2
           call "SYSTEM" using cm returning n3
           call "SYSTEM" using cm returning n4
           call "SYSTEM" using cm returning n5
           display n1 " " n2 " " n3 " " n4 " " n5
           display "tail" no advancing
           call "SYSTEM" using "exit 1"
           stop run.
