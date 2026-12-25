      * Stand-in written for this demo. CardDemo's COBDATFT is an
      * IBM assembler routine (carddemo/asm/COBDATFT.asm), which
      * neither GnuCOBOL nor Cobolean can run. Same date rules;
      * the untranslated part of the application is replaced here.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. COBDATFT.
       DATA DIVISION.
       LINKAGE SECTION.
       01  DATE-REC.
           05  IN-TYPE             PIC X.
           05  IN-DATE             PIC X(20).
           05  OUT-TYPE            PIC X.
           05  OUT-DATE            PIC X(20).
           05  ERROR-MSG           PIC X(38).
       PROCEDURE DIVISION USING DATE-REC.
           IF IN-TYPE = '1' AND OUT-TYPE NOT = '2'
                            AND IN-DATE (5:1) NOT = '-'
               MOVE IN-DATE (1:4) TO OUT-DATE (1:4)
               MOVE '-'           TO OUT-DATE (5:1)
               MOVE IN-DATE (5:2) TO OUT-DATE (6:2)
               MOVE '-'           TO OUT-DATE (8:1)
               MOVE IN-DATE (7:2) TO OUT-DATE (9:2)
           ELSE IF IN-TYPE = '2' AND OUT-TYPE NOT = '1'
               MOVE IN-DATE (1:4) TO OUT-DATE (1:4)
               MOVE IN-DATE (6:2) TO OUT-DATE (5:2)
               MOVE IN-DATE (9:2) TO OUT-DATE (7:2)
           ELSE
               MOVE 'INVALID INPUT' TO ERROR-MSG (1:13)
           END-IF END-IF.
           GOBACK.
