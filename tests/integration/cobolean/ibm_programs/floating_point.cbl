       IDENTIFICATION DIVISION.
       PROGRAM-ID. A.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC 9(3) VALUE 12.
       01 J PIC 9(3)V9 VALUE 2.5.
       01 K PIC S9(5)V99 VALUE -7.25.
       01 E PIC ZZ,ZZ9.99.
       01 T PIC X(10) VALUE "12.77".
       01 N PIC 9(2) VALUE 11.
       01 Q PIC 9(12).
       01 R PIC S9(9)V9(4).
       PROCEDURE DIVISION.
           COMPUTE I = FUNCTION NUMVAL(T).
           DISPLAY I.
           COMPUTE J = FUNCTION NUMVAL(T) / 3.
           DISPLAY J.
           COMPUTE E = FUNCTION NUMVAL(T) * 100 + 1.
           DISPLAY E.
           COMPUTE R = FUNCTION SQRT(2).
           DISPLAY R.
           COMPUTE R ROUNDED = FUNCTION SQRT(J * J + I) / (J - 1).
           DISPLAY R.
           COMPUTE R = J ** 0.5.
           DISPLAY R.
           COMPUTE R = I ** 1.5 * K.
           DISPLAY R.
           COMPUTE R = (- K + FUNCTION SQRT(K * K + 4 * J)) / (2 * J).
           DISPLAY R.
           COMPUTE Q = 2 ** N.
           DISPLAY Q.
           COMPUTE Q = Q + I * 2 ** (N - 1).
           DISPLAY Q.
           COMPUTE R = FUNCTION MAX(K J) / 3 * 3.
           DISPLAY R.
           COMPUTE R = (K + FUNCTION MIN(K 0)) / 7.
           DISPLAY R.
           COMPUTE R = FUNCTION ABS(K) / 7.
           DISPLAY R.
           COMPUTE R = FUNCTION INTEGER(K) / 7.
           DISPLAY R.
           COMPUTE R = FUNCTION INTEGER-PART(K * J) / 7 + J.
           DISPLAY R.
           COMPUTE Q = FUNCTION SQRT(144).
           DISPLAY Q.
           ADD FUNCTION NUMVAL(T) TO K.
           DISPLAY K.
           COMPUTE I = FUNCTION NUMVAL("12345") * 100
              ON SIZE ERROR DISPLAY "SIZE" END-COMPUTE.
           COMPUTE I = FUNCTION NUMVAL("5") / 0
              ON SIZE ERROR DISPLAY "ZERO" END-COMPUTE.
           IF FUNCTION SQRT(17) > 4 DISPLAY "GT" END-IF.
           IF J * J < FUNCTION SQRT(K * K) DISPLAY "LT" ELSE
             DISPLAY "GE" END-IF.
           GOBACK.
