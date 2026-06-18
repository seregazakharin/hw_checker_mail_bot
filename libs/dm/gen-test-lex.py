#!/usr/bin/env python3

import genexpr
import random
import sys


MAX = 1000
CHUNK_LEN = 50


def main():
    param = sys.argv[-1]

    if param == 'task':
        text = 'alpha x1 beta alpha x1 y'
        codes = [1, 2, 3, 1, 2, 4]
    else:
        try:
            nwords = int(param)
        except ValueError:
            nwords = MAX

        text, codes = prepare_data(nwords)

    with open('lex_test.go', 'w') as out:
        print(SOURCE.format(text=go_text(text),
                            codes=go_array(codes)),
              file=out)


def prepare_data(nwords):
    spaces = lambda: ' ' * random.randint(1, 5)

    text = spaces()
    codes = []

    codes_for_words = {}
    words_for_codes = [None]

    while len(codes) < nwords:
        mode = random.choice('kn')      # known or new
        if mode == 'k' and len(codes_for_words) > 0:
            code = random.randrange(1, len(words_for_codes))
            word = words_for_codes[code]
        else:
            word = genexpr.gen_word()
            if word in codes_for_words:
                code = codes_for_words[word]
            else:
                code = len(words_for_codes)
                codes_for_words[word] = code
                words_for_codes.append(word)

        text += word + spaces()
        codes.append(code)

    text = random.choice([text.lstrip(), text.rstrip(), text.strip(), text])
    return text, codes


SOURCE='''
package main

import "testing"

var text = {text}

var expected = []int {{
{codes}
}}

type UnitTestAssocArray map[string]int

func (m UnitTestAssocArray) Assign(s string, x int) {{
\tm[s] = x
}}

func (m UnitTestAssocArray) Lookup(s string) (x int, exists bool) {{
\tx, exists = m[s]
\treturn
}}

func TestLex(t *testing.T) {{
\tvar m = make(UnitTestAssocArray)
\tactual := lex(text, m)

\tif len(expected) != len(actual) {{
\t\tt.Errorf("len(expected) (%d) != len(actual) (%d)", len(expected), len(actual))
\t}}

\tmin := len(expected)
\tif min > len(actual) {{
\t\tmin = len(actual)
\t}}

\tfor i := 0; i < min; i++ {{
\t\tif expected[i] != actual[i] {{
\t\t\tt.Errorf("expected[%d] (%d) != actual[%d] (%d)", i, expected[i], i, actual[i])
\t\t}}
\t}}
}}

'''.strip()


def go_text(text):
    res = '"'
    while len(text) > CHUNK_LEN:
        split = CHUNK_LEN
        while split < len(text) and text[split].isalnum():
            split += 1
        while split < len(text) and text[split] == ' ':
            split += 1
        res += text[:split] + '" +\n\t"'
        text = text[split:]
    return res + text + '"'


def go_array(array):
    text = ''
    while len(array) > 0:
        text += '\t' + ', '.join(map(lambda n: f'{n:5}', array[:10])) + ',\n'
        array = array[10:]
    return text.rstrip()


if __name__=='__main__':
    main()
