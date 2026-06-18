#!/usr/bin/env python3

import collections
import random
import sys


MAX_TOKENS = 500000
MIN_IDENT_CODE = 10 * 62 ** 4
MAX_IDENT_CODE = 62 * 62 ** 4 - 1
IDENT_DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
MAX_CONST = 999999999
SPECS = '+-*/()'


def parsenum(val, maxval):
    if val == 'max':
        return maxval

    try:
        return min(int(float(val)), maxval)
    except ValueError:
        return gen_exp_in_range(maxval)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


def ident_from_code(code):
    if code < len(IDENT_DIGITS):
        return IDENT_DIGITS[code]
    else:
        last = IDENT_DIGITS[code % len(IDENT_DIGITS)]
        return ident_from_code(code // len(IDENT_DIGITS)) + last


class RisingIdentGen:
    def __init__(self, sign):
        assert sign == -1 or sign == +1
        mean_code = (MIN_IDENT_CODE + MAX_IDENT_CODE) // 2
        while True:
            self.current = random.randint(MIN_IDENT_CODE, MAX_IDENT_CODE)
            if (mean_code - self.current) * sign >= 0:
                break
        self.sign = sign

    def __call__(self):
        current = self.current
        next_ = current

        while current != MAX_IDENT_CODE and current != MIN_IDENT_CODE:
            next_ = current + self.sign * random.randint(1, 7 * 62 ** 2)
            if MIN_IDENT_CODE <= next_ <= MAX_IDENT_CODE:
                break

        self.current = next_
        return ident_from_code(current)


def random_ident():
    length = random.randint(1, 6)
    ident = random.choice(LETTERS)
    while len(ident) < length:
        ident += random.choice(IDENT_DIGITS)
    return ident


def gen_tokens(ident_source, n):
    lexems = []
    tokens = []
    known_idents = []
    ident_values = {}

    while len(tokens) < n:
        token = random.choice('csi ')
        if token == 'c':
            value = random.randint(1, MAX_CONST)
            lexems.append(f'!{value}!')
            tokens.append(('CONST', value))
        elif token == 's':
            value = random.randrange(len(SPECS))
            lexems.append(SPECS[value])
            tokens.append(('SPEC', value))
        elif token == 'i':
            if known_idents and random.choice('kn') == 'k':  # known/new
                value = random.randrange(len(known_idents))
                ident = known_idents[value]
            else:
                ident = ident_source()
                if ident in ident_values:
                    value = ident_values[ident]
                else:
                    value = len(known_idents)
                    known_idents.append(ident)
                    ident_values[ident] = value
            lexems.append(f'!{ident}!')
            tokens.append(('IDENT', value))
        else:
            lexems.append(' ')

    line = ''.join(lexems).replace('!!', ' ').replace('!', '')

    return line, tokens


param = sys.argv[-1]
if param.startswith('a'):
    param = param[1:]
    ident_source = random_ident
elif param.startswith('r'):
    param = param[1:]
    ident_source = RisingIdentGen(+1)
elif param.startswith('f'):
    param = param[1:]
    ident_source = RisingIdentGen(-1)
else:
    ident_source = \
        random.choice([random_ident, RisingIdentGen(+1), RisingIdentGen(-1)])

if param == 'task':
    line = 'alpha + x1 (beta alpha) x1 y'
    tokens = [('IDENT', 0), ('SPEC', 0), ('IDENT', 1), ('SPEC', 4),
              ('IDENT', 2), ('IDENT', 0), ('SPEC', 5), ('IDENT', 1),
              ('IDENT', 3)]
else:
    ntokens = parsenum(param, MAX_TOKENS)
    line, tokens = gen_tokens(ident_source, ntokens)


with open('input.txt', 'w') as f:
    print(len(line), file=f)
    print(line, file=f)

with open('expected-output.txt', 'w') as f:
    for token in tokens:
        print(*token, file=f)
