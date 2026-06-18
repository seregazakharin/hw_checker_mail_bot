#!/usr/bin/env python3

import random
import string


NONSPACE = ''.join(set(string.printable) - set(string.whitespace))
MAX_LEN = 99


def random_string(n):
    spaces = ' ' * random.randint(1, n)
    return ''.join(random.choice(NONSPACE + spaces) for _ in spaces)


string = random_string(MAX_LEN)

with open('input.txt', 'w') as f:
    print(string, file=f)

with open('expected-output.txt', 'w') as f:
    print(len(string.split()), file=f)
