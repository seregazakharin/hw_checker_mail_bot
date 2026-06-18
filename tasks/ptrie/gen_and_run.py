#!/usr/bin/env python3

import collections
import random
import sys


MAX_OPS = 10 * 1000

LEN_LIMIT_SMALL = 100
LEN_LIMIT_BIG   = 3000
LEN_LIMIT_HUGE  = 100 * 1000

ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
TERMINATOR = '`'
NARCS = len(ALPHABET) + 1

assert ord('`') + 1 == ord('a')

get_arc_no = lambda string: ord(string[0]) - ord('`')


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


class Heap:
    memory = []

    @staticmethod
    def alloc(class_, *args, **kwargs):
        obj = class_(*args, **kwargs)
        obj.memory_index = len(Heap.memory)
        Heap.memory.append(obj)
        return obj

    @staticmethod
    def free(obj):
        assert hasattr(obj, 'memory_index')
        assert obj is Heap.memory[obj.memory_index]
        assert Heap.memory

        if obj is not Heap.memory[-1]:
            Heap.memory[-1].memory_index = obj.memory_index
            Heap.memory[obj.memory_index] = Heap.memory[-1]

        Heap.memory.pop()

    @staticmethod
    def any_object():
        index = random.randrange(len(Heap.memory))
        return Heap.memory[index]


class Trie:
    def __init__(self, label, prefix_len):
        self.label = label
        self.prefix_len = prefix_len
        self.parent = None
        if label and label[-1] == TERMINATOR:
            self.arcs = None
            self.ndescendants = 1
        else:
            self.arcs = [None] * NARCS
            self.ndescendants = 0
        self.nchildren = 0

    def is_leaf(self):
        return self.arcs == None

    def string(self):
        if self.parent:
            prefix = self.parent.string()
        else:
            prefix = ''

        result = prefix + self.label
        assert self.prefix_len == len(result)
        return result

    def link(self, parent, trie):
        self.parent = parent
        if not parent:
            self.prefix_len = len(self.label)
            return self
        else:
            arc_no = get_arc_no(self.label)
            parent.nchildren += abs(parent.arcs[arc_no] == None)
            parent.arcs[arc_no] = self
            self.prefix_len = parent.prefix_len + len(self.label)
            return trie

    def split_my_arc(self, pos, trie):
        assert pos != 0 and pos != len(self.label)
        parent_prefix = self.parent.prefix_len if self.parent else 0
        split = Heap.alloc(Trie, self.label[:pos], parent_prefix + pos)
        split.ndescendants = self.ndescendants
        self.label = self.label[pos:]
        trie = split.link(self.parent, trie)
        trie = self.link(split, trie)
        return trie, split

    def inc_descendants(self, delta):
        while self:
            self.ndescendants += delta
            self = self.parent

    def delete_me(self, trie):
        # обозначения из слайдов лекции, слайд 103
        l = self.label
        y = self.parent
        Heap.free(self)
        if y == None:
            return None
        else:
            arc_no = get_arc_no(self.label)
            y.arcs[arc_no] = None
            y.nchildren -= 1
            if y.nchildren > 1:
                return trie
            z = [arc for arc in y.arcs if arc != None][0]
            z.label = y.label + z.label
            trie = z.link(y.parent, trie)
            Heap.free(y)
            return trie


def gen_string(limit):
    if limit == 1:
        return TERMINATOR
    length = gen_exp_in_range(limit - 1)
    return ''.join(random.choices(ALPHABET, k=length)) + TERMINATOR


ALL_COMMANDS = ('INSERT', 'DELETE', 'PREFIX')
GROW_COMMANDS = ('INSERT', 'PREFIX')
SHRINK_COMMANDS = ('DELETE', 'PREFIX')


def generate_random(nops, len_limit):
    commands = []
    answers = []
    trie = None

    while len(commands) < nops:
        cmd = random.choice(ALL_COMMANDS)

        if cmd == 'INSERT':
            trie = generate_insert(trie, len_limit, commands)
        elif cmd == 'DELETE':
            trie = generate_delete(trie, commands)
        else:
            assert cmd == 'PREFIX'
            generate_prefix(trie, len_limit, commands, answers)

    return commands, answers


def generate_depth(nops, len_limit):
    commands = []
    answers = []
    trie = None

    while len(commands) < nops // 2:
        cmd = random.choice(GROW_COMMANDS)

        if cmd == 'INSERT':
            trie = generate_insert(trie, len_limit, commands)
        else:
            assert cmd == 'PREFIX'
            generate_prefix(trie, len_limit, commands, answers)

    while len(commands) < nops:
        cmd = random.choice(SHRINK_COMMANDS if trie else ALL_COMMANDS)

        if cmd == 'INSERT':
            trie = generate_insert(trie, len_limit, commands)
        elif cmd == 'DELETE':
            trie = generate_delete(trie, commands)
        else:
            assert cmd == 'PREFIX'
            generate_prefix(trie, len_limit, commands, answers)

    return commands, answers


