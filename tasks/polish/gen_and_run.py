#!/usr/bin/env python3

import random
import sys


def main():
    param = sys.argv[-1]
    if param=='task':
        expr = '(* 5 (+ 3 4))'
        value = 35
    else:
        if param.endswith('s'):
            spaces = lambda: ' '
            param = param[:-1]
        elif param.endswith('j'):
            spaces = lambda: ''
            param = param[:-1]
        else:
            spaces = lambda: random.choice(['', ' '])

        try:
            max_depth = int(param)
        except ValueError:
            max_depth = random.randint(1, 15)

        while True:
            expr, value = gen_expr(spaces, max_depth)
            if -1e6 <= value <= 1e6:
                break

    with open('input.txt', 'w') as f:
        print(expr, file=f)

    with open('expected-output.txt', 'w') as f:
        print(value, file=f)


def gen_expr(spaces, max_depth):
    def rec(depth):
        if depth > 0 and random.random() < depth / max_depth:
            op_char, op_func = random.choice([('+', int.__add__),
                                              ('-', int.__sub__),
                                              ('*', int.__mul__)])
            s1 = spaces()
            xstr, xval = rec(depth - 1)
            s2 = spaces()
            ystr, yval = rec(depth - 1)
            s3 = spaces()
            return f'({op_char}{s1}{xstr}{s2}{ystr}{s3})', op_func(xval, yval)
        else:
            x = random.randint(0, 9)
            return str(x), x
    return rec(max_depth)


if __name__=='__main__':
    main()
