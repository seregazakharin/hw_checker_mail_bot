import kmp
import random
import sys


# Имена переменных взяты из слайдов лекций
def delta1(s, size):
    d1 = [len(s) for a in range(size)]
    for j in range(len(s)):
        d1[s[j]] = len(s) - j - 1
    return d1


def suffix(s):
    sigma = [None] * len(s)
    sigma[len(s) - 1] = len(s) - 1
    t = len(s) - 1
    i = len(s) - 2
    while i >= 0:
        while t < len(s) - 1 and s[t] != s[i]:
            t = sigma[t + 1]
        if s[t] == s[i]:
            t = t - 1
        sigma[i] = t
        i = i - 1
    return sigma


def delta2(s):
    d2 = [None] * len(s)
    sigma = suffix(s)
    t = sigma[0]
    for i in range(len(s)):
        while t < i:
            t = sigma[t + 1]
        d2[i] = -i + t + len(s)
    for i in range(len(s) - 1):
        t = i
        while t < len(s) - 1:
            t = sigma[t + 1]
            if s[i] != s[t]:
                d2[t] = -(i + 1) + len(s)
    return d2


def bmall(s, t):
    alphabet = ''.join(set(s))
    size = len(alphabet)
    s = list(map(alphabet.find, s))
    t = list(map(alphabet.find, t))

    res = []
    d1 = delta1(s, size) + [len(s)]  # and for d1[-1] index
    d2 = delta2(s)
    nd1, nd2 = 0, 0
    k = len(s) - 1
    while k < len(t):
        i = len(s) - 1
        while i >= 0 and t[k] == s[i]:
            i -= 1
            k -= 1
        if i == -1:
            assert s == t[k+1:][:len(s)]
            res.append(k + 1)
            jump = len(s) + 1
        else:
            jump1 = d1[t[k]]
            jump2 = d2[i]
            nd1 += abs(jump1 >= jump2)
            nd2 += abs(jump2 >= jump1)
            jump = max(jump1, jump2)
        k += jump
    return nd1, nd2, res


class BMTaskGen(kmp.TaskGen):
    def __init__(self, param):
        super().__init__(param)
        self.pos = []

    def gen_needle(self):
        alphabet = self.alphabet
        MAX_FRAGMENT_SOURCE = 3 * self.needle_len
        fragments = ''
        while len(fragments) < MAX_FRAGMENT_SOURCE:
            fragments += random.choice(2 * alphabet + [' '] * len(alphabet))
        self.fragments = fragments.split()

        needle = ''
        while len(needle) < self.needle_len:
            needle += random.choice(self.fragments)
        self.needle = needle[:self.needle_len]


    def gen_haystack(self):
        noise = list(set(self.alphabet) - set(self.needle))
        random.shuffle(noise)
        fragments = self.fragments + noise[:len(self.fragments)]

        haystack = ''
        while len(haystack) < self.haystack_len:
            haystack += random.choice(fragments)
        self.haystack = haystack[:self.haystack_len]


    def ok(self):
        nd1, nd2, self.pos = bmall(self.needle, self.haystack)
        if len(self.needle) < len(self.haystack) and (nd1 == 0 or nd2 == 0):
            return 'try next'
        return 'yes' if len(self.pos) > 0 else 'no'