def generate_insert(trie, len_limit, commands):
    if trie == None:
        string = gen_string(len_limit)
        commands.append(('INSERT', string[:-1]))
        return Heap.alloc(Trie, string, len(string))

    # eXist / Split arc / new Branch in node
    how = random.choice('xssssssssssbb')
    if how == 'x':
        while True:
            node = Heap.any_object()
            if node.is_leaf():
                break

        string = node.string()[:-1]
        commands.append(('INSERT', string))
        return trie

    if how == 's' or trie.is_leaf():
        node = Heap.any_object()
        label = node.label
        if len(label) == 1:
            # команду новую не генерируем, оставляем бор как есть
            return trie

        pos = random.randint(1, len(label) - 1)
        if node.prefix_len - len(label) + pos == len_limit - 1:
            # команду новую не генерируем, оставляем бор как есть
            # в этом случае мы просто не сможем породить новый ключ,
            # зациклимся
            return trie
        trie, node = node.split_my_arc(pos, trie)
    else:
        assert how == 'b'
        while True:
            node = Heap.any_object()
            if not node.is_leaf():
                break

    if node.nchildren == NARCS:
        # команду новую не генерируем, оставляем бор как есть
        return trie

    prefix_len = node.prefix_len
    len_limit -= prefix_len
    while True:
        string = gen_string(len_limit)
        if node.arcs[get_arc_no(string)] == None:
            break
    new_node = Heap.alloc(Trie, string, prefix_len + len(string))
    trie = new_node.link(node, trie)
    node.inc_descendants(+1)
    commands.append(('INSERT', new_node.string()[:-1]))
    return trie


def generate_delete(trie, commands):
    if trie == None:
        # команду новую не генерируем, оставляем бор как есть
        return trie

    while True:
        node = Heap.any_object()
        if node.is_leaf():
            break

    string = node.string()[:-1]
    node.inc_descendants(-1)
    trie = node.delete_me(trie)
    commands.append(('DELETE', string))
    return trie


def generate_prefix(trie, len_limit, commands, answers):
    if trie == None:
        string = gen_string(len_limit)[:-1]
        commands.append(('PREFIX', string))
        answers.append(0)
        return

    how = random.choice('xxxn')  # eXist / Not exist
    if how == 'x':
        node = Heap.any_object()
        label_len = len(node.label)

        how = random.choice('sn')  # Split arc / prefix from Node
        if how == 's' and label_len >= 2:
            cut = random.randint(1, label_len - 1)
            string = node.string()[:-cut]
        else:
            string = node.string()

        if string and string[-1] == TERMINATOR:
            string = string[:-1]
            if node.label == TERMINATOR and node.parent:
                node = node.parent

        answer = node.ndescendants
    else:
        string = gen_string(len_limit)[:-1]
        cur_string = string
        cur_node = trie
        answer = 0
        while cur_node:
            if cur_node and cur_node.label.startswith(cur_string):
                answer = cur_node.ndescendants
                break

            if cur_node and cur_string.startswith(cur_node.label):
                cur_string = cur_string[len(cur_node.label):]
                arc_no = get_arc_no(cur_string)
                cur_node = cur_node.arcs[arc_no]
            else:
                break

    commands.append(('PREFIX', string))
    answers.append(answer)


param = sys.argv[-1]
if param.startswith('s'):
    param = param[1:]
    len_limit = LEN_LIMIT_SMALL
elif param.startswith('b'):
    param = param[1:]
    len_limit = LEN_LIMIT_BIG
elif param.startswith('h'):
    param = param[1:]
    len_limit = LEN_LIMIT_HUGE
else:
    len_limit = random.choice([LEN_LIMIT_SMALL, LEN_LIMIT_BIG, LEN_LIMIT_HUGE])

if param.startswith('r'):
    param = param[1:]
    generate = generate_random
elif param.startswith('d'):
    param = param[1:]
    generate = generate_depth
else:
    generate = random.choice([generate_random, generate_depth])

nops = parsenum(param, MAX_OPS)
commands, answers = generate(nops, len_limit)

with open('input.txt', 'w') as f:
    for command in commands:
        print(*command, file=f)
    print('END', file=f)

with open('expected-output.txt', 'w') as f:
    columns = 35
    for i in range(0, len(answers), columns):
        print(*answers[i:i+columns], file=f)
