#!/usr/bin/env python3

import sys

if len(sys.argv) == 1:
    print('Usage:\n   valid-unicode.py file-to-check.txt', file=sys.stderr)
    sys.exit(2)

try:
    with open(sys.argv[1]) as f:
        f.read()
        sys.exit(0)
except UnicodeDecodeError:
    sys.exit(1)
