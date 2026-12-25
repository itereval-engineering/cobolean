       identification division.
       program-id. extern1.
       data division.
       working-storage section.
       01 xb binary-long external.
       01 xs pic s9(4) comp external.
       01 xc pic 9(4)v99 comp external.
       procedure division.
           display xb " " xs " " xc.
           add 1.5 to xb xs xc.
           display xb " " xs " " xc.
           stop run.
