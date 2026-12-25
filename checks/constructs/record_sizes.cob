       identification division.
       program-id. recsizes.
       environment division.
       input-output section.
       file-control.
           select f assign to "f.dat" organization sequential
             file status fs.
           select l assign to "l.dat" organization line sequential
             file status fs.
           select o assign to "o.dat" organization sequential
             file status fs.
       data division.
       file section.
       fd f record contains 20 characters.
       01 fr. 05 f1 pic x(5). 05 f2 pic 9(3).
       fd l record contains 1 to 40 characters.
       01 lr pic x(8).
       fd o record contains 8 characters.
       01 orr pic x(8).
       working-storage section.
       01 fs pic xx. 01 i pic 9. 01 done pic x value "n".
       procedure division.
           open output f l. display fs.
           perform varying i from 1 by 1 until i > 3
             move all "abc" to f1 move i to f2 write fr display fs
             move fr to lr write lr display fs
           end-perform
           close f l.
           open input f. display fs
           perform until done = "o"
             read f at end move "o" to done
             not at end display fr "|" fs end-read
           end-perform
           close f. open i-o f. read f. move 777 to f2. rewrite fr.
           display fs. close f. open extend f. write fr. close f.
           move "n" to done open input l open output o
           perform until done = "o"
             read l at end move "o" to done
             not at end display lr "|" fs write orr from lr end-read
           end-perform
           close l o. stop run.
