import abc
import random


def prefix(s):
    pi = [0]
    t = 0
    for si in s[1:]:
        while t > 0 and s[t] != si:
            t = pi[t - 1]
        if s[t] == si:
            t += 1
        pi.append(t)
    return pi


def gen_alphabet():
    alphabet = list('abcdefghijklmnopqrstuvwxyz')
    random.shuffle(alphabet)
    alphabet = alphabet[:13] + [char.upper() for char in alphabet[13:]]
    alphabet += list('0123456789')
    random.shuffle(alphabet)
    return alphabet


# Обозначения переменных взяты из лекционных слайдов
def gen_kmp_needle(alphabet, needle_len):
    alphabet = alphabet[:15]

    apos = 0
    peek = lambda: alphabet[apos]
    eoa = lambda: apos == len(alphabet)

    s = peek()
    apos += 1
    pi = [0]
    t = 0
    while len(s) < needle_len:
        u = t
        fallbacks = []
        while u > 0:
            fallbacks.append(s[u])
            u = pi[u - 1]

        fallback = random.choice('ffn')
        if fallback == 'f':
            fallbacks = [s[t], *set(fallbacks)]
            s += random.choice(list(fallbacks))
            while t > 0 and s[t] != s[-1]:
                t = pi[t - 1]
            assert s[t] == s[-1]
            t += 1
        elif not eoa():
            avail = list(set(alphabet[:apos]) - set(fallbacks) - {s[-1]})
            if avail and random.choice([True, False]):
                s += random.choice(avail)
            else:
                s += peek()
                apos += 1
            while t > 0 and s[t] != s[-1]:
                t = pi[t - 1]
            assert t == 0
            if s[t] == s[-1]:
                t += 1
        else:
            break
        pi.append(t)
    return s, pi, alphabet


def aba(power):
    return _aba_rec('abcdefghijklmnopqrstuvwxyz'[:power])

def _aba_rec(alphabet):
    if alphabet:
        rec = _aba_rec(alphabet[:-1])
        return rec + alphabet[-1] + rec
    else:
        return ''


def slash_split(param, rand = lambda: int(1.5**random.randint(1, 25))):
    if param.count('/') == 1 and all(map(str.isdigit, param.split('/'))):
        needle, haystack = map(int, param.split('/'))
    else:
        needle = rand()
        haystack = rand()
    return needle, haystack


def is_common_param(param):
    return param.startswith('aa') or param.startswith('ab')


def parse_common_param(param):
    if param.startswith('aab'):
        param = param[3:]
        needle, haystack = slash_split(param)
        needle = 'a' * needle + 'b'
        haystack = 'a' * haystack + 'b'
        return 'aab', needle, haystack
    elif param.startswith('aac'):
        param = param[3:]
        needle, haystack = slash_split(param)
        needle = 'a' * needle + 'b'
        haystack = 'a' * haystack + 'c'
        return 'aac', needle, haystack
    elif param.startswith('aa'):
        param = param[2:]
        needle, haystack = slash_split(param)
        needle = 'a' * needle
        haystack = 'a' * haystack
        return 'aa', needle, haystack
    elif param.startswith('aba'):
        param = param[3:]
        needle, haystack = slash_split(param, lambda: random.randint(1, 7))
        needle = aba(needle)
        haystack = aba(haystack)
        return 'aba', needle, haystack
    elif param.startswith('ab'):
        param = param[2:]
        needle, haystack = slash_split(param)
        needle = 'ab' * needle
        haystack = 'ab' * haystack
        return 'ab', needle, haystack
    else:
        return 'fail', 0, 0


class TaskGen(abc.ABC):
    def __init__(self, param):
        if param[0] == 'y':
            self.expected = 'yes'
            param = param[1:]
        elif param[0] == 'n':
            self.expected = 'no'
            param = param[1:]
        else:
            self.expected = random.choice(['yes', 'no'])
        self.param = param

        self.alphabet = None
        self.needle = None
        self.haystack = None

    def generate(self):
        while True:
            self.needle_len, self.haystack_len = slash_split(self.param)
            self.alphabet = gen_alphabet()
            self.gen_needle()
            self.gen_haystack()
            ans = self.ok()
            if self.needle and self.haystack and ans == self.expected:
                break
        return ans

    @abc.abstractmethod
    def gen_needle(self):
        pass

    @abc.abstractmethod
    def gen_haystack(self):
        pass

    @abc.abstractmethod
    def ok(self):
        pass


class KMPTaskGenBase(TaskGen):
    def __init__(self, param):
        super().__init__(param)
        self.prefix = None

    def gen_needle(self):
        needle, pi, alphabet = gen_kmp_needle(self.alphabet, self.needle_len)
        self.needle = needle
        self.prefix = pi
        self.alphabet = alphabet
