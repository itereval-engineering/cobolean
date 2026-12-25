#!/bin/sh
# Compile and run every program of the kit, then gather their output in a single file.
#
#   sh run.sh results.txt                          IBM COBOL for Linux
#   SYSTEM=zos sh run.sh results.txt              z/OS UNIX (cob2), sources converted to EBCDIC
#   SYSTEM=gnucobol sh run.sh results.txt         dry run, without an IBM compiler
#
# On Linux, everything runs twice: with CHAR(EBCDIC), for the mainframe rules, then with CHAR(NATIVE).
# A test that ends its program abnormally is noted and removed, and the program runs again without it.
# COBC=path names the compiler; OPTIONS="..." replaces the compiler options (a single pass);
# JOBS=8 sets the number of programs run at the same time.
cd "$(dirname "$0")" || exit 1
OUTPUT=${1:-results.txt}
SYSTEM=${SYSTEM:-linux}
JOBS=${JOBS:-4}
CONFIGS=single
case $SYSTEM in
  linux)    [ -n "${OPTIONS+x}" ] || CONFIGS="host native" ;;
  zos)      : "${OPTIONS=ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD)}" ;;
  gnucobol) : "${OPTIONS=-std=ibm -farithmetic-osvs -fsign=EBCDIC -fbinary-size=2-4-8 -fbinary-truncate}" ;;
  *) echo "Unknown SYSTEM: $SYSTEM" >&2; exit 1 ;;
esac
# No dot in this name: it is also the base of the object file names.
T=$(mktemp -d "${TMPDIR:-/tmp}/kitibmXXXXXX") || exit 1
trap 'rm -rf "$T"' EXIT
LIMIT=; command -v timeout >/dev/null 2>&1 && LIMIT="timeout 60"

compile() {    # source, executable
  if [ "$SYSTEM" = gnucobol ]; then
    # shellcheck disable=SC2086
    "${COBC:-cobc}" -x $OPTIONS -o "$2" "$1"
  else
    if [ "$SYSTEM" = linux ] && grep 'END PROGRAM' "$1" >/dev/null; then       # subprograms placed before their caller
      awk '{ block[n + 0] = block[n + 0] $0 "\n" } /END PROGRAM/ { n++ } END { for (i = n; i >= 0; i--) printf "%s", block[i] }' "$1" >"$1.n" && mv "$1.n" "$1"
    fi
    (cd "$(dirname "$1")" && "${COBC:-cob2}" "-q$OPTIONS" -o "$2" "$(basename "$1")")
  fi
}
execute() {    # folder, program: return code, output in out
  mkdir -p "$1/x"             # the files of the program stay in its own folder
  rm -f "$1"/x/*
  INPUT=/dev/null; [ -f "programs/$2.in" ] && INPUT=$PWD/programs/$2.in
  (cd "$1/x" && $LIMIT "$1/prog" <"$INPUT" >"$1/out" 2>"$1/err")
}
one() {
  D="$T/$C/$1"; mkdir -p "$D"; cp "programs/$1.cbl" "$D/$1.cbl"
  if ! compile "$D/$1.cbl" "$D/prog" >"$T/$C/$1.log" 2>&1 || [ ! -x "$D/prog" ]; then echo "*REJECT $1" >"$T/$C/$1.txt"; return; fi
  execute "$D" "$1"; R=$?
  ABENDS=; N=0
  # Abend: a version that announces each test before running it, then the last one announced is removed.
  while ! grep '^\*END ' "$D/out" >/dev/null && [ $N -lt 60 ] && [ ! -f "programs/$1.in" ] && grep '^      \*TEST' "$D/$1.cbl" >/dev/null; do
    N=$((N + 1))
    awk -v l="$ABENDS " '/^      \*TEST/ { keep = index(l, " " $2 " ") == 0; if (keep) print "           DISPLAY \047*T " $2 "\047." ; next }
                         /^      \*ENDTESTS/ { keep = 1 } BEGIN { keep = 1 } keep' "programs/$1.cbl" >"$D/$1.cbl.n"
    mv "$D/$1.cbl.n" "$D/$1.cbl"
    rm -f "$D/prog"; compile "$D/$1.cbl" "$D/prog" >>"$T/$C/$1.log" 2>&1 || break
    execute "$D" "$1"; R2=$?
    grep '^\*END ' "$D/out" >/dev/null && break
    X=$(sed -n 's/^\*T //p' "$D/out" | tail -1 | tr -d ' ')
    [ -n "$X" ] || break
    ABENDS="$ABENDS $X"
    echo "$X, code $R2 : $(tr '\n' ' ' <"$D/err" | cut -c1-200)" >>"$T/$C/$1.log"
    cp "programs/$1.cbl" "$D/$1.cbl"
  done
  { cat "$D/out"; echo; for X in $ABENDS; do echo "*ABEND $X $1"; done; echo "*CODE $1 $R"; } >"$T/$C/$1.txt"
  rm -rf "$D"
}

: >"$T/all"; echo "*SYSTEM $SYSTEM" >>"$T/all"
rm -rf logs
for C in $CONFIGS; do
  case $C in
    host)  OPTIONS="ARITH(COMPAT),TRUNC(STD),CHAR(EBCDIC),BINARY(BE)" ;;
    native) OPTIONS="ARITH(COMPAT),TRUNC(STD),CHAR(NATIVE),BINARY(BE)" ;;
  esac
  mkdir -p "$T/$C" "logs/$C"
  one KSON01
  if grep "REJECT" "$T/$C/KSON01.txt" >/dev/null; then
    echo "The first program does not compile. Message from the compiler:" >&2; cat "$T/$C/KSON01.log" >&2; exit 1
  fi
  n=1
  for f in programs/*.cbl; do
    p=$(basename "$f" .cbl); [ "$p" = KSON01 ] && continue
    [ "$SYSTEM" = zos ] && grep 'FILE-CONTROL' "$f" >/dev/null && continue       # files described in the JCL
    one "$p" &
    n=$((n + 1)); [ $((n % JOBS)) = 0 ] && wait
  done
  wait
  { echo "*CONFIG $C"; echo "*OPTIONS $OPTIONS"; for f in "$T/$C"/*.txt; do cat "$f"; echo; done; } >>"$T/all"
  cp "$T/$C"/*.log "logs/$C/"
  echo "$C: $n programs, $(cat "$T/$C"/*.txt | grep -c '^\*REJECT') rejected by the compiler, $(cat "$T/$C"/*.txt | grep -c '^\*ABEND') tests abended."
done
cp "$T/all" "$OUTPUT"
echo "Results: $OUTPUT, messages: logs/"
