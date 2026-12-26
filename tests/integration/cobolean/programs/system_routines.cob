       IDENTIFICATION DIVISION.
       PROGRAM-ID. ROUTINES.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 P1 PIC X(12) VALUE 'f1.txt'.
       01 P2 PIC X(20) VALUE 'f2.txt'.
       01 PZ PIC X(20) VALUE Z'f3.txt'.
       01 PG. 02 G1 PIC X(3) VALUE 'f4.'.
           02 G2 PIC X(9) VALUE 'txt   abc'.
       01 QN PIC X(20) VALUE '"f5.txt"'.
       01 LS PIC X(20) VALUE ' f6.txt'.
       01 RC PIC S9(9) COMP-5.
       01 R1 PIC 9.
       01 R2 PIC 99.
       01 R3 PIC S9(4) COMP.
       01 BL PIC X(5).
       PROCEDURE DIVISION.
           CALL 'SYSTEM' USING 'rm -rf d1 *.txt'.
           CALL 'SYSTEM' USING 'echo un > f1.txt; echo x > "a b"'.
           MOVE 7 TO RC.
           CALL 'CBL_RENAME_FILE' USING P1 P2
               RETURNING RC.
           DISPLAY 'REN ' RC ' ' RETURN-CODE.
           CALL 'CBL_RENAME_FILE' USING P1 P2.
           DISPLAY 'REN-ABS ' RETURN-CODE.
           MOVE 0 TO RETURN-CODE.
           CALL 'CBL_RENAME_FILE' USING P1 P2 RETURNING R1.
           DISPLAY 'R1 ' R1.
           CALL 'CBL_RENAME_FILE' USING P1 P2 RETURNING R2.
           DISPLAY 'R2 ' R2.
           CALL 'CBL_RENAME_FILE' USING P1 P2 RETURNING R3.
           DISPLAY 'R3 ' R3 ' ' RETURN-CODE.
           CALL 'CBL_COPY_FILE' USING P2 PZ
               RETURNING RC.
           DISPLAY 'COPY ' RC.
           CALL 'CBL_COPY_FILE' USING P2 PG
               RETURNING RC.
           DISPLAY 'COPYG ' RC.
           CALL 'CBL_COPY_FILE' USING P2 'f7.txt'
               RETURNING RC.
           DISPLAY 'COPYLIT ' RC.
           CALL 'CBL_COPY_FILE' USING P2 'no/f7.txt'
               RETURNING RC.
           DISPLAY 'COPYNODIR ' RC.
           CALL 'CBL_COPY_FILE' USING P1 'f8.txt'
               RETURNING RC.
           DISPLAY 'COPYNOSRC ' RC.
           CALL 'CBL_DELETE_FILE' USING P1
               RETURNING RC.
           DISPLAY 'DEL-ABS ' RC.
           CALL 'CBL_DELETE_FILE' USING P2
               RETURNING RC.
           DISPLAY 'DEL ' RC.
           CALL 'CBL_CREATE_DIR' USING 'd1'
               RETURNING RC.
           DISPLAY 'MKDIR ' RC.
           CALL 'CBL_CREATE_DIR' USING 'd1'
               RETURNING RC.
           DISPLAY 'MKDIR2 ' RC.
           CALL 'CBL_CREATE_DIR' USING 'd2/x'
               RETURNING RC.
           DISPLAY 'MKDIR3 ' RC.
           CALL 'CBL_DELETE_FILE' USING 'd1'
               RETURNING RC.
           DISPLAY 'DELDIR ' RC.
           CALL 'CBL_RENAME_FILE' USING 'a b' 'c d'
               RETURNING RC.
           DISPLAY 'SPACE ' RC.
           CALL 'CBL_RENAME_FILE' USING 'f3.txt' 'd1'
               RETURNING RC.
           DISPLAY 'TODIR ' RC.
           CALL 'CBL_DELETE_DIR' USING 'd1'
               RETURNING RC.
           DISPLAY 'RMDIR ' RC.
           CALL 'CBL_DELETE_DIR' USING 'd1'
               RETURNING RC.
           DISPLAY 'RMDIR2 ' RC.
           CALL 'C$GETPID'. IF RETURN-CODE > 9 DISPLAY 'PID'.
           CALL 'CBL_DELETE_FILE' USING 'nada'
             ON EXCEPTION DISPLAY 'EXC'
        END-CALL.
           DISPLAY RETURN-CODE.
           MOVE 0 TO RETURN-CODE.
           CALL 'usleep' USING BY VALUE 10.
           DISPLAY RETURN-CODE.
           CALL 'C$SLEEP' USING 0 NOT ON EXCEPTION DISPLAY 'WAITED'
           END-CALL.
           STOP RUN.
