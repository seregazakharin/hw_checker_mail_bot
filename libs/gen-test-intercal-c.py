#!/usr/bin/env python3

import random
import sys


genint = lambda n: random.randrange(2**n)
geninterleave = lambda: (genint(16), "$", genint(16))
genselect = lambda: (genint(32), "~", genint(32))


def main():
    param = sys.argv[-1]
    if param == "task":
        args = [
            (65535, "$", 0),
            (0, "$", 65535),
            (255, "$", 255),
            (179, "~", 201),
            (201, "~", 179),
            (179, "~", 179),
            (201, "~", 201),
        ]
    else:
        if param.startswith("i"):
            opset = [geninterleave]
            param = param[1:]
        elif param.startswith("s"):
            opset = [genselect]
            param = param[1:]
        else:
            opset = [geninterleave, genselect]

        try:
            count = int(param)
        except ValueError:
            count = random.randrange(20, 1000)

        args = []
        for _ in range(count):
            args.append(random.choice(opset)())

    with open("input.txt", "w") as f:
        print(len(args), file=f)
        for arg in args:
            print(*arg, file=f)

    ops = {"$": interleave, "~": select}
    with (open("expected-output.txt", "w") as fo,
            open("comment.txt", "w") as fc):
        first = True
        for x, op, y in args:
            xs, ys = map(lambda v: bin(v)[2:].rjust(32, "0"), (x, y))
            res = ops[op](xs, ys)[-32:].rjust(32, "0")
            print(int(res, 2), file=fo)
            print("  " + xs, file=fc)
            print(op + " " + ys, file=fc)
            print("-" * 34, file=fc)
            print("  " + res, file=fc)
            if not first:
                print(file=fc)
                print(file=fc)
            first = False


def interleave(xs, ys):
    return "".join(map("".join, zip(xs, ys)))


def select(xs, ys):
    return "".join(x for x, y in zip(xs, ys) if y == "1")


if __name__ == "__main__":
    main()
