#!/usr/bin/env python3

import collections
import enum
import functools
import random
import sys


ARG_MIN = -10**9 + 1
ARG_MAX = +10**9 - 1
VAL_MIN = -2**31
VAL_MAX = +2**31 - 1
MAXOPS = 123456


parsenum = lambda val, max_: max_ if val=='max' else min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (20 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


class StackChange(collections.namedtuple('StackChange', 'before after op')):
    def is_drop(self):
        return self.before > self.after
    def is_grow(self):
        return self.before < self.after


class Command(enum.Enum):
    CONST = StackChange(0, 1, None)
    ADD = StackChange(2, 1, int.__add__)
    SUB = StackChange(2, 1, int.__sub__)
    MUL = StackChange(2, 1, int.__mul__)
    # -7 // 3 == -3,  int(-7 / 3) == -2
    DIV = StackChange(2, 1, lambda x, y: 2**32 if y == 0 else int(x / y))
    MAX = StackChange(2, 1, max)
    MIN = StackChange(2, 1, min)
    NEG = StackChange(1, 1, int.__neg__)
    DUP = StackChange(1, 2, None)
    SWAP = StackChange(2, 2, None)


ALL_COMMANDS = tuple(Command)
DROP_COMMANDS = tuple(cmd for cmd in Command if cmd.value.is_drop())
GROW_COMMANDS = tuple(cmd for cmd in Command if cmd.value.is_grow())
NOT_GROW_COMMANDS = tuple(cmd for cmd in Command if not cmd.value.is_grow())


def choice_command(avail, stack):
    new_value = None
    while True:
        cmd = random.choice(avail)

        if len(stack) < cmd.value.before:
            continue

        if cmd.value.op:
            assert cmd.value.after == 1
            args = stack[:-cmd.value.before - 1:-1]
            new_value = cmd.value.op(*args)
            if new_value < VAL_MIN or VAL_MAX < new_value:
                continue
        elif cmd == Command.CONST:
            new_value = random.randint(ARG_MIN, ARG_MAX)

        return cmd, new_value


def balanced_avail(stack, commands, n):
    if len(stack) == 1 and n - len(commands) == 1:
        return [Command.NEG]
    elif len(stack) == n - len(commands):
        return NOT_GROW_COMMANDS
    elif len(stack) - 1 == n - len(commands):
        return DROP_COMMANDS
    else:
        return ALL_COMMANDS


def depth_avail(stack, commands, n):
    if len(commands) < n // 2 - 1:
        return GROW_COMMANDS
    else:
        return balanced_avail(stack, commands, n)


def generate_base(n, gen_avail, command_set = set()):
    stack = []
    commands = []

    while len(commands) < n:
        avail = gen_avail(stack, commands, n)
        cmd, new_value = choice_command(avail, stack)

        if cmd == Command.CONST:
            stack.append(new_value)
        elif cmd == Command.DUP:
            stack.append(stack[-1])
        elif cmd == Command.SWAP:
            stack[-2], stack[-1] = stack[-1], stack[-2]
        else:
            assert cmd.value.op
            stack[-cmd.value.before:] = [new_value]

        if cmd == Command.CONST:
            commands.append(f'CONST {new_value}')
        else:
            commands.append(cmd.name)

        command_set.add(cmd)

    assert len(stack) == 1
    return stack[0], commands


def generate_all_set(n, gen_avail):
    while True:
        command_set = set()
        res, commands = generate_base(n, gen_avail, command_set=command_set)
        if len(command_set) == len(Command):
            return res, commands


def want_interest(func):
    def generate_interest(n, gen_avail):
        res = 0
        while -3 <= res <= 3:
            res, commands = func(n, gen_avail)
        return res, commands

    return generate_interest


generate = generate_base

param = sys.argv[-1]
if param.startswith('a'):
    param = param[1:]
    generate = generate_all_set

if param.startswith('i'):
    param = param[1:]
    generate = want_interest(generate)

if param.startswith('b'):
    param = param[1:]
    avail = balanced_avail
elif param.startswith('d'):
    param = param[1:]
    avail = depth_avail
else:
    avail = random.choice([balanced_avail, depth_avail])

if param.isdigit() or param == 'max':
    nops = parsenum(param, MAXOPS)
else:
    nops = gen_exp_in_range(MAXOPS)


res, commands = generate(nops, avail)


with open('input.txt', 'w') as f:
    print(*commands, sep='\n', file=f)
    print("END", file=f)

with open('expected-output.txt', 'w') as f:
    print(res, file=f)
