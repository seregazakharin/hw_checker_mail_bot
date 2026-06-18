import collections
import random


class Component(collections.namedtuple('Component', 'vertices edges')):
    def full(self):
        v, e = map(len, self)
        return e == v * (v - 1) / 2

    def half_full(self):
        v, e = map(len, self)
        return e >= v * (v - 1) / 4

    def has_edge(self, i, j):
        return (i, j) in self.edges or (j, i) in self.edges


def glue_components(components):
    edges = set()
    for comp in components:
        edges |= comp.edges
    return edges


def gen_components(nvert, nedges, ncomp=0):
    if ncomp==0:
        ncomp = random.randint(1, int(nvert**0.5))

        if nedges < nvert:
            ncomp = max(nvert - nedges, ncomp)

    assert ncomp >= 1 and ncomp >= nvert - nedges

    vertices = list(range(nvert))
    random.shuffle(vertices)

    components = [Component([vertices.pop()], set()) for _ in range(ncomp)]
    for v in vertices:
        random.choice(components).vertices.append(v)

    for comp in components:
        for i, v in enumerate(comp.vertices[1:], start=1):
            prev = random.randrange(i)
            comp.edges.add((comp.vertices[prev], v))
            nedges -= 1

    assert nedges >= 0

    components_to_fill = [comp for comp in components if not comp.full()]
    unfilled_cache = {}

    while nedges and components_to_fill:
        comp = random.choice(components)
        if comp.full():
            components_to_fill = [comp for comp in components_to_fill
                                  if not comp.full()]
        elif comp.half_full():
            if id(comp) not in unfilled_cache:
                unfilled = [(i, j) for i in comp.vertices for j in comp.vertices
                            if i != j and not comp.has_edge(i, j)]
                random.shuffle(unfilled)
                unfilled_cache[id(comp)] = unfilled
            comp.edges.add(unfilled_cache[id(comp)].pop())
            nedges -= 1
        else:
            i = random.choice(comp.vertices)
            j = random.choice(comp.vertices)
            if i != j and not comp.has_edge(i, j):
                comp.edges.add((i, j))
                nedges -= 1

    return components


def gen_exp_in_range(maxval):
    while True:
        res = int(random.expovariate(1/maxval**0.5))
        if 1 <= res <= maxval:
            return res


def gen_mealy(nstates, nins, nouts, alphabet=None):
    nouts = min(nouts, nins * nstates)
    outs = alphabet[:nouts] if alphabet else gen_alphabet(nouts)
    edges = _spanning_tree_for_mealy(nstates, nins)

    scanned = [False] * nstates
    unscanned = {0}
    while unscanned:
        v = unscanned.pop()
        if not scanned[v]:
            for n in edges[v]:
                edges[n].remove(v)
                if not scanned[n]:
                    unscanned.add(n)


    alias_for_real = list(range(nstates))
    random.shuffle(alias_for_real)

    q0 = alias_for_real[0]
    trans_table = [None] * nstates
    for r, a in enumerate(alias_for_real):
        trans_line = [alias_for_real[n] for n in edges[r]]
        while len(trans_line) < nins:
            trans_line.append(random.randrange(nstates))
        random.shuffle(trans_line)
        trans_table[alias_for_real[r]] = trans_line

    random_symbol = lambda: random.choice(outs)

    outs_table = [[random_symbol() for _ in range(nins)]
                  for _ in range(nstates)]

    return q0, trans_table, outs_table


def gen_alphabet(nsyms, exclude = ()):
    ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
    random_letter = lambda: random.choice(ALPHABET)

    symlen = 1
    while (len(ALPHABET) / 1.5)**symlen < nsyms + len(exclude):
        symlen += 1

    outs = set()
    while len(outs) < nsyms:
        symbol = ''.join(random_letter() for _ in range(symlen))
        if symbol not in exclude:
            outs.add(symbol)

    return list(outs)


def _spanning_tree_for_mealy(nstates, nins):
    edges = [[] for q in range(nstates)]
    qsets = [[q] for q in range(nstates)]
    random.shuffle(qsets)   # На всякий случай, может и не нужно

    incomplete_states = lambda qset: [q for q in qset if len(edges[q]) < nins]

    def drop(pos):
        qsets[pos], qsets[-1] = qsets[-1], qsets[pos]
        return qsets.pop()

    while len(qsets) > 1:
        i = random.randrange(len(qsets))
        set_i = drop(i)
        ic_set_i = incomplete_states(set_i)
        assert ic_set_i

        j = random.randrange(len(qsets))
        set_j = drop(j)
        ic_set_j = incomplete_states(set_j)
        assert ic_set_j

        qi = random.choice(ic_set_i)
        qj = random.choice(ic_set_j)
        edges[qi].append(qj)
        edges[qj].append(qi)
        qsets.append(set_i + set_j)

    return edges


