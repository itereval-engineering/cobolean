       identification division.
       program-id. alter-go-to.
       data division.
       working-storage section.
       01 i pic 9 value 0.
       procedure division.
       main section.
       a1.
           perform b1.
           alter b1 to proceed to b3 b2 to b4.
           perform b1.
           perform b2 thru b4.
           alter b1 to proceed to b2.
           go to b1.
       oth section.
       b1.
           go to b2.
       b2.
           go to b3.
       b3.
           display "b3" add 1 to i if i > 5 stop run.
       b4.
           display "b4" i.
           add 1 to i if i > 6 stop run.
           go to b1.
