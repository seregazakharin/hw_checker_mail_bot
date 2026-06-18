import random


VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'
DIGITS = '0123456789'
BAD_CHARS = '!#$%^&[]{}?;:'

MIN_VALUE = -2**31
MAX_VALUE = 2**31 - 1


def gen_syllable(digits):
    syllables = [random.choice(VOWELS),
                 random.choice(VOWELS) + random.choice(CONSONANTS),
                 random.choice(CONSONANTS) + random.choice(VOWELS),
                 random.choice(CONSONANTS)]
    if digits:
        syllables.append(random.choice(DIGITS))
    return random.choice(syllables)


def gen_word():
    nsyllables = random.randint(0, 5)
    word = gen_syllable(digits=False)
    for _ in range(nsyllables):
        word += gen_syllable(digits=True)
    return word


def gen_token_string(ntokens, ok):
    tokens = []
    tags = []

    op_names = {
        '+': 'PLUS', '-': 'MINUS', '*': 'MUL', '/': 'DIV',
        '(': 'LPAREN', ')': 'RPAREN'
    }

    while len(tokens) < ntokens:
        value = random.choice('env+-*/()')
        if value == 'n':
            value = str(random.randint(0, MAX_VALUE))
            tokens.append('@' + value + '@')
            tags.append(('NUMBER', value))
        elif value == 'v':
            value = gen_word()
            tokens.append('@' + value + '@')
            tags.append(('VAR', value))
        elif value == 'e':
            if not ok:
                tokens.append(random.choice(BAD_CHARS))
                tags.append(('ERROR', None))
        else:
            tokens.append(value)
            tags.append((op_names[value], value))

    text = join_tokens(tokens)
    return text, tags


def join_tokens(tokens):
    spaces = lambda: ' ' * random.randint(0, 2)
    text = spaces()

    for token in tokens:
        text += token + spaces()

    text = text.replace('@@', ' ')
    text = text.replace('@', '')
    return text


class DepthError(Exception):
    pass


def dec_depth(depth):
    if depth:
        return depth - 1
    else:
        raise DepthError()


def overflow(value):
    if MIN_VALUE <= value <= MAX_VALUE:
        return value
    else:
        raise OverflowError()


class ExprGenerator:
    def __init__(self):
        self.variables = {}

    @staticmethod
    def generate(ok=True):
        while True:
            try:
                eg = ExprGenerator()
                tokens, value = eg.e(20)
                if not ok:
                    error = random.choice('di')
                    if error == 'd':
                        index = random.randrange(len(tokens))
                        # частный случай: x - …, удаляется tokens[0],
                        # получается - … — унарный минус, т.е. корректная
                        # строка.
                        if index == 0 and len(tokens) >= 2 and tokens[1] == '-':
                            continue
                        del tokens[index]
                    else:
                        index = random.randrange(len(tokens) + 1)
                        tokens.insert(index, random.choice(BAD_CHARS))
                break
            except (DepthError, OverflowError, ZeroDivisionError):
                continue
        return join_tokens(tokens), value, eg.variables

    def e(self, depth):
        depth = dec_depth(depth)
        branch = random.choice(('T', 'E+T', 'E-T'))
        if branch == 'T':
            return self.t(depth)
        else:
            et, ev = self.e(depth)
            tt, tv = self.t(depth)
            if branch == 'E+T':
                return et + ['+'] + tt, overflow(ev + tv)
            else:
                return et + ['-'] + tt, overflow(ev - tv)

    def t(self, depth):
        depth = dec_depth(depth)
        branch = random.choice(('F', 'T*F', 'T/F'))
        if branch == 'F':
            return self.f(depth)
        else:
            tt, tv = self.t(depth)
            ft, fv = self.f(depth)
            if branch == 'T*F':
                return tt + ['*'] + ft, overflow(tv * fv)
            else:
                return tt + ['/'] + ft, overflow(tv // fv)

    def f(self, depth):
        branch = random.choice(('n', 'v', 'V', '(E)'))
        if branch == 'n':
            value = self.genvalue()
            return ['@' + str(value) + '@'], value
        elif branch == 'v' or (branch == 'V' and len(self.variables) == 0):
            name = gen_word()
            if name in self.variables:
                value = self.variables[name]
            else:
                value = self.genvalue()
                self.variables[name] = value
            return ['@' + name + '@'], self.variables[name]
        elif branch == 'V':
            assert len(self.variables) > 0
            name, value = random.choice(list(self.variables.items()))
            return ['@' + name + '@'], value
        else:
            depth = dec_depth(depth)
            et, ev = self.e(depth)
            return ['('] + et + [')'], ev

    def genvalue(self):
        if 'm' == random.choice('mxxxxx'):
            return random.randint(0, MAX_VALUE)
        else:
            return random.randint(0, 10000)