def canonic(q0, trans_table, outs_table):
    valid_automata(q0, trans_table, outs_table)

    new_for_old = [None] * len(trans_table)
    next_id = 0

    stack = [q0]
    while stack:
        v = stack.pop()
        if new_for_old[v] == None:
            new_for_old[v] = next_id
            next_id += 1
            for n in reversed(trans_table[v]):
                if new_for_old[n] == None:
                    stack.append(n)

    assert None not in new_for_old
    old_for_new = [o for n, o in sorted((n, o) for o, n in enumerate(new_for_old))]
    trans_table_c = [[new_for_old[onext] for onext in trans_table[o]]
                     for o in old_for_new]
    outs_table_c = [outs_table[o] for o in old_for_new]

    return trans_table_c, outs_table_c


def valid_automata(q0, trans_table, outs_table):
    assert len(trans_table) == len(outs_table)
    ncols = list(map(len, trans_table)) + list(map(len, outs_table))
    assert ncols[1:] == ncols[:-1]
    assert 0 <= q0 < len(trans_table)

    return len(trans_table), ncols[0]


def print_mealy_automata_as_input(q0, trans_table, outs_table, stream):
    nstates, nins = valid_automata(q0, trans_table, outs_table)
    print(len(trans_table), file=stream)
    print(len(trans_table[0]), file=stream)
    print(q0, file=stream)
    for line in trans_table + outs_table:
        print(*line, file=stream)


def print_mealy_automata_as_dot(q0, trans_table, outs_table, stream):
    nstates, nins = valid_automata(q0, trans_table, outs_table)
    print('digraph {', file=stream)
    print('    rankdir = LR', file=stream)
    for q in range(nstates):
        for col, let in zip(range(nins), 'abcdefghijklmnopqrstuvwxyz'):
            n = trans_table[q][col]
            out = outs_table[q][col]
            print('    {} -> {} [label = "{}({})"]'.format(q, n, let, out),
                  file=stream)
    print('}', file=stream)


def inflate(q0, trans_table_src, outs_table_src, nstates):
    nstates_src, nins = valid_automata(q0, trans_table_src, outs_table_src)

    new_states = list(range(nstates))
    random.shuffle(new_states)
    news_for_src = [[q] for q in new_states[:nstates_src]]
    for q in new_states[nstates_src:]:
        random.choice(news_for_src).append(q)
    del new_states

    src_for_new = {}
    for src, news in enumerate(news_for_src):
        for new in news:
            src_for_new[new] = src

    trans_table = []
    outs_table = []
    for new in range(nstates):
        src = src_for_new[new]
        trans_table.append([random.choice(news_for_src[nsrc])
                            for nsrc in trans_table_src[src]])
        outs_table.append(outs_table_src[src])

    return random.choice(news_for_src[q0]), trans_table, outs_table


class PriorityQueue:
    def __init__(self):
        self.items = []

    def insert(self, elem):
        elem.index = len(self.items)
        self.items.append(elem)
        self.sieve(len(self.items) - 1)

    def sieve(self, i):
        items = self.items
        new = items[i]
        while i > 0:
            p = (i - 1) // 2
            if new.key >= items[p].key:
                break
            items[i] = items[p]
            items[i].index = i
            i = p
        items[i] = new
        new.index = i

    def extract_min(self):
        res = self.items[0]
        if len(self.items) > 1:
            self.items[0] = self.items.pop()
            self.items[0].index = 0
            self.heapify(0)
        else:
            self.items = []
        return res

    def heapify(self, i):
        items = self.items

        def heapify(i):
            while True:
                c = 2 * i + 1
                if c >= len(items):
                    return
                if items[i].key > items[c].key:
                    prev_i = items[i]
                    items[i] = items[c]
                    items[c] = prev_i
                    items[i].index = i
                    items[c].index = c
                    heapify(c)
                c += 1
                if c >= len(items) or items[i].key <= items[c].key:
                    return
                prev_i = items[i]
                items[i] = items[c]
                items[c] = prev_i
                items[i].index = i
                items[c].index = c
                i = c

        heapify(i)

    def empty(self):
        return len(self.items) == 0
