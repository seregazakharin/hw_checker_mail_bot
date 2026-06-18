#!/usr/bin/env python3

import enum
import random
import sys


MAXVALABS = 2*10**9 - 1
MAXOPS = 100000


parsenum = lambda val, max_: min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


class Queue:
    def __init__(self):
        self.values = []
        self.next = 0

    def is_empty(self):
        return self.next == len(self.values)

    def enqueue(self, value):
        self.values.append(value)

    def dequeue(self):
        assert not self.is_empty()
        value = self.values[self.next]
        self.next += 1
        return value


class Command(enum.Enum):
    ENQ = enum.auto()
    DEQ = enum.auto()
    EMPTY = enum.auto()


ALL_COMMANDS = tuple(Command)
EMPTY_COMMANDS = (Command.ENQ, Command.EMPTY)
GROW_COMMANDS = (Command.ENQ,) * 5 + (Command.EMPTY,)
DROP_COMMANDS = (Command.DEQ,) * 5 + (Command.EMPTY,)


def interpret_command(commands, answers, queue, cmd):
    if cmd == Command.ENQ:
        value = random.randint(-MAXVALABS, +MAXVALABS)
        queue.enqueue(value)
        commands.append(f'ENQ {value}')
    elif cmd == Command.DEQ:
        commands.append(cmd.name)
        answers.append(queue.dequeue())
    else:
        assert cmd == Command.EMPTY

        if commands and commands[-1] == cmd.name:
            return

        commands.append(cmd.name)
        answers.append('true' if queue.is_empty() else 'false')


def generate_random(n):
    queue = Queue()
    commands = []
    answers = []

    while len(commands) < n:
        avail = EMPTY_COMMANDS if queue.is_empty() else ALL_COMMANDS
        cmd = random.choice(avail)
        interpret_command(commands, answers, queue, cmd)

    commands.append('END')

    return commands, answers


def generate_depth(n):
    queue = Queue()
    commands = []
    answers = []

    while len(commands) < n / 2:
        cmd = random.choice(GROW_COMMANDS)
        interpret_command(commands, answers, queue, cmd)

    while len(commands) < n:
        avail = EMPTY_COMMANDS if queue.is_empty() else DROP_COMMANDS
        cmd = random.choice(avail)
        interpret_command(commands, answers, queue, cmd)

    commands.append('END')

    return commands, answers


param = sys.argv[-1]
if param.startswith('r'):
    generate = generate_random
    param = param[1:]
elif param.startswith('d'):
    generate = generate_depth
    param = param[1:]
else:
    generate = random.choice((generate_random, generate_depth))


if param.isdigit():
    nops = parsenum(param, MAXOPS)
elif param == 'max':
    nops = MAXOPS
else:
    nops = gen_exp_in_range(MAXOPS)


commands, answers = generate(nops)


with open('input.txt', 'w') as f:
    print(*commands, sep='\n', file=f)

with open('expected-output.txt', 'w') as f:
    print(*answers, sep='\n', file=f)
