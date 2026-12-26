       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 TB.
          05 CNT PIC 9(3) COMP.
          05 E OCCURS 0 TO 5 TIMES DEPENDING ON CNT
             ASCENDING KEY IS K INDEXED BY IX.
             10 K PIC X(3).
             10 V PIC 9(3).
       01 T2.
          05 CN2 PIC 9(3).
          05 F OCCURS 1 TO 5 TIMES DEPENDING ON CN2 PIC X(2).
       01 R PIC 9(5) VALUE 0.
       01 S PIC X(40).
       PROCEDURE DIVISION.
           MOVE 3 TO CNT.
           MOVE 'AAA' TO K(1). MOVE 10 TO V(1).
           MOVE 'BBB' TO K(2). MOVE 20 TO V(2).
           MOVE 'CCC' TO K(3). MOVE 30 TO V(3).
           MOVE 2 TO CN2.
           MOVE 'xy' TO F(1). MOVE 'zt' TO F(2).
           CALL 'SUBP' USING TB R T2.
           DISPLAY 'R=' R ' CNT=' CNT ' CN2=' CN2.
           DISPLAY 'T2=[' T2 ']'.
           MOVE T2 TO S. DISPLAY 'S=[' S ']'.
           DISPLAY K(4) V(4).
           CALL 'SUBP' USING TB R T2.
           DISPLAY 'R=' R ' CNT=' CNT ' T2=[' T2 ']'.
           STOP RUN.
       END PROGRAM MAINP.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SUBP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC 9(3).
       01 L PIC X(20).
       LINKAGE SECTION.
       01 LTB.
          05 LC PIC 9(3) COMP.
          05 LE OCCURS 0 TO 5 TIMES DEPENDING ON LC
             ASCENDING KEY IS LK INDEXED BY LX.
             10 LK PIC X(3).
             10 LV PIC 9(3).
       01 LR PIC 9(5).
       01 LT2.
          05 LCN PIC 9(3).
          05 LF OCCURS 1 TO 5 TIMES DEPENDING ON LCN PIC X(2).
       PROCEDURE DIVISION USING LTB LR LT2.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > LC
              ADD LV(I) TO LR
           END-PERFORM.
           SEARCH ALL LE AT END DISPLAY 'NONE'
              WHEN LK(LX) = 'BBB' DISPLAY 'FOUND ' LV(LX).
           SEARCH ALL LE AT END DISPLAY 'NONE'
              WHEN LK(LX) = 'DDD' DISPLAY 'FOUND ' LV(LX).
           DISPLAY 'LT2=[' LT2 ']'.
           MOVE LT2 TO L. DISPLAY 'L=[' L ']'.
           ADD 1 TO LC. MOVE 'DDD' TO LK(LC). MOVE 40 TO LV(LC).
           ADD 1 TO LCN. MOVE 'ab' TO LF(LCN).
           DISPLAY 'LT2=[' LT2 ']'.
           GOBACK.
       END PROGRAM SUBP.
