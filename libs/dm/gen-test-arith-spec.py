#!/usr/bin/env python3

import genexpr
import random
import sys


def main():
    param = sys.argv[-1]
    if param == 'ok':
        ok = True
    elif param == 'err':
        ok = False
    else:
        ok = random.choice((True, False))

    expr, value, variables = genexpr.ExprGenerator.generate(ok)

    with open('run-arith.sh', 'w') as f:
        print('#!/bin/bash', file=f)
        print(file=f)
        print('go build -o @BASENAME@ @BASENAME@.go', file=f)
        print(f"./@BASENAME@ '{expr}'", file=f)

    with open('input.txt', 'w') as f:
        print(*variables.values(), sep='\n', file=f)

    with open('expected-output.txt', 'w') as f:
        print(value if ok else 'error', file=f)


if __name__=='__main__':
    main()
