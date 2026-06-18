#!/usr/bin/env python3

import random
import sys


MIN_NUMBERS = 3
MAX_NUMBERS = 1000


def main():
    param = sys.argv[-1]
    if param == "task":
        numbers = [946, 14, 2, 2025]
    else:
        try:
            count = int(param)
            count = min(max(MIN_NUMBERS, count), MAX_NUMBERS)
        except:
            count = random.randint(MIN_NUMBERS, MAX_NUMBERS)

        numbers = [random.randint(1, 3999) for _ in range(count)]

    with open("input-args.txt", "w") as f:
        print(*map(roman, numbers), file=f)

    numbers.sort()

    with open("expected-output.txt", "w") as f:
        print(*map(roman, numbers), sep="\n", file=f)


def roman(value):
    result = ""
    digits = "IVXLCDM--"
    while value > 0:
        I, V, X = digits[:3]
        section = [
            "",
            "{I}",
            "{I}{I}",
            "{I}{I}{I}",
            "{I}{V}",
            "{V}",
            "{V}{I}",
            "{V}{I}{I}",
            "{V}{I}{I}{I}",
            "{I}{X}",
        ][value % 10].format(I=I, V=V, X=X)
        result = section + result
        value, digits = value // 10, digits[2:]
    return result


if __name__ == "__main__":
    main()
