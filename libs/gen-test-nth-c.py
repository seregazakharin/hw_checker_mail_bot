#!/usr/bin/env python3

import random
import sys


MAX_COUNT = 100_000


def main():
    param = sys.argv[-1]
    try:
        count = max(0, min(int(param), MAX_COUNT))
    except ValueError:
        count = gen_exp_in_range(10, MAX_COUNT)

    numbers = [0]
    while len(numbers) < count:
        numbers.append(numbers[-1] + random.randint(0, 10))
    max_num = numbers[-1]
    offset = random.randint(-max_num // 2, +max_num // 2)
    offset += random.randint(-100, +100)
    for i in range(count):
        numbers[i] += offset
    k = random.randrange(count)
    q = numbers[k]
    random.shuffle(numbers)

    with open("input.txt", "w") as f:
        print(count, k, file=f)
        WIDTH = 9
        for offset in range(0, count, WIDTH):
            print(
                *(f"{n:8}" for n in numbers[offset : offset + WIDTH]),
                file=f,
            )

    with open("expected-output.txt", "w") as f:
        print(q, file=f)


def gen_exp_in_range(minval, maxval):
    res = minval - 1
    while not (minval <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res


if __name__ == "__main__":
    main()
