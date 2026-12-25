//KIT9     JOB (ACCOUNT),'REAL PROGRAMS',CLASS=A,MSGCLASS=X,
//         NOTIFY=&SYSUID,REGION=0M
//         EXPORT SYMLIST=*
//         SET HLQ=&SYSUID..KITIBM
//         SET RES=&HLQ..RKIT9
//CLEAN    EXEC PGM=IEFBR14
//D        DD DSN=&RES,DISP=(MOD,DELETE),UNIT=SYSDA,SPACE=(TRK,1)
//KD01 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD01,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD01.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-CHECK-AUTOMATION/EMPPAY.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD01,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD01(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD02 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD02,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. EMPPAY.
       AUTHOR. ASHIS KUMAR NAIK.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       77 REC-COUNTER PIC 9(1).
       01 EMP-RECORD.
         05 EMP-NAME.
           10 EMP-FNAME PIC X(15) VALUE 'FRANCISCO'.
           10 EMP-LNAME PIC X(15).
         05 EMP-HOURLY-RATE PIC 9(3)V99.
         05 EMP-OT-RATE PIC V99.
         05 EMP-REWARD PIC V99.
         05 EMP-HOURS PIC 9(3).
         05 EMP-PAY-WEEK PIC 9(7)V99.
         05 EMP-PAY-MONTH PIC 9(7)V99.

       PROCEDURE DIVISION.
         PERFORM INITIALIZATION.
         PERFORM PAYMENT-WEEKLY.
         PERFORM PAYMENT-MONTHLY.
         PERFORM SHOW-OUTPUT.
         STOP RUN.

       INITIALIZATION.
         MOVE "Millard" TO EMP-FNAME.
         MOVE "Fillmore" TO EMP-LNAME.
         MOVE 19 TO EMP-HOURS.
         MOVE 23.50 TO EMP-HOURLY-RATE.

       PAYMENT-WEEKLY.
         IF EMP-HOURS >= 40
           MOVE .25 TO EMP-OT-RATE
         ELSE IF EMP-HOURS >= 50
           MOVE .50 TO EMP-OT-RATE
         ELSE
           MOVE ZERO TO EMP-OT-RATE.
         COMPUTE EMP-PAY-WEEK =
           (EMP-HOURS * EMP-HOURLY-RATE) * (1 + EMP-OT-RATE).

       PAYMENT-MONTHLY.
         IF EMP-HOURS > 150
           MOVE .50 TO EMP-REWARD
         ELSE
           MOVE ZERO TO EMP-REWARD.
         COMPUTE EMP-PAY-MONTH =
             (EMP-PAY-WEEK * 4) * (1 + EMP-REWARD).

       SHOW-OUTPUT.
         DISPLAY "Name: " EMP-NAME.
         DISPLAY "Hours Worked Per Week: " EMP-HOURS.
         DISPLAY "Hourly Rate: " EMP-HOURLY-RATE.
         DISPLAY "Bonus-Rate: " EMP-OT-RATE.
         DISPLAY "Gross Pay Per Week: " EMP-PAY-WEEK .
         DISPLAY "Gross Pay Per Month: " EMP-PAY-MONTH .
         DISPLAY "Hi Chris - how's Loretta today?".
