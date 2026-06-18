#!/usr/bin/env python3

import random
import string
import sys


MIN_LINES = 3
MAX_LINES = 1000

EOF_PROBES = {
    "small": 0.1,
    "mid": 0.005,
    "big": 0.0005,
}

PAIR = {"(": ")", "[": "]", "{": "}"}
LEFTS = "".join(PAIR.keys())
RIGHTS = "".join(PAIR.values())

MIN_OUTPUT = 5

TASK = [
    (False, "[EyvWS{Fcv}mI]w(ek{}w))Q"),
    (True, "zpIFG"),
    (True, "(rDfAJPhk){KbBJ}p{JAz}C[X]Gb{}eIV"),
    (True, "Nw{(OuPDwncT)MMpOj}qoKESPNt"),
    (True, "XINYsr"),
    (False, "qbulL}"),
    (True, "Q([A[]e(ntdIw)qP]vioxc)ZrgR{G}bqj(aRsDBZ)"),
    (True, "i(OVewuKRA){e}{[]YfxfMAzrd{}AvYajEBEivEkamm}mKOq"),
    (False, "AdilF)(bDetQeLCnABfHU(omY)DbdQ)DGf"),
    (True, "[qkD]p"),
]


def parsenum(minval, val, maxval):
    if val == "max":
        return maxval
    else:
        return max(minval, min(int(float(val)), maxval))


def gen_exp_in_range(minval, maxval):
    res = 0
    while not (minval <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res


def main():
    param = sys.argv[-1]
    results = []
    if param == "task":
        with open("input.txt", "w") as f:
            for i, (ok, line) in enumerate(TASK, start=1):
                print(line + (";" if i != len(TASK) else "."), file=f)
                results.append(ok)
    else:
        try:
            if "/" in param:
                size, count = param.split("/")
                eof_probe = EOF_PROBES[size]
                count = parsenum(MIN_LINES, count, MAX_LINES)
            else:
                eof_probe = EOF_PROBES[param]
                count = gen_exp_in_range(MIN_LINES, MAX_LINES)
        except:
            eof_probe = random.choice(list(EOF_PROBES.values()))
            count = gen_exp_in_range(MIN_LINES, MAX_LINES)

        with open("input.txt", "w") as f:
            for i in range(1, count + 1):
                results.append(gen_line(eof_probe, f))
                print(";" if i != count else ".", file=f)

    with open("expected-output.txt", "w") as f:
        for result in results:
            print("YES" if result else "NO", file=f)


def gen_line(eof_probe, out_file):
    control_stack, real_stack = [], []
    error_probe = eof_probe / 2 if random.choice("EO") == "E" else 0  # Error, Ok
    ok = True
    count = 0

    def emit(char):
        nonlocal ok, count
        out_file.write(char)
        count += 1
        if char in LEFTS:
            real_stack.append(PAIR[char])
        elif char in RIGHTS:
            if not real_stack:
                ok = False
            elif real_stack[-1] != char:
                real_stack.pop()
                ok = False
            else:
                real_stack.pop()

    while control_stack or count < MIN_OUTPUT or random.random() >= eof_probe:
        if random.random() < error_probe:
            if control_stack:
                if random.choice("AD") == "A":  # Add, Drop
                    while True:
                        bracket = random.choice(RIGHTS)
                        if bracket != control_stack[-1]:
                            break
                    emit(bracket)
                else:
                    control_stack.pop()
            else:
                emit(random.choice(RIGHTS))
        elif random.choice("BLLLL") == "L":  # Bracket, Letter
            emit(random.choice(string.ascii_letters))
        else:
            # Left, Right
            choices = "LR" + "R" * len(control_stack)
            if control_stack and random.choice(choices) == "R":
                emit(control_stack.pop())
            else:
                bracket = random.choice(LEFTS)
                emit(bracket)
                control_stack.append(PAIR[bracket])
    return ok and len(real_stack) == 0


if __name__ == "__main__":
    main()
