import random
import sys


RANGE = 1000


def putarray(array, file):
    WIDTH = 80 // 6
    while array:
        print(*map(lambda n: f'{n:5}', array[:WIDTH]), file=file)
        array = array[WIDTH:]


genint = lambda: random.randint(-RANGE, +RANGE)

def random_array(nelems):
    return [genint() for _ in range(nelems)]

def fwdrange(nelems):
    base = genint()
    return list(range(base, base + nelems))

def revrange(nelems):
    return fwdrange(nelems)[::-1]

def const(nelems):
    c = genint()
    return [c] * nelems

GENERATORS = {
    'a': random_array,
    'r': fwdrange,
    'R': revrange,
    'c': const,
}

param = sys.argv[-1]

if param[0] in GENERATORS:
    generator = GENERATORS[param[0]]
    param = param[1:]
else:
    generator = random_array

if '/' in param:
    nelems, window = param.split('/')
else:
    nelems, window = param, 'x'

if nelems.isdigit():
    nelems = int(nelems)
else:
    nelems = int(1.5**random.randint(1, 30))

if window.isdigit():
    window = int(window)
else:
    window = random.randint(1, 20)

array = generator(nelems)


def generate_files(with_window):
    with open('input.txt', 'w') as f:
        if with_window:
            print(nelems, window, file=f)
        else:
            print(nelems, file=f)
        putarray(array, f)

    array.sort()

    with open('expected-output.txt', 'w') as f:
        putarray(array, f)
