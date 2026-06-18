#!/usr/bin/env python3

import random
import sys


MAX_WORDS = 5_000
MAX_BYTES = 50_000

VOWELS = "aeiouy"
CONSONANTS = "bcdfghjklmnpqrstvwxy"

SYLLABLES = [
    sy for v in VOWELS for c in CONSONANTS for sy in [v, c, v + c, c + v]
]


def main():
    param = sys.argv[-1]
    if param == "task":
        words = "the quick brown fox jumps over the lazy dog".split()
    else:
        words = gen_words(param)

    with open("input-args.txt", "w") as f:
        print(*words, file=f)

    words.sort()

    with open("expected-output.txt", "w") as f:
        print(*words, sep="\n", file=f)


class Words:
    def __init__(self):
        self.__words = []
        self.__bytes = 0

    @property
    def bytes(self):
        return self.__bytes + len(self.__words)

    def drop_any(self):
        assert self.__words
        n = random.randrange(len(self.__words))
        word = self.__words[n]
        self.__words[n] = self.__words[-1]
        self.__words.pop()
        self.__bytes -= len(word)
        return word

    def add(self, word):
        self.__words.append(word)
        self.__bytes += len(word)

    def __len__(self):
        return len(self.__words)

    def __iter__(self):
        return self

    def __next__(self):
        if len(self):
            return self.drop_any()
        else:
            raise StopIteration()


def gen_words(param):
    if param == "max":
        nwords = MAX_WORDS
    else:
        try:
            nwords = int(param)
        except ValueError:
            nwords = random.randint(1, MAX_WORDS)

    words = Words()
    seed = []
    for _ in range(random.randint(1, 5)):
        word = ""
        for _ in range(5):
            word += random.choice(SYLLABLES)
        seed.append(word)

    while len(words) < nwords and words.bytes < MAX_BYTES:
        if len(seed) == 0:
            assert len(words) > 0
            word = words.drop_any()
            if random.randint(1, 5) == 1:
                seed.append(word)
            for _ in range(random.randint(1, 3)):
                seed.append(word + random.choice(SYLLABLES))
            random.shuffle(seed)
        else:
            words.add(seed.pop())

    return list(words)


if __name__ == "__main__":
    main()
