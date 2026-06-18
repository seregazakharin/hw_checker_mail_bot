#!/usr/bin/env python3

import sys


def main():
    if len(sys.argv) < 3:
        print('same-formula.py file1 file2', file=sys.stderr)
        return 2

    left = tokenize(sys.argv[1])
    right = tokenize(sys.argv[2])

    if 'ERROR' in left + right:
        return 1

    if left == right:
        return 0

    for error in ([('syntax', 'error')], [('cycle',)]):
        if error in (left, right):
            return 1

    if multiset(left) != multiset(right):
        return 1

    return 0 if sanity(left) and sanity(right) else 1


def tokenize(filename):
    with open(filename) as f:
        return list(map(tokenize_line, f))


def tokenize_line(line):
    tokens = []

    while len(line) > 0:
        if line[0].isspace():
            line = line.lstrip()
        elif line[0] in '+-/*()=,':
            tokens.append(line[0])
            line = line[1:]
        elif line[0].isdigit():
            number = ''
            while len(line) > 0 and line[0].isdigit():
                number += line[0]
                line = line[1:]
            tokens.append(number)
        elif line[0].isalpha():
            word = ''
            while len(line) > 0 and line[0].isalnum():
                word += line[0]
                line = line[1:]
            tokens.append(word)
        else:
            return 'ERROR'

    return tuple(tokens)


def multiset(lines):
    ms = {}
    for line in lines:
        ms[line] = ms.get(line, 0) + 1
    return sorted(ms.items())


is_word = lambda token: token[0].isalpha()
filter_words = lambda tokens: set(filter(is_word, tokens))


def sanity(lines):
    known_vars = set()
    for line in lines:
        eq = line.index('=')
        left, right = line[:eq], line[eq + 1:]
        left_vars, right_vars = map(filter_words, (left, right))

        if right_vars - known_vars:
            print('Неопределённые переменные:', *(right_vars - known_vars),
                    file=sys.stderr)
            return False

        if left_vars & known_vars:
            print('Повторное определение переменных:', *(left_vars & known_vars),
                    file=sys.stderr)
            return False

        known_vars |= left_vars

    return True



if __name__ == '__main__':
    sys.exit(main())
