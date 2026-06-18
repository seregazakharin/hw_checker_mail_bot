#!/usr/bin/env python3

import random
import sys


VOWELS = "aeiouy"
CONSONANTS = "bcdfghjklmnpqrstvwxz"
ALPABET = VOWELS + CONSONANTS
MIN_WORD = 10
MAX_WORD = 10000


def main():
    gen, m, n, k, pos = parse_input()
    for _ in range(1000):
        s, t = gen(m, n, k)
        sd = shingles_dict(s, k)
        td = shingles_dict(t, k)
        common = {
            shingle: min(sd[shingle], td[shingle])
            for shingle in sorted(sd.keys() & td.keys())
        }
        if not pos or len(common) > 0:
            break

    with open("input-args.txt", "w") as f:
        print(s, t, k, file=f)

    with open("expected-output.txt", "w") as f:
        print(sum(common.values()), file=f)

    with open("comment.txt", "w") as f:
        for shingle, count in common.items():
            if count == 1:
                print(shingle, file=f)
            else:
                print(shingle, "×", count, file=f)


def bound(minval, value, maxval):
    return max(minval, min(value, maxval))


def gen_exp_in_range(minval, maxval):
    res = minval - 1
    while not (minval <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res


def parse_input():
    param = sys.argv[-1]
    if param.startswith("task"):
        if "/" in param:
            _, k = param.split("/")
            k = int(k)
        else:
            k = 4
        return task_gen, None, None, k, False

    if param.startswith("w"):
        mode = word_gen
        param = param[1:]
    elif param.startswith("b"):
        mode = ab_gen
        param = param[1:]
    elif param.startswith("a"):
        mode = a_gen
        param = param[1:]
    else:
        mode = random.choice((word_gen, ab_gen, a_gen))

    pos = False
    if param.endswith("+"):
        pos = True
        param = param[:-1]

    try:
        m, n, k = map(int, map(float, param.split("/")))
        m = bound(MIN_WORD, m, MAX_WORD)
        n = bound(MIN_WORD, m, MAX_WORD)
        k = bound(MIN_WORD, k, min(m, n))
    except Exception:
        m = gen_exp_in_range(MIN_WORD, MAX_WORD)
        n = gen_exp_in_range(MIN_WORD, MAX_WORD)
        k = gen_exp_in_range(MIN_WORD, min(m, n))

    return mode, m, n, k, pos


def task_gen(m, n, k):
    return "algorithm", "logarithm"


def word_gen(m, n, k):
    syllables = [v + c for v in VOWELS for c in CONSONANTS]
    syllables += [c + v for v in VOWELS for c in CONSONANTS]
    syllables += list(VOWELS)
    syllables += list(CONSONANTS)
    random.shuffle(syllables)
    syllables = syllables[: k // 3]

    words = list(syllables)
    while len(words) < k:
        words.append(random.choice(words) + random.choice(words))

    strings = []
    for count in (m, n):
        string = ""
        while len(string) < count:
            string += random.choice(words)
        strings.append(string[:count])

    return strings


def ab_gen(m, n, k):
    strings = []
    a = random.choice(ALPABET)
    b = a
    while b == a:
        b = random.choice(ALPABET)
    chars = a + b

    for count in (m, n):
        string = ""
        cur = random.randint(0, 1)
        while len(string) < count:
            string += chars[cur]
            if random.randint(1, k) == 1:
                cur = (cur + 1) % 2
        strings.append(string)

    return strings


def a_gen(m, n, k):
    letter = random.choice(ALPABET)
    return letter * m, letter * n


def shingles_dict(string, k):
    counts = {}
    for start in range(len(string) + 1 - k):
        shingle = string[start : start + k]
        counts.setdefault(shingle, 0)
        counts[shingle] += 1
    return counts


if __name__ == "__main__":
    main()
