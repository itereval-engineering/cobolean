      * Written for this demo. On z/OS, JCL passes PARM='2022071800'
      * to CBACT04C (carddemo/jcl/INTCALC.jcl). This driver reads the
      * same ten characters from standard input and passes them on.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. INTDRV.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  EXTERNAL-PARMS.
           05  PARM-LENGTH         PIC S9(04) COMP VALUE 10.
           05  PARM-DATE           PIC X(10).
       PROCEDURE DIVISION.
           ACCEPT PARM-DATE.
           CALL 'CBACT04C' USING EXTERNAL-PARMS.
           STOP RUN.
