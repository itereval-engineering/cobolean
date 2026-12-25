       identification division.
       program-id. srcform.
      >>DEFINE CONSTANT LENGTH-5 AS 5
      >>define constant GREETING as "welcome"
       data division.
       working-storage section.
       copy "replaced_marks.cpy" replacing ==:P:== by ==zz==.
       copy "replaced_twice.cpy" replacing
           leading ==old-name== by ==new==
           trailing ==-old-done== by ==-done==.
       01 a-counter pic 9(3) value LENGTH-5.
       01 t pic x(10) value GREETING.
       procedure division.
      >>DISPLAYX "never"
      >>D    display "debug".
                                                          display a-cou
      -    nter " " t.
           add LENGTH-5 to a-counter. display a-counter.
           display zz-group " " new-b " " c-done " " new-long.
           stop run.