/*
//LKED.SYSLIN DD DSN=&&OD02,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD02(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD03 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD03,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD03.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP LEARN-COBOL/SORT-TRANSACTIONS.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD03,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD03(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD04 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD04,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SORT-TRANSACTIONS.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-I                  PIC 9 VALUE 1.
       01  WS-J                  PIC 9 VALUE 1.
       01  WS-MONEY              PIC $$$,$$9.99.
       01  TXN-TABLE.
           05 TXN OCCURS 5 TIMES.
              10 TXN-ACCOUNT     PIC X(05).
              10 TXN-AMOUNT      PIC 9(05)V99.
       01  TEMP-TXN.
           05 TEMP-ACCOUNT       PIC X(05).
           05 TEMP-AMOUNT        PIC 9(05)V99.

       PROCEDURE DIVISION.
           MOVE "A200" TO TXN-ACCOUNT(1).
           MOVE 0100.00 TO TXN-AMOUNT(1).
           MOVE "A100" TO TXN-ACCOUNT(2).
           MOVE 0025.50 TO TXN-AMOUNT(2).
           MOVE "A300" TO TXN-ACCOUNT(3).
           MOVE 0300.00 TO TXN-AMOUNT(3).
           MOVE "A100" TO TXN-ACCOUNT(4).
           MOVE 0010.00 TO TXN-AMOUNT(4).
           MOVE "A200" TO TXN-ACCOUNT(5).
           MOVE 0075.25 TO TXN-AMOUNT(5).

           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 4
               PERFORM VARYING WS-J FROM WS-I BY 1 UNTIL WS-J > 5
                   IF TXN-ACCOUNT(WS-J) < TXN-ACCOUNT(WS-I)
                       PERFORM SWAP-ROWS
                   ELSE
                       IF TXN-ACCOUNT(WS-J) = TXN-ACCOUNT(WS-I)
                          AND TXN-AMOUNT(WS-J) < TXN-AMOUNT(WS-I)
                           PERFORM SWAP-ROWS
                       END-IF
                   END-IF
               END-PERFORM
           END-PERFORM.

           DISPLAY "SORTED TRANSACTIONS".
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 5
               MOVE TXN-AMOUNT(WS-I) TO WS-MONEY
               DISPLAY TXN-ACCOUNT(WS-I) " " WS-MONEY
           END-PERFORM.
           GOBACK.

       SWAP-ROWS.
           MOVE TXN(WS-I) TO TEMP-TXN.
           MOVE TXN(WS-J) TO TXN(WS-I).
           MOVE TEMP-TXN TO TXN(WS-J).
/*
//LKED.SYSLIN DD DSN=&&OD04,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD04(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD05 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD05,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD05.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL68-MAINFRAME-PROJECTS/PROJ3.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD05,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD05(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD06 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD06,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
      ******************************************************************
      * FILENAME: HERC01.SOURCE.COBOL(PROJ3)                           *
      * PROJECT 3: CONDITIONAL LOGIC AND CONTROL FLOW                  *
      * This program is designed for COBOL 68 environments.            *
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PROJ3.
      *
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
      *
       DATA DIVISION.
       WORKING-STORAGE SECTION.
      *
       01  WS-DATA-FIELDS.
           05  WS-TEST-NUMBER          PIC S9(5) VALUE +0.
           05  WS-CHOICE               PIC X(1)  VALUE 'B'.
           05  WS-LOOP-COUNTER         PIC 9(2)  VALUE 0.
       01  WS-DISPLAY-NUMBER           PIC -ZZZ99.
      *
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY ' '.
           DISPLAY 'PROJECT 3: CONDITIONAL LOGIC AND CONTROL FLOW'.
           DISPLAY '-----------------------------------------------'.
      *
      *    TASK 1: IF/ELSE FOR NUMBER CONDITION ---
           DISPLAY ' '.
           DISPLAY '--- IF/ELSE DEMONSTRATION ---'.
      *
           MOVE 10 TO WS-TEST-NUMBER.
           PERFORM CHECK-NUMBER-CONDITION THRU
               CHECK-NUMBER-CONDITION-EXIT.
      *
           MOVE -5 TO WS-TEST-NUMBER.
           PERFORM CHECK-NUMBER-CONDITION THRU
               CHECK-NUMBER-CONDITION-EXIT.
      *
           MOVE 0 TO WS-TEST-NUMBER.
           PERFORM CHECK-NUMBER-CONDITION THRU
               CHECK-NUMBER-CONDITION-EXIT.
      *
      *    TASK 2: EVALUATE FOR MULTIPLE CHOICE ---
           DISPLAY ' '.
           DISPLAY '--- EVALUATE STATEMENT DEMONSTRATION ---'.
      *
           MOVE 'A' TO WS-CHOICE.
           PERFORM PROCESS-CHOICE THRU PROCESS-CHOICE-EXIT.
      *
           MOVE 'B' TO WS-CHOICE.
           PERFORM PROCESS-CHOICE THRU PROCESS-CHOICE-EXIT.
      *
           MOVE 'C' TO WS-CHOICE.
           PERFORM PROCESS-CHOICE THRU PROCESS-CHOICE-EXIT.
      *
           MOVE 'X' TO WS-CHOICE.
           PERFORM PROCESS-CHOICE THRU PROCESS-CHOICE-EXIT.
      *
      *    TASK 3: PERFORM N TIMES LOOP ---
           DISPLAY ' '.
           DISPLAY '--- PERFORM VARYING LOOP (1 TO 10) ---'.
      *
           MOVE 1 TO WS-LOOP-COUNTER.
           PERFORM DISPLAY-LOOP-COUNTER
               10 TIMES.
      *
           DISPLAY '-----------------------------------------------'.
           STOP RUN.
      *
       CHECK-NUMBER-CONDITION.
           MOVE WS-TEST-NUMBER TO WS-DISPLAY-NUMBER.
           DISPLAY 'CHECKING NUMBER: ' WS-DISPLAY-NUMBER.
           IF WS-TEST-NUMBER > 0
               DISPLAY '    RESULT: THE NUMBER IS POSITIVE.'
           ELSE IF WS-TEST-NUMBER < 0
               DISPLAY '    RESULT: THE NUMBER IS NEGATIVE.'
           ELSE
               DISPLAY '    RESULT: THE NUMBER IS ZERO.'.
      *
       CHECK-NUMBER-CONDITION-EXIT.
           EXIT.
      *
      * IN COBOL 68, EVALUATE IS NOT AVAILABLE
       PROCESS-CHOICE.
           DISPLAY 'PROCESSING CHOICE: ' WS-CHOICE.
           IF WS-CHOICE = 'A'
               DISPLAY '   SELECTED: OPTION A - ALPHA.'
           ELSE IF WS-CHOICE = 'B'
               DISPLAY '   SELECTED: OPTION B - BETA.'
           ELSE IF WS-CHOICE = 'C'
               DISPLAY '   SELECTED: OPTION C - GAMMA.'
           ELSE
               DISPLAY '   SELECTED: INVALID OR OTHER OPTION.'.
      *
       PROCESS-CHOICE-EXIT.
           EXIT.
      *
       DISPLAY-LOOP-COUNTER.
           DISPLAY 'NUMBER: ' WS-LOOP-COUNTER.
           ADD 1 TO WS-LOOP-COUNTER.
/*
//LKED.SYSLIN DD DSN=&&OD06,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD06(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD07 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD07,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD07.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL68-MAINFRAME-PROJECTS/PROJ1.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD07,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD07(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD08 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD08,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
      ******************************************************************
      * FILENAME: HERC01.SOURCE.COBOL(PROJ1)                           *
      * PROJECT 1: DATA MANIPULATION AND BASIC ARITHMETIC              *
      * This program is designed for COBOL 68 environments.            *
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PROJ1.
      *
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
      *
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-DATA-FIELDS.
           05  WS-ALPHANUMERIC-FIELD   PIC X(20) VALUE 'HI COBOL WORLD'.
           05  WS-INTEGER-1            PIC 9(5)  VALUE 12345.
           05  WS-INTEGER-2            PIC 9(5)  VALUE 00050.
           05  WS-PACKED-DECIMAL-1     PIC S9(3)V99 COMP-3 VALUE +12.34.
           05  WS-PACKED-DECIMAL-2     PIC S9(3)V99 COMP-3 VALUE -05.25.
           05  WS-DISPLAY-PACKED-DECIMAL-2 PIC -Z(5).99.
           05  WS-RESULT-ADD           PIC S9(5)V99 COMP-3.
           05  WS-DISPLAY-ADD          PIC +Z(5).99.
           05  WS-RESULT-SUB           PIC S9(5)V99 COMP-3.
           05  WS-DISPLAY-SUB          PIC +Z(9).99.
           05  WS-RESULT-MUL           PIC S9(6)V99 COMP-3.
           05  WS-DISPLAY-MUL          PIC +,ZZZ,ZZZ.99.
           05  WS-RESULT-DIV           PIC S9(5)V99 COMP-3.
           05  WS-DISPLAY-DIV          PIC +Z(11).99.
           05  WS-MOVE-TARGET-ALPHA    PIC X(20).
           05  WS-MOVE-TARGET-NUM      PIC 9(5).
      *
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY 'PROJECT 1: BASIC COBOL PROGRAM'.
           DISPLAY '------------------------------------'.
      *
           COMPUTE WS-RESULT-ADD =
               WS-INTEGER-1 + WS-INTEGER-2.
           MOVE WS-RESULT-ADD TO WS-DISPLAY-ADD.
      *
           COMPUTE WS-RESULT-SUB =
               WS-PACKED-DECIMAL-1 - WS-PACKED-DECIMAL-2.
           MOVE WS-RESULT-SUB TO WS-DISPLAY-SUB.
      *
           COMPUTE WS-RESULT-MUL =
               WS-INTEGER-1 * WS-PACKED-DECIMAL-1.
           MOVE WS-RESULT-MUL TO WS-DISPLAY-MUL.
      *
           COMPUTE WS-RESULT-DIV =
               WS-INTEGER-1 / WS-INTEGER-2.
           MOVE WS-RESULT-DIV TO WS-DISPLAY-DIV.
      *
           MOVE WS-ALPHANUMERIC-FIELD TO WS-MOVE-TARGET-ALPHA.
           MOVE WS-INTEGER-1 TO WS-MOVE-TARGET-NUM.
           MOVE WS-PACKED-DECIMAL-2 TO WS-DISPLAY-PACKED-DECIMAL-2.
      *
           DISPLAY 'ALPHANUMERIC (PIC X(20) ): '
                WS-ALPHANUMERIC-FIELD.
           DISPLAY 'INTEGER 1 (PIC 9(5)): '
                WS-INTEGER-1.
           DISPLAY 'INTEGER 2 (PIC 9(5)): '
                WS-INTEGER-2.
           DISPLAY 'PACKED DECIMAL 1 (PIC S9(3)V99 COMP-3): '
                WS-PACKED-DECIMAL-1.
           DISPLAY 'PACKED DECIMAL 2 ((PIC S9(3)V99 COMP-3): '
                WS-PACKED-DECIMAL-2.
           DISPLAY 'PACKED DECIMAL 2 (PIC -Z(3).99): '
                WS-DISPLAY-PACKED-DECIMAL-2.
           DISPLAY 'ADD RESULT (PIC S9(5)V99 COMP-3): '
                WS-RESULT-ADD.
           DISPLAY 'ADD RESULT (PIC +Z(5).99): '
                WS-DISPLAY-ADD.
           DISPLAY 'SUBTRACT RESULT (PIC S9(5)V99 COMP-3): '
                WS-RESULT-SUB.
           DISPLAY 'SUBTRACT RESULT (PIC +Z(9).99): '
                WS-DISPLAY-SUB.
           DISPLAY 'MULTIPLY RESULT (PIC S9(5)V99 COMP-3): '
                WS-RESULT-MUL.
           DISPLAY 'MULTIPLY RESULT (PIC +,ZZZ,ZZZ.99 - FIXED): '
                WS-DISPLAY-MUL.
           DISPLAY 'DIVIDE RESULT (PIC S9(5)V99 COMP-3): '
                WS-RESULT-DIV.
           DISPLAY 'DIVIDE RESULT (PIC +Z(11).99): '
                WS-DISPLAY-DIV.
           DISPLAY 'MOVED ALPHANUMERIC (PIC X(20)): '
                WS-MOVE-TARGET-ALPHA.
           DISPLAY 'MOVED NUMERIC (PIC 9(5)): '
                WS-MOVE-TARGET-NUM.
           DISPLAY '------------------------------------'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD08,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD08(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD09 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD09,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD09.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL/TIPOS-DE-DATOS.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD09,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD09(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD10 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD10,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
      ******************************************************************
      * Author: Byron Stevens Villegas Moya
      * Date: 2023-06-07
      * Purpose: Tipos de datos
      * Tectonics: cobc
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. TIPOS-DE-DATOS.
       AUTHOR. BYRON VILLEGAS MOYA.
       DATE-WRITTEN. 17-10-2024.
       REMARKS. Tipos de Datos.

       DATA DIVISION.
       FILE SECTION.
       WORKING-STORAGE SECTION.
       01 SALUDO PICTURE XXXX VALUE "Hola". *> 01 -> numero nivel de var
       01 SALUDO2 PIC XXXX VALUE "Hola". *> Es exactamente lo mismo de a
       01 SALUDO3 PICTURE X(04) VALUE "Hola". *> Es exactamente lo mismo
       01 SALUDO4 PIC X(04) VALUE "Hola". *> Forma completamente abrevia
       01 WS-PERSONA. *> Variable compuesta con un subjunto de variables
           05 RUT PIC X(12).
           05 NOMBRES PIC X(25).
           05 APELLIDOS PIC X(25).
           05 EDAD PIC 9(03).
           05 SEXO PIC X(01) VALUE "M".
           05 FECHANACIMIENTO PIC X(10).
           05 TIPO PIC X(01).
               88 TIPOS-VALIDOS VALUE "S" "A".
               88 SOCIO VALUE "S".
               88 APODERADO  VALUE "A".
       01 WS-GROUP. *> Variable compuesta de tipo grupo
           05 ELEM1 PIC X(10).
           05 ELEM2 PIC X(10).

       PROCEDURE DIVISION.
            DISPLAY "Hello world" *> Muestra un texto en consola
            DISPLAY 70 *> Imprimir un numero en consola

            MOVE "11.111.111-1" TO RUT
            MOVE "BYRON STEVENS" TO NOMBRES
            MOVE "VILLEGAS MOYA" TO APELLIDOS
            MOVE 26 TO EDAD
            MOVE "1996-06-22" TO FECHANACIMIENTO
            MOVE "S" TO TIPO

            DISPLAY "Persona: " WS-PERSONA
            DISPLAY "Rut: " RUT
            DISPLAY "Nombres: " NOMBRES
            DISPLAY "Apellidos: " APELLIDOS
            DISPLAY "Tipo: " TIPO
            DISPLAY "Edad: " EDAD
            DISPLAY "Sexo: " SEXO
            DISPLAY "Fecha de nacimiento: " FECHANACIMIENTO

            IF NOT TIPOS-VALIDOS THEN
                DISPLAY "Tipo persona no valido"
            END-IF

            IF APODERADO THEN
               DISPLAY "Es apoderado"
            END-IF

            IF SOCIO THEN
               DISPLAY "Es socio"
            END-IF

            MOVE "BYRON" TO ELEM1
            MOVE "MILA" TO ELEM2

            DISPLAY WS-GROUP
            DISPLAY ELEM1
            DISPLAY ELEM2

            STOP RUN.
       END PROGRAM TIPOS-DE-DATOS.
/*
//LKED.SYSLIN DD DSN=&&OD10,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD10(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD11 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD11,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD11.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-EXAMPLES/TRIM.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD11,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD11(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD12 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD12,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
      ******************************************************************
      * author: Erik Eriksen
      * date: 2021-09-05
      * updated: 2022-04-26
      * purpose: intrinsic trim function example.
      * tectonics: cobc
      ******************************************************************
       identification division.
       program-id. trim-function-test.

       data division.
       file section.

       working-storage section.

       01  ws-test-string-1    pic x(30) value "    hello world       ".

       01  ws-test-string-2    pic x(30).

       procedure division.
       main-procedure.
           display "--" ws-test-string-1 "--"
           display "--" function trim(ws-test-string-1) "--"
           display "--" function trim(ws-test-string-1 leading) "--"
           display "--" function trim(ws-test-string-1 trailing) "--"

           move "******************************" to ws-test-string-2
           display ws-test-string-2
           move ws-test-string-1 to ws-test-string-2
           display ws-test-string-2

           move "******************************" to ws-test-string-2
           display ws-test-string-2
           move function trim(ws-test-string-1) to ws-test-string-2
           display ws-test-string-2

           move "******************************" to ws-test-string-2
           display ws-test-string-2
           move function trim(ws-test-string-1 leading)
               to ws-test-string-2
           display ws-test-string-2

           move "******************************" to ws-test-string-2
           display ws-test-string-2
           move function trim(ws-test-string-1 trailing)
               to ws-test-string-2
           display ws-test-string-2


           display "--" "    String literal    " "--"
           display "--" function trim("   String literal    ") "--"
           display
               "--" function trim("     String literal   " leading) "--"
           end-display
           display
               "--" function trim("   String literal    " trailing) "--"
           end-display


           stop run.

       end program trim-function-test.
/*
//LKED.SYSLIN DD DSN=&&OD12,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD12(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD13 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD13,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD13.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL/LONGREAD.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD13,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD13(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD14 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD14,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. LONGREAD.
       ENVIRONMENT DIVISION.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-COUNTER PIC 9(3) VALUE ZERO.
       PROCEDURE DIVISION.
       1000-MAIN.
           PERFORM 2000-LONG
           STOP RUN.
       2000-LONG.
           DISPLAY 'LINE-01'
           DISPLAY 'LINE-02'
           DISPLAY 'LINE-03'
           DISPLAY 'LINE-04'
           DISPLAY 'LINE-05'
           DISPLAY 'LINE-06'
           DISPLAY 'LINE-07'
           DISPLAY 'LINE-08'
           DISPLAY 'LINE-09'
           DISPLAY 'LINE-10'
           DISPLAY 'LINE-11'
           DISPLAY 'LINE-12'
           DISPLAY 'LINE-13'
           DISPLAY 'LINE-14'
           DISPLAY 'LINE-15'
           DISPLAY 'LINE-16'
           DISPLAY 'LINE-17'
           DISPLAY 'LINE-18'
           DISPLAY 'LINE-19'
           DISPLAY 'LINE-20'
           DISPLAY 'LINE-21'
           DISPLAY 'LINE-22'
           DISPLAY 'LINE-23'
           DISPLAY 'LINE-24'
           DISPLAY 'LINE-25'
           DISPLAY 'LINE-26'
           DISPLAY 'LINE-27'
           DISPLAY 'LINE-28'
           DISPLAY 'LINE-29'
           DISPLAY 'LINE-30'
           DISPLAY 'LINE-31'
           DISPLAY 'LINE-32'
           DISPLAY 'LINE-33'
           DISPLAY 'LINE-34'
           DISPLAY 'LINE-35'
           DISPLAY 'LINE-36'
           DISPLAY 'LINE-37'
           DISPLAY 'LINE-38'
           DISPLAY 'LINE-39'
           DISPLAY 'LINE-40'
           DISPLAY 'LINE-41'
           DISPLAY 'LINE-42'
           DISPLAY 'LINE-43'
           DISPLAY 'LINE-44'
           DISPLAY 'LINE-45'
           DISPLAY 'LINE-46'
           DISPLAY 'LINE-47'
           DISPLAY 'LINE-48'
           DISPLAY 'LINE-49'
           DISPLAY 'LINE-50'
           DISPLAY 'LINE-51'
           DISPLAY 'LINE-52'
           DISPLAY 'LINE-53'
           DISPLAY 'LINE-54'
           DISPLAY 'LINE-55'
           DISPLAY 'LINE-56'
           DISPLAY 'LINE-57'
           DISPLAY 'LINE-58'
           DISPLAY 'LINE-59'
           DISPLAY 'LINE-60'
           DISPLAY 'LINE-61'
           DISPLAY 'LINE-62'
           DISPLAY 'LINE-63'
           DISPLAY 'LINE-64'
           DISPLAY 'LINE-65'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD14,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD14(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD15 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD15,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD15.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-HELLO/EXAMPLE15.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD15,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD15(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD16 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD16,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       >>SOURCE FORMAT FREE
IDENTIFICATION DIVISION.
PROGRAM-ID. exampel15.
AUTHOR. Ursin Filli
DATE-WRITTEN. May 1st 2020
ENVIRONMENT DIVISION.

DATA DIVISION.
FILE SECTION.
WORKING-STORAGE SECTION.
01 Table1.
       02 Friend PIC X(15) OCCURS 4 TIMES.

01 CustTable.
       02 CustName OCCURS 5 TIMES.
           03 FName PIC X(15).
           03 LName PIC X(15).

01 OrderTable.
       02 Product OCCURS 2 TIMES INDEXED BY I.
           03 ProdName PIC X(10).
           03 ProdSize OCCURS 3 TIMES INDEXED BY J.
               04 SizeType PIC A.
PROCEDURE DIVISION.
SET I J TO 1
Move 'Blue Shirt' TO Product(I)
MOVE 'S' To ProdSize(I,J)
SET J UP BY 1
MOVE 'M' To ProdSize(I,J)
SET J DOWN BY 1
MOVE 'Blue ShirtSMLRed Shirt SML' TO OrderTable
PERFORM GetProduct VARYING I FROM 1 BY 1 UNTIL I>2.
GO TO LookUp.

GetProduct.
       DISPLAY Product(I)
       PERFORM GetSizes VARYING J FROM 1 BY 1 UNTIL J>3.

GetSizes.
       DISPLAY ProdSize(I,J).

LookUp.
       SET I TO 1.
       SEARCH Product
           AT END DISPLAY 'Product Not Found'
           WHEN ProdName(I) = 'Red Shirt'
               DISPLAY 'Red Shirt Found'
       END-SEARCH.

STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD16,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD16(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD17 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD17,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD17.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-HELLO/EXAMPLE9.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD17,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD17(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD18 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD18,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       >>SOURCE FORMAT FREE
IDENTIFICATION DIVISION.
PROGRAM-ID. example9.
AUTHOR. Ursin Filli
DATE-WRITTEN. April 29th 2020
ENVIRONMENT DIVISION.

DATA DIVISION.
FILE SECTION.
WORKING-STORAGE SECTION.
01 SampStr     PIC X(18) VALUE "errie beef sneezd".
01 NumChars    PIC 99 VALUE 0.
01 NumEs       PIC 99 VALUE 0.
01 Fname       PIC X(6) VALUE "Martin".
01 MName       PIC X(11) VALUE "Luther King".
01 LName       PIC X(4) VALUE "King".
01 FLName      PIC X(11).
01 FMLName     PIC X(18).
01 SStr1       PIC X(7) VALUE "The egg".
01 SStr2       PIC X(9) VALUE "is #1 and".
01 Dest        PIC X(33) VALUE "is the big chicken".
01 Ptr         PIC 9 VALUE 1.
01 SStr3       PIC X(3).
01 SStr4       PIC X(3).
PROCEDURE DIVISION.
INSPECT SampStr TALLYING NumChars FOR CHARACTERS
DISPLAY "Number of Characters : " NumChars
INSPECT SampStr TALLYING NumEs FOR ALL 'e'
DISPLAY "Number of Es : " NumEs
DISPLAY FUNCTION UPPER-CASE(SampStr)
DISPLAY FUNCTION LOWER-CASE(SampStr)

STRING FName DELIMITED BY SIZE
SPACE
LName DELIMITED BY SIZE
INTO FLName
DISPLAY FLName.

STRING FLName DELIMITED BY SPACES
SPACE
MName DELIMITED BY SIZE
SPACE
LName DELIMITED BY SIZE
INTO FMLName
ON OVERFLOW DISPLAY "Overflowed".
DISPLAY FMLName.

STRING SStr1 DELIMITED BY SIZE
SPACE
SStr2 DELIMITED BY "#"
INTO Dest
WITH POINTER ptr
ON OVERFLOW DISPLAY "Overflowed".
DISPLAY Dest.

UNSTRING SStr1 DELIMITED BY SPACE
INTO SStr3, SStr4
END-UNSTRING.
DISPLAY SStr4.

STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD18,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD18(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD19 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD19,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD19.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBALT/PICLAB.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD19,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD19(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD20 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD20,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *

       IDENTIFICATION DIVISION.
       PROGRAM-ID. PIC-LAB.

       DATA DIVISION.
       WORKING-STORAGE SECTION.

       01  TEXT-FIELD            PIC X(10) VALUE "FRENLY".
       01  ALPHA-ONLY            PIC A(6)   VALUE "HUSKLY".
       01  NUMERIC-FIELD         PIC 9(5)   VALUE 123.
       01  DECIMAL-FIELD         PIC 9(4)V99 VALUE 4321.89.
       01  SIGNED-FIELD          PIC S9(4)  VALUE -42.
       01  BINARY-FIELD          PIC 9(4) COMP VALUE 9999.
       01  PACKED-FIELD          PIC 9(4) COMP-3 VALUE 1234.

       01  TEMP-TEXT.
           05 TEMP-CHAR OCCURS 10 TIMES PIC X.
       01  RIGHT-JUSTIFIED-TEXT.
           05 RJ-CHAR   OCCURS 10 TIMES PIC X.

       01  TEMP-LEN              PIC 99.
       01  START-POS             PIC 99.
       01  IDX                   PIC 99.

       PROCEDURE DIVISION.

           MOVE "LEFT" TO TEMP-TEXT.
           MOVE FUNCTION LENGTH(
               FUNCTION TRIM(TEMP-TEXT TRAILING)
           ) TO TEMP-LEN.
           COMPUTE START-POS = 11 - TEMP-LEN.

           PERFORM VARYING IDX FROM 1 BY 1 UNTIL IDX > 10
               MOVE SPACE TO RJ-CHAR(IDX)
           END-PERFORM.

           PERFORM VARYING IDX FROM 1 BY 1 UNTIL IDX > TEMP-LEN
               MOVE TEMP-CHAR(IDX) TO RJ-CHAR(START-POS)
               ADD 1 TO START-POS
           END-PERFORM.

           DISPLAY "TEXT-FIELD:           >" TEXT-FIELD "<".
           DISPLAY "ALPHA-ONLY (A):       >" ALPHA-ONLY "<".
           DISPLAY "NUMERIC-FIELD:        >" NUMERIC-FIELD "<".
           DISPLAY "DECIMAL-FIELD:        >" DECIMAL-FIELD "<".
           DISPLAY "SIGNED-FIELD:         >" SIGNED-FIELD "<".

           DISPLAY "JUSTIFIED TEXT:       >" RIGHT-JUSTIFIED-TEXT "<".

           DISPLAY "BINARY-FIELD (COMP):  >" BINARY-FIELD "<".
           DISPLAY "PACKED-FIELD (C-3):   >" PACKED-FIELD "<".

           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD20,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD20(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD21 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD21,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD21.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP THESIS/SIEVEOFERATHOSTENES.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD21,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD21(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD22 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD22,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       identification division.
       program-id. sieveoferathosthenes.
      ******************************************************************
      * Cobol sieves of Erathosthenes inspired by Peter Dibble
      ******************************************************************
       environment division.
       data division.
       working-storage section.
       77  prime                          pic 9(5) comp.
       77  prime-count                    pic 9(5) comp.
       77  i                              pic 9(4) comp.
       77  k                              pic 9(5) comp.
       01  bit-array.
            03 flag occurs 8191 times       pic 9 comp.
       procedure division.
       start-up.
            display "ten iterations".
            perform sieve through sieve-end.
            display "primes found: ", prime-count.
            stop run.
       sieve.
            move zero to prime-count.
            move 1 to i.
            perform init-bits 8191 times.
            move 1 to i.
            perform scan-for-primes through end-scan-for-primes
                 8191 times.
       sieve-end.
            exit.
       init-bits.
            move 1 to flag (i).
            add 1 to i.
       end-init-bits.
            exit.
       scan-for-primes.
            if flag (i) = 0
                 then
                      go to not-prime.
            add i i 1 giving prime.
            display prime
            add i prime giving k.
            perform strikout until k > 8191.
            add 1 to prime-count.
       not-prime.
            add 1 to i.
       end-scan-for-primes.
            exit.
       strikout.
            move 0 to flag (k).
            add prime to k.
       end-program.
            exit.
/*
//LKED.SYSLIN DD DSN=&&OD22,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD22(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD23 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD23,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD23.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP IRONPROOF-COBOL/REAL_02_INVOICE_TOTAL.'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD23,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD23(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD24 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD24,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. INVOICE-TOTAL.
      *---------------------------------------------------------------
      * Invoice with line items, tax, discount (Quebec GST+QST)
      *---------------------------------------------------------------
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-INVOICE-NUM      PIC X(12)    VALUE 'INV-2024-0312'.
       01  WS-CUSTOMER-ID      PIC X(10)    VALUE 'CLT-004521'.
       01  WS-INVOICE-DATE     PIC X(10)    VALUE '2024-03-15'.
       01  WS-LINE-ITEMS.
           05  WS-ITEM OCCURS 5 TIMES.
               10  WS-ITEM-DESC   PIC X(20).
               10  WS-ITEM-QTY    PIC 9(4).
               10  WS-ITEM-PRICE  PIC 9(5)V99.
               10  WS-ITEM-TOTAL  PIC 9(7)V99.
       01  WS-IDX              PIC 9        VALUE ZEROS.
       01  WS-SUBTOTAL         PIC 9(8)V99  VALUE ZEROS.
       01  WS-DISCOUNT-PCT     PIC 9V9999   VALUE 0.0500.
       01  WS-DISCOUNT-AMT     PIC 9(7)V99  VALUE ZEROS.
       01  WS-AFTER-DISCOUNT   PIC 9(8)V99  VALUE ZEROS.
       01  WS-GST-RATE         PIC 9V9999   VALUE 0.0500.
       01  WS-QST-RATE         PIC 9V9999   VALUE 0.0998.
       01  WS-GST-AMT          PIC 9(6)V99  VALUE ZEROS.
       01  WS-QST-AMT          PIC 9(6)V99  VALUE ZEROS.
       01  WS-TOTAL-TAX        PIC 9(7)V99  VALUE ZEROS.
       01  WS-INVOICE-TOTAL    PIC 9(9)V99  VALUE ZEROS.
       01  WS-NUM-ITEMS        PIC 9        VALUE 5.

       PROCEDURE DIVISION.
       MAIN-PARA.
           PERFORM INIT-ITEMS
           MOVE ZEROS TO WS-SUBTOTAL
           PERFORM CALC-LINE-TOTALS
               VARYING WS-IDX FROM 1 BY 1
               UNTIL WS-IDX > WS-NUM-ITEMS
           IF WS-SUBTOTAL >= 5000
               MOVE 0.1000 TO WS-DISCOUNT-PCT
           ELSE IF WS-SUBTOTAL >= 2000
               MOVE 0.0500 TO WS-DISCOUNT-PCT
           ELSE
               MOVE 0.0000 TO WS-DISCOUNT-PCT
           END-IF
           COMPUTE WS-DISCOUNT-AMT =
               WS-SUBTOTAL * WS-DISCOUNT-PCT
           COMPUTE WS-AFTER-DISCOUNT =
               WS-SUBTOTAL - WS-DISCOUNT-AMT
           COMPUTE WS-GST-AMT =
               WS-AFTER-DISCOUNT * WS-GST-RATE
           COMPUTE WS-QST-AMT =
               WS-AFTER-DISCOUNT * WS-QST-RATE
           COMPUTE WS-TOTAL-TAX =
               WS-GST-AMT + WS-QST-AMT
           COMPUTE WS-INVOICE-TOTAL =
               WS-AFTER-DISCOUNT + WS-TOTAL-TAX
           DISPLAY 'INVOICE:   ' WS-INVOICE-NUM
           DISPLAY 'CUSTOMER:  ' WS-CUSTOMER-ID
           DISPLAY 'SUBTOTAL:  ' WS-SUBTOTAL
           DISPLAY 'DISCOUNT:  ' WS-DISCOUNT-AMT
           DISPLAY 'GST:       ' WS-GST-AMT
           DISPLAY 'QST:       ' WS-QST-AMT
           DISPLAY 'TOTAL:     ' WS-INVOICE-TOTAL
           STOP RUN.

       INIT-ITEMS.
           MOVE 'SERVER RACK UNIT' TO WS-ITEM-DESC(1)
           MOVE 2 TO WS-ITEM-QTY(1)
           MOVE 1250.00 TO WS-ITEM-PRICE(1)
           MOVE 'CAT6 CABLE 100FT' TO WS-ITEM-DESC(2)
           MOVE 10 TO WS-ITEM-QTY(2)
           MOVE 45.99 TO WS-ITEM-PRICE(2)
           MOVE 'SSD 1TB NVME' TO WS-ITEM-DESC(3)
           MOVE 4 TO WS-ITEM-QTY(3)
           MOVE 189.99 TO WS-ITEM-PRICE(3)
           MOVE 'UPS 1500VA' TO WS-ITEM-DESC(4)
           MOVE 1 TO WS-ITEM-QTY(4)
           MOVE 425.00 TO WS-ITEM-PRICE(4)
           MOVE 'PATCH PANEL 48PT' TO WS-ITEM-DESC(5)
           MOVE 2 TO WS-ITEM-QTY(5)
           MOVE 175.00 TO WS-ITEM-PRICE(5).

       CALC-LINE-TOTALS.
           COMPUTE WS-ITEM-TOTAL(WS-IDX) =
               WS-ITEM-QTY(WS-IDX)
               * WS-ITEM-PRICE(WS-IDX)
           ADD WS-ITEM-TOTAL(WS-IDX) TO WS-SUBTOTAL.
/*
//LKED.SYSLIN DD DSN=&&OD24,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD24(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD25 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD25,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD25.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP IRONPROOF-COBOL/MOVE_05_REFORMAT.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD25,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD25(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD26 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD26,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. MOVE-REFORMAT.
      *---------------------------------------------------------------
      * Data reformatting with MOVE - date and name formatting
      *---------------------------------------------------------------
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-INPUT-DATE       PIC 9(8)     VALUE 20240315.
       01  WS-DATE-PARTS.
           05  WS-IN-YEAR      PIC 9(4)     VALUE ZEROS.
           05  WS-IN-MONTH     PIC 9(2)     VALUE ZEROS.
           05  WS-IN-DAY       PIC 9(2)     VALUE ZEROS.
       01  WS-FORMATTED-DATE   PIC X(10)    VALUE SPACES.
       01  WS-ISO-DATE         PIC X(10)    VALUE SPACES.
       01  WS-MONTH-NAME       PIC X(9)     VALUE SPACES.
       01  WS-FIRST-NAME       PIC X(15)    VALUE 'JEAN-PAUL'.
       01  WS-LAST-NAME        PIC X(20)    VALUE 'TREMBLAY'.
       01  WS-FULL-NAME        PIC X(36)    VALUE SPACES.
       01  WS-SORT-NAME        PIC X(36)    VALUE SPACES.
       01  WS-ACCT-RAW         PIC 9(12)    VALUE 100045678901.
       01  WS-ACCT-FORMATTED   PIC X(14)    VALUE SPACES.
       01  WS-ACCT-PART1       PIC 9(4)     VALUE ZEROS.
       01  WS-ACCT-PART2       PIC 9(4)     VALUE ZEROS.
       01  WS-ACCT-PART3       PIC 9(4)     VALUE ZEROS.

       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE WS-INPUT-DATE TO WS-DATE-PARTS
           EVALUATE WS-IN-MONTH
               WHEN 01  MOVE 'JANUARY' TO WS-MONTH-NAME
               WHEN 02  MOVE 'FEBRUARY' TO WS-MONTH-NAME
               WHEN 03  MOVE 'MARCH' TO WS-MONTH-NAME
               WHEN 04  MOVE 'APRIL' TO WS-MONTH-NAME
               WHEN 05  MOVE 'MAY' TO WS-MONTH-NAME
               WHEN 06  MOVE 'JUNE' TO WS-MONTH-NAME
               WHEN 07  MOVE 'JULY' TO WS-MONTH-NAME
               WHEN 08  MOVE 'AUGUST' TO WS-MONTH-NAME
               WHEN 09  MOVE 'SEPTEMBER' TO WS-MONTH-NAME
               WHEN 10  MOVE 'OCTOBER' TO WS-MONTH-NAME
               WHEN 11  MOVE 'NOVEMBER' TO WS-MONTH-NAME
               WHEN 12  MOVE 'DECEMBER' TO WS-MONTH-NAME
               WHEN OTHER MOVE 'UNKNOWN' TO WS-MONTH-NAME
           END-EVALUATE
           MOVE SPACES TO WS-FULL-NAME
           MOVE SPACES TO WS-SORT-NAME
           MOVE WS-FIRST-NAME TO WS-FULL-NAME(1:15)
           MOVE WS-LAST-NAME TO WS-FULL-NAME(17:20)
           MOVE WS-LAST-NAME TO WS-SORT-NAME(1:20)
           MOVE WS-FIRST-NAME TO WS-SORT-NAME(22:15)
           DISPLAY 'INPUT DATE:  ' WS-INPUT-DATE
           DISPLAY 'MONTH:       ' WS-MONTH-NAME
           DISPLAY 'FULL NAME:   ' WS-FULL-NAME
           DISPLAY 'SORT NAME:   ' WS-SORT-NAME
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD26,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD26(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD27 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD27,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD27.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP IRONPROOF-COBOL/ARITH_06_CURRENCY_CONV'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD27,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD27(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD28 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD28,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. CURRENCY-CONVERT.
      *---------------------------------------------------------------
      * Multi-currency conversion (CAD base)
      *---------------------------------------------------------------
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-AMOUNT-CAD       PIC 9(9)V99  VALUE 5000.00.
       01  WS-RATE-USD         PIC 9V999999 VALUE 0.741200.
       01  WS-RATE-EUR         PIC 9V999999 VALUE 0.682500.
       01  WS-RATE-GBP         PIC 9V999999 VALUE 0.585300.
       01  WS-RATE-JPY         PIC 9(3)V99  VALUE 110.25.
       01  WS-AMOUNT-USD       PIC 9(9)V99  VALUE ZEROS.
       01  WS-AMOUNT-EUR       PIC 9(9)V99  VALUE ZEROS.
       01  WS-AMOUNT-GBP       PIC 9(9)V99  VALUE ZEROS.
       01  WS-AMOUNT-JPY       PIC 9(12)V99 VALUE ZEROS.
       01  WS-CURRENCY-CODE    PIC X(3)     VALUE 'USD'.
       01  WS-CONVERTED        PIC 9(12)V99 VALUE ZEROS.
       01  WS-FEE-RATE         PIC 9V9999   VALUE 0.0150.
       01  WS-FEE-AMOUNT       PIC 9(6)V99  VALUE ZEROS.
       01  WS-NET-CONVERTED    PIC 9(12)V99 VALUE ZEROS.

       PROCEDURE DIVISION.
       MAIN-PARA.
           COMPUTE WS-AMOUNT-USD = WS-AMOUNT-CAD * WS-RATE-USD
           COMPUTE WS-AMOUNT-EUR = WS-AMOUNT-CAD * WS-RATE-EUR
           COMPUTE WS-AMOUNT-GBP = WS-AMOUNT-CAD * WS-RATE-GBP
           COMPUTE WS-AMOUNT-JPY = WS-AMOUNT-CAD * WS-RATE-JPY
           EVALUATE WS-CURRENCY-CODE
               WHEN 'USD'
                   MOVE WS-AMOUNT-USD TO WS-CONVERTED
               WHEN 'EUR'
                   MOVE WS-AMOUNT-EUR TO WS-CONVERTED
               WHEN 'GBP'
                   MOVE WS-AMOUNT-GBP TO WS-CONVERTED
               WHEN 'JPY'
                   MOVE WS-AMOUNT-JPY TO WS-CONVERTED
               WHEN OTHER
                   MOVE ZEROS TO WS-CONVERTED
           END-EVALUATE
           COMPUTE WS-FEE-AMOUNT = WS-CONVERTED * WS-FEE-RATE
           COMPUTE WS-NET-CONVERTED =
               WS-CONVERTED - WS-FEE-AMOUNT
           DISPLAY 'CAD AMOUNT:  ' WS-AMOUNT-CAD
           DISPLAY 'CURRENCY:    ' WS-CURRENCY-CODE
           DISPLAY 'CONVERTED:   ' WS-CONVERTED
           DISPLAY 'FEE:         ' WS-FEE-AMOUNT
           DISPLAY 'NET AMOUNT:  ' WS-NET-CONVERTED
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD28,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD28(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD29 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD29,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD29.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP OSGENER-OSLISTA/OSTESTS.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD29,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD29(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD30 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD30,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
000100 IDENTIFICATION DIVISION.
000200 PROGRAM-ID. OSENGINEUNITTESTS.
000300 REMARKS. AUTOMATED UNIT TEST HARNESS FOR THE SCD ENGINE.
000400          TARGET COMPILER: GNUCOBOL -std=mvs (COBOL-85 SUBSET).
000500
000600 ENVIRONMENT DIVISION.
000700 CONFIGURATION SECTION.
000800 SPECIAL-NAMES.
000900     DECIMAL-POINT IS COMMA.
001000
001100 DATA DIVISION.
001200 WORKING-STORAGE SECTION.
001300* -- GLOBAL WORK BUFFERS AND TEST INTERFACE
001400 01  TEST-BUFFERS.
001500     05  TEST-BUFFER-IN      PIC X(100) VALUE SPACES.
001600     05  TEST-BUFFER-OUT     PIC X(100) VALUE SPACES.
001700     05  WS-TEST-RESULT      PIC X(10)  VALUE "FAILED".
001800
001900* -- STRUCTURES MIRRORING THE MAIN ENGINE FOR EVALUATION
002000 01  WS-UNPK-WORK.
002100     05  REG-BYTE            PIC 9(4) BINARY.
002200     05  NIBBLE-HIGH         PIC 9(4) BINARY.
002300     05  NIBBLE-LOW          PIC 9(4) BINARY.
002400     05  STR-ZONED           PIC X(31) VALUE SPACES.
002500     05  IDX-ZONED           PIC 9(2) BINARY VALUE 1.
002510*    -- ONE-DIGIT DISPLAY STAGE: A BINARY ITEM MOVED STRAIGHT
002520*    -- INTO X(1) ARRIVES AS "0" (LEFT BYTE OF "0001"). TC-02
002530*    -- FIX (REVIEW 2026-07-23): STAGE THROUGH PIC 9 DISPLAY.
002540     05  NIB-DIG             PIC 9        VALUE 0.
002600
002700 01  WS-MOD10-WORK.
002800     05  MOD10-SUM           PIC 9(4) BINARY VALUE 0.
002900     05  MOD10-PRODUCT       PIC 9(4) BINARY VALUE 0.
003000     05  DIGIT-VAL           PIC 9(1) BINARY VALUE 0.
003100     05  CHECK-DIGIT         PIC 9(1) BINARY VALUE 0.
003200     05  WS-REMAINDER        PIC 9(4) BINARY VALUE 0.
003300     05  WEIGHT-VAL          PIC 9(1) BINARY VALUE 2.
003400
003500 01  WS-RULE-STATE.
003600     05  COND-FLAG-MATRIX OCCURS 8 TIMES PIC X VALUE "N".
003700     05  CODE-10-PRESENT     PIC X VALUE "N".
003800     05  CODE-20-PRESENT     PIC X VALUE "N".
003900     05  SW-BATCH-CORRUPT    PIC X VALUE "N".
004000
004100 01  AUX-POINTERS.
004200     05  I                   PIC 9(4) BINARY VALUE 1.
004300     05  K                   PIC 9(4) BINARY VALUE 1.
004400     05  IDX-BUFF            PIC 9(4) BINARY VALUE 1.
004500
004600 PROCEDURE DIVISION.
004700 EXECUTIVE-SUITE.
004800     DISPLAY "==================================================".
004900     DISPLAY "SCD ENGINE - AUTOMATED UNIT TEST SUITE ACTIVE     ".
005000     DISPLAY "==================================================".
005100
005200     PERFORM RUN-TC-01-MOD10.
005300     PERFORM RUN-TC-02-UNPK.
005400     PERFORM RUN-TC-03-INCON-ND.
005500     PERFORM RUN-TC-04-CODIG-OBL.
005600     PERFORM RUN-TC-05-COND-FLAGS.
005700
005800     DISPLAY "==================================================".
005900     DISPLAY "END OF TEST SUITE EXECUTION                       ".
006000     DISPLAY "==================================================".
006100     STOP RUN.
006200
006300* ===============================================================
006400* TC-01: MOD-10 CHECK DIGIT ALGORITHM (zDVy)
006500* ===============================================================
006600 RUN-TC-01-MOD10.
006700     MOVE "12345" TO STR-ZONED(1:5).
006800     MOVE 0 TO MOD10-SUM.
006900     MOVE 2 TO WEIGHT-VAL.
007000*    -- RIGHT-TO-LEFT WEIGHTED PASS (WEIGHTS 2,1,2,1...)
007100     PERFORM VARYING I FROM 5 BY -1 UNTIL I < 1
007200         MOVE STR-ZONED(I:1) TO DIGIT-VAL
007300         MOVE DIGIT-VAL TO MOD10-PRODUCT
007310         MULTIPLY WEIGHT-VAL BY MOD10-PRODUCT END-MULTIPLY
007400         IF MOD10-PRODUCT > 9
007500             SUBTRACT 9 FROM MOD10-PRODUCT END-SUBTRACT
007600         END-IF
007700         ADD MOD10-PRODUCT TO MOD10-SUM END-ADD
008000         IF WEIGHT-VAL = 2
008100             MOVE 1 TO WEIGHT-VAL
008200         ELSE
008300             MOVE 2 TO WEIGHT-VAL
008400         END-IF
008500     END-PERFORM.
008600*    -- G9: DIVIDE/REMAINDER (STANDARD 85) VS FUNCTION REM
008610     DIVIDE MOD10-SUM BY 10 GIVING MOD10-PRODUCT
008620         REMAINDER WS-REMAINDER END-DIVIDE.
008700     IF WS-REMAINDER = 0
008710         MOVE 0 TO CHECK-DIGIT
008800     ELSE
008810         COMPUTE CHECK-DIGIT = 10 - WS-REMAINDER
008820         END-COMPUTE
008900     END-IF.
008900
009000*    -- ASSERT: THE CHECK DIGIT FOR "12345" MUST BE 5
009100     IF CHECK-DIGIT = 5
009200         MOVE "PASSED" TO WS-TEST-RESULT
009300     ELSE
009400         MOVE "FAILED" TO WS-TEST-RESULT
009500     END-IF.
009600     DISPLAY "TC-01 (zDVy Mod-10 Checksum)  : " WS-TEST-RESULT.
009700
009800* ===============================================================
009900* TC-02: COMP-3 UNPACKING AND SIGN EXTRACTION (UNPK)
010000* ===============================================================
010100 RUN-TC-02-UNPK.
010200*    -- INJECT PACKED VALUE +12345 AS RAW HEX BYTES
010300     MOVE X"12345C" TO TEST-BUFFER-IN(1:3).
010400     MOVE SPACES TO STR-ZONED.
010500     MOVE 1 TO IDX-ZONED.
010600
010700*    -- SIMULATE THE BYTE-BY-BYTE NIBBLE SWEEP ROUTINE
010800     PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
010900*        -- SIMULATED BINARY LOAD OF EACH RAW BYTE
011000         EVALUATE I
011100*            X"12" = 18 DECIMAL
011200             WHEN 1 MOVE 18 TO REG-BYTE
011300*            X"34" = 52 DECIMAL
011400             WHEN 2 MOVE 52 TO REG-BYTE
011500*            X"5C" = 92 DECIMAL
011600             WHEN 3 MOVE 92 TO REG-BYTE
011700         END-EVALUATE
011800*        -- G9: SINGLE DIVIDE/REMAINDER (STANDARD 85)
011810         DIVIDE REG-BYTE BY 16 GIVING NIBBLE-HIGH
011820             REMAINDER NIBBLE-LOW END-DIVIDE
012000         IF I = 3
012100*            -- LAST BYTE: FINAL DIGIT + SIGN (C = POSITIVE)
012200             MOVE NIBBLE-HIGH TO NIB-DIG
012300             MOVE NIB-DIG TO STR-ZONED(IDX-ZONED:1)
012400         ELSE
012500             MOVE NIBBLE-HIGH TO NIB-DIG
012600             MOVE NIB-DIG TO STR-ZONED(IDX-ZONED:1)
012700             MOVE NIBBLE-LOW TO NIB-DIG
012800             MOVE NIB-DIG TO STR-ZONED(IDX-ZONED + 1:1)
012900             ADD 2 TO IDX-ZONED END-ADD
013000         END-IF
013100     END-PERFORM.
013200
013300*    -- ASSERT: THE UNPACKED STRING MUST BE "12345"
013400     IF STR-ZONED(1:5) = "12345"
013500         MOVE "PASSED" TO WS-TEST-RESULT
013600     ELSE
013700         MOVE "FAILED" TO WS-TEST-RESULT
013800     END-IF.
013900     DISPLAY "TC-02 (UNPK Mainframe COMP-3) : " WS-TEST-RESULT.
014000
014100* ===============================================================
014200* TC-03: ACTIVE CORRECTIVE CONSISTENCY VALIDATION (INCON ND)
014300* ===============================================================
014400 RUN-TC-03-INCON-ND.
014500*    -- FIELD WITH ALPHABETIC GARBAGE IN A NUMERIC ZONE
014600     MOVE "ARG12A45" TO TEST-BUFFER-IN(1:8).
014700*    -- SIMULATE THE INCON CARD: CLEAN POSITIONS 4 TO 6
014800     PERFORM VARYING K FROM 4 BY 1 UNTIL K > 6
014900         IF TEST-BUFFER-IN(K:1) NOT NUMERIC
015000             MOVE "0" TO TEST-BUFFER-IN(K:1)
015100         END-IF
015200     END-PERFORM.
015300
015400*    -- ASSERT: THE LETTER "A" MUST BE FORCED TO "0"
015500     IF TEST-BUFFER-IN(1:8) = "ARG12045"
015600         MOVE "PASSED" TO WS-TEST-RESULT
015700     ELSE
015800         MOVE "FAILED" TO WS-TEST-RESULT
015900     END-IF.
016000     DISPLAY "TC-03 (INCON ND Active Clean) : " WS-TEST-RESULT.
016100
016200* ===============================================================
016300* TC-04: MANDATORY CODE PRESENCE PER BATCH (CODIG OBL)
016400* ===============================================================
016500 RUN-TC-04-CODIG-OBL.
016600*    -- CARD CODIG '10',OBL,'20': '20' PRESENT, '10' MISSING
016700     MOVE "N" TO CODE-10-PRESENT.
016800     MOVE "S" TO CODE-20-PRESENT.
016900     MOVE "N" TO SW-BATCH-CORRUPT.
017000
017100     IF CODE-20-PRESENT = "S" AND CODE-10-PRESENT = "N"
017200         MOVE "S" TO SW-BATCH-CORRUPT
017300     END-IF.
017400
017500*    -- ASSERT: BATCH MUST COLLAPSE ON MISSING MANDATORY CODE
017600     IF SW-BATCH-CORRUPT = "S"
017700         MOVE "PASSED" TO WS-TEST-RESULT
017800     ELSE
017900         MOVE "FAILED" TO WS-TEST-RESULT
018000     END-IF.
018100     DISPLAY "TC-04 (CODIG Relational Chk)  : " WS-TEST-RESULT.
018200
018300* ===============================================================
018400* TC-05: CONDITIONAL LOGICAL INDICATOR MATRIX (COND/FIELDx)
018500* ===============================================================
018600 RUN-TC-05-COND-FLAGS.
018700*    -- BRANCH FIELD
018800     MOVE "0501" TO TEST-BUFFER-IN(1:4).
018900     MOVE "N" TO COND-FLAG-MATRIX(1).
019000     MOVE SPACES TO TEST-BUFFER-OUT(1:6).
019100
019200*    -- EVALUATE RULE: COND1 IF BRANCH > '0500'
019300     IF TEST-BUFFER-IN(1:4) > "0500"
019400         MOVE "S" TO COND-FLAG-MATRIX(1)
019500     END-IF.
019600
019700*    -- SIMULATE CARD FIELD1: MOVE DATA ONLY IF FLAG 1 IS ON
019800     IF COND-FLAG-MATRIX(1) = "S"
019900         MOVE "VAL-OK" TO TEST-BUFFER-OUT(1:6)
020000     END-IF.
020100
020200*    -- ASSERT: FLAG ACTIVE AND FIELD MUST READ "VAL-OK"
020300     IF TEST-BUFFER-OUT(1:6) = "VAL-OK"
020400         MOVE "PASSED" TO WS-TEST-RESULT
020500     ELSE
020600         MOVE "FAILED" TO WS-TEST-RESULT
020700     END-IF.
020800     DISPLAY "TC-05 (COND Indicator Route)  : " WS-TEST-RESULT.
/*
//LKED.SYSLIN DD DSN=&&OD30,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD30(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD31 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD31,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD31.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-DEFECTS-SUITE/DF02TEST.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD31,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD31(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD32 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD32,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.

       PROGRAM-ID. DF02TEST.

      *REMARKS:    COBOL SOURCE CODE FOR SNIPPLET 02 DEFECT

      ******************************************************************
      ****     ERROR IN ARRAY SEARCH, NOT UNIQUELY DEFINED NAME     ****
      ****     (CAUSED BY SUBSCRIPT BEFORE THE QUALIFIED NAME)      ****
      ******************************************************************

       ENVIRONMENT DIVISION.

       INPUT-OUTPUT SECTION.

       FILE-CONTROL.

       DATA DIVISION.

       FILE SECTION.

       WORKING-STORAGE SECTION.

       01  WS-PARTS-CONTROL.

           05 WS-PARTS-ANTI-THEFT       PIC 9(01) VALUE ZERO.
           05 WS-PARTS-MR-PLANT         PIC X(03) VALUE SPACES.
           05 WS-TABLE-DETAIL.
               10 WS-PARTS-PLANT-1      PIC X(03) VALUE '901'.
               10 WS-PARTS-SELLDOWN-1   PIC 9(01) VALUE 0.
               10 WS-PARTS-PLANT-2      PIC X(03) VALUE '902'.
               10 WS-PARTS-SELLDOWN-2   PIC 9(01) VALUE 0.
               10 WS-PARTS-PLANT-3      PIC X(03) VALUE '903'.
               10 WS-PARTS-SELLDOWN-3   PIC 9(01) VALUE 3.
               10 WS-PARTS-PLANT-4      PIC X(03) VALUE '904'.
               10 WS-PARTS-SELLDOWN-4   PIC 9(01) VALUE 4.
               10 WS-PARTS-PLANT-5      PIC X(03) VALUE '905'.
               10 WS-PARTS-SELLDOWN-5   PIC 9(01) VALUE 5.
           05 WS-PARTS-ENTRIES          REDEFINES
           WS-TABLE-DETAIL.
               10 WS-PARTS-TABLE-ENTRIES OCCURS 5 TIMES.
                   15 WS-PARTS-PLANT    PIC X(03).
                   15 WS-PARTS-SELLDOWN PIC 9(01).

       01  WS-SUB                       PIC S9(01) VALUE +0.
       01  WS-SUB-MAX                   PIC S9(01) VALUE +5.
       01  WS-NEW-LOCATION              PIC X(3) VALUE SPACES.

       PROCEDURE DIVISION.

       1000-START-OF-JOB.

           DISPLAY 'DF02TEST START OF JOB' UPON CONSOLE.

       1000-CHECK-PARTS-MR-PLANT.

           IF WS-PARTS-MR-PLANT > SPACES
               MOVE WS-PARTS-MR-PLANT TO WS-NEW-LOCATION
           ELSE

      **** BEFORE CODE BEGINS (PROBLEM)
      ****    PERFORM VARYING WS-SUB FROM +1 BY +1
      ****       UNTIL WS-PARTS-PLANT (WS-SUB)   [SUBSCRIPT POSITION]
      ****          OF WS-PARTS-ENTRIES > SPACES
      ****         AND WS-PARTS-SELLDOWN (WS-SUB [SUBSCRIPT POSITION]
      ****          OF-WS-PARTS-ENTRIES NOT EQUAL ZERO OR WS-SUB-MAX
      ****        MOVE WS-PARTS-PLANT (WS-SUB)   [SUBSCRIPT POSITION]
      ****          OF WS-WS-PARTS-ENTRIES TO WS-NEW-LOCATION
      ****    END-PERFORM.
      **** BEFORE CODE ENDS (PROBLEM)

      **** AFTER CODE BEGINS (CORRECT)
              PERFORM VARYING WS-SUB FROM +1 BY +1
                 UNTIL WS-PARTS-PLANT
                    OF WS-PARTS-ENTRIES (WS-SUB) > SPACES
                  AND WS-PARTS-SELLDOWN
                   OF WS-PARTS-ENTRIES (WS-SUB) NOT EQUAL ZERO
                  AND WS-SUB NOT GREATER THAN WS-SUB-MAX
              END-PERFORM
              MOVE WS-PARTS-PLANT
                  OF WS-PARTS-ENTRIES (WS-SUB) TO WS-NEW-LOCATION.
      **** AFTER CODE ENDS (CORRECT)

           DISPLAY 'DF02TEST NEW LOCATION = ' WS-NEW-LOCATION
                                              UPON CONSOLE.

       1000-END-OF-JOB.

           DISPLAY 'DF02TEST END OF JOB' UPON CONSOLE.

           GOBACK.

/*
//LKED.SYSLIN DD DSN=&&OD32,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD32(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD33 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD33,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD33.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-DEFECTS-SUITE/DF04TEST.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD33,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD33(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD34 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD34,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
        IDENTIFICATION DIVISION.

       PROGRAM-ID. DF04TEST.

      *REMARKS:    COBOL SOURCE CODE FOR SNIPPLET 04 DEFECT

      ******************************************************************
      ****    PROBLEM WITH MOVE STATEMENT TO RIGHT-ADJUST FIELD     ****
      ****    (CAUSED BY OVERLAPPING OF DATA AFTER DATA CHANGED)    ****
      ******************************************************************

       ENVIRONMENT DIVISION.

       INPUT-OUTPUT SECTION.

       FILE-CONTROL.

       DATA DIVISION.

       FILE SECTION.

       WORKING-STORAGE SECTION.

      **** AFTER CODE BEGINS (ADDED)
       01  WS-I-CTL-1                   PIC X(04)  VALUE '18'.
       01  WS-I-CTL-2                   PIC X(04)  VALUE '100'.
       01  WS-I-CTL-3                   PIC X(04)  VALUE '694'.
       01  WS-I-CTL-4                   PIC X(04)  VALUE '000'.
      **** AFTER CODE ENDS (ADDED)

       01  WS-O-CTL-1                   PIC X(04)  VALUE SPACES.
       01  WS-O-CTL-2                   PIC X(04)  VALUE SPACES.
       01  WS-O-CTL-3                   PIC X(04)  VALUE SPACES.
       01  WS-O-CTL-4                   PIC X(04)  VALUE SPACES.

       PROCEDURE DIVISION.

       1000-START-OF-JOB.

           DISPLAY 'DF04TEST START OF JOB' UPON CONSOLE.

       1000-RIGHT-ADUST-FIELD-DATA.

      **** BEFORE CODE BEGINS (PROBLEM)
      ****     MOVE WS-O-CTL-1 (1:2)   TO WS-O-CTL-1 (3:2).  [OVERLAP]
      ****     MOVE '00'               TO WS-O-CTL-1 (1:2).
      ****     MOVE WS-O-CTL-2 (1:3)   TO WS-O-CTL-2 (2:3).  [OVERLAP]
      ****     MOVE '0'                TO WS-O-CTL-2 (1:1).
      ****     MOVE WS-O-CTL-3 (1:3)   TO WS-O-CTL-3 (2:3).  [OVERLAP]
      ****     MOVE '0'                TO WS-O-CTL-3 (1:1).
      ****     MOVE '0000'             TO WS-O-CTL-4.
      **** BEFORE CODE ENDS (PROBLEM)

      **** AFTER CODE BEGINS (CORRECT)
               MOVE '0000'             TO WS-O-CTL-1.
               MOVE WS-I-CTL-1 (1:1)   TO WS-O-CTL-1 (3:1).
               MOVE WS-I-CTL-1 (2:1)   TO WS-O-CTL-1 (4:1).
               MOVE '0000'             TO WS-O-CTL-2.
               MOVE WS-I-CTL-2 (1:1)   TO WS-O-CTL-2 (2:1).
               MOVE WS-I-CTL-2 (2:1)   TO WS-O-CTL-2 (3:1).
               MOVE WS-I-CTL-2 (3:1)   TO WS-O-CTL-2 (4:1).
               MOVE '0000'             TO WS-O-CTL-3.
               MOVE WS-I-CTL-3 (1:1)   TO WS-O-CTL-3 (2:1).
               MOVE WS-I-CTL-3 (2:1)   TO WS-O-CTL-3 (3:1).
               MOVE WS-I-CTL-3 (3:1)   TO WS-O-CTL-3 (4:1).
               MOVE '0000'             TO WS-O-CTL-4.
      **** AFTER CODE ENDS (CORRECT)

           DISPLAY 'DF04TEST CONTROL 1 = ' WS-O-CTL-1
                                           UPON CONSOLE.
           DISPLAY 'DF04TEST CONTROL 2 = ' WS-O-CTL-2
                                           UPON CONSOLE.
           DISPLAY 'DF04TEST CONTROL 3 = ' WS-O-CTL-3
                                           UPON CONSOLE.
           DISPLAY 'DF04TEST CONTROL 4 = ' WS-O-CTL-4
                                           UPON CONSOLE.

       1000-END-OF-JOB.

           DISPLAY 'DF04TEST END OF JOB' UPON CONSOLE.

           GOBACK.

/*
//LKED.SYSLIN DD DSN=&&OD34,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD34(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD35 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD35,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD35.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-DEFECTS-SUITE/DF19TEST.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD35,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD35(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD36 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD36,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.

       PROGRAM-ID. DF19TEST.

      *REMARKS:    COBOL SOURCE CODE FOR SNIPPLET 19 DEFECT

      ******************************************************************
      ****     PROBLEM MOVING CHARACTER FIELD TO NUMERIC FIELD      ****
      ****    (CAUSE DUE TO CHARACTER INSTEAD OF NUMERIC FIELDS     ****
      ******************************************************************

       ENVIRONMENT DIVISION.

       INPUT-OUTPUT SECTION.

       FILE-CONTROL.

       DATA DIVISION.

       FILE SECTION.

       WORKING-STORAGE SECTION.

       01  WS-INPUT-DUE-DATE           PIC X(19)     VALUE '2021 09 15'.

      **** BEFORE CODE BEGINS (PROBLEM)
      *01  WS-DUE-DATE-1                  [CHARACTER FIELD PICTURE]
      *    05 WS-YYYY-1                PIC X(04)     VALUE SPACES.
      *    05 FILLER                   PIC X(01)     VALUE SPACES.
      *    05 WS-MM-1                  PIC X(02)     VALUE SPACES.
      *    05 FILLER                   PIC X(01)     VALUE SPACES.
      *    05 WS-DD-1                  PIC X(02)     VALUE SPACES.
      *    05 FILLER                   PIC X(09)     VALUE SPACES.
      *01  WS-DUE-DATE-2.                  [CHARACTER FIELD PICTURE]
      *    05 WS-YYYY-2                PIC X(4)      VALUE SPACES.
      *    05 WS-MM-2                  PIC X(2)      VALUE SPACES.
      *    05 WS-DD-2                  PIC X(2)      VALUE SPACES.
      *01 WS-HOST-DUE-DATE             PIC S9(9)     VALUE ZERO  COMP.
      **** BEFORE CODE ENDS (PROBLEM)

      **** AFTER CODE BEGINS (CORRECT)
       01  WS-DUE-DATE-1.
           05 WS-YYYY-1                PIC 9(04)     VALUE ZERO.
           05 FILLER                   PIC X(01)     VALUE SPACES.
           05 WS-MM-1                  PIC 9(02)     VALUE ZERO.
           05 FILLER                   PIC X(01)     VALUE SPACES.
           05 WS-DD-1                  PIC 9(02)     VALUE ZERO.
           05 FILLER                   PIC X(09)     VALUE SPACES.

       01  WS-DUE-DATE-2.
           05 WS-YYYY-2                PIC 9(4)      VALUE ZERO.
           05 WS-MM-2                  PIC 9(2)      VALUE ZERO.
           05 WS-DD-2                  PIC 9(2)      VALUE ZERO.
           05 WS-NULL-2                PIC 9(1)      VALUE ZERO.

       01 WS-HOST-DUE-DATE             PIC S9(9)     VALUE ZERO.
      **** AFTER CODE ENDS (CORRECT)

       PROCEDURE DIVISION.

       1000-START-OF-JOB.

           DISPLAY 'DF19TEST START OF JOB' UPON CONSOLE.

       1000-FORMAT-HOST-DATE.

           MOVE WS-INPUT-DUE-DATE      TO WS-DUE-DATE-1.

      **** BEFORE CODE BEGINS (PROBLEM)
      **** MOVE WS-YYYY-1              TO WS-YYYY-2.
      **** MOVE WS-MM-1                TO WS-MM-2.  [CHARACTER FIELDS]
      **** MOVE WS-DD-1                TO WS-DD-2.  [ASSUMED NUMERIC]
      **** BEFORE CODE ENDS (PROBLEM)

      **** AFTER CODE BEGINS (CORRECT)
           IF WS-YYYY-1 NUMERIC
              AND
              WS-MM-1 NUMERIC
              AND
              WS-DD-1 NUMERIC
                MOVE WS-YYYY-1         TO WS-YYYY-2
                MOVE WS-MM-1           TO WS-MM-2
                MOVE WS-DD-1           TO WS-DD-2
                MOVE ZERO              TO WS-NULL-2
                MOVE WS-DUE-DATE-2     TO WS-HOST-DUE-DATE
           ELSE
                DISPLAY 'DF19TEST INVALID DATE' UPON CONSOLE
                GO TO 1000-END-OF-JOB
           END-IF.
      **** AFTER CODE ENDS (CORRECT)
      *
           DISPLAY 'DF19TEST HOST DUE DATE = ' WS-HOST-DUE-DATE
                                               UPON CONSOLE.

       1000-END-OF-JOB.

           DISPLAY 'DF19TEST END OF JOB' UPON CONSOLE.

           GOBACK.

/*
//LKED.SYSLIN DD DSN=&&OD36,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD36(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD37 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD37,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD37.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-DEFECTS-SUITE/DF26TEST.CBL'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD37,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD37(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD38 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD38,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.

       PROGRAM-ID. DF26TEST.

      *REMARKS:    COBOL SOURCE CODE FOR SNIPPLET 26 DEFECT

      ******************************************************************
      ****   ERROR IN NOT FINDING SEARCH ENTRY USING SEARCH ALL     ****
      ****   (CAUSED BY MISSING READ AT END CHECK FOR TABLE END)    ****
      ******************************************************************

       ENVIRONMENT DIVISION.

       INPUT-OUTPUT SECTION.

       FILE-CONTROL.

       DATA DIVISION.

       FILE SECTION.

       WORKING-STORAGE SECTION.

       01  WS-SEARCH-TABLE.

           05 WS-TABLE-DETAIL.
               10  WS-COMPANY-CODE-1   PIC X(03) VALUE '101'.
               10  WS-POLICY-NUMBER-1  PIC X(12) VALUE 'POLICY NBR 1'.
               10  WS-SEARCH-RESULT-1  PIC X(08) VALUE 'RESULT 1'.
               10  WS-COMPANY-CODE-2   PIC X(03) VALUE '102'.
               10  WS-POLICY-NUMBER-2  PIC X(12) VALUE 'POLICY NBR 2'.
               10  WS-SEARCH-RESULT-2  PIC X(08) VALUE 'RESULT 2'.
               10  WS-COMPANY-CODE-3   PIC X(03) VALUE '103'.
               10  WS-POLICY-NUMBER-3  PIC X(12) VALUE 'POLICY NBR 3'.
               10  WS-SEARCH-RESULT-3  PIC X(08) VALUE 'RESULT 3'.
               10  WS-COMPANY-CODE-4   PIC X(03) VALUE '104'.
               10  WS-POLICY-NUMBER-4  PIC X(12) VALUE 'POLICY NBR 4'.
               10  WS-SEARCH-RESULT-4  PIC X(08) VALUE 'RESULT 4'.
               10  WS-COMPANY-CODE-5   PIC X(03) VALUE '105'.
               10  WS-POLICY-NUMBER-5  PIC X(12) VALUE 'POLICY NBR 5'.
               10  WS-SEARCH-RESULT-5  PIC X(08) VALUE 'RESULT 5'.

       01  WS-SEARCH-TABLE-R           REDEFINES WS-SEARCH-TABLE.
           05  WS-TABLE-ENTRIES        OCCURS 5 TIMES
                                       INDEXED BY WS-SUB.
               10  WS-COMPANY-CODE     PIC X(03).
               10  WS-POLICY-NUMBER    PIC X(12).
               10  WS-SEARCH-RESULT    PIC X(08).

       01  WS-INPUT-COMPANY           PIC X(03) VALUE '103'.
       01  WS-INPUT-POLICY            PIC X(12) VALUE 'POLICY NBR 3'.
       01  WS-OUTPUT-RESULT           PIC X(08) VALUE SPACES.

       PROCEDURE DIVISION.

       1000-START-OF-JOB.

           DISPLAY 'DF26TEST START OF JOB' UPON CONSOLE.

       1000-SEARCH-TABLE.

      **** BEFORE CODE BEGINS (PROBLEM)
      **** SEARCH ALL WS-TABLE-ENTRIES       [MISSING AT END STATEMENT]
      **** WHEN WS-COMPANY-CODE (WS-SUB) = WS-INPUT-COMPANY
      **** AND
      **** WS-POLICY-NUMBER (WS-SUB) = WS-INPUT-POLICY
      ****     MOVE WS-SEARCH-RESULT (WS-SUB)
      ****                             TO WS-OUTPUT-RESULT
      **** END-SEARCH.
      **** BEFORE CODE ENDS (PROBLEM)

      **** AFTER CODE BEGINS (CORRECT)
           SET WS-SUB                  TO +1.
           SEARCH WS-TABLE-ENTRIES
               AT END
                   GO TO 1000-END-OF-JOB
               WHEN WS-COMPANY-CODE (WS-SUB) = WS-INPUT-COMPANY
               AND
               WS-POLICY-NUMBER (WS-SUB) = WS-INPUT-POLICY
                   MOVE WS-SEARCH-RESULT (WS-SUB)
                                       TO WS-OUTPUT-RESULT
           END-SEARCH.
      **** AFTER CODE ENDS (CORRECT)

           DISPLAY 'DF26TEST OUTPUT RESULT = ' WS-OUTPUT-RESULT
                                               UPON CONSOLE.

       1000-END-OF-JOB.

           DISPLAY 'DF26TEST END OF JOB' UPON CONSOLE.

           GOBACK.

/*
//LKED.SYSLIN DD DSN=&&OD38,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD38(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD39 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD39,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD39.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-EXEMPLOS/PROG005_STRINGS.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD39,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD39(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD40 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD40,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
      ******************************************************************
      * Author: ENIO BASSO
      * Date: 2018-02-26
      * Purpose: COBOL STUDY - Strings
      *
      * Para programar sugiro: o OpenCobolIDE para o Visual Studio Code
      *
      * Compilo com o gnu-cobol usando a seguinte command line:
      * cobc -x -o bin/prog005_strings -std=default prog005_strings.cob
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PROG008_STRING.
       DATA DIVISION.
       FILE SECTION.
       WORKING-STORAGE SECTION.

       77 SAUX            PIC X(15).
       77 CONT            PIC 9(2).
       77 YESNO           PIC 9.

       77 IDX PIC 9(1).

       PROCEDURE DIVISION.
       MAIN-PROCEDURE.
            MOVE "HELLO WORLD 123!!" TO SAUX.

            DISPLAY " ".
            DISPLAY "==== EXEMPLO 1 ====".
            DISPLAY "SAUX='" SAUX "'".

            MOVE 0 TO CONT.
            INSPECT SAUX TALLYING CONT FOR CHARACTERS.
            DISPLAY "CONT=" CONT " - FOR CHARACTERS".

            MOVE 0 TO CONT.
            INSPECT SAUX TALLYING CONT FOR ALL "L".
            DISPLAY "CONT=" CONT " - FOR ALL 'L'".

            MOVE 0 TO CONT.
            INSPECT SAUX TALLYING CONT
                    FOR CHARACTERS BEFORE INITIAL " ".
            DISPLAY "CONT=" CONT " - BEFORE INITIAL ' '".

            MOVE 0 TO CONT.
            INSPECT SAUX TALLYING CONT
                    FOR CHARACTERS AFTER INITIAL " ".
            DISPLAY "CONT=" CONT " - AFTER INITIAL ' '".

            MOVE 0 TO YESNO.
            INSPECT SAUX TALLYING YESNO
                    FOR LEADING "H".
            DISPLAY "YESNO=" YESNO " - FOR LEADING 'H' 0=N / 1=Y".

            INSPECT SAUX REPLACING FIRST "E" BY "A".
            DISPLAY "SAUX='" SAUX "' - REPLACING FIRST 'E' BY 'A'".

            INSPECT SAUX REPLACING ALL "LLO" BY "PPY".
            DISPLAY "SAUX='" SAUX "' - REPLACING ALL 'LLO' BY 'PPY'".

            MOVE " HOLA-DAY" TO SAUX.
            INSPECT SAUX REPLACING ALL "HOLA" BY "GOOD"
                    AFTER INITIAL " " BEFORE INITIAL "-".
            DISPLAY "SAUX='" SAUX "' - HOLA-DAY TO GOOD-DAY'".

            MOVE "HELLO WORLD" TO SAUX.
            INSPECT SAUX CONVERTING "ABCDEFGHIJKLMNOPQRSTUVWXZ"
                TO "abcdefghijklmnopqrstuvwxz".
            DISPLAY "SAUX='" SAUX "' - CONVERTING'".

            INSPECT SAUX REPLACING CHARACTERS BY "F".
            DISPLAY "SAUX='" SAUX "' - REPLACING ".

           STOP RUN.

       END PROGRAM PROG008_STRING.
/*
//LKED.SYSLIN DD DSN=&&OD40,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD40(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD41 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD41,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KD41.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  W PIC X VALUE SPACE.
       PROCEDURE DIVISION.
           DISPLAY '*STEP COBOL-EXEMPLOS/PROG002_OPERACOES.COB'.
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OD41,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD41(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KD42 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OD42,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
      ******************************************************************
      * Author: ENIO BASSO
      * Date: 2018-02-26
      * Purpose: COBOL STUDY - Operacoes em programas Cobol
      *
      * Para programar sugiro: o OpenCobolIDE para o Visual Studio Code
      *
      * Compilo com o gnu-cobol usando a seguinte command line:
      * cobc -x -o bin/prog002_operacoes.cob -std=default prog002_operac
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. YOUR-PROGRAM-NAME.
       DATA DIVISION.
       FILE SECTION.
       WORKING-STORAGE SECTION.
           77 WRK-VALOR1       PIC 9(10) VALUES 10.
           77 WRK-VALOR2       PIC 9(10) VALUES ZEROS.
           77 WRK-A            PIC 9(2) VALUES 1.
           77 WRK-B            PIC 9(2) VALUES 1.
           77 WRK-C            PIC 9(2) VALUES ZEROS.

           01 WRK-TOTAIS.
              05 WRK-TOTAL     PIC 9(10) VALUE 19.

       PROCEDURE DIVISION.
       MAIN-PROCEDURE.
           DISPLAY "===== start =======".
           MOVE 20 TO WRK-VALOR2.
           DISPLAY "MOVE 20 TO WRK-VALOR2 -->" WRK-VALOR2.

           MOVE WRK-VALOR1 TO WRK-VALOR2.
           DISPLAY "MOVE WRK-VALOR1 TO WRK-VALOR2 -->" WRK-VALOR2.

           MOVE 70 TO WRK-VALOR1 WRK-VALOR2.
           DISPLAY "MOVE 70 TO WRK-VALOR1 WRK-VALOR2 -->" WRK-VALOR2.

           MOVE WRK-TOTAL OF WRK-TOTAIS TO WRK-VALOR2.
           DISPLAY "MOVE WRK-TOTAL OF WRK-TOTAIS TO WRK-VALOR2. -->"
      -              WRK-VALOR2.

           DISPLAY "--------".
           DISPLAY "A = 1, B = 1, C = 1".

           DISPLAY " ".
           ADD 1 1 TO WRK-A.
           DISPLAY "ADD B C TO A (A = B + C + A) -->" WRK-A.

           MOVE 1 TO WRK-A.
           ADD 1 TO WRK-A WRK-B.
           DISPLAY " ".
           DISPLAY "ADD 1 TO A B (A = A + 1; B = B + 1) -->"
           DISPLAY "A= " WRK-A " , B= " WRK-B.

           DISPLAY " ".
           ADD 1 1 GIVING WRK-A.
           DISPLAY "ADD B C GIVING A (A = B + C) -->" WRK-A.

           DISPLAY "============ SUBTRACT ============= ".
           MOVE 99 TO WRK-A.
           MOVE 0 TO WRK-B.
           DISPLAY "A= 99, B= 0".
           SUBTRACT 30 23 FROM WRK-A
                          GIVING WRK-B.
           DISPLAY "SUBTRACT 30 23 FROM A GIVING B.-->"
           DISPLAY "A= " WRK-A " , B= " WRK-B.

           DISPLAY "============ MULTIPLY ============= ".
           MOVE 40 TO WRK-A.
           MOVE 0 TO WRK-B.
           DISPLAY "A= 40, B= 0".
           MULTIPLY 2 BY WRK-A.
           DISPLAY "MULTIPLY A BY 2 -->"
           DISPLAY "A= " WRK-A " , B= " WRK-B.

           DISPLAY "============ MULTIPLY ============= ".
           MOVE 40 TO WRK-A.
           MOVE 0 TO WRK-B.
           DISPLAY "A= 40, B= 0".
           MULTIPLY 2 BY WRK-A GIVING WRK-B.
           DISPLAY "MULTIPLY A BY 2 GIVING B.-->"
           DISPLAY "A= " WRK-A " , B= " WRK-B.

           DISPLAY "============ DIVIDE =============".
           MOVE 81 TO WRK-A.
           MOVE 0 TO WRK-B.
           MOVE 0 TO WRK-C.
           DISPLAY "A= 80, B= 0".
           DIVIDE WRK-A BY 2 GIVING WRK-B REMAINDER WRK-C.
           DISPLAY "DIVIDE A BY 2 GIVING B REMAINDER C .-->"
           DISPLAY "A= " WRK-A " , B= " WRK-B " , C= " WRK-C.

      ****** Tive que tirar o ponto.
           DISPLAY " ".
           MOVE 99 TO WRK-A.
           ADD 1 TO WRK-A
           ON SIZE ERROR
              DISPLAY "ON SIZE ERROR -->" WRK-A.

            STOP RUN.
       END PROGRAM YOUR-PROGRAM-NAME.
/*
//LKED.SYSLIN DD DSN=&&OD42,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GD42(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//
