#!/usr/bin/env python3

import genexpr
import random
import sys


MAX_TOKENS = 100
CHUNK_LEN = 50


def main():
    param = sys.argv[-1]
    if param == 'ok':
        ok = True
    elif param == 'err':
        ok = False
    else:
        ok = random.choice((True, False))

    ntokens = random.randint(1, MAX_TOKENS)
    text, tags = genexpr.gen_token_string(ntokens, ok)

    checks = [(CHECK_LEXEM.format(tag=tag, image=image) if tag != 'ERROR'
               else CHECK_LEXEM_ERROR.format(tag=tag))
              for tag, image in tags]

    text = go_text(text)
    checks = '\n\n'.join(checks)

    with open('arith_test.go', 'w') as f:
        print(SOURCE.format(**locals()), file=f)


SOURCE = '''
package main

import "testing"

var expr = {text}

func TestLexer(t *testing.T) {{
\tlexems := make(chan Lexem)
\tgo lexer(expr, lexems)

\tvar lexem Lexem
\tvar ok bool
{checks}

\tlexem, ok = <-lexems
\tif ok {{ t.Error("Канал должен быть пустым") }}
}}
'''.strip()

CHECK_LEXEM = '''
\tlexem, ok = <-lexems
\tif ! ok {{ t.Error("Канал не должен быть пустым") }}
\tif lexem.Tag != {tag} {{
\t\tt.Errorf("Неожиданный тег лексемы %v, ожидался {tag}", lexem.Tag)
\t}}
\tif lexem.Image != "{image}" {{
\t\tt.Errorf("Неожиданный образ лексемы '%s', ожидался '{image}'", lexem.Image)
\t}}
'''.strip('\n')

CHECK_LEXEM_ERROR = '''
\tlexem, ok = <-lexems
\tif ! ok {{ t.Error("Канал не должен быть пустым") }}
\tif lexem.Tag != ERROR {{
\t\tt.Errorf("Неожиданный тег лексемы %v, ожидался ERROR", lexem.Tag)
\t}}
'''.strip('\n')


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


if __name__=='__main__':
    main()
