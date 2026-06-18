#!/usr/bin/env python3

import random
import sys


def main():
    param = sys.argv[-1]

    try:
        nchans, nitems = map(int, param.split('/'))
    except ValueError:
        nchans = random.randint(1, 100)
        nitems = random.randint(1, 1000)

    sources = [[] for _ in range(nchans)]
    target = []

    current = random.randint(-10000, +10000) / 1000
    for _ in range(nitems):
        random.choice(sources).append(current)
        target.append(current)
        current += random.choice([0] + 10 * [random.randint(1, 10000) / 1000])

    for i, source in enumerate(sources):
        for j, item in enumerate(source):
            source[j] = FILL_ITEM.format(value=item)
        sources[i] = FILL_SOURCE.format(fill_items='\n'.join(source))

    sources = '\n\n'.join(sources)
    target = '\n'.join(map(CHECK_ITEMS.format, target))

    with open('chan_merge_floats_test.go', 'w') as out:
        print(SOURCE.format(fill_sources=sources, item_checks=target),
              file=out)


SOURCE = '''
package main

import "testing"

func TestMergeSeqs(t *testing.T) {{
\tvar source, target chan float64
\tvar sources = make([]chan float64, 0)

{fill_sources}

\ttarget = make(chan float64)
\tgo MergeSeqs(sources, target)

\tvar value float64
\tvar ok bool

{item_checks}

\tvalue, ok = <-target
\tif ok {{
\t\tt.Error("Канал должен быть пустым")
\t}}
}}
'''.strip()

FILL_SOURCE = '''
\tsource = make(chan float64)
\tgo func(source chan float64) {{
{fill_items}
\t\tclose(source)
\t}}(source)
\tsources = append(sources, source)
'''.strip('\n')


FILL_ITEM = '''
\t\tsource <- {value:.8}
'''.strip('\n')


CHECK_ITEMS = '''
\tvalue, ok = <-target
\tif !ok {{
\t\tt.Error("Канал не должен быть пустым")
\t}}
\tif value != {0:.8} {{
\t\tt.Errorf("Неожиданное значение %f, ожидалось %f", value, {0:.8})
\t}}
'''.strip('\n')


if __name__=='__main__':
    main()
