       identification division.
       program-id. sortidx.
       environment division.
       input-output section.
       file-control.
           select x assign to "x.dat" organization indexed
             access dynamic record key xk file status fs.
           select y assign to "y.dat" organization indexed
             access sequential record key yk file status fs.
           select o assign to "o.txt" organization line sequential.
           select s assign to "s.tmp".
       data division.
       file section.
       fd x. 01 xr. 05 xk pic 9(3). 05 xv pic x(5).
       fd y. 01 yr. 05 yk pic x(5). 05 yv pic 9(3).
       fd o. 01 ord. 05 ov pic x(5). 05 ok pic 9(3).
       sd s. 01 sr. 05 sk pic x(5). 05 sv pic 9(3).
       01 sr2. 05 s2v pic x(3). 05 s2k pic x(5).
       working-storage section.
       01 fs pic xx. 01 i pic 9(3). 01 done pic x value "n".
       procedure division.
           open output x.
           perform varying i from 9 by -2 until i < 2
             move i to xk move all "zy" to xv
             if i > 5 move "aa" to xv end-if
             move i to xv(3:3) write xr display fs
           end-perform
           close x.
           display "sr " sort-return.
           sort s on ascending key s2k using x output procedure p1.
           display "sr " sort-return.
           sort s on descending key ok of ord using x giving o.
           sort s on ascending key yk input procedure p2 giving y.
           open input y perform until done = "o"
             read y next at end move "o" to done
             not at end display yr end-read end-perform close y.
           sort s ascending key s2v using x giving o.
           stop run.
       p1. perform until done = "o"
             return s at end move "o" to done
             not at end display sr end-return end-perform.
           move "n" to done.
       p2. move "bbbbb002" to sr release sr. move "aaaaa003" to sr
           release sr. move "aaaaa001" to sr release sr.
           move "ccccc001" to sr release sr.
