#!/usr/bin/env python3

import rankdict
import sys


commands = rankdict.generate(sys.argv[-1])

with open('input.txt', 'w') as f:
    for cmd, item in commands:
        if cmd == rankdict.Command.INSERT:
            print('INSERT', item.key, item.value, file=f)
        elif cmd == rankdict.Command.LOOKUP:
            print('LOOKUP', item.key, file=f)
        elif cmd == rankdict.Command.DELETE:
            print('DELETE', item.key, file=f)
        else:
            assert cmd == rankdict.Command.RANK_SEARCH
            print('SEARCH', item.rank, file=f)
    print('END', file=f)

with open('expected-output.txt', 'w') as f:
    for cmd, item in commands:
        if cmd == rankdict.Command.LOOKUP:
            print(item.value, file=f)
        elif cmd == rankdict.Command.RANK_SEARCH:
            print(item.value, file=f)
