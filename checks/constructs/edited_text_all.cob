       identification division.
       program-id. edited2.
       data division.
       working-storage section.
       01 l. 05 a pic bbx(3)/x. 05 b pic x0x.
       procedure division.
           move all "0" to a b. display "[" l "]".
           move all "x" to a b. display "[" l "]".
           move all spaces to a b. display "[" l "]".
           move high-values to a. move quote to b. display "[" l "]".
           move all zero to a b. display "[" l "]".
           stop run.
