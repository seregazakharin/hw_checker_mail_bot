#!/usr/bin/env python3

import random
import sys


ASCII = 'AbCdEfGh123456!@#$%^&*()_+=-[]{}'
CYRILLIC = 'АбВгДеЁжЗиЙкѢѴІѲѣѵіѳ'
GREEK = 'αΒγΔεΖηΘιΚλΜνΟ'
MATH = '∑Σ∫√≥∀∃⊥⊈⊆≺∅∏≡∈∊∪⋂⋃∩'
EMOJI = '😀😁😂😃😅😄😆'
CHINESE = '因為希臘人的書寫工具是蠟板'
CURRENCY = '€₽¥₤₿'
SETS = (ASCII, CYRILLIC, GREEK, MATH, EMOJI, CHINESE, CURRENCY)


def main():
    param = sys.argv[-1]
    try:
        string_len = int(param)
    except ValueError:
        string_len = random.randint(len(SETS), 15)

    chars = []
    for charset in SETS:
        chars.append(random.choice(charset))

    while len(chars) < string_len:
        chars.append(random.choice(random.choice(SETS)))

    random.shuffle(chars)
    string = ''.join(chars[:string_len])

    with open('utf8_test.go', 'w') as out:
        print(SOURCE.format(string=string), file=out)


SOURCE = '''
package main

import "testing"

func TestEncode(t *testing.T) {{
\tinput := ([]rune)("{string}")
\texpected := ([]byte)("{string}")
\tactual := encode(input)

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

func TestDecode(t *testing.T) {{
\tinput := ([]byte)("{string}")
\texpected := ([]rune)("{string}")
\tactual := decode(input)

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


if __name__=='__main__':
    main()
