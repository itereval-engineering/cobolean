       identification division.
       program-id. h.
       environment division.
       configuration section.
       special-names. decimal-point is comma.
       data division.
       working-storage section.
       01 g pic x(8) value "0". 
       01 n redefines g pic 9(6)v99.
       01 n2 redefines g pic s9(6)v99.
       01 n3 redefines g pic 9(5)v999.
       procedure division.
           display n "|" n2 "|" n3 "|".
           move "12 4 6 8" to g display n "|" n3 "|" n2.
           move "      12" to g display n "|" n3 "|" n2.
           move "       2" to g display n "|" n3 "|" n2.
           move "000000 2" to g display n "|" n3 "|" n2.
           move "1234563 " to g display n "|" n3 "|" n2.
           move "        " to g display n "|" n3 "|" n2.
           stop run.
