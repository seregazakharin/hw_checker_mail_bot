#!/usr/bin/env python3

import random
import sys


MAX_POWER = 2**30 - 1


def main():
    param = sys.argv[-1]
    try:
        if '/' in param:
            digits, power = param.split('/')
            digits = int(digits)
            if power.startswith('m'):
                power = MAX_POWER
            else:
                power = int(power)
            power = max(2, power)
        else:
            digits = int(param)
            power = max(2, gen_exp_in_range(MAX_POWER))
    except ValueError:
        digits = 7
        power = max(2, gen_exp_in_range(MAX_POWER))

    x = gen_long_number(digits, power)
    y = gen_long_number(digits, power)

    r = long_from_int(int_from_long(x, power) + int_from_long(y, power), power)

    with open('add_test.go', 'w') as out:
        print(SOURCE.format(x=format_num(x),
                            y=format_num(y),
                            r=format_num(r),
                            power=power),
              file=out)


SOURCE = '''
package main

import "testing"

func TestAdd(t *testing.T) {{
\tx := []int32 {{{x}}}
\ty := []int32 {{{y}}}
\texpected := []int32 {{{r}}}
\tactual := add(x, y, {power})

\tif len(expected) != len(actual) {{
\t\tt.Errorf("len(expected) (%d) != len(actual) (%d)", len(expected), len(actual))
\t}}

\tmin := len(expected)
\tif min > len(actual) {{
\t\tmin = len(actual)
\t}}

\tfor i := 0; i < min; i++ {{
\t\tif expected[i] != actual[i] {{
\t\t\tt.Errorf("expected[%d] (%d) != actual[%d] (%d)", i, expected[i], i, actual[i])
\t\t}}
\t}}
}}
'''.strip()


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


def gen_long_number(digits, power):
    while True:
        digits = random.randint(max(1, digits // 2), digits)
        result = [random.randrange(power) for _ in range(digits)]

        while len(result) > 1 and result[-1] == 0:
            result.pop()

        if result != [0]:
            return result


def int_from_long(num, power):
    if len(num) > 0:
        return num[0] + power * int_from_long(num[1:], power)
    else:
        return 0


def long_from_int(intval, power):
    if intval > 0:
        return [intval % power] + long_from_int(intval // power, power)
    else:
        return []


def format_num(num):
    return ', '.join(map(str, num))


if __name__=='__main__':
    main()
