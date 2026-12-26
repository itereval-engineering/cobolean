       >>SOURCE FORMAT FREE
identification division.
program-id. rel.
environment division.
input-output section.
file-control.
 select f assign "r.dat" organization relative access dynamic relative k file status s.
 select g assign "r.dat" organization relative access sequential relative key k file status s.
data division.
file section.
fd f. 
01 fr pic x(5).
01 fr2. 05 fa pic 99. 05 fb pic x(3).
fd g. 
01 gr pic x(5).
working-storage section.
01 k pic 9(4) value 7.
01 s pic xx.
procedure division.
 display "init[" gr "]".
 open output g. display "open out " s.
 perform 6 times move "abc" to gr write gr invalid key display "inv" not invalid key display "ok" end-write display "w " s " " k "[" gr "]" end-perform.
 rewrite gr. display "rewrite in output " s.
 close g. display "close " s.
 open i-o g. display "io " s. read g. display "r " s " " k "[" gr "]". move 99 to k. move "RRR" to gr. rewrite gr. display "rew " s " " k.
 rewrite gr. display "rew twice " s " " k.
 read g. delete g. display "del " s " " k.  delete g. display "del twice " s " " k "[" gr "]".
 move "zz" to gr. write gr. display "write in io seq " s " " k.
 perform 6 times read g next at end display "end" not at end display "r " s " " k "[" gr "]" end-read end-perform. display "after end " s " " k "[" gr "]".
 close g.
 open i-o f. display "io " s.
 move 2 to k. move "12two" to fr. write fr invalid key display "inv" not invalid key display "ok" end-write display s.
 write fr invalid key display "inv" not invalid key display "ok" end-write display s.
 move 0 to k. 
 read f invalid key display "inv" end-read display "zero r " s.
 move 12 to k. move "twelv" to fr. write fr display "w12 " s.
 move 10 to k. read f invalid key display "inv" end-read display "r10 " s " [" fr "]".
 move 3 to k. read f display "r3 " s "[" fr "]". read f next. display "next " s " " k "[" fr "]".
 move 7 to k. start f key >= k invalid key display "inv" end-start display "start " s " " k. read f next. display "next " s " " k "[" fr "]".
 read f next at end display "end" end-read. display "next " s " " k "[" fr "]".
 read f next at end display "end" end-read. display "next " s " " k "[" fr "]".
 move 4 to k. start f key < k invalid key display "inv" end-start display "start< " s " " k. read f next. display "next " s " " k "[" fr "]".
 move 6 to k. start f invalid key display "inv" end-start display "start= " s " " k. read f next. display "next " s " " k "[" fr "]".
 move 2 to k. read f. add 5 to fa. rewrite fr2. display s. read f next into s. display s k.
 delete f. display "d " s. read f next. display "next " s " " k "[" fr "]". rewrite fr from "new". read f. display s fr.
 close f. close f. display "close2 " s. read f. display "closed r " s. write fr. display "closed w " s. start f key > k. display "closed s " s.
 open input f. write fr. display "in w " s.
 move 1 to k. read f. display s " " k " " fr. close f.
 open output f. display s. move 5 to k. write fr. display "o5 " s. read f. display "out r " s. close f.
 open input g. read g. display s k gr. read g. display s k. read g. display s k. read g. display s k. close g.
 stop run.
