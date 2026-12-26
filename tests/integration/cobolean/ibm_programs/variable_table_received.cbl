       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 TB.
          05 CNT PIC 9(3) COMP.
          05 E OCCURS 1 TO 5 TIMES DEPENDING ON CNT
             ASCENDING KEY IS K INDEXED BY IX.
             10 K PIC X(3).
             10 V PIC 9(3).
       01 R PIC 9(5) VALUE 0.
       PROCEDURE DIVISION.
           MOVE 3 TO CNT.
           MOVE 'AAA' TO K(1). MOVE 10 TO V(1).
           MOVE 'BBB' TO K(2). MOVE 20 TO V(2).
           MOVE 'CCC' TO K(3). MOVE 30 TO V(3).
           CALL 'SUBP' USING TB R.
           DISPLAY 'R=' R ' ' K(4) V(4).
           GOBACK.
       END PROGRAM MAINP.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SUBP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC 9(3).
       01 C PIC 9(3) VALUE 0.
       01 L PIC X(20).
       01 N PIC 9 VALUE 2.
       01 W.
          05 WA PIC X(2) VALUE 'za'.
          05 WT PIC X OCCURS 1 TO 6 DEPENDING ON N.
       LINKAGE SECTION.
       01 LTB.
          05 LC PIC 9(3) COMP.
          05 LE OCCURS 1 TO 5 TIMES DEPENDING ON LC
             ASCENDING KEY IS LK INDEXED BY LX.
             10 LK PIC X(3).
             10 LV PIC 9(3).
       01 LR PIC 9(5).
       PROCEDURE DIVISION USING LTB LR.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > LC
              ADD LV(I) TO LR
           END-PERFORM.
           SEARCH ALL LE AT END DISPLAY 'NONE'
              WHEN LK(LX) = 'BBB' DISPLAY 'FOUND ' LV(LX)
           END-SEARCH.
           ADD 1 TO LC. MOVE 'DDD' TO LK(LC). MOVE 40 TO LV(LC).
           MOVE LTB(3:) TO L. DISPLAY L.
           MOVE 6 TO N. MOVE 'zazazz' TO W(3:).
           MOVE 3 TO N.
           INSPECT W TALLYING C FOR ALL 'z'.
           DISPLAY C ' ' W.
           GOBACK.
       END PROGRAM SUBP.
