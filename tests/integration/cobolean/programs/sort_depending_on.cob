identification division.
program-id. sort-depending-on.
data division.
working-storage section.
01 s pic s9(5) value 42. 01 v pic s9(3)v99 value 1.5. 01 c pic s9(5) comp value 42. 01 p pic 9(5)v9 comp-3 value 42. 01 sc pic 9(5) comp-5 value 42. 01 sp pic -(3)9.9. 01 lt pic s9(3) sign leading separate value 5. 01 lt2 pic s9(3) sign trailing separate value -5. 01 vp pic v99 value .25. 01 ix index.
01 bg pic 9v9(36). 01 b2 pic 9(20)v9(18). 01 x pic x(20).
01 n pic 99 value 3.
01 t. 03 r occurs 1 to 9 depending on n. 05 k pic 9(2). 05 kv pic x.
01 z pic x(4).
procedure division.
 display "[" function trim(s) "][" function trim(v) "][" function trim(c) "][" function trim(p) "][" function trim(sc) "]"
 display "[" function trim(lt) "][" function trim(lt2) "][" function trim(vp) "][" function trim(s leading) "][" function trim(s trailing) "]" 
 compute bg = function pi display bg  compute bg = function e display bg
 move "33c11a22b" to t move "zzzz" to z sort r on ascending key k display t "|" z
 move 9 to n move "33c11a22b09d08e07f06g05h04i" to t move 4 to n sort r descending key k move 9 to n display t
 move 0 to n sort r ascending key k move 9 to n display t
 stop run.
