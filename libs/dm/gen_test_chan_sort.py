#!/usr/bin/env python3

import gen_test_sort


MAX_POWER = 2**30 - 1


def generate(funcname, filename):
    mode, max_items, exact = gen_test_sort.parse_param()
    input_data, _ = gen_test_sort.prepare_data(mode, max_items, exact)
    indices = list(range(len(input_data)))
    indices.sort(key=lambda i: abs(input_data[i]))

    index_checks = []
    for index in indices:
        index_checks.append(CHECK_INDEX.format(expected=index))

    with open(filename, 'w') as out:
        print(SOURCE.format(input=gen_test_sort.go_array(input_data),
                            index_checks='\n\n'.join(index_checks),
                            funcname=funcname),
              file=out)


SOURCE = '''
package main

import "math"
import "testing"

var items = []float64{{
{input}
}}

func Test{funcname}(t *testing.T) {{
\tindices := make(chan int)
\tgo {funcname}(len(items),
\t\tfunc(i, j int) int {{
\t\t\treturn int(math.Abs(items[i]) - math.Abs(items[j]))
\t\t}},
\t\tindices)

\tvar index int
\tvar ok bool

{index_checks}

\tindex, ok = <-indices
\tif ok {{
\t\tt.Error("Канал должен быть пустым")
\t}}
}}
'''.strip()


CHECK_INDEX = '''
\tindex, ok = <-indices
\tif !ok {{
\t\tt.Error("Канал не должен быть пустым")
\t}}
\tif index != {expected} {{
\t\tt.Errorf("Неожиданный индекс %d, ожидался {expected}", index)
\t}}
'''.strip('\n')
