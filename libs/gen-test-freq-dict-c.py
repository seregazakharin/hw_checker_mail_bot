#!/usr/bin/env python3

import random
import sys


VOWELS = "aeiouy"
CONSONANTS = "bcdfghjklmnpqrstvwxz"
MAX_WORD_LEN = 10
MIN_WORDS = 10
MAX_WORDS = 1000000
MIN_UNIQ = 1
MAX_UNIQ = 10000


def main():
    param = sys.argv[-1]
    if param == "task":
        text = """
exal greka cherez reku
vidit greka v reke rak
sunul greka ruku v reku
rak za ruku greku cap
        """.strip()
        words = text.split()
        check_mem = False
    else:
        text = None
        nwords, nuniq, check_mem = parse_input(param)
        words = gen_words(nwords, nuniq)

    counts = make_freq_dict(words)
    counts = list(counts.items())
    counts.sort()
    counts.sort(key=lambda pair: pair[1], reverse=True)

    with open("input.txt", "w") as f:
        print(len(words), file=f)
        if text is not None:
            print(text, file=f)
        else:
            buffer = []
            for word in words:
                buffer.append(word)
                join = " ".join(buffer)
                if len(join) > 70:
                    print(join, file=f)
                    buffer = []
            print(*buffer, file=f)

    with open("expected-output.txt", "w") as f:
        for word, count in counts:
            print(word, count, file=f)

    if check_mem:
        with open("mem_limit.txt", "w") as f:
            print("9000", file=f)


def bound(minval, value, maxval):
    return max(minval, min(value, maxval))


def gen_exp_in_range(minval, maxval):
    res = minval - 1
    while not (minval <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res
    pass


def parse_input(param):
    check_mem = False
    if param.endswith("m"):
        check_mem = True
        param = param[:-1]

    try:
        nwords, nuniq = map(int, map(float, param.split("/")))
        nwords = bound(MIN_WORDS, nwords, MAX_WORDS)
        nuniq = bound(MIN_UNIQ, nuniq, nwords)
    except:
        nwords = gen_exp_in_range(MIN_WORDS, MAX_WORDS)
        nuniq = gen_exp_in_range(MIN_UNIQ, nwords)

    return nwords, nuniq, check_mem


def gen_words(nwords, nuniq):
    syllables = [c + v for c in CONSONANTS for v in VOWELS]
    syllables += [v + c for c in CONSONANTS for v in VOWELS]
    syllables += list(CONSONANTS)
    syllables += list(VOWELS) * 2

    words = set()
    while len(words) < nuniq:
        word_len = random.randint(1, MAX_WORD_LEN)
        word = ""
        while len(word) < word_len:
            word += random.choice(syllables)
        word = word[:MAX_WORD_LEN]
        words.add(word)

    words = list(words)
    while len(words) < nwords:
        words.append(random.choice(words))

    random.shuffle(words)
    return words


def make_freq_dict(words):
    counts = {}
    for word in words:
        counts.setdefault(word, 0)
        counts[word] += 1
    return counts


if __name__ == "__main__":
    main()
