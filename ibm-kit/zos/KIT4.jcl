//KIT4     JOB (ACCOUNT),'FILES AND CALLS VSAM',CLASS=A,MSGCLASS=X,
//         NOTIFY=&SYSUID,REGION=0M
//         EXPORT SYMLIST=*
//         SET HLQ=&SYSUID..KITIBM
//         SET RES=&HLQ..RKIT4
//CLEAN    EXEC PGM=IEFBR14
//D        DD DSN=&RES,DISP=(MOD,DELETE),UNIT=SYSDA,SPACE=(TRK,1)
//KFIC01 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OFIC01,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KFIC01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA ORGANIZATION IS SEQUENTIAL FILE
               STATUS IS SA.
           SELECT FB ASSIGN TO FICB ORGANIZATION IS SEQUENTIAL FILE
               STATUS IS SB.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 EA PIC X(20).
       FD FB.
       01 EB PIC X(20).
       WORKING-STORAGE SECTION.
       01 SA PIC XX.
       01 SB PIC XX.
       01 N PIC 9 VALUE 0.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KFIC01'.
           OPEN OUTPUT FA.
           DISPLAY 'FIC0001 ' SA.
           MOVE 'FIRST' TO EA.
           WRITE EA.
           DISPLAY 'FIC0001 ' SA.
           MOVE 'SECOND' TO EA.
           WRITE EA.
           CLOSE FA.
           DISPLAY 'FIC0001 ' SA.
           OPEN INPUT FA.
           DISPLAY 'FIC0002 ' SA.
           PERFORM UNTIL SA NOT = '00'
           READ FA NOT AT END ADD 1 TO N DISPLAY 'FIC0002 <' EA '>'
           END-READ
           END-PERFORM.
           DISPLAY 'FIC0003 ' SA ' ' N.
           CLOSE FA.
           OPEN INPUT FB.
           DISPLAY 'FIC0004 ' SB.
           OPEN INPUT FB FA.
           DISPLAY 'FIC0005 ' SB ' ' SA.
           CLOSE FA.
           READ FA END-READ.
           DISPLAY 'FIC0006 ' SA.
           DISPLAY '*END KFIC01'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OFIC01,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GFIC01(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA DD DSN=&&FICA,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=20,BLKSIZE=0)
