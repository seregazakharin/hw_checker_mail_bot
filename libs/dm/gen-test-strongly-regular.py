#!/usr/bin/env python3

import collections
import random
import sys


MAX_NTERMS = 26


Edge = collections.namedtuple('Edge', 'rec next')


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    if param == 'task':
        strongly_regular = True
        rules = [('Z', 'XY'), ('X', 'aY'), ('Y', 'bX'), ('Y', 'c')]
        sccs_info = [('Z', 'none'), ('XY', 'recR')]
        axiom = 'Z'
    else:
        if param.startswith('+'):
            strongly_regular = True
            param = param.removeprefix('+')
        elif param.startswith('-'):
            strongly_regular = False
            param = param.removeprefix('-')
        else:
            strongly_regular = random.choice([True, False])

        try:
            nnterms = int(param)
            nnterms = adjust_range(nnterms, 1, MAX_NTERMS)
        except ValueError:
            nnterms = random.randint(1, MAX_NTERMS)

        axiom, sccs, nterm_graph = gen_nterm_graph(nnterms)
        rules, sccs_info = gen_rules(nterm_graph, sccs, strongly_regular)
        random.shuffle(rules)

    with open('input.txt', 'w') as f:
        print(len(rules), axiom, file=f)
        for nterm, symbols in rules:
            symbols = symbols or 'e'
            print(nterm + '->' + symbols, file=f)

    with open('expected-output.txt', 'w') as f:
        print('yes' if strongly_regular else 'no', file=f)

    with open('comment.txt', 'w') as f:
        print('Взаимнорекурсивные нетерминалы:', file=f)
        for scc, mode in sccs_info:
            mode = {
                'none': 'нет рекурсии',
                'recL': 'левая рекурсия',
                'recR': 'правая рекурсия',
            }.get(mode, 'НЕДОПУСТИМАЯ РЕКУРСИЯ')
            print('  {', ', '.join(scc), '} —', mode, file=f)


def gen_nterm_graph(nnterms):
    nterms = [chr(code) for code in range(ord('A'), ord('Z') + 1)]
    random.shuffle(nterms)
    nterms = nterms[:nnterms]
    axiom = nterms[0]
    sccs = [[] for _ in range(random.randint(1, nnterms))]

    for i in range(len(sccs)):
        sccs[i].append(nterms[i])

    for i in range(len(sccs), len(nterms)):
        random.choice(sccs).append(nterms[i])

    reached, unreached, bucket_edges = [0], list(range(1, len(sccs))), []
    while len(unreached) > 0:
        r = random.choice(reached)
        u = random.choice(unreached)
        if r > u:
            continue
        bucket_edges.append((r, u))
        unreached.remove(u)
        reached.append(u)

    edges = {nterm : [] for nterm in nterms}
    for f, t in bucket_edges:
        f, t = map(lambda x: random.choice(sccs[x]), [f, t])
        edges[f].append(Edge(False, t))

    for scc in sccs:
        for f, t in make_scc(scc):
            edges[f].append(Edge(True, t))

    return axiom, sccs, edges


def make_scc(scc):
    edges = []
    incomplete = list(scc)

    def bfs(start):
        queue, i = [start], 0
        while i < len(queue):
            next_ = queue[i]
            i += 1
            for from_, to in edges:
                if from_ == next_ and to not in queue:
                    queue.append(to)
        return set(scc) - set(queue)

    while len(incomplete) > 0:
        v = random.choice(incomplete)
        unreached = bfs(v)
        if len(unreached) == 0:
            incomplete.remove(v)
        else:
            edges.append((v, random.choice(list(unreached))))

    return edges


random_term = lambda: random.choice('abcdfghijklmnopqrstuvwxyz') # без «e»


def gen_rules(nterm_graph, sccs, strongly_regular):
    scc_modes = []
    broken_scc = None if strongly_regular else random.randrange(len(sccs))
    for i, scc in enumerate(sccs):
        if i == broken_scc:
            choice = ['recLR', 'recMid', 'recMulti']
        else:
            choice = ['recL', 'recR']
            if len(scc) == 1:
                choice.append('none')
        scc_modes.append(random.choice(choice))

    rec_edges = lambda edges: [next_ for rec, next_ in edges if rec]

    rules = []
    avail_sccs = sccs[1:]
    def random_symbol():
        if random.choice('tn') == 'n' and avail_sccs:
            return random.choice(random.choice(avail_sccs))
        else:
            return random_term()

    for scc, mode in zip(sccs, scc_modes):
        if mode == 'none':
            assert len(scc) == 1
            nterm = scc[0]
            edges = nterm_graph[nterm]
            assert not any(edge.rec for edge in edges)

            nterm_rules = [[] for _ in range(random.randint(1, 3))]
            fill_rules(nterm_rules, nterm_graph[nterm], avail_sccs)
            for rule in nterm_rules:
                rules.append((nterm, ''.join(rule)))
        else:
            broken = False
            if mode == 'recL':
                left = True
            elif mode == 'recR':
                left = False
            else:
                broken = True
                left = random.choice((True, False))

            for nterm in scc:
                rec_targets = rec_edges(nterm_graph[nterm])
                if len(scc) == 1 or random.choice([True, False]):
                    rec_targets.append(nterm)
                for _ in range(random.randint(0, 1)):
                    rec_targets.append(random.choice(rec_targets))
                for _ in range(random.randint(0, 1)):
                    rec_targets.append('')
                nterm_rules = [[] for _ in rec_targets]
                if broken:
                    nterm_rules.append([])
                fill_rules(nterm_rules, nterm_graph[nterm], avail_sccs)
                for rule, rec in zip(nterm_rules, rec_targets):
                    right = ''.join(rule)
                    if right == '' and nterm == rec:
                        right = random_symbol()
                    right = rec + right if left else right + rec
                    rules.append((nterm, right))
                if broken:
                    rule = nterm_rules[-1]
                    if rule == []:
                        rule = random_symbol()
                    rec = random.choice(scc)
                    right = ''.join(rule)
                    if mode == 'recLR':
                        right = right + rec if left else rec + right
                    elif mode == 'recMid':
                        if len(right) >= 2:
                            split = random.randint(1, len(right) - 1)
                            right = right[:split] + rec + right[split:]
                        else:
                            right += rec + right
                    else:
                        assert mode == 'recMulti'
                        right = [*right, rec]
                        for _ in range(random.randint(1, 2)):
                            right.append(random.choice(scc))
                        random.shuffle(right)
                        right = ''.join(right)
                    rules.append((nterm, right))

        avail_sccs = avail_sccs[1:]
    return rules, zip(sccs, scc_modes)


def fill_rules(rules, req_edges, avail_sccs):
    for edge in req_edges:
        if not edge.rec:
            random.choice(rules).append(edge.next)
    if avail_sccs:
        for i in range(random.randrange(5)):
            random.choice(rules).append(
                random.choice(random.choice(avail_sccs))
            )
    for i in range(random.randrange(5)):
        random.choice(rules).append(random_term())
    for rule in rules:
        random.shuffle(rule)


if __name__ == '__main__':
    main()
