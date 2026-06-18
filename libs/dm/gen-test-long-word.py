#!/usr/bin/env python3

import collections
import enum
import random
import sys


MAX_SYMS = 26
MAX_STATES = 50
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


Automata = collections.namedtuple('Automata', 'q0 states')


class Mode(enum.IntEnum):
    INFINITE = 0
    NONE_FINITE = 1
    ONE_FINITE = 2
    ALL_FINITE = 3


def main():
    param = sys.argv[-1]

    if param == 'task_':
        assert False
    else:
        if param.startswith('i'):
            finite = Mode.INFINITE
            param = param.removeprefix('i')
        elif param.startswith('o'):
            finite = Mode.ONE_FINITE
            param = param.removeprefix('o')
        elif param.startswith('a'):
            finite = Mode.ALL_FINITE
            param = param.removeprefix('a')
        elif param.startswith('n'):
            finite = Mode.NONE_FINITE
            param = param.removeprefix('n')
        else:
            finite = random.choice(list(Mode))

        try:
            nstates, nsyms = map(int, map(float, param.split('/')))
            nstates = adjust_range(nstates, 1, MAX_STATES)
            nsyms = adjust_range(nsyms, 0, MAX_SYMS)
        except ValueError:
            nstates = random.randint(1, MAX_STATES)
            nsyms = random.randint(0, MAX_SYMS)

    automata, finite = gen_automata(nstates, nsyms, finite)
    ok, value = find_max_word(automata)

    with open('input.txt', 'w') as f:
        print(nsyms, nstates, automata.q0, file=f)
        for final, *trans in automata.states:
            print('-+'[final], *trans, file=f)

    with open('expected-output.txt', 'w') as f:
        if ok:
            print(len(value), file=f)
        else:
            print(value, file=f)

    if ok:
        with open('comment.txt', 'w') as f:
            print('Одно из длиннейших слов:', value, file=f)

    if len(automata.states) < 20:
        with open('comment.dot', 'w') as f:
            print('digraph {', file=f)
            print('    rankdir=LR', file=f)
            print('    fictive [style=invis]', file=f)
            print('    fictive ->', automata.q0, file=f)
            for i, (final, *nexts) in enumerate(automata.states):
                shape = 'doublecircle' if final else 'circle'
                print(f'    {i} [shape={shape}]', file=f)
                for sym, next_ in zip(ALPHABET, nexts):
                    print(f'    {i} -> {next_} [label="{sym}"]', file=f)
            print('}', file=f)


def gen_automata(nstates, nsyms, finite):
    for _ in range(100):
        edges, safe_states = gen_automata_draft(nstates, nsyms)
        if finite in (Mode.INFINITE, Mode.NONE_FINITE) or len(safe_states) > 0:
            break
    else:
        finite = Mode.INFINITE

    set_choice = lambda set_: {random.choice(list(set_))} if set_ else set()
    match finite:
        case Mode.INFINITE:
            danger_states = set(range(nstates)) - safe_states
            final = set_choice(danger_states) | set_choice(safe_states)
        case Mode.NONE_FINITE:
            final = set()
        case Mode.ONE_FINITE:
            final = set_choice(safe_states)
        case Mode.ALL_FINITE:
            final = safe_states

    renames = list(range(nstates))
    random.shuffle(renames)

    states = [[] for _ in renames]
    for i in range(nstates):
        state = states[renames[i]]
        state.append(i in final)
        random.shuffle(edges[i])
        for next_ in edges[i]:
            state.append(renames[next_])

    return Automata(renames[0], states), finite


def gen_automata_draft(nstates, nsyms):
    edges = gen_topo_spanning_tree(nstates, nsyms)
    ntraps = max(1, nstates // 5)
    trap_idx = nstates - ntraps

    edge_no = nstates - 1  # остовное дерево
    for i in range(trap_idx, nstates):
        while len(edges[i]) < nsyms:
            edges[i].append(i)
            edge_no += 1

    nrev_edges = nstates * nsyms // 20
    total_edges = nstates * nsyms
    for i in range(trap_idx):
        while len(edges[i]) < nsyms:
            if random.randrange(total_edges - edge_no) >= nrev_edges:
                edges[i].append(random.randrange(i + 1, nstates))
            else:
                edges[i].append(random.randrange(0, i + 1))
                nrev_edges -= 1
            edge_no += 1
    assert edge_no == total_edges

    danger_states = [False] * nstates
    reachable_states = [{q} for q in range(nstates)]
    visited = [False] * nstates

    def dfs(path, current):
        if current in path:
            danger_states[current] = True

        if not visited[current]:
            path = path + [current]
            visited[current] = True
            for next_ in edges[current]:
                reachable_states[current] |= dfs(path, next_)
        return reachable_states[current]

    dfs([], 0)
    safe_states = set(range(nstates))
    for danger, reachable in zip(danger_states, reachable_states):
        if danger:
            safe_states -= reachable

    return edges, safe_states


def gen_topo_spanning_tree(nstates, nsyms):
    edges = [[] for _ in range(nstates)]
    groups = [[q] for q in range(nstates)]
    random.shuffle(groups)

    incomplete_states = lambda qs: [q for q in qs if len(edges[q]) < nsyms]
    drop = lambda: groups.pop(random.randrange(len(groups)))

    while len(groups) > 1:
        g1 = drop()
        g2 = drop()

        inc1 = incomplete_states(g1)
        inc2 = incomplete_states(g2)

        q1 = random.choice(inc1)
        q2 = random.choice(inc2)

        edges[q1].append(q2)
        edges[q2].append(q1)

        groups.append(g1 + g2)

    new_edges = []
    queue, cur_idx = [0], 0
    while cur_idx < len(queue):
        q_old = queue[cur_idx]
        cur_idx += 1

        new_edges.append([])

        for next_old in edges[q_old]:
            edges[next_old].remove(q_old)
            next_new = len(queue)
            queue.append(next_old)
            new_edges[-1].append(next_new)

    return new_edges



def find_max_word(automata):
    strings = [None] * len(automata.states)
    strings[automata.q0] = ''
    final_strings = []

    for i in (0, 1):
        for _ in automata.states:
            for qcur, (_, *nexts) in enumerate(automata.states):
                if strings[qcur] is None:
                    continue

                for sym, qnext in zip(ALPHABET, nexts):
                    newstr = strings[qcur] + sym
                    if strings[qnext] is None or len(strings[qnext]) < len(newstr):
                        strings[qnext] = newstr
        final_strings.append([s for s, q in zip(strings, automata.states) if q[0]])

    if final_strings[0] == []:
        return False, 'EMPTY'
    if final_strings[0] != final_strings[1]:
        return False, 'INF'
    else:
        return True, max(final_strings[0], key=len)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        sys.argv[-1] = 'task'
        main()
