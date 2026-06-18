#!/usr/bin/env python3

import math
import random
import sys


MAX=5


class Rat:
    def __init__(self, num, denom=1):
        self.num = num
        self.denom = denom
        self.norm()

    def norm(self):
        if self.denom == 0:
            raise ZeroDivisionError()

        gcd = math.gcd(self.num, self.denom)

        if self.denom < 0:
            gcd *= -1

        self.num //= gcd
        self.denom //= gcd

    def is_zero(self):
        return self.num == 0

    def is_one(self):
        return self.num == self.denom

    def __sub__(lhs, rhs):
        return Rat(lhs.num * rhs.denom - rhs.num * lhs.denom,
                   lhs.denom * rhs.denom)

    def __mul__(lhs, rhs):
        return Rat(lhs.num * rhs.num, lhs.denom * rhs.denom)

    def __truediv__(lhs, rhs):
        return Rat(lhs.num * rhs.denom, lhs.denom * rhs.num)

    def __str__(self):
        return f'{self.num}/{self.denom}'

    def __int__(self):
        assert self.denom == 1
        return self.num


class Equation:
    def __init__(self, coefs, right):
        self.coefs = coefs
        self.right = right

    def normalize(self):
        c0 = self.coefs[0]
        if c0.is_zero():
            return self
        else:
            return Equation([c / c0 for c in self.coefs], self.right / c0)

    def c0(self):
        return self.coefs[0]

    def __sub__(self, other):
        return Equation([a - b for a, b in zip(self.coefs, other.coefs)],
                        self.right - other.right)

    def drop_c0(self):
        assert self.coefs[0].is_zero()
        return Equation(self.coefs[1:], self.right)

    def half_solve(self, xs):
        assert self.coefs[0].is_one()
        assert len(xs) + 1 == len(self.coefs)

        res = self.right
        for x, c in zip(xs, self.coefs[1:]):
            res -= x * c
        return [res] + xs

    def __str__(self):
        ratstr = lambda r: '{:2}'.format(int(r))
        return '  '.join(map(ratstr, self.coefs + [self.right]))


def main():
    param = sys.argv[-1]
    system, ok, solution = gen_system(param)

    with open('input.txt', 'w') as f:
        print(len(system), file=f)
        for eq in system:
            print(eq, file=f)

    with open('expected-output.txt', 'w') as f:
        if ok:
            print(*solution, sep='\n', file=f)
        else:
            print('No solution', file=f)


def gen_system(param):
    if param == 'task':
        matrix = [[-4, -1, +8, +2],
                  [+7, -7, +7, +3],
                  [+5, -1, -4, +7]]
        system = [Equation([Rat(c) for c in line[:-1]], Rat(line[-1]))
                  for line in matrix]
        ok, solution = solve(system)
        assert ok
        return system, ok, solution

    if param.endswith('+'):
        has_solution = True
        param = param[:-1]
    elif param.endswith('-'):
        has_solution = False
        param = param[:-1]
    else:
        has_solution = random.choice((True, False))

    if param.startswith('m'):
        count = MAX
    else:
        try:
            count = min(int(param), MAX)
        except ValueError:
            count = random.randint(1, MAX)

    rand_rat = lambda: Rat(random.randint(-9, 9))

    while True:
        system = []
        for _ in range(count):
            system.append(Equation([rand_rat() for _ in range(count)],
                          rand_rat()))
        ok, solution = solve(system)
        if ok == has_solution:
            break

    return system, ok, solution


def solve(system):
    system = list(map(Equation.normalize, system))

    if system == []:
        return True, []

    for i, eq in enumerate(system):
        assert eq.c0().is_zero() or eq.c0().is_one()
        if eq.c0().is_one():
            break
    else:
        return False, None

    if i > 0:
        system[0], system[i] = system[i], system[0]

    first = system[0]
    lasts = [(eq - first if eq.c0().is_one() else eq).drop_c0()
             for eq in system[1:]]
    ok, xs = solve(lasts)

    if ok:
        return True, first.half_solve(xs)
    else:
        return False, None


if __name__=='__main__':
    main()
