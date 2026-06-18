#!/usr/bin/env python3

import random
import sys


MAX=10000


def main(func):
    mode, max_items, exact = parse_param()
    input_data, expected = prepare_data(mode, max_items, exact)
    with open(func + '_test.go', 'w') as out:
        print(SOURCE.format(input=go_array(input_data),
                            expected=go_array(expected),
                            count=len(input_data),
                            func=func,
                            Func=func.title()),
              file=out)


def parse_param():
    param = sys.argv[-1]

    if param[0] in 'rfs':
        mode = param[0]
        param = param[1:]
    else:
        mode = random.choice('rfs')

    exact = False
    if param[0] == '=':
        exact = True
        param = param[1:]

    try:
        max_items = int(param)
    except ValueError:
        max_items = MAX

    return mode, max_items, exact


def prepare_data(mode, max_items, exact):
    nitems = (max_items if exact
              else random.randint(max(max_items - 50, 0), max_items + 50))

    if nitems == 0:
        return [], []

    items = [random.randint(-1000, +1000)]

    while len(items) < nitems:
        items.append(items[-1] + random.randint(0, 10))

    if mode=='r':
        return items, items
    elif mode=='f':
        return items[::-1], items
    else:
        shuffled = list(items)
        random.shuffle(shuffled)
        return shuffled, items


SOURCE='''
package main

import "testing"

var items = []int {{
{input}
}}

var expected = []int {{
{expected}
}}

func Test{Func}(t *testing.T) {{
\t{func}({count},
\t\tfunc (i, j int) bool {{
\t\t\treturn items[i] < items[j]
\t\t}},
\t\tfunc (i, j int) {{
\t\t\titems[i], items[j] = items[j], items[i]
\t\t}})

\tfor i := 0; i < {count}; i++ {{
\t\tif items[i] != expected[i] {{
\t\t\tt.Errorf("items[%d] (%d) != expected[%d] (%d)", i, items[i], i, expected[i])
\t\t}}
\t}}
}}
'''.strip()

def go_array(array):
    text = ''
    while len(array) > 0:
        text += '\t' + ', '.join(map(lambda n: f'{n:5}', array[:10])) + ',\n'
        array = array[10:]
    return text.rstrip()


if __name__=='__main__':
    main(func='xsort')
