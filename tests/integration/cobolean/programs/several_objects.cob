       identification division.
       program-id. objects.
       data division.
       working-storage section.
       01 a pic xx.
       01 b pic xx value "SV".
       01 n pic s9(3) value 2.
       01 k pic 9.
       procedure division.
           perform varying k from 1 by 1 until k > 4
               evaluate k when 1 move "SH" to a when 2 move "SV" to a
                          when 3 move "MN" to a when 4 move "ZZ" to a
               end-evaluate
               if a = ("SH" or b) display k " 1 yes" end-if
               if a not = ("SH" and b) display k " 2 yes" end-if
               if a > ("MN" and "SH" or "SV") display k " 3 yes" end-if
               if a = ("SH" or "SV") or "MN" display k " 4 yes" end-if
               if not (a = ("SH" or "MN")) display k " 5 yes" end-if
               if k + 1 < (n or 4) and k not = (1 or 2)
                   display k " 6 yes" end-if
           end-perform.
           stop run.
