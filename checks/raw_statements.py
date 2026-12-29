"""The statements of raw_numbers.py: each one reads the number A, whose bytes may not be digits."""

import random


def of_calculations(r: random.Random, digits: int, scale: int, other: tuple[int, int]) -> dict[str, str]:
    """The kinds of statement that read a number, and one statement of each."""
    start, shown = r.choice(("5", "0", "12", "B")), 'DISPLAY "<" WX ">"'
    number = str(r.choice((0, 1, 5, 12, 100, 99999, 1234567, -1, -20))) + r.choice(("", "", ".5", ".25"))
    sign, x = r.choice(("=", ">", "<", ">=", "<=", "NOT =")), r.choice(("B", "D", number, "ZERO", "B + 0", "D * 2", "W"))
    test = 'IF {} DISPLAY "T" ELSE DISPLAY "F" END-IF'
    return {
        "ADD": f"MOVE {start} TO W ADD A TO W {shown}",
        "ADD to a raw": f"ADD {r.choice(('1', 'D', 'B'))} TO A DISPLAY A G",
        "ADD B": f"MOVE 1 TO W ADD A B TO W {shown}",
        "SUBTRACT": f"MOVE {start} TO W SUBTRACT A FROM W {shown}",
        "ADD ROUNDED": f"MOVE 5 TO W ADD A TO W ROUNDED {shown}",
        "ADD SIZE": f'MOVE 5 TO W ADD A TO W ON SIZE ERROR DISPLAY "S" END-ADD {shown}',
        "ADD GIVING": f"ADD A 1 GIVING W {shown}",
        "ADD GIVING 1": f"ADD A GIVING W {shown}" if r.random() < 0.5 else f"SUBTRACT A FROM B GIVING W {shown}",
        "COMPUTE": f"COMPUTE W = A {shown}",
        "COMPUTE +": f"COMPUTE W = {r.choice(('A + 1', 'A * B', 'B - A', '- A', '(A + B) * 2'))} {shown}",
        "DIVIDE": f"DIVIDE A BY {r.choice(('3', '7', '100'))} GIVING W {shown}",
        "REMAINDER": f"DIVIDE A BY 7 GIVING D REMAINDER W {shown} DISPLAY D",
        "MULTIPLY": f"MULTIPLY A BY 3 GIVING W {shown}",
        "MOVE": f"MOVE A TO W {shown}",
        "MOVE text": 'MOVE A TO TX DISPLAY "<" TX ">" IF A = TX DISPLAY "T" END-IF' if scale == 0 else "DISPLAY A",
        "MOVE edited": 'MOVE A TO E DISPLAY "<" E ">"',
        "COMPUTE edited": 'COMPUTE E = A + 1 DISPLAY "<" E ">"',
        "DISPLAY": 'DISPLAY A "<" B ">"',
        "IF": test.format(f"A {sign} {x}"),
        "IF reversed": test.format(f"{x} {sign} A"),
        "IF sign": test.format(f"A IS {r.choice(('POSITIVE', 'NEGATIVE', 'ZERO', 'NUMERIC'))}"),
        "subscript": "IF A > 0 DISPLAY TE(A + 1) END-IF" if scale == 0 and digits <= 3 else "DISPLAY A",
        "part": "DISPLAY T(A + 1:B + 1)" if scale == 0 == other[1] and digits <= 3 and other[0] <= 2 else "DISPLAY A",
        "TIMES": 'PERFORM A TIMES DISPLAY "." END-PERFORM' if scale == 0 and digits <= 2 else "DISPLAY B",
        "VARYING": f"MOVE 0 TO N PERFORM VARYING W FROM 1 BY A UNTIL W > 3 OR N > 5 ADD 1 TO N {shown} END-PERFORM",
        "MOD": "COMPUTE W = FUNCTION MOD(A + 1, 7) " + shown if scale == 0 else "DISPLAY A",
    }


def of_texts(r: random.Random) -> dict[str, str]:
    """The statements that see the number as a text, or read it in another way than its own."""
    shown, sign = 'DISPLAY "<" TX ">"', r.choice(("=", ">", "<"))
    low, high = sorted((r.choice((0, 1, 5)), r.choice((7, 12, 100))))
    return {
        "MOVE several": f"MOVE FR TO GT MOVE 1 TO N MOVE {r.choice(('TA(1)', 'TA(N)', 'A'))} TO {r.choice(('A1 A2', 'A1 W', 'W A1', 'A1', 'W D'))} "
        'DISPLAY A1 "<" WX ">" D',
        "MOVE part": f"MOVE A(1:1) TO TX {shown}",
        "TRIM": f'DISPLAY "<" FUNCTION TRIM(A{r.choice(("", " LEADING", " TRAILING"))}) ">"',
        "TRIM moved": f"MOVE FUNCTION TRIM(A) TO {r.choice(('TX', 'W', 'E', 'W A1'))} {shown} DISPLAY WX E A1",
        "TRIM in a function": f"COMPUTE W = FUNCTION {r.choice(('LENGTH', 'NUMVAL'))}(FUNCTION TRIM(A)) DISPLAY WX",
        "TRIM in a text": f"MOVE SPACES TO TX STRING FUNCTION TRIM(A) DELIMITED BY SIZE INTO TX {shown}",
        "function of a text": f"MOVE FUNCTION {r.choice(('UPPER-CASE', 'REVERSE'))}(A) TO TX {shown}",
        "function of a number": f'COMPUTE W = FUNCTION {r.choice(("ABS(A)", "MAX(A B)", "INTEGER(A)", "MIN(A 5)", "NUMVAL(A)"))} DISPLAY "<" WX ">"',
        "STRING": f"MOVE SPACES TO TX STRING A DELIMITED BY {r.choice(('SIZE', 'SPACE', 'ZERO'))} INTO TX {shown}",
        "UNSTRING": f"MOVE SPACES TO TX UNSTRING A DELIMITED BY SPACE INTO TX {shown}",
        "INSPECT": f'MOVE 0 TO N INSPECT A TALLYING N FOR ALL {r.choice(("SPACE", "ZERO"))} DISPLAY N INSPECT A REPLACING ALL SPACE BY ZERO DISPLAY A "<" B ">"',
        "EVALUATE": f'EVALUATE A WHEN 0 DISPLAY "0" WHEN {low} THRU {high} DISPLAY "R" WHEN B DISPLAY "B" WHEN OTHER DISPLAY "O" END-EVALUATE',
        "condition name": 'IF A0 DISPLAY "0" END-IF IF AR DISPLAY "R" END-IF',
        "IF text": f'IF A {sign} {r.choice(("SPACES", "ZEROS", chr(34) + " 12" + chr(34), "TX", "LOW-VALUES"))} DISPLAY "T" ELSE DISPLAY "F" END-IF',
        "PERFORM UNTIL": f'MOVE 0 TO N PERFORM UNTIL N > 3 OR A {sign} {high} ADD 1 TO N DISPLAY "." END-PERFORM',
        "COMPUTE ROUNDED": 'COMPUTE W ROUNDED = A / 3 DISPLAY "<" WX ">"',
        "in place": f"{r.choice(('MULTIPLY 2 BY A', 'DIVIDE 2 INTO A', 'SUBTRACT 1 FROM A', 'COMPUTE A = A + 1', 'MOVE A TO A'))} DISPLAY A G",
        "INITIALIZE": 'INITIALIZE G REPLACING NUMERIC DATA BY 7 DISPLAY A "<" B ">"',
    }
