import collections
import enum
import random
import sys


VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'
MAXOPS = 100*1000
MAXVALABS = 10**9 - 1
MAXWORDLEN = 9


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


def gen_word():
    word = ''
    while len(word) < MAXWORDLEN:
        v = random.choice(VOWELS)
        c = random.choice(CONSONANTS)
        syllable = random.choice([v, c, v + c, c + v] * 9 + [' '] * 7)
        if syllable == ' ':
            if word == '':
                continue
            else:
                break
        word += syllable

    return word[:MAXWORDLEN]


class Item(collections.namedtuple('Item', 'key value rank')):
    @staticmethod
    def random():
        key = random.randint(-MAXVALABS, +MAXVALABS)
        value = gen_word()
        return Item(key, value, 0)

    def with_rank(self, rank):
        return Item(self.key, self.value, rank)


class Tree(collections.namedtuple('Tree', 'item left right')):
    class Exist(Exception):
        pass

    def item_by_rank(self, rank):
        if rank < self.item.rank:
            return self.left.item_by_rank(rank)
        elif rank > self.item.rank:
            return self.right.item_by_rank(rank - self.item.rank - 1)
        else:
            return self.item

    def random_rank(self):
        return random.randrange(size(self))

    def random_item(self):
        item_rank = self.random_rank()
        item = self.item_by_rank(item_rank)
        return item.with_rank(item_rank)


def size(t):
    s = 0
    while t != None:
        s += t.item.rank + 1
        t = t.right
    return s


def insert(t, item):
    if t == None:
        return Tree(item.with_rank(0), None, None)
    elif item.key < t.item.key:
        left = insert(t.left, item)
        root_item = t.item.with_rank(t.item.rank + 1)
        return Tree(root_item, left, t.right)
    elif item.key > t.item.key:
        right = insert(t.right, item)
        return Tree(t.item, t.left, right)
    else:
        raise Tree.Exist


def delete(t, rank):
    assert t != None
    if rank < t.item.rank:
        left = delete(t.left, rank)
        root_item = t.item.with_rank(t.item.rank - 1)
        return Tree(root_item, left, t.right)
    elif rank > t.item.rank:
        right = delete(t.right, rank - t.item.rank - 1)
        return Tree(t.item, t.left, right)
    elif t.left == None and t.right == None:
        return None
    elif t.left == None:
        return t.right
    elif t.right == None:
        return t.left
    else:
        next_ = t.right.item_by_rank(0)
        right = delete(t.right, 0)
        root_item = next_.with_rank(t.item.rank)
        return Tree(root_item, t.left, right)


class FuncWrapper:
    def __init__(self, func):
        self.func = func

    def __call__(self, cmd, tree, commands):
        return self.func(cmd, tree, commands)


class Command(enum.Enum):
    def __insert(cmd, tree, commands):
        while True:
            try:
                item = Item.random()
                tree = insert(tree, item)
                break
            except Tree.Exist:
                pass
        commands.append((cmd, item))
        return tree

    def __pick(cmd, tree, commands):
        item = tree.random_item()
        commands.append((cmd, item))
        return tree

    def __delete(cmd, tree, commands):
        assert cmd == Command.DELETE
        rank = tree.random_rank()
        item = tree.item_by_rank(rank)
        commands.append((cmd, item))
        return delete(tree, rank)

    INSERT = FuncWrapper(__insert)
    LOOKUP = FuncWrapper(__pick)
    DELETE = FuncWrapper(__delete)
    RANK_SEARCH = FuncWrapper(__pick)

    def perform(self, tree, commands):
        return self.value(self, tree, commands)


ALL_COMMANDS = tuple(Command)
GROW_COMMANDS = (Command.INSERT,) * 10 + (Command.LOOKUP, Command.RANK_SEARCH)
SHRINK_COMMANDS = (Command.DELETE,) * 10 + (Command.LOOKUP, Command.RANK_SEARCH)


def random_command(tree, cmd_set):
    return random.choice(cmd_set) if tree else Command.INSERT


def gen_random_commands(nops):
    commands = []
    tree = None

    while len(commands) < nops:
        cmd = random_command(tree, ALL_COMMANDS)
        tree = cmd.perform(tree, commands)

    return commands


def gen_depth_commands(nops):
    commands = []
    tree = None

    while len(commands) < nops // 2:
        cmd = random_command(tree, GROW_COMMANDS)
        tree = cmd.perform(tree, commands)

    while len(commands) < nops:
        cmd = random_command(tree, SHRINK_COMMANDS)
        tree = cmd.perform(tree, commands)

    return commands


def generate(param):
    if param.startswith('r'):
        param = param[1:]
        gen_function = gen_random_commands
    elif param.startswith('d'):
        param = param[1:]
        gen_function = gen_depth_commands
    elif param.startswith('a'):
        param = param[1:]
        def gen_function(nops):
            while True:
                commands = gen_random_commands(nops)
                uniq = set(cmd for cmd, item in commands)
                if len(uniq) == len(Command):
                    return commands
    else:
        gen_function = random.choice([gen_random_commands, gen_depth_commands])

    nops = parsenum(param, MAXOPS)
    return gen_function(nops)
