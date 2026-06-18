#!/usr/bin/env python3

import sys

if len(sys.argv) == 1:
    print('Usage:\n   valid-unicode.py file-to-check.txt', file=sys.stderr)
    sys.exit(2)

with open(sys.argv[1]) as f:
    for char in f.read():
        if not (32 <= ord(char) <= 127 or char in '\t\n\r'):
            sys.exit(1)
sys.exit(0)
