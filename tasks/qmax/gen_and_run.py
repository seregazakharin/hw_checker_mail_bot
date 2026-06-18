#!/usr/bin/env python3

import enum
import random
import sys


MAXVALABS = 2*10**9 - 1
MAXOPS = 300000


def parsenum(val, maxval):
    if val == 'max':
        return maxval

    try:
        return min(int(float(val)), maxval)
    except ValueError:
        return gen_exp_in_range(maxval)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


class StackMax:
    def __init__(self):
        self.values = []

    def is_empty(self):
        return len(self.values) == 0

    def push(self, value):
        if self.is_empty():
            self.values.append((value, value))
        else:
            self.values.append((value, max(value, self.maximum())))

    def pop(self):
        return self.values.pop()[0]

    def maximum(self):
        return self.values[-1][1]

    def __len__(self):
        return len(self.values)


class QueueMax:
    def __init__(self):
        self.head = StackMax()
        self.tail = StackMax()

    def is_empty(self):
        return self.head.is_empty() and self.tail.is_empty()

    def enqueue(self, value):
        self.tail.push(value)

    def dequeue(self):
        if self.head.is_empty():
            while not self.tail.is_empty():
                self.head.push(self.tail.pop())
        return self.head.pop()

    def maximum(self):
        if self.head.is_empty():
            return self.tail.maximum()
        elif self.tail.is_empty():
            return self.head.maximum()
        else:
            return max(self.head.maximum(), self.tail.maximum())


class Command(enum.Enum):
    ENQ = enum.auto()
    DEQ = enum.auto()
    MAX = enum.auto()
    EMPTY = enum.auto()
    DROPS = enum.auto()


ALL_COMMANDS = (Command.ENQ, Command.DEQ, Command.MAX, Command.EMPTY)
EMPTY_COMMANDS = (Command.ENQ, Command.EMPTY)
FILL_COMMANDS = (Command.ENQ,) * 200 + (Command.MAX,) * 500 + (Command.DROPS,)


def random_avail(queue):
    return EMPTY_COMMANDS if queue.is_empty() else ALL_COMMANDS


def depth_avail(queue):
    return EMPTY_COMMANDS if queue.is_empty() else FILL_COMMANDS


def random_generate(n, gen_avail):
    queue = QueueMax()
    commands = []
    answers = []

    while len(commands) < n:
        avail = gen_avail(queue)
        cmd = random.choice(avail)

        if cmd == Command.ENQ:
            value = random.randint(-MAXVALABS, +MAXVALABS)
            queue.enqueue(value)
            commands.append(f'ENQ {value}')
        elif cmd == Command.DEQ:
            commands.append(cmd.name)
            answers.append(queue.dequeue())
        elif cmd == Command.MAX or cmd == Command.EMPTY:
            if commands and commands[-1] == cmd.name:
                continue

            commands.append(cmd.name)

            if cmd == Command.MAX:
                answers.append(queue.maximum())
            else:
                assert cmd == Command.EMPTY
                answers.append('true' if queue.is_empty() else 'false')
        else:
            assert cmd == Command.DROPS

            drop = 40
            while drop > 0 and not queue.is_empty() and len(commands) < n:
                commands.append('DEQ')
                answers.append(queue.dequeue())
                drop -= 1

    return commands, answers


def rising_generate(n, sign):
    STEP = 100
    start_val_abs = MAXVALABS // STEP
    value = random.randint(-STEP, +STEP)

    queue = QueueMax()
    commands = []
    answers = []
    inserts = n // 2

    while len(commands) < n:
        if inserts > 0:
            value += sign * random.randint(0, STEP)
            commands.append(f'ENQ {value}')
            queue.enqueue(value)
            inserts -= 1
            if sign > 0:
                commands.append('MAX')
                answers.append(queue.maximum())
        else:
            if queue.is_empty():
                commands.append('EMPTY')
                answers.append('true')
            else:
                commands.append('DEQ')
                answers.append(queue.dequeue())

            if sign < 0 and len(commands) < n:
                if queue.is_empty():
                    commands.append('EMPTY')
                    answers.append('true')
                else:
                    commands.append('MAX')
                    answers.append(queue.maximum())

    return commands, answers


def equal_generate(n, _):
    queue = QueueMax()
    commands = []
    answers = []
    value = random.randint(-MAXVALABS, +MAXVALABS)

    while len(commands) < n / 3:
        commands.append(f'ENQ {value}')
        queue.enqueue(value)

    while len(commands) < n:
        if queue.is_empty():
            commands.append('EMPTY')
            answers.append('true')
        else:
            commands.append('MAX')
            answers.append(queue.maximum())
            commands.append('DEQ')
            answers.append(queue.dequeue())

    return commands, answers


param = sys.argv[-1]

if param.startswith('a'):
    param = param[1:]
    generate = random_generate
    gen_param = random_avail
elif param.startswith('d'):
    param = param[1:]
    generate = random_generate
    gen_param = depth_avail
elif param.startswith('r'):
    param = param[1:]
    generate = rising_generate
    gen_param = +1
elif param.startswith('f'):
    param = param[1:]
    generate = rising_generate
    gen_param = -1
elif param.startswith('f'):
    param = param[1:]
    generate = rising_generate
    gen_param = -1
elif param.startswith('q'):
    param = param[1:]
    generate = equal_generate
    gen_param = None
else:
    generate = random.choice([random_generate, rising_generate, equal_generate])
    if generate == random_generate:
        gen_param = random.choice([random_avail, depth_avail])
    elif generate == rising_generate:
        gen_param = random.choice([+1, -1])
    else:
        gen_param = None

nops = parsenum(param, MAXOPS)
commands, answers = generate(nops, gen_param)


with open('input.txt', 'w') as f:
    print(*commands, sep='\n', file=f)
    print('END', file=f)

with open('expected-output.txt', 'w') as f:
    print(*answers, sep='\n', file=f)
