       identification division.
       program-id. largeval.
       data division.
       working-storage section.
       01 a pic 9(3) value 12345.
       01 b pic s9(3)v9 value -1234.56.
       01 c pic 99 value 1.55.
       01 d pic 9 comp value 119.
       01 e pic s9(3) comp value -4000.
       01 f pic 9(3) comp-5 value 61613.
       01 g pic s9(3) comp-3 value 1234.
       01 h pic s9(4)v99 value 12.345.
       01 i pic s9(3) sign leading separate value -1234.
       01 j pic 99 value 007.
       01 k pic v99 value 1.25.
       01 l binary-long value 1234567890.
       01 m pic s9(2) comp-5 value -100.
       01 n pic s9(3) value -1000.
       procedure division.
           display a " " b " " c " " d " " e " " f " " g " " h.
           display i " " j " " k " " l " " m " " n.
           if n < 0 display "neg" else display "pos".
           if n = 0 display "zero".
           add 1 to a b c d e f g h i j l m.
           display a " " b " " c " " d " " e " " f " " g " " h.
           display i " " j " " k " " l " " m.
           stop run.
