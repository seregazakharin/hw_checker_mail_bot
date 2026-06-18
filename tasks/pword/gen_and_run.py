#!/usr/bin/env python3

import kmp
import random
import sys


class PWordTaskGen(kmp.KMPTaskGenBase):
    def gen_haystack(self):
        s = self.needle
        all_prefixes = [s[0:n + 1] for n in range(len(s))]
        chunks = 20 * all_prefixes + list(self.alphabet)

        haystack = ''
        while len(haystack) < self.haystack_len:
            haystack += random.choice(chunks)
        self.haystack = haystack[:self.haystack_len]


    def ok(self):
        # Обозначения переменных взяты из лекционных слайдов
        s = self.needle
        pi = self.prefix
        t = self.haystack

        q, k = 0, 0
        while k < len(t):
            while q > 0 and (q == len(s) or s[q] != t[k]):
                q = pi[q - 1]
            if s[q] == t[k]:
                q += 1
            if q == 0:
                return 'no'
            k += 1
        return 'yes'


param = sys.argv[-1]
if param == 'task':
    needle = 'abracadabra'
    haystack = 'abrabracada'
    ans = 'yes'
elif kmp.is_common_param(param):
    mode, needle, haystack = kmp.parse_common_param(param)
    if param.startswith('aab'):
        ans = 'yes'
    elif param.startswith('aac'):
        ans = 'no'
    elif param.startswith('aa'):
        ans = 'yes'
    elif param.startswith('aba'):
        ans = 'yes' if len(needle) >= len(haystack) else 'no'
    else:
        needle, haystack, ans = 'a', 'a', 'yes'
else:
    task_gen = PWordTaskGen(param)
    ans = task_gen.generate()
    needle = task_gen.needle
    haystack = task_gen.haystack


with open('input-args.txt', 'w') as f:
    print(needle, haystack, file=f)

with open('expected-output.txt', 'w') as f:
    print(ans, file=f)
