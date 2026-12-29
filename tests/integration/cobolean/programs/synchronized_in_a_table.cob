       IDENTIFICATION DIVISION.
       PROGRAM-ID. SYNCHRONIZED-IN-A-TA.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 T.
          03 R OCCURS 3.
             05 N PIC S9(4) COMP SYNC.
             05 M PIC X(2).
             05 K PIC S9(9) COMP SYNC.
       01 U.
          03 R2 OCCURS 3.
             05 M2 PIC X(4).
             05 K2 PIC S9(9) COMP SYNC.
       01 I PIC 9.
       PROCEDURE DIVISION.
           DISPLAY FUNCTION LENGTH(T) ' ' FUNCTION LENGTH(U).
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
               MOVE I TO N(I) K(I) K2(I) MOVE 'XY' TO M(I) M2(I)
           END-PERFORM.
           DISPLAY N(2) M(2) K(3) M2(3) K2(3).
           STOP RUN.
