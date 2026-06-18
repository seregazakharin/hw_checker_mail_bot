#!/usr/bin/env python3

import sys


def main():
    mode, *params = get_params()
    if mode == 'frame':
        frame(*params)
    elif mode == 'check':
        check(*params)
    else:
        print("Usage: frame <height> <width> <text>")


def get_params():
    if len(sys.argv) >= 4 and sys.argv[1] == '--check':
        left = sys.argv[2]
        right = sys.argv[3]
        return 'check', left, right
    elif len(sys.argv) >= 4:
        height = int(sys.argv[1])
        width = int(sys.argv[2])
        text = sys.argv[3]
        return 'frame', height, width, text
    else:
        return 'error',


def frame(height, width, text):
    if width < len(text) + 2 or height < 3:
        print('Error')
        return

    lines_before = (height + 1) // 2
    lines_after = height - lines_before
    spaces = width - 2 - len(text)
    spaces_before = spaces // 2
    spaces_after = spaces - spaces_before

    empty = ['*' + ' ' * (width - 2) + '*']
    print('*' * width,
          *(empty * (lines_before - 2)),
          '*' + ' ' * spaces_before + text + ' ' * spaces_after + '*',
          *(empty * (lines_after - 1)),
          '*' * width,
          sep='\n')


def check(left, right):
    left = load_file(left)
    right = load_file(right)
    sys.exit(0 if left == right else 1)


def load_file(name):
    with open(name) as f:
        return '\n'.join(line.rstrip() for line in f).rstrip()


if __name__ == '__main__':
    main()
