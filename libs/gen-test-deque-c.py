#!/usr/bin/env python3

import enum
import random
import sys


MAXVALABS = 2 * 10**9 - 1
MAXOPS = 100000


parsenum = lambda val, max_: min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res


# Отладочная печать оставлена намеренно

class Deque:
    def __init__(self):
        self.values = [None]
        self.head = 0
        self.tail = -1

    def is_empty(self):
        return self.head > self.tail

    def lenqueue(self, value):
        # print("LENQ", self.values, self.head, self.tail, value)
        if self.head == 0:
            ext = len(self.values)
            self.values = [None] * ext + self.values
            self.head += ext
            self.tail += ext
        self.head -= 1
        self.values[self.head] = value

    def renqueue(self, value):
        # print("RENQ", self.values, self.head, self.tail, value)
        self.tail += 1
        if self.tail == len(self.values):
            self.values.append(value)
        else:
            self.values[self.tail] = value

    def ldeque(self):
        # print("LDEQ", self.values, self.head, self.tail)
        assert not self.is_empty()
        value = self.values[self.head]
        self.values[self.head] = None
        self.head += 1
        assert value is not None
        return value

    def rdeque(self):
        # print("RDEQ", self.values, self.head, self.tail)
        assert not self.is_empty()
        value = self.values[self.tail]
        self.values[self.tail] = None
        self.tail -= 1
        assert value is not None
        return value


class Command(enum.Enum):
    LENQ = enum.auto()
    RENQ = enum.auto()
    LDEQ = enum.auto()
    RDEQ = enum.auto()
    EMPTY = enum.auto()


ALL_COMMANDS = tuple(Command)
EMPTY_COMMANDS = (Command.LENQ, Command.EMPTY, Command.RENQ, Command.EMPTY)
GROW_COMMANDS = (Command.LENQ, Command.RENQ) * 5 + (Command.EMPTY,) * 2
DROP_COMMANDS = (Command.LDEQ, Command.RDEQ) * 5 + (Command.EMPTY,) * 2


def interpret_command(commands, answers, queue, cmd):
    if cmd == Command.LENQ:
        value = random.randint(-MAXVALABS, +MAXVALABS)
        queue.lenqueue(value)
        commands.append(f"LENQ {value}")
    elif cmd == Command.RENQ:
        value = random.randint(-MAXVALABS, +MAXVALABS)
        queue.renqueue(value)
        commands.append(f"RENQ {value}")
    elif cmd == Command.LDEQ:
        commands.append(cmd.name)
        answers.append(queue.ldeque())
    elif cmd == Command.RDEQ:
        commands.append(cmd.name)
        answers.append(queue.rdeque())
    else:
        assert cmd == Command.EMPTY

        if commands and commands[-1] == cmd.name:
            return

        commands.append(cmd.name)
        answers.append("true" if queue.is_empty() else "false")


def generate_random(n):
    queue = Deque()
    commands = []
    answers = []

    while len(commands) < n:
        avail = EMPTY_COMMANDS if queue.is_empty() else ALL_COMMANDS
        cmd = random.choice(avail)
        interpret_command(commands, answers, queue, cmd)

    commands.append("END")

    return commands, answers


def generate_depth(n):
    queue = Deque()
    commands = []
    answers = []

    while len(commands) < n / 2:
        cmd = random.choice(GROW_COMMANDS)
        interpret_command(commands, answers, queue, cmd)

    while len(commands) < n:
        avail = EMPTY_COMMANDS if queue.is_empty() else DROP_COMMANDS
        cmd = random.choice(avail)
        interpret_command(commands, answers, queue, cmd)

    commands.append("END")

    return commands, answers


param = sys.argv[-1]
if param.startswith("r"):
    generate = generate_random
    param = param[1:]
elif param.startswith("d"):
    generate = generate_depth
    param = param[1:]
else:
    generate = random.choice((generate_random, generate_depth))


if param.isdigit():
    nops = parsenum(param, MAXOPS)
elif param == "max":
    nops = MAXOPS
else:
    nops = gen_exp_in_range(MAXOPS)


commands, answers = generate(nops)


with open("input.txt", "w") as f:
    print(*commands, sep="\n", file=f)

with open("expected-output.txt", "w") as f:
    print(*answers, sep="\n", file=f)
