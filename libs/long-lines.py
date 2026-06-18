#!/usr/bin/env python3

import sys


MAX_LEN = 120


def main():
    if len(sys.argv) == 1:
        check(sys.stdin)
    else:
        for filename in sys.argv[1:]:
            with open(filename) as f:
                check(f)
    sys.exit(1)


def check(stream):
    for line in stream:
        if len(line.rstrip('\n')) > MAX_LEN:
            sys.exit(0)


if __name__ == '__main__':
    main()
