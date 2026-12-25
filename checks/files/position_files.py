"""Where READ NEXT and READ PREVIOUS start in an indexed file: short sessions on few records and several keys, for run.sh.

python3 position_files.py seed cases > script"""

import random
import sys

R = random.Random(int(sys.argv[1]))


def rec():
    return (R.choice("1357") + R.choice("abcd") + R.choice("xyz")).encode().hex()


for c in range(int(sys.argv[2])):
    p = f"c{c}/f"
    print(f"CASE {c} 0\nDIR c{c}\nR r0 T:1 T:1 T:1\nX 0")
    print(f"F f0 {p.encode().hex()} r0 indexed dynamic r0_0 r0_1:{R.randrange(2)},r0_2:1 0 0 1 {R.randrange(2)} 0 0\nP {p}")
    if R.random() < 0.7:
        print("C open_output s:f0 n:1")
        for _ in range(R.choice([0, 1, 2, 4])):
            print(f"V r0 {rec()}\nC write_or s:f0 rec:r0:3")
        print("C close s:f0 n:1")
    for _ in range(2):
        print("C open_io s:f0 n:1")
        for _ in range(R.randint(2, 7)):
            op = R.choice(["next", "next", "previous", "previous", "write", "write", "delete", "rewrite", "key", "start"])
            if op == "next":
                print("C read_at_end s:f0")
                continue
            if op == "previous":
                print("C read_previous s:f0 n:1")
                continue
            print(f"V r0 {rec()}")
            print(
                {
                    "write": "C write_or s:f0 rec:r0:3",
                    "delete": "C delete s:f0 n:1",
                    "rewrite": "C rewrite s:f0 rec:r0:3 n:1",
                    "key": f"C read_key s:f0 n:{R.randrange(3)} n:1",
                    "start": f"C start s:f0 s:{R.choice(['eq', 'lt', 'le', 'gt', 'ge'])} n:{R.randrange(3)} n:1 n:1",
                }[op]
            )
        print("C close s:f0 n:1")
    print("END")
