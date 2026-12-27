"""Three programs that call each other, to cut in two parts in every way: PAYDAY calls RATES, which calls ROUNDS."""

PAYDAY = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. PAYDAY.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-IN ASSIGN TO INFILE.
           SELECT F-OUT ASSIGN TO OUTFILE.
       DATA DIVISION.
       FILE SECTION.
       FD  F-IN.
       01  IN-REC.
           05  IN-KEY    PIC X(4).
           05  IN-AMOUNT PIC 9(5).
           05  FILLER    PIC X(71).
       FD  F-OUT.
       01  OUT-REC       PIC X(30).
       WORKING-STORAGE SECTION.
       01  DONE PIC X VALUE 'N'.
       01  ASKED.
           05  A-KEY     PIC X(4).
           05  A-AMOUNT  PIC S9(7)V99 COMP-3.
       01  SHOWN         PIC -(6)9.99.
       01  N             PIC S9(4) COMP VALUE 0.
       PROCEDURE DIVISION.
       MAIN-P.
           OPEN INPUT F-IN OUTPUT F-OUT.
           DISPLAY 'START ' NO ADVANCING.
           PERFORM UNTIL DONE = 'Y'
               READ F-IN AT END MOVE 'Y' TO DONE
               NOT AT END PERFORM ONE-P
               END-READ
           END-PERFORM.
           CLOSE F-IN F-OUT.
           DISPLAY 'CALLS ' N.
           STOP RUN.
       ONE-P.
           MOVE IN-KEY TO A-KEY.
           MOVE IN-AMOUNT TO A-AMOUNT.
           CALL 'RATES' USING ASKED N.
           DISPLAY IN-KEY ' ' A-AMOUNT ' ' N ' ' RETURN-CODE.
           MOVE SPACES TO OUT-REC.
           STRING IN-KEY ' ' A-KEY DELIMITED BY SIZE INTO OUT-REC.
           MOVE A-AMOUNT TO SHOWN.
           MOVE SHOWN TO OUT-REC (12:10).
           WRITE OUT-REC.
"""
RATES = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. RATES.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-TOT ASSIGN TO TOTALS ORGANIZATION INDEXED
               ACCESS RANDOM RECORD KEY T-KEY.
       DATA DIVISION.
       FILE SECTION.
       FD  F-TOT.
       01  T-REC.
           05  T-KEY     PIC X(4).
           05  T-AMOUNT  PIC 9(7).
       WORKING-STORAGE SECTION.
       01  SEEN PIC S9(4) COMP VALUE 0.
       01  WORK PIC S9(7)V9(4) COMP-3.
       LINKAGE SECTION.
       01  L-ASKED.
           05  L-KEY     PIC X(4).
           05  L-AMOUNT  PIC S9(7)V99 COMP-3.
       01  L-N           PIC S9(4) COMP.
       PROCEDURE DIVISION USING L-ASKED L-N.
       RATES-P.
           IF SEEN = 0 OPEN I-O F-TOT.
           ADD 1 TO SEEN.
           DISPLAY 'RATES ' SEEN.
           IF L-AMOUNT = 88888
               MOVE 3000 TO RETURN-CODE
               STOP RUN.
           IF L-AMOUNT = 99999 CALL 'NOTHERE'.
           MOVE L-KEY TO T-KEY.
           READ F-TOT.
           ADD L-AMOUNT TO T-AMOUNT.
           REWRITE T-REC.
           COMPUTE WORK = L-AMOUNT * 1.0375.
           CALL 'ROUNDS' USING WORK L-AMOUNT.
           MOVE SEEN TO L-N.
           MOVE 'DONE' TO L-KEY.
           COMPUTE RETURN-CODE = SEEN * 100.
           GOBACK.
"""
ROUNDS = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. ROUNDS.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  CARRIED PIC S9(7)V9(4) COMP-3 VALUE 0.
       LINKAGE SECTION.
       01  R-IN  PIC S9(7)V9(4) COMP-3.
       01  R-OUT PIC S9(7)V99 COMP-3.
       PROCEDURE DIVISION USING R-IN R-OUT.
       ROUNDS-P.
           ADD R-IN TO CARRIED.
           MOVE CARRIED TO R-OUT.
           SUBTRACT R-OUT FROM CARRIED.
           DISPLAY 'LEFT ' CARRIED.
           IF R-IN < 0 STOP RUN.
           EXIT PROGRAM.
"""
JOB = """//PAY JOB 1
//PAY     EXEC PGM=PAYDAY
//INFILE  DD DSN=PAY.IN,DISP=SHR
//TOTALS  DD DSN=PAY.TOTALS,DISP=SHR
//OUTFILE DD DSN=PAY.OUT,DISP=(NEW,CATLG),
//        DCB=(RECFM=FB,LRECL=30)
"""
SOURCES = {"PAYDAY.cbl": PAYDAY, "RATES.cbl": RATES, "ROUNDS.cbl": ROUNDS, "PAY.jcl": JOB}
