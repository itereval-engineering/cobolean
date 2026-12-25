#!/bin/bash
# run.sh WORK build                  : compiles the Java library with its driver, and the Lean driver
# run.sh WORK model SEED CASES IBM   : Python against Java, then Lean against Java (IBM: 0 or 1)
# run.sh WORK gnu SEED CASES         : GnuCOBOL against Java
# run.sh WORK position SEED CASES    : the same, on READ NEXT and PREVIOUS of indexed files
set -e
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd); mkdir -p "$1"; work=$(cd "$1" && pwd)
case $2 in
build)
  rm -rf "$work/classes" "$work/lean"; mkdir -p "$work/classes" "$work/lean"
  javac -Xlint:all -d "$work/classes" "$root"/runtimes/java/cobol/*.java "$here/FilesDriver.java"
  cp "$root/lean/lean-toolchain" "$here/FilesLean.lean" "$work/lean/"; cp -r "$root/lean/Cobol" "$work/lean/"
  printf 'name = "files"\n[[lean_lib]]\nname = "Cobol"\nroots = ["Cobol.Runtime", "Cobol.Base", "Cobol.Numbers", "Cobol.Text"]\n[[lean_exe]]\nname = "fileslean"\nroot = "FilesLean"\n' > "$work/lean/lakefile.toml"
  cd "$work/lean" && lake build fileslean ;;
model)
  w="$work/model-$3-$5"; rm -rf "$w"; mkdir -p "$w/p" "$w/j"; cd "$w"
  python3 "$here/fuzz_files.py" "$3" "$4" "$5" > script
  for i in $(seq 1 3000); do echo "line $i"; done > stdin
  (cd p && python3 "$here/files_driver.py" "$root/runtimes/python" ../script ../out.p < ../stdin > ../screen.p) & a=$!
  (cd j && java -cp "$work/classes" cobol.FilesDriver ../script ../out.j < ../stdin > ../screen.j) & b=$!
  wait $a; wait $b
  "$work/lean/.lake/build/bin/fileslean" script out.l stdin > screen.l
  r=0
  python3 "$here/compare.py" out.p out.j screen.p screen.j || r=1
  python3 "$here/compare.py" out.l out.j screen.l screen.j lean || r=1
  exit $r ;;
gnu|position)
  w="$work/$2-$3"; rm -rf "$w"; mkdir -p "$w/j" "$w/g"; cd "$w"
  if [ "$2" = gnu ]; then python3 "$here/fuzz_files.py" "$3" "$4" 0 gnu; else python3 "$here/position_files.py" "$3" "$4"; fi > script
  (cd j && java -cp "$work/classes" cobol.FilesDriver ../script ../out.j v < /dev/null > /dev/null)
  python3 "$here/gnu.py" script out.j g ;;
esac
