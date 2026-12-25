// Colours for one line at a time: enough to read, and fast on very long programs.

const COBOL_WORDS = `ACCEPT ADD ADVANCING AFTER ALL ALSO AND ANY ASCENDING ASSIGN AT BEFORE BINARY BLANK BY CALL CANCEL CLOSE COMP COMP-1 COMP-2 COMP-3
COMP-4 COMP-5 COMPUTATIONAL COMPUTE CONTENT CONTINUE CONVERTING COPY CORRESPONDING COUNT DATA DELETE DELIMITED DELIMITER DEPENDING DESCENDING DISPLAY DIVIDE
DIVISION DOWN ELSE END END-ADD END-CALL END-COMPUTE END-DELETE END-DIVIDE END-EVALUATE END-EXEC END-IF END-MULTIPLY END-PERFORM END-READ END-RETURN END-REWRITE
END-SEARCH END-START END-STRING END-SUBTRACT END-UNSTRING END-WRITE ENTRY ENVIRONMENT EQUAL ERROR EVALUATE EXEC EXIT EXTEND FD FILE FILE-CONTROL FILLER FIRST
FOR FROM FUNCTION GIVING GO GOBACK GREATER HIGH-VALUES IDENTIFICATION IF IN INDEXED INITIAL INITIALIZE INPUT INPUT-OUTPUT INSPECT INTO INVALID IS JUSTIFIED KEY
LEADING LESS LINE LINKAGE LOW-VALUES MERGE MOVE MULTIPLY NEGATIVE NEXT NOT NUMERIC OCCURS OF ON OPEN OR ORGANIZATION OTHER OUTPUT OVERFLOW PACKED-DECIMAL
PARAGRAPH PERFORM PIC PICTURE POINTER POSITIVE PROCEDURE PROGRAM PROGRAM-ID READ RECORD REDEFINES REFERENCE REMAINDER RENAMES REPLACE REPLACING RETURN RETURNING
REWRITE ROUNDED RUN SEARCH SECTION SELECT SENTENCE SEPARATE SEQUENTIAL SET SIGN SIZE SORT SPACE SPACES START STATUS STOP STORAGE STRING SUBTRACT SYNC
TALLYING TEST THAN THEN THROUGH THRU TIMES TO TRAILING TRUE UNSTRING UNTIL UP UPON USAGE USE USING VALUE VALUES VARYING WHEN WITH WORKING-STORAGE WRITE
ZERO ZEROES ZEROS`.split(/\s+/);
const PYTHON_WORDS = "and as break class continue def del elif else except False finally for from global if import in is lambda None not or pass raise return True try while with".split(" ");
const JAVA_WORDS = "boolean break case catch class continue default do else extends final finally for if implements import int interface long new null package private public return static String super switch this throw throws true false try var void while record".split(" ");
const RUST_WORDS = "as break const continue else enum fn for if impl in let loop match mod move mut pub ref return self Self static struct true false type use where while".split(" ");

const words = { cobol: new Set(COBOL_WORDS), python: new Set(PYTHON_WORDS), java: new Set(JAVA_WORDS), rust: new Set(RUST_WORDS) };
const PARTS = {
  cobol: /(\*>.*$)|("(?:[^"]|"")*"?|'(?:[^']|'')*'?)|([A-Za-z0-9][\w-]*)/g,
  python: /(#.*$)|((?:b|rb|r|f)?(?:"""[^]*?(?:"""|$)|"(?:[^"\\]|\\.)*"?|'(?:[^'\\]|\\.)*'?))|(@?\w+)/g,
  java: /(\/\/.*$)|("(?:[^"\\]|\\.)*"?|'(?:[^'\\]|\\.)*'?)|(@?\w+)/g,
  rust: /(\/\/.*$|#!?\[.*\]$)|(b?"(?:[^"\\]|\\.)*"?|b'(?:[^'\\]|\\.)*')|(\w+!?)/g,
};

function kind(word, language) {
  if (/^[\d.]+$/.test(word)) return "number";
  return words[language].has(language === "cobol" ? word.toUpperCase() : word) ? "word" : "";
}

function code(text, language, out) {
  let end = 0;
  for (const match of text.matchAll(PARTS[language])) {
    if (match.index > end) out.push(["", text.slice(end, match.index)]);
    out.push([match[1] ? "note" : match[2] ? "text" : kind(match[0], language), match[0]]);
    end = match.index + match[0].length;
  }
  if (end < text.length) out.push(["", text.slice(end)]);
}

/** [class, text] pieces of a line. In fixed format, columns 1 to 6 and after 72 are not code. */
export function pieces(line, language, fixed = false) {
  const out = [];
  if (language !== "cobol") code(line, language, out);
  else if (!fixed) {
    if (/^\s*\*/.test(line)) out.push(["note", line]);
    else code(line, language, out);
  } else {
    if (line.length) out.push(["margin", line.slice(0, 6)]);
    if (/[*/]/.test(line[6] ?? "")) out.push(["note", line.slice(6, 72)]);
    else code(line.slice(6, 72), language, out);
    if (line.length > 72) out.push(["margin", line.slice(72)]);
  }
  return out;
}

/** Guess the format like a reader does: fixed when the first columns hold no code. */
export function looksFixed(lines) {
  const used = lines.slice(0, 400).filter((line) => line.trim() && !/^\s*\*>/.test(line));
  const fixed = used.filter((line) => /^[ \d]{6}[ *\-/dD]/.test(line) || /^.{6}[*/]/.test(line)).length;
  return used.length > 0 && fixed / used.length > 0.8;
}
