#!/usr/bin/env python3

import bm
import kmp
import random


class KMPTaskGen(kmp.KMPTaskGenBase):
    def __init__(self, param):
        super().__init__(param)
        self.pos = []

    def gen_haystack(self):
        # Обозначения переменных взяты из лекционных слайдов
        s = self.needle
        pi = self.prefix

        alphabet = list(set(self.alphabet) - set(s))
        apos = 0
        peek = lambda: alphabet[apos]
        eoa = lambda: apos == len(alphabet)

        q, t = 0, ''
        self.pos = []
        while len(t) < self.haystack_len:
            u = q
            fallbacks = []
            while u > 0:
                fallbacks.append(s[u])
                u = pi[u - 1]

            fallback = random.choice('ffn')
            if fallback == 'f':
                fallbacks = [s[q], *set(fallbacks)]
                t += random.choice(fallbacks)
                while q > 0 and s[q] != t[-1]:
                    q = pi[q - 1]
                assert s[q] == t[-1]
                q += 1
            elif not eoa():
                avail = list(set(alphabet[:apos]) - set(fallbacks) - {s[-1]})
                if avail and random.choice([True, False]):
                    t += random.choice(avail)
                else:
                    t += peek()
                    apos += 1
                while q > 0 and s[q] != t[-1]:
                    q = pi[q - 1]
                assert q == 0
            else:
                break
            if q == len(s):
                self.pos.append(len(t) - len(s))
                q = pi[q - 1]

        self.haystack = t

    def ok(self):
        return 'yes' if len(self.pos) > 0 else 'no'


def result(task_gen):
    return task_gen.needle, task_gen.haystack, task_gen.pos


def main(param):
    if param == 'k.lect':
        needle, haystack = 'aab', 'aacaaabcd'
        pos = [4]
    elif param == 'b.lect':
        needle, haystack = 'at.that', 'which.finally_.halts...at.that.point'
        pos = [23]
    elif kmp.is_common_param(param):
        mode, needle, haystack = kmp.parse_common_param(param)
        if param.startswith('aab'):
            pos = [len(haystack) - len(needle)]
        elif param.startswith('aac'):
            pos = []
        elif param.startswith('aa'):
            pos = list(range(0, len(haystack) - len(needle) + 1))
        elif param.startswith('aba'):
            if len(needle) <= len(haystack):
                pos = list(range(0, len(haystack), len(needle) + 1))
            else:
                pos = []
        elif param.startswith('ab'):
            pos = list(range(0, len(haystack) - len(needle) + 2, 2))
        else:
            needle, haystack, pos = 'a', 'a', [0]
    else:
        if param.startswith('k.'):
            task_gen = KMPTaskGen
            param = param[2:]
        elif param.startswith('b.'):
            task_gen = bm.BMTaskGen
            param = param[2:]
        else:
            task_gen = random.choice([KMPTaskGen, bm.BMTaskGen])
        task_gen = task_gen(param)
        task_gen.generate()
        needle, haystack, pos = result(task_gen)
    return needle, haystack, pos


def save_files(needle, haystack, pos):
    with open('input-args.txt', 'w') as f:
        print(needle, haystack, file=f)

    with open('expected-output.txt', 'w') as f:
        print(*pos, file=f)
