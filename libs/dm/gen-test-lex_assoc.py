#!/usr/bin/env python3

import genexpr
import random
import sys


MAX = 1000
CHUNK_LEN = 50


def main():
    param = sys.argv[-1]

    if param == 'sl':
        test_function = 'makeSkipList'
    elif param == 'avl':
        test_function = 'makeAVL'
    else:
        test_function = random.choice(('makeSkipList', 'makeAVL'))

    assoc_tests = map(format_test_case, gen_assoc_tests())

    with open('lex_assoc_test.go', 'w') as out:
        print(SOURCE.format(test_function=test_function,
                            tests='\n'.join(assoc_tests)),
              file=out)


def gen_assoc_tests():
    a = {}
    random_exist_name = lambda: random.choice(list(a.keys()))

    for _ in range(MAX):
        if len(a) > 0:
            mode = random.choice(('assign', 'lookup-ok', 'lookup-none'))
        else:
            mode = random.choice(('assign', 'lookup-none'))
        if mode == 'assign':
            if len(a) > 0 and random.choice(('exist', 'new')) == 'exist':
                name = random_exist_name()
            else:
                name = random_name()
            value = random.randint(0, 123456)
            a[name] = value
            yield mode, name, value
        elif mode == 'lookup-ok':
            name = random_exist_name()
            yield mode, name, a[name]
        else:
            assert mode == 'lookup-none', mode
            while True:
                name = random_name()
                if name not in a:
                    break
            yield mode, name



def random_name():
    return ''.join(random.choice('quickbrownfoxjumpsoverthelazydog')
                   for _ in range(random.randint(1, 5)))


def format_test_case(tests):
    mode, *args = tests
    if mode == 'assign':
        return '\ta.Assign("{0}", {1})'.format(*args)
    elif mode == 'lookup-ok':
        return '''
\tx, e = a.Lookup("{0}")
\tif !e {{
\t\tt.Errorf("Key {0} must be exist")
\t}} else if x != {1} {{
\t\tt.Errorf("Expected value {1} for key {0}, but got %d", x)
\t}}
'''.format(*args).strip('\n')
    else:
        assert mode == 'lookup-none', mode
        return '''
\tx, e = a.Lookup("{0}")
\tif e {{
\t\tt.Errorf("Key {0} must not be exist, but bound with value %d", x)
\t}}
'''.format(*args).strip('\n')


SOURCE='''
package main

import "testing"


func TestLexAssoc(t *testing.T) {{
\tvar a = {test_function}()
\tvar x int
\tvar e bool

{tests}
}}

'''.strip()



if __name__=='__main__':
    main()