//DVSM01 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV1 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV1) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM01 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM01,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV1 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM01'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0001 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0002 ' SV.
           MOVE 'YYA' TO CV.
           MOVE 31440.80 TO MV.
           MOVE 'H;K2;5' TO TV.
           WRITE EV.
           DISPLAY 'VSM0003 ' SV.
           MOVE 'DYA' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'YAaUZy' TO TV.
           WRITE EV.
           DISPLAY 'VSM0004 ' SV.
           MOVE 'XZY' TO CV.
           MOVE 24419.29 TO MV.
           MOVE 'g71X U' TO TV.
           WRITE EV.
           DISPLAY 'VSM0005 ' SV.
           MOVE 'DYA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0006 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0006 ' SV END-IF.
           MOVE 'DWE' TO CV.
           MOVE 673.48 TO MV.
           MOVE 'MF2Ifg' TO TV.
           WRITE EV.
           DISPLAY 'VSM0007 ' SV.
           MOVE 'BYZ' TO CV.
           MOVE -74378.63 TO MV.
           MOVE 'oZ7aY1' TO TV.
           WRITE EV.
           DISPLAY 'VSM0008 ' SV.
           MOVE 'XZY' TO CV.
           DELETE FV.
           DISPLAY 'VSM0009 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0010 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0010 ' SV END-IF.
           MOVE 'XAF' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0011 ' SV.
           MOVE 'XCA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0012 ' SV.
           MOVE 'FBA' TO CV.
           MOVE -99163.91 TO MV.
           MOVE '..?(sK' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0013 ' SV.
           MOVE 'FXF' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0014 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0015 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0015 ' SV END-IF.
           MOVE 'YYA' TO CV.
           MOVE -71706.03 TO MV.
           MOVE 'I9?_0n' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0016 ' SV.
           MOVE 'BYZ' TO CV.
           MOVE -99999.99 TO MV.
           MOVE 'EF.) -' TO TV.
           WRITE EV.
           DISPLAY 'VSM0017 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0018 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0018 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0019 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0019 ' SV END-IF.
           MOVE 'FBA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0020 ' SV.
           MOVE 'FYF' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0021 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0021 ' SV END-IF.
           MOVE 'FBA' TO CV.
           MOVE 32677.75 TO MV.
           MOVE 'l5vFvL' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0022 ' SV.
           MOVE 'XZY' TO CV.
           MOVE -25734.02 TO MV.
           MOVE 'y ZCB+' TO TV.
           WRITE EV.
           DISPLAY 'VSM0023 ' SV.
           MOVE 'FBA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0024 ' SV.
           MOVE 'XCA' TO CV.
           MOVE 0.01 TO MV.
           MOVE 'rd)1tk' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0025 ' SV.
           MOVE 'FYF' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0026 ' SV.
           MOVE 'FBA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0027 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0027 ' SV END-IF.
           MOVE 'FBA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0028 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0028 ' SV END-IF.
           MOVE 'DYA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0029 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0029 ' SV END-IF.
           MOVE 'XBB' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0030 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0031 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0031 ' SV END-IF.
           MOVE 'XZY' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0032 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0032 ' SV END-IF.
           MOVE 'EXW' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0033 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0033 ' SV END-IF.
           MOVE 'EYE' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0034 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0035 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0035 ' SV END-IF.
           MOVE 'FXF' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0036 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0036 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0037 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0037 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0038 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0038 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0039 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0039 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0040 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0040 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0041 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0041 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0042 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0042 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0043 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0043 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0044 ' SV.
           DISPLAY '*END KVSM01'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM01,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM01(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV1 DD DSN=&HLQ..FICV1,DISP=SHR
//DVSM02 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV2 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV2) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM02 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM02,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM02.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV2 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM02'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0045 ' SV.
           MOVE 'CYZ' TO CV.
           MOVE -15301.04 TO MV.
           MOVE ':GS<ya' TO TV.
           WRITE EV.
           DISPLAY 'VSM0046 ' SV.
           MOVE 'AAE' TO CV.
           MOVE 72416.92 TO MV.
           MOVE '48PafJ' TO TV.
           WRITE EV.
           DISPLAY 'VSM0047 ' SV.
           MOVE 'CYC' TO CV.
           MOVE 23547.08 TO MV.
           MOVE 'Mb=8f;' TO TV.
           WRITE EV.
           DISPLAY 'VSM0048 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0049 ' SV.
           MOVE 'BWF' TO CV.
           MOVE 20626.36 TO MV.
           MOVE 'p6467%' TO TV.
           WRITE EV.
           DISPLAY 'VSM0050 ' SV.
           MOVE 'FEW' TO CV.
           MOVE -94190.15 TO MV.
           MOVE ')c2S9d' TO TV.
           WRITE EV.
           DISPLAY 'VSM0051 ' SV.
           MOVE 'EXB' TO CV.
           MOVE 1.28 TO MV.
           MOVE '5zXRBh' TO TV.
           WRITE EV.
           DISPLAY 'VSM0052 ' SV.
           MOVE 'ZEZ' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0053 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0054 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0054 ' SV END-IF.
           MOVE 'FYZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0055 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0055 ' SV END-IF.
           MOVE 'WZB' TO CV.
           MOVE -61628.79 TO MV.
           MOVE 'resrNt' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0056 ' SV.
           MOVE 'WZB' TO CV.
           MOVE 9672.71 TO MV.
           MOVE 'S0IzPs' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0057 ' SV.
           MOVE 'CYZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0058 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0058 ' SV END-IF.
           MOVE 'WZB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0059 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0059 ' SV END-IF.
           MOVE 'WZB' TO CV.
           MOVE 54023.07 TO MV.
           MOVE '8AH9 B' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0060 ' SV.
           MOVE 'XYA' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0061 ' SV.
           MOVE 'XYA' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0062 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0063 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0063 ' SV END-IF.
           MOVE 'AAE' TO CV.
           DELETE FV.
           DISPLAY 'VSM0064 ' SV.
           MOVE 'XDZ' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0065 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0066 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0066 ' SV END-IF.
           MOVE 'DBX' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0067 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0067 ' SV END-IF.
           MOVE 'FYZ' TO CV.
           DELETE FV.
           DISPLAY 'VSM0068 ' SV.
           MOVE 'EAY' TO CV.
           MOVE -31747.65 TO MV.
           MOVE 'q/6U3v' TO TV.
           WRITE EV.
           DISPLAY 'VSM0069 ' SV.
           MOVE 'WZB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0070 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0070 ' SV END-IF.
           MOVE 'FEW' TO CV.
           MOVE -10000.00 TO MV.
           MOVE 'wZDbvj' TO TV.
           WRITE EV.
           DISPLAY 'VSM0071 ' SV.
           MOVE 'XDZ' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'Q OkSe' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0072 ' SV.
           MOVE 'AAE' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0073 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0073 ' SV END-IF.
           MOVE 'AEA' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0074 ' SV.
           MOVE 'BWF' TO CV.
           DELETE FV.
           DISPLAY 'VSM0075 ' SV.
           MOVE 'AAE' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0076 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0076 ' SV END-IF.
           MOVE 'WZB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0077 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0077 ' SV END-IF.
           MOVE 'FEW' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0078 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0078 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0079 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0079 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0080 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0080 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0081 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0081 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0082 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0082 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0083 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0083 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0084 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0084 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0085 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0085 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0086 ' SV.
           DISPLAY '*END KVSM02'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM02,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM02(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV2 DD DSN=&HLQ..FICV2,DISP=SHR
//DVSM03 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV3 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV3) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM03 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM03,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM03.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV3 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM03'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0087 ' SV.
           MOVE 'WAZ' TO CV.
           MOVE 0.00 TO MV.
           MOVE '=Kh)Q<' TO TV.
           WRITE EV.
           DISPLAY 'VSM0088 ' SV.
           MOVE 'WXF' TO CV.
           MOVE -95359.14 TO MV.
           MOVE 'Z.T&b.' TO TV.
           WRITE EV.
           DISPLAY 'VSM0089 ' SV.
           MOVE 'WDX' TO CV.
           MOVE 10000.00 TO MV.
           MOVE '9M>?Ya' TO TV.
           WRITE EV.
           DISPLAY 'VSM0090 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0091 ' SV.
           MOVE 'YEX' TO CV.
           MOVE -79.77 TO MV.
           MOVE '?N%O+B' TO TV.
           WRITE EV.
           DISPLAY 'VSM0092 ' SV.
           MOVE 'XAB' TO CV.
           MOVE 89118.79 TO MV.
           MOVE 'LW%DE+' TO TV.
           WRITE EV.
           DISPLAY 'VSM0093 ' SV.
           MOVE 'FXD' TO CV.
           MOVE 90018.27 TO MV.
           MOVE '.DA7 V' TO TV.
           WRITE EV.
           DISPLAY 'VSM0094 ' SV.
           MOVE 'ADC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0095 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0095 ' SV END-IF.
           MOVE 'ADC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0096 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0096 ' SV END-IF.
           MOVE 'YBA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0097 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0097 ' SV END-IF.
           MOVE 'EZA' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0098 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0099 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0099 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0100 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0100 ' SV END-IF.
           MOVE 'WDX' TO CV.
           MOVE 34763.00 TO MV.
           MOVE '6tj6CH' TO TV.
           WRITE EV.
           DISPLAY 'VSM0101 ' SV.
           MOVE 'YEX' TO CV.
           MOVE 35091.92 TO MV.
           MOVE 'aMk70j' TO TV.
           WRITE EV.
           DISPLAY 'VSM0102 ' SV.
           MOVE 'DAF' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0103 ' SV.
           MOVE 'DAF' TO CV.
           MOVE -0.04 TO MV.
           MOVE 'd>mEbE' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0104 ' SV.
           MOVE 'XCE' TO CV.
           MOVE -10000.00 TO MV.
           MOVE '<p>avz' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0105 ' SV.
           MOVE 'WDX' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0106 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0106 ' SV END-IF.
           MOVE 'DAF' TO CV.
           DELETE FV.
           DISPLAY 'VSM0107 ' SV.
           MOVE 'EZA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0108 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0108 ' SV END-IF.
           MOVE 'EZA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0109 ' SV.
           MOVE 'XAB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0110 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0110 ' SV END-IF.
           MOVE 'YBA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0111 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0112 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0112 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0113 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0113 ' SV END-IF.
           MOVE 'XAY' TO CV.
           DELETE FV.
           DISPLAY 'VSM0114 ' SV.
           MOVE 'WXF' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0115 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0115 ' SV END-IF.
           MOVE 'WDX' TO CV.
           MOVE -0.01 TO MV.
           MOVE 'R/LM49' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0116 ' SV.
           MOVE 'FXD' TO CV.
           MOVE 374.35 TO MV.
           MOVE 'G4qt>b' TO TV.
           WRITE EV.
           DISPLAY 'VSM0117 ' SV.
           MOVE 'FXD' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0118 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0118 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0119 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0119 ' SV END-IF.
           MOVE 'XCE' TO CV.
           DELETE FV.
           DISPLAY 'VSM0120 ' SV.
           MOVE 'ADC' TO CV.
           MOVE 64689.03 TO MV.
           MOVE 'w%qW43' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0121 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0122 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0122 ' SV END-IF.
           MOVE 'YXB' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0123 ' SV.
           MOVE 'WAZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0124 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0124 ' SV END-IF.
           MOVE 'XCE' TO CV.
           DELETE FV.
           DISPLAY 'VSM0125 ' SV.
           MOVE 'WDX' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0126 ' SV.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0127 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0127 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0128 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0128 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0129 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0129 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0130 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0130 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0131 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0131 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0132 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0132 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0133 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0133 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0134 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0134 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0135 ' SV.
           DISPLAY '*END KVSM03'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM03,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM03(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV3 DD DSN=&HLQ..FICV3,DISP=SHR
//DVSM04 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV4 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV4) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM04 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM04,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM04.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV4 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM04'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0136 ' SV.
           MOVE 'WBW' TO CV.
           MOVE 85781.64 TO MV.
           MOVE ' en)BO' TO TV.
           WRITE EV.
           DISPLAY 'VSM0137 ' SV.
           MOVE 'BYW' TO CV.
           MOVE 88956.87 TO MV.
           MOVE '0.(Nv=' TO TV.
           WRITE EV.
           DISPLAY 'VSM0138 ' SV.
           MOVE 'ZFY' TO CV.
           MOVE 20964.47 TO MV.
           MOVE 'SCxhEK' TO TV.
           WRITE EV.
           DISPLAY 'VSM0139 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0140 ' SV.
           MOVE 'WEW' TO CV.
           MOVE 5.19 TO MV.
           MOVE 'ePQ&%w' TO TV.
           WRITE EV.
           DISPLAY 'VSM0141 ' SV.
           MOVE 'XEE' TO CV.
           MOVE -97777.88 TO MV.
           MOVE 'N1yM%I' TO TV.
           WRITE EV.
           DISPLAY 'VSM0142 ' SV.
           MOVE 'ZBC' TO CV.
           MOVE 0.73 TO MV.
           MOVE 'Ffyeo*' TO TV.
           WRITE EV.
           DISPLAY 'VSM0143 ' SV.
           MOVE 'ZFY' TO CV.
           MOVE 0.05 TO MV.
           MOVE '?Wg,*F' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0144 ' SV.
           MOVE 'YEC' TO CV.
           DELETE FV.
           DISPLAY 'VSM0145 ' SV.
           MOVE 'ABC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0146 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0146 ' SV END-IF.
           MOVE 'XXC' TO CV.
           MOVE 44463.53 TO MV.
           MOVE 'I>0h9L' TO TV.
           WRITE EV.
           DISPLAY 'VSM0147 ' SV.
           MOVE 'XEE' TO CV.
           MOVE -0.04 TO MV.
           MOVE 'QdSl.F' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0148 ' SV.
           MOVE 'ZFY' TO CV.
           MOVE -51447.42 TO MV.
           MOVE 'moohSW' TO TV.
           WRITE EV.
           DISPLAY 'VSM0149 ' SV.
           MOVE 'YEC' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0150 ' SV.
           MOVE 'WXC' TO CV.
           DELETE FV.
           DISPLAY 'VSM0151 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0152 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0152 ' SV END-IF.
           MOVE 'BYW' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0153 ' SV.
           MOVE 'WXC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0154 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0154 ' SV END-IF.
           MOVE 'ABC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0155 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0155 ' SV END-IF.
           MOVE 'XXC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0156 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0156 ' SV END-IF.
           MOVE 'ZBC' TO CV.
           MOVE 49904.42 TO MV.
           MOVE 'i9P5QU' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0157 ' SV.
           MOVE 'CBW' TO CV.
           MOVE -491.45 TO MV.
           MOVE 'i4Pl6p' TO TV.
           WRITE EV.
           DISPLAY 'VSM0158 ' SV.
           MOVE 'YYB' TO CV.
           MOVE 42146.12 TO MV.
           MOVE 'BQ_<K2' TO TV.
           WRITE EV.
           DISPLAY 'VSM0159 ' SV.
           MOVE 'FCB' TO CV.
           DELETE FV.
           DISPLAY 'VSM0160 ' SV.
           MOVE 'ZFY' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0161 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0161 ' SV END-IF.
           MOVE 'BCD' TO CV.
           MOVE -21.82 TO MV.
           MOVE 'LRFxD&' TO TV.
           WRITE EV.
           DISPLAY 'VSM0162 ' SV.
           MOVE 'CBW' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0163 ' SV.
           MOVE 'ZBC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0164 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0164 ' SV END-IF.
           MOVE 'WEW' TO CV.
           MOVE 0.04 TO MV.
           MOVE '8E0/i&' TO TV.
           WRITE EV.
           DISPLAY 'VSM0165 ' SV.
           MOVE 'YEC' TO CV.
           MOVE 0.08 TO MV.
           MOVE 'c.W66,' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0166 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0167 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0167 ' SV END-IF.
           MOVE 'ABC' TO CV.
           MOVE 7.44 TO MV.
           MOVE 'F%+>KX' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0168 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0169 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0169 ' SV END-IF.
           MOVE 'XEE' TO CV.
           MOVE -10000.00 TO MV.
           MOVE 'toebk>' TO TV.
           WRITE EV.
           DISPLAY 'VSM0170 ' SV.
           MOVE 'FCB' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0171 ' SV.
           MOVE 'CBW' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0172 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0172 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0173 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0173 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0174 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0174 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0175 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0175 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0176 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0176 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0177 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0177 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0178 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0178 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0179 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0179 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0180 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0180 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0181 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0181 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0182 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0182 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0183 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0183 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0184 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0184 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0185 ' SV.
           DISPLAY '*END KVSM04'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM04,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM04(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV4 DD DSN=&HLQ..FICV4,DISP=SHR
//DVSM05 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV5 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV5) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM05 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM05,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM05.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV5 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM05'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0186 ' SV.
           MOVE 'b19' TO CV.
           MOVE 10000.00 TO MV.
           MOVE ';UNEaa' TO TV.
           WRITE EV.
           DISPLAY 'VSM0187 ' SV.
           MOVE '1y*' TO CV.
           MOVE -37966.77 TO MV.
           MOVE '?tAvjP' TO TV.
           WRITE EV.
           DISPLAY 'VSM0188 ' SV.
           MOVE '9x*' TO CV.
           MOVE 39999.00 TO MV.
           MOVE 'mMw63a' TO TV.
           WRITE EV.
           DISPLAY 'VSM0189 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0190 ' SV.
           MOVE '1y0' TO CV.
           MOVE 10000.00 TO MV.
           MOVE 'mX<d- ' TO TV.
           WRITE EV.
           DISPLAY 'VSM0191 ' SV.
           MOVE '0Y0' TO CV.
           MOVE 31580.61 TO MV.
           MOVE '>swfjj' TO TV.
           WRITE EV.
           DISPLAY 'VSM0192 ' SV.
           MOVE 'BAy' TO CV.
           MOVE -1853.80 TO MV.
           MOVE '+Yk.fr' TO TV.
           WRITE EV.
           DISPLAY 'VSM0193 ' SV.
           MOVE 'BAy' TO CV.
           DELETE FV.
           DISPLAY 'VSM0194 ' SV.
           MOVE 'ABA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0195 ' SV.
           MOVE 'ABA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0196 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0196 ' SV END-IF.
           MOVE '9x*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0197 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0197 ' SV END-IF.
           MOVE '1y0' TO CV.
           MOVE 10000.00 TO MV.
           MOVE ' S*GZ+' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0198 ' SV.
           MOVE '1y*' TO CV.
           MOVE 0.04 TO MV.
           MOVE 'AcfG 0' TO TV.
           WRITE EV.
           DISPLAY 'VSM0199 ' SV.
           MOVE '1y*' TO CV.
           DELETE FV.
           DISPLAY 'VSM0200 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0201 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0201 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0202 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0202 ' SV END-IF.
           MOVE '1y*' TO CV.
           MOVE -84549.58 TO MV.
           MOVE 'Xtuc_.' TO TV.
           WRITE EV.
           DISPLAY 'VSM0203 ' SV.
           MOVE 'c8x' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0204 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0204 ' SV END-IF.
           MOVE 'zyz' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'ImXiOe' TO TV.
           WRITE EV.
           DISPLAY 'VSM0205 ' SV.
           MOVE '0Y0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0206 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0206 ' SV END-IF.
           MOVE '1y*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0207 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0207 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0208 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0208 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0209 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0209 ' SV END-IF.
           MOVE 'BAy' TO CV.
           MOVE 0.02 TO MV.
           MOVE ';K)aCS' TO TV.
           WRITE EV.
           DISPLAY 'VSM0210 ' SV.
           MOVE 'zyz' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0211 ' SV.
           MOVE 'ABA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0212 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0212 ' SV END-IF.
           MOVE 'AZ-' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0213 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0213 ' SV END-IF.
           MOVE '9x*' TO CV.
           DELETE FV.
           DISPLAY 'VSM0214 ' SV.
           MOVE '9x*' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0215 ' SV.
           MOVE '9x*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0216 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0216 ' SV END-IF.
           MOVE '9x*' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0217 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0218 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0218 ' SV END-IF.
           MOVE 'yb-' TO CV.
           MOVE -8.86 TO MV.
           MOVE 'Cq)6oA' TO TV.
           WRITE EV.
           DISPLAY 'VSM0219 ' SV.
           MOVE 'ABA' TO CV.
           MOVE 70937.56 TO MV.
           MOVE 'D*fEd<' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0220 ' SV.
           MOVE '1y0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0221 ' SV.
           MOVE 'AZ-' TO CV.
           DELETE FV.
           DISPLAY 'VSM0222 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0223 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0223 ' SV END-IF.
           MOVE 'zyz' TO CV.
           MOVE 84399.80 TO MV.
           MOVE 'woagMF' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0224 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0225 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0225 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0226 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0226 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0227 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0227 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0228 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0228 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0229 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0229 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0230 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0230 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0231 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0231 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0232 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0232 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0233 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0233 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0234 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0234 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0235 ' SV.
           DISPLAY '*END KVSM05'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM05,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM05(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV5 DD DSN=&HLQ..FICV5,DISP=SHR
//DVSM06 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV6 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV6) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM06 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM06,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM06.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV6 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM06'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0236 ' SV.
           MOVE 'xbY' TO CV.
           MOVE -21732.87 TO MV.
           MOVE '_P4gQa' TO TV.
           WRITE EV.
           DISPLAY 'VSM0237 ' SV.
           MOVE 'X8A' TO CV.
           MOVE 3008.13 TO MV.
           MOVE '3FAd_<' TO TV.
           WRITE EV.
           DISPLAY 'VSM0238 ' SV.
           MOVE '-Ax' TO CV.
           MOVE -80463.88 TO MV.
           MOVE 'h /8(M' TO TV.
           WRITE EV.
           DISPLAY 'VSM0239 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0240 ' SV.
           MOVE 'CC-' TO CV.
           MOVE -99999.99 TO MV.
           MOVE 'Qrj1o0' TO TV.
           WRITE EV.
           DISPLAY 'VSM0241 ' SV.
           MOVE 'Z*z' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'hY<?U?' TO TV.
           WRITE EV.
           DISPLAY 'VSM0242 ' SV.
           MOVE 'aa0' TO CV.
           MOVE -50279.29 TO MV.
           MOVE '7BoKp_' TO TV.
           WRITE EV.
           DISPLAY 'VSM0243 ' SV.
           MOVE '-X8' TO CV.
           MOVE 22097.67 TO MV.
           MOVE '*)4)>d' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0244 ' SV.
           MOVE 'aCZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0245 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0245 ' SV END-IF.
           MOVE 'Z*z' TO CV.
           MOVE -87160.03 TO MV.
           MOVE ' H_ELA' TO TV.
           WRITE EV.
           DISPLAY 'VSM0246 ' SV.
           MOVE 'X8A' TO CV.
           MOVE 373.04 TO MV.
           MOVE 'Vf pv%' TO TV.
           WRITE EV.
           DISPLAY 'VSM0247 ' SV.
           MOVE 'aa0' TO CV.
           MOVE 17984.78 TO MV.
           MOVE 'zLt7;3' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0248 ' SV.
           MOVE '-X8' TO CV.
           MOVE 99999.99 TO MV.
           MOVE '=DrW;N' TO TV.
           WRITE EV.
           DISPLAY 'VSM0249 ' SV.
           MOVE 'Yca' TO CV.
           DELETE FV.
           DISPLAY 'VSM0250 ' SV.
           MOVE '*B0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0251 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0251 ' SV END-IF.
           MOVE 'Z*z' TO CV.
           DELETE FV.
           DISPLAY 'VSM0252 ' SV.
           MOVE '8*b' TO CV.
           MOVE -17904.76 TO MV.
           MOVE '%T>687' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0253 ' SV.
           MOVE 'xbB' TO CV.
           DELETE FV.
           DISPLAY 'VSM0254 ' SV.
           MOVE '1yy' TO CV.
           MOVE -14094.39 TO MV.
           MOVE 'YBq5T>' TO TV.
           WRITE EV.
           DISPLAY 'VSM0255 ' SV.
           MOVE 'aa0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0256 ' SV.
           MOVE 'Z*z' TO CV.
           MOVE 10000.00 TO MV.
           MOVE '>jn=&q' TO TV.
           WRITE EV.
           DISPLAY 'VSM0257 ' SV.
           MOVE '1yy' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0258 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0258 ' SV END-IF.
           MOVE 'aCZ' TO CV.
           MOVE 99999.99 TO MV.
           MOVE '+:PGu ' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0259 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0260 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0260 ' SV END-IF.
           MOVE 'Z*z' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0261 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0261 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0262 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0262 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0263 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0263 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0264 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0264 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0265 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0265 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0266 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0266 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0267 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0267 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0268 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0268 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0269 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0269 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0270 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0270 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0271 ' SV.
           DISPLAY '*END KVSM06'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM06,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM06(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV6 DD DSN=&HLQ..FICV6,DISP=SHR
//DVSM07 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV7 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV7) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM07 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM07,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM07.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV7 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM07'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0272 ' SV.
           MOVE '9a0' TO CV.
           MOVE -62495.45 TO MV.
           MOVE '(WdF9c' TO TV.
           WRITE EV.
           DISPLAY 'VSM0273 ' SV.
           MOVE 'Ya-' TO CV.
           MOVE 82761.21 TO MV.
           MOVE 'aRXUVO' TO TV.
           WRITE EV.
           DISPLAY 'VSM0274 ' SV.
           MOVE 'ZCZ' TO CV.
           MOVE 10000.00 TO MV.
           MOVE 'QrKo4Z' TO TV.
           WRITE EV.
           DISPLAY 'VSM0275 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0276 ' SV.
           MOVE 'y11' TO CV.
           MOVE 18407.95 TO MV.
           MOVE 'Nm2-_5' TO TV.
           WRITE EV.
           DISPLAY 'VSM0277 ' SV.
           MOVE 'X89' TO CV.
           MOVE 70043.98 TO MV.
           MOVE 'p=B12f' TO TV.
           WRITE EV.
           DISPLAY 'VSM0278 ' SV.
           MOVE 'xXC' TO CV.
           MOVE 94193.64 TO MV.
           MOVE ',qvRiI' TO TV.
           WRITE EV.
           DISPLAY 'VSM0279 ' SV.
           MOVE 'cb0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0280 ' SV.
           MOVE 'X89' TO CV.
           MOVE 59807.87 TO MV.
           MOVE '4KmPwW' TO TV.
           WRITE EV.
           DISPLAY 'VSM0281 ' SV.
           MOVE 'xXC' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'Zhl*K<' TO TV.
           WRITE EV.
           DISPLAY 'VSM0282 ' SV.
           MOVE 'cb0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0283 ' SV.
           MOVE 'c*8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0284 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0284 ' SV END-IF.
           MOVE 'xXC' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0285 ' SV.
           MOVE 'z-Z' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0286 ' SV.
           MOVE 'X89' TO CV.
           DELETE FV.
           DISPLAY 'VSM0287 ' SV.
           MOVE 'y11' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0288 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0288 ' SV END-IF.
           MOVE '108' TO CV.
           MOVE 11289.69 TO MV.
           MOVE '6OWO:z' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0289 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0290 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0290 ' SV END-IF.
           MOVE 'B91' TO CV.
           DELETE FV.
           DISPLAY 'VSM0291 ' SV.
           MOVE 'B91' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0292 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0292 ' SV END-IF.
           MOVE '108' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0293 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0293 ' SV END-IF.
           MOVE 'ZCZ' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0294 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0295 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0295 ' SV END-IF.
           MOVE '108' TO CV.
           DELETE FV.
           DISPLAY 'VSM0296 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0297 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0297 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0298 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0298 ' SV END-IF.
           MOVE 'c*8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0299 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0299 ' SV END-IF.
           MOVE 'c*8' TO CV.
           DELETE FV.
           DISPLAY 'VSM0300 ' SV.
           MOVE '-A0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0301 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0301 ' SV END-IF.
           MOVE 'z-Z' TO CV.
           MOVE 96437.65 TO MV.
           MOVE 'K0i8Yq' TO TV.
           WRITE EV.
           DISPLAY 'VSM0302 ' SV.
           MOVE 'B91' TO CV.
           MOVE 0.08 TO MV.
           MOVE '9rU*Y)' TO TV.
           WRITE EV.
           DISPLAY 'VSM0303 ' SV.
           MOVE '8Yb' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0304 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0305 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0305 ' SV END-IF.
           MOVE '9a0' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0306 ' SV.
           MOVE 'c*8' TO CV.
           MOVE -99999.99 TO MV.
           MOVE 'gs%<%d' TO TV.
           WRITE EV.
           DISPLAY 'VSM0307 ' SV.
           MOVE 'Ya-' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0308 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0308 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0309 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0309 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0310 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0310 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0311 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0311 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0312 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0312 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0313 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0313 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0314 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0314 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0315 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0315 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0316 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0316 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0317 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0317 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0318 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0318 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0319 ' SV.
           DISPLAY '*END KVSM07'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM07,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM07(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV7 DD DSN=&HLQ..FICV7,DISP=SHR
//DVSM08 EXEC PGM=IDCAMS,COND=EVEN
//SYSPRINT DD SYSOUT=*
//SYSIN DD *,SYMBOLS=JCLONLY
  DELETE &HLQ..FICV8 CLUSTER PURGE
  SET MAXCC = 0
  DEFINE CLUSTER (NAME(&HLQ..FICV8) INDEXED -
    KEYS(3 0) RECORDSIZE(13 13) -
    TRACKS(1 1) SHAREOPTIONS(2 3))
/*
//KVSM08 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OVSM08,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM08.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV8 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM08'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0320 ' SV.
           MOVE 'bZz' TO CV.
           MOVE 99999.99 TO MV.
           MOVE '=DAqsI' TO TV.
           WRITE EV.
           DISPLAY 'VSM0321 ' SV.
           MOVE 'x*8' TO CV.
           MOVE 31214.16 TO MV.
           MOVE 'y;lt6J' TO TV.
           WRITE EV.
           DISPLAY 'VSM0322 ' SV.
           MOVE '1Yz' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'y4chT>' TO TV.
           WRITE EV.
           DISPLAY 'VSM0323 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0324 ' SV.
           MOVE 'C9A' TO CV.
           MOVE -18847.02 TO MV.
           MOVE ':rO_8p' TO TV.
           WRITE EV.
           DISPLAY 'VSM0325 ' SV.
           MOVE 'Y*c' TO CV.
           MOVE -99999.99 TO MV.
           MOVE '_s(IL;' TO TV.
           WRITE EV.
           DISPLAY 'VSM0326 ' SV.
           MOVE '9Xc' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'gnVJtj' TO TV.
           WRITE EV.
           DISPLAY 'VSM0327 ' SV.
           MOVE '8bC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0328 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0328 ' SV END-IF.
           MOVE 'Y*c' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0329 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0329 ' SV END-IF.
           MOVE '9Xc' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0330 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0331 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0331 ' SV END-IF.
           MOVE 'xc8' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0332 ' SV.
           MOVE '*Xx' TO CV.
           MOVE 43537.51 TO MV.
           MOVE '4hXB%r' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0333 ' SV.
           MOVE '1x0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0334 ' SV.
           MOVE 'cC*' TO CV.
           MOVE 2149.32 TO MV.
           MOVE '1_g,(c' TO TV.
           WRITE EV.
           DISPLAY 'VSM0335 ' SV.
           MOVE '1x0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0336 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0336 ' SV END-IF.
           MOVE 'Y*c' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0337 ' SV.
           MOVE 'yZc' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0338 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0338 ' SV END-IF.
           MOVE 'Z-1' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0339 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0339 ' SV END-IF.
           MOVE 'cC*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0340 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0340 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0341 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0341 ' SV END-IF.
           MOVE '1Yz' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'E5rQAq' TO TV.
           WRITE EV.
           DISPLAY 'VSM0342 ' SV.
           MOVE 'C9A' TO CV.
           MOVE 0.01 TO MV.
           MOVE 'ljq7ti' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0343 ' SV.
           MOVE 'Y*c' TO CV.
           MOVE 64738.27 TO MV.
           MOVE 'WXAN6F' TO TV.
           WRITE EV.
           DISPLAY 'VSM0344 ' SV.
           MOVE '9Xc' TO CV.
           MOVE 10000.00 TO MV.
           MOVE 'bmyX> ' TO TV.
           WRITE EV.
           DISPLAY 'VSM0345 ' SV.
           MOVE 'Y*c' TO CV.
           MOVE 67280.03 TO MV.
           MOVE 'RN4DFZ' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0346 ' SV.
           MOVE 'yZc' TO CV.
           MOVE 71064.91 TO MV.
           MOVE 'nqKPK5' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0347 ' SV.
           MOVE 'x01' TO CV.
           MOVE -49305.82 TO MV.
           MOVE 'b9</7p' TO TV.
           WRITE EV.
           DISPLAY 'VSM0348 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0349 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0349 ' SV END-IF.
           MOVE 'Z-1' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0350 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0350 ' SV END-IF.
           MOVE 'xc8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0351 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0351 ' SV END-IF.
           MOVE 'bZz' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0352 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0353 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0353 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0354 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0354 ' SV END-IF.
           MOVE '9Xc' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0355 ' SV.
           MOVE 'x*8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0356 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0356 ' SV END-IF.
           MOVE 'cC*' TO CV.
           DELETE FV.
           DISPLAY 'VSM0357 ' SV.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0358 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0358 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0359 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0359 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0360 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0360 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0361 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0361 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0362 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0362 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0363 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0363 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0364 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0364 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0365 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0365 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0366 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0366 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0367 ' SV.
           DISPLAY '*END KVSM08'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OVSM08,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GVSM08(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICV8 DD DSN=&HLQ..FICV8,DISP=SHR
//KSEQ01 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSEQ01,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSEQ01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FQ ASSIGN TO FICQ1 FILE STATUS IS SQ.
       DATA DIVISION.
       FILE SECTION.
       FD FQ.
       01 EQ.
           05 TQ PIC X(5).
           05 NQ PIC S9(3)V9(2) COMP-3.
       WORKING-STORAGE SECTION.
       01 SQ PIC XX.
       01 ZQ PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSEQ01'.
           OPEN OUTPUT FQ.
           DISPLAY 'SEQ0001 ' SQ.
           MOVE ')zYT3' TO TQ.
           MOVE -0.33 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0002 ' SQ.
           MOVE 's,rSS' TO TQ.
           MOVE 0.00 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0003 ' SQ.
           MOVE 'KVg_d' TO TQ.
           MOVE -367.28 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0004 ' SQ.
           CLOSE FQ.
           OPEN EXTEND FQ.
           DISPLAY 'SEQ0005 ' SQ.
           MOVE '.wsTc' TO TQ.
           MOVE -418.76 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0006 ' SQ.
           CLOSE FQ.
           DISPLAY 'SEQ0007 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0008 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0008 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0009 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0009 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0010 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0010 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0011 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0011 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0012 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0012 ' SQ END-IF.
           WRITE EQ.
           DISPLAY 'SEQ0013 ' SQ.
           CLOSE FQ.
           OPEN I-O FQ.
           DISPLAY 'SEQ0014 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0015 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0015 ' SQ END-IF.
           MOVE 'J2%Xp' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0016 ' SQ.
           REWRITE EQ.
           DISPLAY 'SEQ0017 ' SQ.
           CLOSE FQ.
           CLOSE FQ.
           DISPLAY 'SEQ0018 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0019 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0019 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0020 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0020 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0021 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0021 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0022 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0022 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0023 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0023 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0024 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0024 ' SQ END-IF.
           OPEN INPUT FQ.
           DISPLAY 'SEQ0025 ' SQ.
           CLOSE FQ.
           DISPLAY '*END KSEQ01'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OSEQ01,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSEQ01(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICQ1 DD DSN=&&FICQ1,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=8,BLKSIZE=0)
//KSEQ02 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSEQ02,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSEQ02.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FQ ASSIGN TO FICQ2 FILE STATUS IS SQ.
       DATA DIVISION.
       FILE SECTION.
       FD FQ.
       01 EQ.
           05 TQ PIC X(5).
           05 NQ PIC S9(3)V9(2) COMP-3.
       WORKING-STORAGE SECTION.
       01 SQ PIC XX.
       01 ZQ PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSEQ02'.
           OPEN OUTPUT FQ.
           DISPLAY 'SEQ0026 ' SQ.
           MOVE 'g?pT)' TO TQ.
           MOVE 999.99 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0027 ' SQ.
           MOVE ';,b5b' TO TQ.
           MOVE 891.72 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0028 ' SQ.
           MOVE ':vNt<' TO TQ.
           MOVE 999.99 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0029 ' SQ.
           CLOSE FQ.
           OPEN EXTEND FQ.
           DISPLAY 'SEQ0030 ' SQ.
           MOVE 'zoX<X' TO TQ.
           MOVE -33.01 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0031 ' SQ.
           MOVE 'hVsJn' TO TQ.
           MOVE -577.47 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0032 ' SQ.
           MOVE 'q22eI' TO TQ.
           MOVE 405.51 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0033 ' SQ.
           CLOSE FQ.
           DISPLAY 'SEQ0034 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0035 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0035 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0036 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0036 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0037 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0037 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0038 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0038 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0039 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0039 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0040 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0040 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0041 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0041 ' SQ END-IF.
           WRITE EQ.
           DISPLAY 'SEQ0042 ' SQ.
           CLOSE FQ.
           OPEN I-O FQ.
           DISPLAY 'SEQ0043 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0044 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0044 ' SQ END-IF.
           MOVE 'ZZ?h:' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0045 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0046 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0046 ' SQ END-IF.
           MOVE 'OoLS(' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0047 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0048 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0048 ' SQ END-IF.
           MOVE 't1p>t' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0049 ' SQ.
           REWRITE EQ.
           DISPLAY 'SEQ0050 ' SQ.
           CLOSE FQ.
           CLOSE FQ.
           DISPLAY 'SEQ0051 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0052 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0052 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0053 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0053 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0054 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0054 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0055 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0055 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0056 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0056 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0057 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0057 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0058 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0058 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0059 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0059 ' SQ END-IF.
           OPEN INPUT FQ.
           DISPLAY 'SEQ0060 ' SQ.
           CLOSE FQ.
           DISPLAY '*END KSEQ02'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OSEQ02,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSEQ02(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICQ2 DD DSN=&&FICQ2,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=8,BLKSIZE=0)
//KSEQ03 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSEQ03,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSEQ03.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FQ ASSIGN TO FICQ3 FILE STATUS IS SQ.
       DATA DIVISION.
       FILE SECTION.
       FD FQ.
       01 EQ.
           05 TQ PIC X(5).
           05 NQ PIC S9(3)V9(2) COMP-3.
       WORKING-STORAGE SECTION.
       01 SQ PIC XX.
       01 ZQ PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSEQ03'.
           OPEN OUTPUT FQ.
           DISPLAY 'SEQ0061 ' SQ.
           MOVE '%_Zgd' TO TQ.
           MOVE -999.99 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0062 ' SQ.
           MOVE 'DS:e ' TO TQ.
           MOVE -653.56 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0063 ' SQ.
           MOVE 'NEb?;' TO TQ.
           MOVE -932.30 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0064 ' SQ.
           MOVE 'rLe_H' TO TQ.
           MOVE -0.01 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0065 ' SQ.
           CLOSE FQ.
           OPEN EXTEND FQ.
           DISPLAY 'SEQ0066 ' SQ.
           MOVE 'yPf*,' TO TQ.
           MOVE 980.82 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0067 ' SQ.
           CLOSE FQ.
           DISPLAY 'SEQ0068 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0069 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0069 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0070 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0070 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0071 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0071 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0072 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0072 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0073 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0073 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0074 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0074 ' SQ END-IF.
           WRITE EQ.
           DISPLAY 'SEQ0075 ' SQ.
           CLOSE FQ.
           OPEN I-O FQ.
           DISPLAY 'SEQ0076 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0077 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0077 ' SQ END-IF.
           MOVE 'FfF Q' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0078 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0079 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0079 ' SQ END-IF.
           MOVE 'p,b5E' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0080 ' SQ.
           REWRITE EQ.
           DISPLAY 'SEQ0081 ' SQ.
           CLOSE FQ.
           CLOSE FQ.
           DISPLAY 'SEQ0082 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0083 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0083 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0084 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0084 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0085 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0085 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0086 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0086 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0087 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0087 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0088 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0088 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0089 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0089 ' SQ END-IF.
           OPEN INPUT FQ.
           DISPLAY 'SEQ0090 ' SQ.
           CLOSE FQ.
           DISPLAY '*END KSEQ03'
           STOP RUN.
/*
//LKED.SYSLIN DD DSN=&&OSEQ03,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSEQ03(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICQ3 DD DSN=&&FICQ3,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=8,BLKSIZE=0)
//KSRF01 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF01,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA1.
           SELECT FB ASSIGN TO FICB1 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC1.
           SELECT FX ASSIGN TO FICD1.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF01'.
           OPEN OUTPUT FA.
           MOVE 'Yc' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1726 TO CC-A.
           MOVE -100.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'xC' TO CA-A.
           MOVE 4 TO CB-A.
           MOVE 34 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 40 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'Ac' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -335.3 TO CD-A.
           MOVE 5 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'cb' TO CA-A.
           MOVE 11 TO CB-A.
           MOVE -1985 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 46 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'CZ' TO CA-A.
           MOVE 15 TO CB-A.
           MOVE -3475 TO CC-A.
           MOVE 145.8 TO CD-A.
           MOVE 16 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Ba' TO CA-A.
           MOVE 300 TO CB-A.
           MOVE -7057 TO CC-A.
           MOVE -592.8 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'cC' TO CA-A.
           MOVE 419 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 55.9 TO CD-A.
           MOVE 46 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'ca' TO CA-A.
           MOVE 936 TO CB-A.
           MOVE -2786 TO CC-A.
           MOVE 652.3 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'AB' TO CA-A.
           MOVE 852 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 764.6 TO CD-A.
           MOVE 22 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'CC' TO CA-A.
           MOVE -933 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -834.7 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'YZ' TO CA-A.
           MOVE 100 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 100.0 TO CD-A.
           MOVE 64 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'aZ' TO CA-A.
           MOVE -205 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -612.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CE-S ON DESCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0001 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0001 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0002 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0002 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0003 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0003 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0004 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0004 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0005 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0005 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0006 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0006 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0007 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0007 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0008 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0008 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0009 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0009 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0010 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0010 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0011 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0011 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0012 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0012 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0013 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0013 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF01'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF01,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF01(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA1 DD DSN=&&FICA1,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB1 DD DSN=&&FICB1,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC1 DD DSN=&&FICC1,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD1 DD DSN=&&FICD1,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF03 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF03,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF03.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA3.
           SELECT FB ASSIGN TO FICB3 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC3.
           SELECT FX ASSIGN TO FICD3.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF03'.
           OPEN OUTPUT FA.
           MOVE '-b' TO CA-A.
           MOVE -4 TO CB-A.
           MOVE -83 TO CC-A.
           MOVE 7.4 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'Za' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -80.0 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '*Y' TO CA-A.
           MOVE 951 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 2.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1C' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -673.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'xc' TO CA-A.
           MOVE 675 TO CB-A.
           MOVE 5 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 45 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'xY' TO CA-A.
           MOVE 711 TO CB-A.
           MOVE -6404 TO CC-A.
           MOVE 0.7 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -434.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'YY' TO CA-A.
           MOVE -298 TO CB-A.
           MOVE 6892 TO CC-A.
           MOVE 252.8 TO CD-A.
           MOVE 43 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'YY' TO CA-A.
           MOVE 379 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 418.5 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '1X' TO CA-A.
           MOVE 213 TO CB-A.
           MOVE 6 TO CC-A.
           MOVE 112.9 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'bZ' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -1000 TO CC-A.
           MOVE -515.8 TO CD-A.
           MOVE 29 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'BA' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -909.6 TO CD-A.
           MOVE 82 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0027 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0027 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0028 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0028 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0029 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0029 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0030 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0030 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0031 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0031 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0032 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0032 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0033 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0033 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0034 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0034 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0035 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0035 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0036 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0036 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0037 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0037 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0038 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0038 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0039 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0039 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF03'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF03,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF03(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA3 DD DSN=&&FICA3,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB3 DD DSN=&&FICB3,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC3 DD DSN=&&FICC3,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD3 DD DSN=&&FICD3,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF04 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF04,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF04.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA4.
           SELECT FB ASSIGN TO FICB4 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC4.
           SELECT FX ASSIGN TO FICD4.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF04'.
           OPEN OUTPUT FA.
           MOVE 'Xb' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 97 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'XC' TO CA-A.
           MOVE 882 TO CB-A.
           MOVE 8444 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 4 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '1b' TO CA-A.
           MOVE 904 TO CB-A.
           MOVE 436 TO CC-A.
           MOVE -3.3 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '-X' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -6320 TO CC-A.
           MOVE -423.1 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'Zb' TO CA-A.
           MOVE 224 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 727.0 TO CD-A.
           MOVE 59 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE '8c' TO CA-A.
           MOVE 468 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -999.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '0Y' TO CA-A.
           MOVE 791 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 74 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'bX' TO CA-A.
           MOVE -801 TO CB-A.
           MOVE 1866 TO CC-A.
           MOVE 43.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'CZ' TO CA-A.
           MOVE -279 TO CB-A.
           MOVE 4470 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 69 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'xA' TO CA-A.
           MOVE -546 TO CB-A.
           MOVE -42 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 37 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'zc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE 58.8 TO CD-A.
           MOVE 25 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '9Z' TO CA-A.
           MOVE -999 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 821.8 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CC-S ON ASCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0040 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0040 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0041 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0041 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0042 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0042 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0043 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0043 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0044 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0044 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0045 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0045 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0046 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0046 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0047 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0047 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0048 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0048 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0049 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0049 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0050 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0050 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0051 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0051 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0052 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0052 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF04'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF04,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF04(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA4 DD DSN=&&FICA4,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB4 DD DSN=&&FICB4,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC4 DD DSN=&&FICC4,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD4 DD DSN=&&FICD4,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF06 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF06,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF06.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA6.
           SELECT FB ASSIGN TO FICB6 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC6.
           SELECT FX ASSIGN TO FICD6.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF06'.
           OPEN OUTPUT FA.
           MOVE '1Z' TO CA-A.
           MOVE 667 TO CB-A.
           MOVE 9307 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'Zb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1482 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'AA' TO CA-A.
           MOVE 613 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 598.3 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '8Z' TO CA-A.
           MOVE 674 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE -100.0 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'aA' TO CA-A.
           MOVE -34 TO CB-A.
           MOVE 8331 TO CC-A.
           MOVE -1.3 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'XY' TO CA-A.
           MOVE 969 TO CB-A.
           MOVE -1000 TO CC-A.
           MOVE -730.2 TO CD-A.
           MOVE 86 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '0A' TO CA-A.
           MOVE 831 TO CB-A.
           MOVE -1 TO CC-A.
           MOVE -735.5 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'aC' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -452.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'BX' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 5759 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '1b' TO CA-A.
           MOVE 933 TO CB-A.
           MOVE -1235 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '*C' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'CB' TO CA-A.
           MOVE -2 TO CB-A.
           MOVE -7527 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0066 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0066 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0067 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0067 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0068 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0068 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0069 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0069 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0070 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0070 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0071 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0071 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0072 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0072 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0073 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0073 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0074 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0074 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0075 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0075 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0076 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0076 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0077 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0077 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0078 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0078 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF06'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF06,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF06(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA6 DD DSN=&&FICA6,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB6 DD DSN=&&FICB6,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC6 DD DSN=&&FICC6,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD6 DD DSN=&&FICD6,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF07 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF07,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF07.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA7.
           SELECT FB ASSIGN TO FICB7 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC7.
           SELECT FX ASSIGN TO FICD7.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF07'.
           OPEN OUTPUT FA.
           MOVE '8B' TO CA-A.
           MOVE -999 TO CB-A.
           MOVE -8946 TO CC-A.
           MOVE -583.8 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '9A' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'BY' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 217 TO CC-A.
           MOVE -885.2 TO CD-A.
           MOVE 70 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'AY' TO CA-A.
           MOVE 790 TO CB-A.
           MOVE 3175 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 37 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '8a' TO CA-A.
           MOVE 167 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 170.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Ba' TO CA-A.
           MOVE -4 TO CB-A.
           MOVE -8667 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 60 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'BZ' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE -3438 TO CC-A.
           MOVE 786.1 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '-b' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9336 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'aA' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -622.9 TO CD-A.
           MOVE 98 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'aC' TO CA-A.
           MOVE 815 TO CB-A.
           MOVE -43 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 56 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'BY' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 925.3 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'ZB' TO CA-A.
           MOVE 324 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 77.9 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CD-S ON ASCENDING KEY CB-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0079 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0079 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0080 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0080 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0081 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0081 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0082 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0082 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0083 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0083 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0084 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0084 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0085 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0085 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0086 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0086 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0087 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0087 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0088 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0088 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0089 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0089 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0090 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0090 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0091 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0091 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF07'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF07,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF07(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA7 DD DSN=&&FICA7,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB7 DD DSN=&&FICB7,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC7 DD DSN=&&FICC7,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD7 DD DSN=&&FICD7,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF09 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF09,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF09.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA9.
           SELECT FB ASSIGN TO FICB9 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC9.
           SELECT FX ASSIGN TO FICD9.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF09'.
           OPEN OUTPUT FA.
           MOVE 'bc' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 1000 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 7 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aZ' TO CA-A.
           MOVE 606 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -365.4 TO CD-A.
           MOVE 26 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '*c' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 91 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE 336 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'cA' TO CA-A.
           MOVE 596 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'xY' TO CA-A.
           MOVE 908 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 499.5 TO CD-A.
           MOVE 88 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '-a' TO CA-A.
           MOVE -999 TO CB-A.
           MOVE -8789 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'AA' TO CA-A.
           MOVE 710 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE -793.8 TO CD-A.
           MOVE 45 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'xB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 30 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'AY' TO CA-A.
           MOVE 372 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 98 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '8a' TO CA-A.
           MOVE 900 TO CB-A.
           MOVE -2582 TO CC-A.
           MOVE -0.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'ZC' TO CA-A.
           MOVE 14 TO CB-A.
           MOVE 8815 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CA-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0105 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0105 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0106 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0106 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0107 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0107 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0108 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0108 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0109 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0109 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0110 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0110 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0111 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0111 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0112 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0112 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0113 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0113 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0114 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0114 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0115 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0115 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0116 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0116 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0117 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0117 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF09'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF09,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF09(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA9 DD DSN=&&FICA9,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB9 DD DSN=&&FICB9,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC9 DD DSN=&&FICC9,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD9 DD DSN=&&FICD9,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF10 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF10,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF10.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA10.
           SELECT FB ASSIGN TO FICB10 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC10.
           SELECT FX ASSIGN TO FICD10.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF10'.
           OPEN OUTPUT FA.
           MOVE '1b' TO CA-A.
           MOVE -73 TO CB-A.
           MOVE -2465 TO CC-A.
           MOVE -0.7 TO CD-A.
           MOVE 32 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '1B' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9947 TO CC-A.
           MOVE 171.3 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'aC' TO CA-A.
           MOVE -911 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE -307 TO CB-A.
           MOVE -1290 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'BX' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 495 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'AZ' TO CA-A.
           MOVE 340 TO CB-A.
           MOVE 2505 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'yY' TO CA-A.
           MOVE 148 TO CB-A.
           MOVE 7 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '*Z' TO CA-A.
           MOVE -5 TO CB-A.
           MOVE -2198 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'YZ' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -7736 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '0C' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -407.6 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'cB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'XZ' TO CA-A.
           MOVE -571 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -789.6 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CB-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0118 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0118 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0119 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0119 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0120 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0120 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0121 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0121 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0122 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0122 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0123 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0123 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0124 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0124 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0125 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0125 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0126 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0126 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0127 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0127 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0128 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0128 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0129 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0129 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0130 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0130 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF10'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF10,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF10(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA10 DD DSN=&&FICA10,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB10 DD DSN=&&FICB10,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC10 DD DSN=&&FICC10,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD10 DD DSN=&&FICD10,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF12 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF12,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF12.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA12.
           SELECT FB ASSIGN TO FICB12 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC12.
           SELECT FX ASSIGN TO FICD12.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF12'.
           OPEN OUTPUT FA.
           MOVE 'bC' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 2.0 TO CD-A.
           MOVE 39 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '-Z' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE -7937 TO CC-A.
           MOVE -753.6 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'aB' TO CA-A.
           MOVE 339 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE 610 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -2.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'yY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 9474 TO CC-A.
           MOVE 157.7 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'CB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 6362 TO CC-A.
           MOVE 7.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'YC' TO CA-A.
           MOVE -505 TO CB-A.
           MOVE 5265 TO CC-A.
           MOVE 100.0 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'YA' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -2053 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'XX' TO CA-A.
           MOVE 48 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'yC' TO CA-A.
           MOVE 987 TO CB-A.
           MOVE 2874 TO CC-A.
           MOVE 669.1 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'zY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -999.9 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'zB' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 4 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 84 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CB-S ON ASCENDING KEY CC-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0144 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0144 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0145 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0145 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0146 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0146 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0147 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0147 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0148 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0148 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0149 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0149 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0150 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0150 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0151 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0151 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0152 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0152 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0153 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0153 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0154 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0154 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0155 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0155 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0156 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0156 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF12'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF12,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF12(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA12 DD DSN=&&FICA12,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB12 DD DSN=&&FICB12,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC12 DD DSN=&&FICC12,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD12 DD DSN=&&FICD12,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF13 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF13,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF13.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA13.
           SELECT FB ASSIGN TO FICB13 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC13.
           SELECT FX ASSIGN TO FICD13.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF13'.
           OPEN OUTPUT FA.
           MOVE 'xB' TO CA-A.
           MOVE -797 TO CB-A.
           MOVE -3 TO CC-A.
           MOVE 90.2 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'zB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 9762 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'Bb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'bB' TO CA-A.
           MOVE 264 TO CB-A.
           MOVE -9841 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE -302 TO CB-A.
           MOVE 3413 TO CC-A.
           MOVE -129.7 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Ab' TO CA-A.
           MOVE 266 TO CB-A.
           MOVE 1376 TO CC-A.
           MOVE -622.6 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'Ab' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 998.5 TO CD-A.
           MOVE 17 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'zZ' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -8244 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 48 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE '*a' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 4766 TO CC-A.
           MOVE 208.6 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '9A' TO CA-A.
           MOVE 410 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 2.5 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'CB' TO CA-A.
           MOVE 4 TO CB-A.
           MOVE -1716 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 35 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '*B' TO CA-A.
           MOVE 265 TO CB-A.
           MOVE -7077 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 52 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CA-S ON DESCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0157 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0157 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0158 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0158 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0159 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0159 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0160 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0160 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0161 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0161 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0162 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0162 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0163 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0163 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0164 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0164 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0165 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0165 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0166 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0166 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0167 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0167 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0168 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0168 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0169 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0169 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF13'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF13,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF13(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA13 DD DSN=&&FICA13,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB13 DD DSN=&&FICB13,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC13 DD DSN=&&FICC13,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD13 DD DSN=&&FICD13,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF15 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF15,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF15.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA15.
           SELECT FB ASSIGN TO FICB15 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC15.
           SELECT FX ASSIGN TO FICD15.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF15'.
           OPEN OUTPUT FA.
           MOVE 'ab' TO CA-A.
           MOVE 709 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 94 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '9B' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 175.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '9B' TO CA-A.
           MOVE -61 TO CB-A.
           MOVE -5496 TO CC-A.
           MOVE 785.4 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '0C' TO CA-A.
           MOVE -340 TO CB-A.
           MOVE -5145 TO CC-A.
           MOVE -3.4 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'yX' TO CA-A.
           MOVE -846 TO CB-A.
           MOVE 8596 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 91 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE '9a' TO CA-A.
           MOVE 107 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -537.1 TO CD-A.
           MOVE 5 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'BA' TO CA-A.
           MOVE 478 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'XA' TO CA-A.
           MOVE 3 TO CB-A.
           MOVE -3352 TO CC-A.
           MOVE -212.3 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'YC' TO CA-A.
           MOVE 621 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 110.2 TO CD-A.
           MOVE 4 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '9C' TO CA-A.
           MOVE -9 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 787.6 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '0a' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 2.7 TO CD-A.
           MOVE 5 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'AB' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 26 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CE-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0183 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0183 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0184 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0184 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0185 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0185 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0186 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0186 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0187 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0187 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0188 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0188 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0189 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0189 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0190 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0190 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0191 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0191 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0192 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0192 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0193 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0193 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0194 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0194 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0195 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0195 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF15'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF15,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF15(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA15 DD DSN=&&FICA15,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB15 DD DSN=&&FICB15,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC15 DD DSN=&&FICC15,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD15 DD DSN=&&FICD15,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF16 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF16,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF16.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA16.
           SELECT FB ASSIGN TO FICB16 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC16.
           SELECT FX ASSIGN TO FICD16.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF16'.
           OPEN OUTPUT FA.
           MOVE '9Z' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 7414 TO CC-A.
           MOVE 748.1 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'bC' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -7942 TO CC-A.
           MOVE 128.0 TO CD-A.
           MOVE 7 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'aY' TO CA-A.
           MOVE -757 TO CB-A.
           MOVE -2752 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '*a' TO CA-A.
           MOVE 8 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.9 TO CD-A.
           MOVE 50 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '8B' TO CA-A.
           MOVE -865 TO CB-A.
           MOVE 4047 TO CC-A.
           MOVE 72.4 TO CD-A.
           MOVE 9 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Aa' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 67 TO CC-A.
           MOVE -934.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '*Y' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -0.2 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'yZ' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE '*B' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'zY' TO CA-A.
           MOVE 88 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 694.7 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '0Y' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '*Y' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.6 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CE-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0196 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0196 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0197 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0197 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0198 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0198 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0199 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0199 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0200 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0200 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0201 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0201 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0202 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0202 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0203 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0203 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0204 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0204 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0205 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0205 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0206 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0206 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0207 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0207 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0208 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0208 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF16'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF16,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF16(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA16 DD DSN=&&FICA16,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB16 DD DSN=&&FICB16,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC16 DD DSN=&&FICC16,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD16 DD DSN=&&FICD16,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF18 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF18,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF18.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA18.
           SELECT FB ASSIGN TO FICB18 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC18.
           SELECT FX ASSIGN TO FICD18.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF18'.
           OPEN OUTPUT FA.
           MOVE '8a' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 130 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '-b' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 5.8 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'cc' TO CA-A.
           MOVE -231 TO CB-A.
           MOVE 6389 TO CC-A.
           MOVE -820.8 TO CD-A.
           MOVE 28 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1Z' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -3 TO CC-A.
           MOVE 2.0 TO CD-A.
           MOVE 82 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'yc' TO CA-A.
           MOVE -100 TO CB-A.
           MOVE -8 TO CC-A.
           MOVE -811.8 TO CD-A.
           MOVE 54 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '*a' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 8 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'xb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -1605 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 16 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'AX' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 343.5 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'cC' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -439.2 TO CD-A.
           MOVE 67 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '1C' TO CA-A.
           MOVE 994 TO CB-A.
           MOVE 6087 TO CC-A.
           MOVE 737.3 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'yX' TO CA-A.
           MOVE -475 TO CB-A.
           MOVE 6091 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0222 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0222 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0223 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0223 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0224 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0224 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0225 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0225 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0226 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0226 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0227 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0227 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0228 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0228 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0229 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0229 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0230 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0230 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0231 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0231 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0232 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0232 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0233 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0233 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0234 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0234 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF18'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF18,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF18(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA18 DD DSN=&&FICA18,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB18 DD DSN=&&FICB18,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC18 DD DSN=&&FICC18,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD18 DD DSN=&&FICD18,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF02 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF02,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF02.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA2.
           SELECT FB ASSIGN TO FICB2 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC2.
           SELECT FX ASSIGN TO FICD2.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF02'.
           OPEN OUTPUT FA.
           MOVE 'cB' TO CA-A.
           MOVE -725 TO CB-A.
           MOVE 9 TO CC-A.
           MOVE -626.8 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aY' TO CA-A.
           MOVE -365 TO CB-A.
           MOVE 5135 TO CC-A.
           MOVE 814.9 TO CD-A.
           MOVE 34 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'ZC' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -4009 TO CC-A.
           MOVE 864.6 TO CD-A.
           MOVE 25 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '-c' TO CA-A.
           MOVE -859 TO CB-A.
           MOVE -5 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'bb' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -1999 TO CC-A.
           MOVE 602.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Yb' TO CA-A.
           MOVE 549 TO CB-A.
           MOVE 4057 TO CC-A.
           MOVE 0.8 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'bc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -943 TO CC-A.
           MOVE 1.4 TO CD-A.
           MOVE 30 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'AA' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -68.5 TO CD-A.
           MOVE 20 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE '-Z' TO CA-A.
           MOVE 452 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE -904.3 TO CD-A.
           MOVE 47 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'BC' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1940 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 39 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'Ca' TO CA-A.
           MOVE 605 TO CB-A.
           MOVE -9464 TO CC-A.
           MOVE 484.1 TO CD-A.
           MOVE 88 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'aY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE 76.0 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CB-M ON ASCENDING KEY CE-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0014 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0014 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0015 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0015 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0016 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0016 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0017 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0017 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0018 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0018 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0019 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0019 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0020 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0020 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0021 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0021 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0022 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0022 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0023 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0023 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0024 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0024 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0025 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0025 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0026 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0026 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF02'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF02,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF02(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA2 DD DSN=&&FICA2,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB2 DD DSN=&&FICB2,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC2 DD DSN=&&FICC2,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD2 DD DSN=&&FICD2,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF05 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF05,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF05.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA5.
           SELECT FB ASSIGN TO FICB5 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC5.
           SELECT FX ASSIGN TO FICD5.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF05'.
           OPEN OUTPUT FA.
           MOVE '0Z' TO CA-A.
           MOVE -910 TO CB-A.
           MOVE 2306 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aa' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'bc' TO CA-A.
           MOVE 938 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 45.1 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1C' TO CA-A.
           MOVE 215 TO CB-A.
           MOVE -61 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'Zc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9582 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 42 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'cc' TO CA-A.
           MOVE 963 TO CB-A.
           MOVE -601 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'Yb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 7 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '8Y' TO CA-A.
           MOVE -106 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -866.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'ZZ' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 28 TO CC-A.
           MOVE 295.5 TO CD-A.
           MOVE 42 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'Zc' TO CA-A.
           MOVE 580 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -283.8 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'ZZ' TO CA-A.
           MOVE 548 TO CB-A.
           MOVE -1218 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 74 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '-c' TO CA-A.
           MOVE 811 TO CB-A.
           MOVE -63 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CC-M ON ASCENDING KEY CD-M ON
               DESCENDING KEY CE-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0053 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0053 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0054 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0054 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0055 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0055 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0056 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0056 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0057 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0057 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0058 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0058 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0059 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0059 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0060 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0060 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0061 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0061 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0062 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0062 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0063 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0063 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0064 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0064 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0065 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0065 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF05'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF05,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF05(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA5 DD DSN=&&FICA5,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB5 DD DSN=&&FICB5,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC5 DD DSN=&&FICC5,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD5 DD DSN=&&FICD5,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF08 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF08,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF08.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA8.
           SELECT FB ASSIGN TO FICB8 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC8.
           SELECT FX ASSIGN TO FICD8.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF08'.
           OPEN OUTPUT FA.
           MOVE '8B' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 7123 TO CC-A.
           MOVE -206.7 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '-Y' TO CA-A.
           MOVE 728 TO CB-A.
           MOVE 4542 TO CC-A.
           MOVE 244.2 TO CD-A.
           MOVE 56 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'YA' TO CA-A.
           MOVE 276 TO CB-A.
           MOVE 5925 TO CC-A.
           MOVE -0.5 TO CD-A.
           MOVE 65 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'yC' TO CA-A.
           MOVE -231 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'yA' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -756.8 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE '-X' TO CA-A.
           MOVE 130 TO CB-A.
           MOVE 3785 TO CC-A.
           MOVE -145.0 TO CD-A.
           MOVE 25 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CC-S ON
               ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'YY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -8 TO CC-A.
           MOVE -0.3 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '-b' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 5294 TO CC-A.
           MOVE 725.2 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'Bc' TO CA-A.
           MOVE 787 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'bB' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -2479 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 84 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'bc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -8391 TO CC-A.
           MOVE 747.5 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'cB' TO CA-A.
           MOVE 3 TO CB-A.
           MOVE -140 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CC-S ON
               ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CB-M ON ASCENDING KEY CC-M ON
               ASCENDING KEY CD-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0092 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0092 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0093 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0093 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0094 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0094 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0095 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0095 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0096 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0096 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0097 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0097 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0098 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0098 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0099 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0099 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0100 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0100 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0101 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0101 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0102 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0102 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0103 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0103 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0104 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0104 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF08'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF08,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF08(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA8 DD DSN=&&FICA8,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB8 DD DSN=&&FICB8,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC8 DD DSN=&&FICC8,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD8 DD DSN=&&FICD8,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF11 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF11,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF11.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA11.
           SELECT FB ASSIGN TO FICB11 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC11.
           SELECT FX ASSIGN TO FICD11.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF11'.
           OPEN OUTPUT FA.
           MOVE 'XB' TO CA-A.
           MOVE -4 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 158.8 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '1Z' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 70 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'YY' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '-B' TO CA-A.
           MOVE 565 TO CB-A.
           MOVE 7162 TO CC-A.
           MOVE -961.4 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '0b' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 8138 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 62 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'CX' TO CA-A.
           MOVE 834 TO CB-A.
           MOVE 4145 TO CC-A.
           MOVE 265.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON DESCENDING KEY CE-S ON
               DESCENDING KEY CB-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'aZ' TO CA-A.
           MOVE 380 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -177.1 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '8C' TO CA-A.
           MOVE -606 TO CB-A.
           MOVE 92 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'Bb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 821.4 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'ZZ' TO CA-A.
           MOVE 932 TO CB-A.
           MOVE -63 TO CC-A.
           MOVE 962.3 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'YZ' TO CA-A.
           MOVE -124 TO CB-A.
           MOVE -8065 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 92 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '*A' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9979 TO CC-A.
           MOVE 415.3 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON DESCENDING KEY CE-S ON
               DESCENDING KEY CB-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CC-M ON DESCENDING KEY CE-M ON
               DESCENDING KEY CB-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0131 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0131 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0132 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0132 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0133 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0133 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0134 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0134 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0135 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0135 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0136 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0136 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0137 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0137 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0138 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0138 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0139 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0139 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0140 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0140 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0141 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0141 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0142 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0142 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0143 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0143 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF11'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF11,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF11(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA11 DD DSN=&&FICA11,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB11 DD DSN=&&FICB11,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC11 DD DSN=&&FICC11,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD11 DD DSN=&&FICD11,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF14 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF14,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF14.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA14.
           SELECT FB ASSIGN TO FICB14 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC14.
           SELECT FX ASSIGN TO FICD14.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF14'.
           OPEN OUTPUT FA.
           MOVE 'bb' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 64 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'BA' TO CA-A.
           MOVE 100 TO CB-A.
           MOVE -8688 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 46 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '1a' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 2816 TO CC-A.
           MOVE -368.1 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'Yb' TO CA-A.
           MOVE 9 TO CB-A.
           MOVE 4545 TO CC-A.
           MOVE 2.2 TO CD-A.
           MOVE 15 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'xZ' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 564.3 TO CD-A.
           MOVE 81 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -6606 TO CC-A.
           MOVE -727.6 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CD-S ON DESCENDING KEY CA-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'XY' TO CA-A.
           MOVE 9 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 151.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'ZB' TO CA-A.
           MOVE 963 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -659.1 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'Cc' TO CA-A.
           MOVE -100 TO CB-A.
           MOVE 5538 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'cX' TO CA-A.
           MOVE -988 TO CB-A.
           MOVE -7 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 91 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'cc' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 592 TO CC-A.
           MOVE 243.7 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '0c' TO CA-A.
           MOVE -821 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -80.5 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CD-S ON DESCENDING KEY CA-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON DESCENDING KEY CD-M ON DESCENDING KEY CA-M ON
               DESCENDING KEY CE-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0170 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0170 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0171 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0171 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0172 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0172 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0173 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0173 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0174 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0174 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0175 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0175 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0176 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0176 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0177 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0177 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0178 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0178 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0179 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0179 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0180 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0180 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0181 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0181 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0182 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0182 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF14'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF14,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF14(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA14 DD DSN=&&FICA14,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB14 DD DSN=&&FICB14,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC14 DD DSN=&&FICC14,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD14 DD DSN=&&FICD14,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KSRF17 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OSRF17,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF17.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA17.
           SELECT FB ASSIGN TO FICB17 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC17.
           SELECT FX ASSIGN TO FICD17.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF17'.
           OPEN OUTPUT FA.
           MOVE '9c' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -87.6 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aB' TO CA-A.
           MOVE 77 TO CB-A.
           MOVE -6156 TO CC-A.
           MOVE -0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '-C' TO CA-A.
           MOVE -8 TO CB-A.
           MOVE -1000 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1b' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE 69 TO CC-A.
           MOVE 610.9 TO CD-A.
           MOVE 9 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '*b' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -4547 TO CC-A.
           MOVE 270.7 TO CD-A.
           MOVE 87 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Cb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 72.2 TO CD-A.
           MOVE 49 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'xZ' TO CA-A.
           MOVE 3 TO CB-A.
           MOVE -5 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'Aa' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 74 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'aX' TO CA-A.
           MOVE -6 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -491.1 TO CD-A.
           MOVE 65 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '0a' TO CA-A.
           MOVE -55 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 29 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'zZ' TO CA-A.
           MOVE 187 TO CB-A.
           MOVE -99 TO CC-A.
           MOVE -483.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CD-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0209 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0209 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0210 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0210 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0211 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0211 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0212 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0212 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0213 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0213 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0214 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0214 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0215 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0215 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0216 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0216 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0217 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0217 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0218 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0218 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0219 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0219 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0220 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0220 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0221 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0221 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF17'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
/*
//LKED.SYSLIN DD DSN=&&OSRF17,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GSRF17(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//GO.FICA17 DD DSN=&&FICA17,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICB17 DD DSN=&&FICB17,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICC17 DD DSN=&&FICC17,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.FICD17 DD DSN=&&FICD17,DISP=(NEW,DELETE),UNIT=SYSDA,
//            SPACE=(TRK,(1,1)),DCB=(RECFM=FB,LRECL=14,BLKSIZE=0)
//GO.SORTWK01 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK02 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//GO.SORTWK03 DD UNIT=SYSDA,SPACE=(TRK,(5,5))
//KCAL01 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OCAL01,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL01.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PA PIC S9(3)V9(2) COMP-3.
       01 PB PIC S9(4) COMP.
       01 PO PIC X.
       01 PR PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       01 PT PIC X(8).
       01 TG.
           05 TN PIC S9(3) COMP-3 OCCURS 3.
           05 TS PIC S9(4) COMP.
           05 TM PIC X(3).
       01 ZA PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 ZB PIC S9(4) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCAL01'.
           MOVE 0 TO PB.
           MOVE -674 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0001 ' ZB.
           MOVE 824 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0002 ' ZB.
           MOVE -914 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0003 ' ZB.
           MOVE 'nSxJ;8.u' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0004 <' PT '>'.
           MOVE 0.69 TO PA.
           MOVE 9758 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0005 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 197 TO TN(1).
           MOVE 741 TO TN(2).
           MOVE 392 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0006 ' ZB ' ' TM.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0007 ' ZB.
           MOVE -616.96 TO PA.
           MOVE 8771 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0008 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'wNDX9hEM' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0009 <' PT '>'.
           MOVE 3.29 TO PA.
           MOVE 86 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0010 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -711 TO TN(1).
           MOVE -999 TO TN(2).
           MOVE 706 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0011 ' ZB ' ' TM.
           MOVE -819 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0012 ' ZB.
           MOVE -0.98 TO PA.
           MOVE 1000 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0013 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -854.78 TO PA.
           MOVE 23 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0014 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 957 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0015 ' ZB.
           MOVE 'axn8Ez.k' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0016 <' PT '>'.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0017 ' ZB.
           MOVE 0.09 TO PA.
           MOVE 1000 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0018 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE ':cOVhB&c' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0019 <' PT '>'.
           MOVE '>31Ff32b' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0020 <' PT '>'.
           MOVE -334.32 TO PA.
           MOVE 3259 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0021 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -8.14 TO PA.
           MOVE -5447 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0022 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'w3tL+/XM' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0023 <' PT '>'.
           MOVE 2713 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0024 ' ZB.
           MOVE 614 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0025 ' ZB.
           MOVE -18.47 TO PA.
           MOVE 0 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0026 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0027 ' ZB.
           MOVE -512 TO TN(1).
           MOVE 120 TO TN(2).
           MOVE -998 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0028 ' ZB ' ' TM.
           MOVE 999.99 TO PA.
           MOVE 5 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0029 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -120.44 TO PA.
           MOVE -7763 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0030 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 430.13 TO PA.
           MOVE 2127 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0031 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 3806 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0032 ' ZB.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0033 ' ZB.
           MOVE -958 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0034 ' ZB.
           MOVE 100 TO TN(1).
           MOVE 894 TO TN(2).
           MOVE 2 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0035 ' ZB ' ' TM.
           MOVE 8.94 TO PA.
           MOVE 0 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0036 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 2667 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0037 ' ZB.
           MOVE 54.11 TO PA.
           MOVE -3630 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0038 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 1732 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0039 ' ZB.
           MOVE 154.32 TO PA.
           MOVE 3461 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0040 ' ZA ' ' ZB ' ' PO ' ' PR.
           DISPLAY '*END KCAL01'
           STOP RUN.
       END PROGRAM KCAL01.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 A PIC S9(3)V9(2) COMP-3.
       01 B PIC S9(4) COMP.
       01 O PIC X.
       01 R PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION USING A B O R.
       MAIN.
           EVALUATE O
           WHEN '+' COMPUTE R = A + B
           WHEN '-' COMPUTE R = A - B
           WHEN OTHER COMPUTE R = A * B
           END-EVALUATE.
           MOVE 1 TO A.
           MOVE 2 TO B.
           GOBACK.
       END PROGRAM SPCAL1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR1.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC S9(4) COMP VALUE 10.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 3 TO N.
           MOVE N TO B.
           EXIT PROGRAM.
       END PROGRAM SPGAR1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP1.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC S9(4) COMP VALUE 0.
       LINKAGE SECTION.
       01 G.
           05 N PIC S9(3) COMP-3 OCCURS 3.
           05 S PIC S9(4) COMP.
           05 M PIC X(3).
       PROCEDURE DIVISION USING G.
       MAIN.
           MOVE 0 TO S.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
           ADD N(I) TO S
           END-PERFORM.
           IF S < 0 MOVE 'NEG' TO M ELSE MOVE 'POS' TO M END-IF.
           GOBACK.
       END PROGRAM SPGRP1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL1' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD1.
/*
//LKED.SYSLIN DD DSN=&&OCAL01,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GCAL01(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KCAL02 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OCAL02,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL02.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PA PIC S9(3)V9(2) COMP-3.
       01 PB PIC S9(4) COMP.
       01 PO PIC X.
       01 PR PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       01 PT PIC X(8).
       01 TG.
           05 TN PIC S9(3) COMP-3 OCCURS 3.
           05 TS PIC S9(4) COMP.
           05 TM PIC X(3).
       01 ZA PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 ZB PIC S9(4) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCAL02'.
           MOVE 0 TO PB.
           MOVE -12 TO TN(1).
           MOVE 999 TO TN(2).
           MOVE 400 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0041 ' ZB ' ' TM.
           MOVE 1807 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0042 ' ZB.
           MOVE -995 TO TN(1).
           MOVE 0 TO TN(2).
           MOVE -2 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0043 ' ZB ' ' TM.
           MOVE 'liTOQUqA' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0044 <' PT '>'.
           MOVE -77.28 TO PA.
           MOVE 9808 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0045 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0046 ' ZB.
           MOVE 148 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0047 ' ZB.
           MOVE 1420 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0048 ' ZB.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0049 ' ZB.
           MOVE '6VtJu;TF' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0050 <' PT '>'.
           MOVE -803.24 TO PA.
           MOVE -8415 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0051 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 4 TO PB.
           CALL 'SPCHN2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0052 ' ZB.
           MOVE -973.51 TO PA.
           MOVE 6598 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0053 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -891.27 TO PA.
           MOVE 1 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0054 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -562.73 TO PA.
           MOVE 5892 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0055 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 1267 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0056 ' ZB.
           MOVE 945.49 TO PA.
           MOVE 5009 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0057 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -3.41 TO PA.
           MOVE 9 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0058 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'L-JTx&d7' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0059 <' PT '>'.
           MOVE 323.86 TO PA.
           MOVE 0 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0060 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 743 TO TN(1).
           MOVE -196 TO TN(2).
           MOVE -56 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0061 ' ZB ' ' TM.
           MOVE -14 TO TN(1).
           MOVE -597 TO TN(2).
           MOVE 449 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0062 ' ZB ' ' TM.
           MOVE 752.14 TO PA.
           MOVE -2 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0063 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 497.16 TO PA.
           MOVE 1206 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0064 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 100 TO TN(1).
           MOVE 632 TO TN(2).
           MOVE -999 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0065 ' ZB ' ' TM.
           MOVE 'C<PvkGZF' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0066 <' PT '>'.
           MOVE -372 TO TN(1).
           MOVE 65 TO TN(2).
           MOVE 0 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0067 ' ZB ' ' TM.
           MOVE 648 TO PB.
           CALL 'SPCHN2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0068 ' ZB.
           MOVE 1910 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0069 ' ZB.
           MOVE -999.99 TO PA.
           MOVE 9999 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0070 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0071 ' ZB.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0072 ' ZB.
           MOVE 3440 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0073 ' ZB.
           MOVE 133.20 TO PA.
           MOVE 7877 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0074 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 0.04 TO PA.
           MOVE 1014 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0075 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0076 ' ZB.
           MOVE 3252 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0077 ' ZB.
           MOVE 'J-EZ5xfJ' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0078 <' PT '>'.
           MOVE -999 TO PB.
           CALL 'SPCHN2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0079 ' ZB.
           MOVE 0.19 TO PA.
           MOVE 58 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0080 ' ZA ' ' ZB ' ' PO ' ' PR.
           DISPLAY '*END KCAL02'
           STOP RUN.
       END PROGRAM KCAL02.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 A PIC S9(3)V9(2) COMP-3.
       01 B PIC S9(4) COMP.
       01 O PIC X.
       01 R PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION USING A B O R.
       MAIN.
           EVALUATE O
           WHEN '+' COMPUTE R = A + B
           WHEN '-' COMPUTE R = A - B
           WHEN OTHER COMPUTE R = A * B
           END-EVALUATE.
           MOVE 1 TO A.
           MOVE 2 TO B.
           GOBACK.
       END PROGRAM SPCAL2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR2.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC S9(4) COMP VALUE 10.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 3 TO N.
           MOVE N TO B.
           EXIT PROGRAM.
       END PROGRAM SPGAR2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP2.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC S9(4) COMP VALUE 0.
       LINKAGE SECTION.
       01 G.
           05 N PIC S9(3) COMP-3 OCCURS 3.
           05 S PIC S9(4) COMP.
           05 M PIC X(3).
       PROCEDURE DIVISION USING G.
       MAIN.
           MOVE 0 TO S.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
           ADD N(I) TO S
           END-PERFORM.
           IF S < 0 MOVE 'NEG' TO M ELSE MOVE 'POS' TO M END-IF.
           GOBACK.
       END PROGRAM SPGRP2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL2' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD2.
/*
//LKED.SYSLIN DD DSN=&&OCAL02,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GCAL02(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KCAL03 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OCAL03,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL03.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PA PIC S9(3)V9(2) COMP-3.
       01 PB PIC S9(4) COMP.
       01 PO PIC X.
       01 PR PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       01 PT PIC X(8).
       01 TG.
           05 TN PIC S9(3) COMP-3 OCCURS 3.
           05 TS PIC S9(4) COMP.
           05 TM PIC X(3).
       01 ZA PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 ZB PIC S9(4) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCAL03'.
           MOVE 0 TO PB.
           MOVE 880 TO PB.
           CALL 'SPCOD3' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0081 ' ZB.
           MOVE -0.80 TO PA.
           MOVE 4280 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0082 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0083 ' ZB.
           MOVE -999 TO TN(1).
           MOVE 109 TO TN(2).
           MOVE 988 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0084 ' ZB ' ' TM.
           MOVE 810.79 TO PA.
           MOVE -9176 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0085 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0086 ' ZB.
           MOVE 435.29 TO PA.
           MOVE -2 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0087 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -1.30 TO PA.
           MOVE -236 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0088 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 100 TO PB.
           CALL 'SPCHN3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0089 ' ZB.
           MOVE 'AdRNm(:b' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0090 <' PT '>'.
           MOVE -6.64 TO PA.
           MOVE 3203 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0091 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 1021 TO PB.
           CALL 'SPCOD3' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0092 ' ZB.
           MOVE 'dr(M1YwP' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0093 <' PT '>'.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0094 ' ZB.
           MOVE -183.17 TO PA.
           MOVE 6907 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0095 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -999 TO PB.
           CALL 'SPCHN3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0096 ' ZB.
           MOVE 467 TO TN(1).
           MOVE 173 TO TN(2).
           MOVE -999 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0097 ' ZB ' ' TM.
           MOVE 544.34 TO PA.
           MOVE 9065 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0098 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -0.58 TO PA.
           MOVE -9270 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0099 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'VD7OjXg%' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0100 <' PT '>'.
           MOVE 'Sr>GRnx/' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0101 <' PT '>'.
           MOVE 610.01 TO PA.
           MOVE 3544 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0102 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 566 TO TN(1).
           MOVE 245 TO TN(2).
           MOVE 274 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0103 ' ZB ' ' TM.
           MOVE -813.44 TO PA.
           MOVE 5280 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0104 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 782.86 TO PA.
           MOVE 0 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0105 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0106 ' ZB.
           MOVE -194.34 TO PA.
           MOVE 9999 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0107 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'H8U=Vpq*' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0108 <' PT '>'.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0109 ' ZB.
           MOVE 'SNVY(AP_' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0110 <' PT '>'.
           MOVE 449.91 TO PA.
           MOVE 3703 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0111 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 811.50 TO PA.
           MOVE -4 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0112 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -945.85 TO PA.
           MOVE 9647 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0113 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'os7.& *f' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0114 <' PT '>'.
           MOVE 'QRQgIs5,' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0115 <' PT '>'.
           MOVE 467.23 TO PA.
           MOVE -5521 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0116 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 723 TO TN(1).
           MOVE 0 TO TN(2).
           MOVE 579 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0117 ' ZB ' ' TM.
           MOVE 2359 TO PB.
           CALL 'SPCOD3' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0118 ' ZB.
           MOVE -888.91 TO PA.
           MOVE -3 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0119 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'Z=72VfF=' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0120 <' PT '>'.
           DISPLAY '*END KCAL03'
           STOP RUN.
       END PROGRAM KCAL03.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 A PIC S9(3)V9(2) COMP-3.
       01 B PIC S9(4) COMP.
       01 O PIC X.
       01 R PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION USING A B O R.
       MAIN.
           EVALUATE O
           WHEN '+' COMPUTE R = A + B
           WHEN '-' COMPUTE R = A - B
           WHEN OTHER COMPUTE R = A * B
           END-EVALUATE.
           MOVE 1 TO A.
           MOVE 2 TO B.
           GOBACK.
       END PROGRAM SPCAL3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR3.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC S9(4) COMP VALUE 10.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 3 TO N.
           MOVE N TO B.
           EXIT PROGRAM.
       END PROGRAM SPGAR3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP3.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC S9(4) COMP VALUE 0.
       LINKAGE SECTION.
       01 G.
           05 N PIC S9(3) COMP-3 OCCURS 3.
           05 S PIC S9(4) COMP.
           05 M PIC X(3).
       PROCEDURE DIVISION USING G.
       MAIN.
           MOVE 0 TO S.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
           ADD N(I) TO S
           END-PERFORM.
           IF S < 0 MOVE 'NEG' TO M ELSE MOVE 'POS' TO M END-IF.
           GOBACK.
       END PROGRAM SPGRP3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL3' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD3.
/*
//LKED.SYSLIN DD DSN=&&OCAL03,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GCAL03(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//KCAL04 EXEC IGYWCLG,
//  PARM.COBOL='ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD),OUTDD(KITOUT)',
//  COND.COBOL=EVEN,
//  COND.LKED=((8,LT,COBOL),EVEN),
//  COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)
//COBOL.SYSLIN DD DSN=&&OCAL04,DISP=(NEW,PASS),UNIT=SYSDA,
//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)
//COBOL.SYSIN DD *
       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL04.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PA PIC S9(3)V9(2) COMP-3.
       01 PB PIC S9(4) COMP.
       01 PO PIC X.
       01 PR PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       01 PT PIC X(8).
       01 TG.
           05 TN PIC S9(3) COMP-3 OCCURS 3.
           05 TS PIC S9(4) COMP.
           05 TM PIC X(3).
       01 ZA PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 ZB PIC S9(4) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCAL04'.
           MOVE 0 TO PB.
           CALL 'SPLOC4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0121 ' ZB.
           CALL 'SPLOC4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0122 ' ZB.
           CALL 'SPLOC4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0123 ' ZB.
           CALL 'SPGAR4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0124 ' ZB.
           CALL 'SPGAR4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0125 ' ZB.
           CALL 'SPGAR4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0126 ' ZB.
           CALL 'SPLOC4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0127 ' ZB.
           CALL 'SPLOC4' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0128 ' ZB.
           DISPLAY '*END KCAL04'
           STOP RUN.
       END PROGRAM KCAL04.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL4.
       DATA DIVISION.
       LINKAGE SECTION.
       01 A PIC S9(3)V9(2) COMP-3.
       01 B PIC S9(4) COMP.
       01 O PIC X.
       01 R PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION USING A B O R.
       MAIN.
           EVALUATE O
           WHEN '+' COMPUTE R = A + B
           WHEN '-' COMPUTE R = A - B
           WHEN OTHER COMPUTE R = A * B
           END-EVALUATE.
           MOVE 1 TO A.
           MOVE 2 TO B.
           GOBACK.
       END PROGRAM SPCAL4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR4.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC S9(4) COMP VALUE 10.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 3 TO N.
           MOVE N TO B.
           EXIT PROGRAM.
       END PROGRAM SPGAR4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPLOC4.
       DATA DIVISION.
       LOCAL-STORAGE SECTION.
       01 N PIC S9(4) COMP VALUE 10.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 3 TO N.
           MOVE N TO B.
           GOBACK.
       END PROGRAM SPLOC4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP4.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC S9(4) COMP VALUE 0.
       LINKAGE SECTION.
       01 G.
           05 N PIC S9(3) COMP-3 OCCURS 3.
           05 S PIC S9(4) COMP.
           05 M PIC X(3).
       PROCEDURE DIVISION USING G.
       MAIN.
           MOVE 0 TO S.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
           ADD N(I) TO S
           END-PERFORM.
           IF S < 0 MOVE 'NEG' TO M ELSE MOVE 'POS' TO M END-IF.
           GOBACK.
       END PROGRAM SPGRP4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT4.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN4.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL4' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL4.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL4.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD4.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD4.
/*
//LKED.SYSLIN DD DSN=&&OCAL04,DISP=(OLD,DELETE)
//LKED.SYSLMOD DD DSN=&&GCAL04(GO)
//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT=SYSDA,
//            SPACE=(TRK,(30,30)),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)
//
