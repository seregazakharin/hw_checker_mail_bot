#!/usr/bin/env python3

import random
import sys


def main():
    param = sys.argv[-1]
    if param.startswith("+"):
        expected_found = True
        param = param[1:]
    elif param.startswith("-"):
        expected_found = False
        param = param[1:]
    else:
        expected_found = random.choice((True, True, False))

    if param.startswith("c"):
        const_arg = True
        param = param[1:]
    else:
        const_arg = False

    try:
        length = int(param)
    except ValueError:
        length = random.randint(10, 100)

    while True:
        string = gen_string(length) if expected_found else " " * length
        words = string.split()
        longest = max(words, key=len, default=None)
        found = longest is not None
        if found:
            # Поскольку слово длиннейшее, то первое вхождение, найденное
            # .find, будет правильным вхождением. Вхождение-подстрока
            # другого слова заведомо не найдётся, т.к. это слово длиннейшее
            offset = string.find(longest)
        if found == expected_found:
            break

    if found:
        template = UNIT_TEST_FOUND_CONST if const_arg else UNIT_TEST_FOUND
        print(template.format(string=string, word=longest, offset=offset))
    else:
        template = UNIT_TEST_NOT_FOUND_CONST if const_arg else UNIT_TEST_NOT_FOUND
        print(template.format(string=string))


VOWELS = "aeiouy"
CONSONANTS = "bcdfghjklmnpqrstvwxy"

SYLLABLES = [
    sy for v in VOWELS for c in CONSONANTS for sy in [v, c, v + c, c + v]
]


def gen_string(count):
    result = ""
    while len(result) < count:
        if random.randint(1, 5) == 1:
            result += " "
        else:
            result += random.choice(SYLLABLES)

    return result[:count]


UNIT_TEST_FOUND = """
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


static char *my_strdup(const char *string)
{{
\tsize_t size = strlen(string);
\tchar *result = malloc(size + 1);
\tmemcpy(result, string, size + 1);
\treturn result;
}}


extern const char *longest_word(const char *string);


int main()
{{
\tchar *string = my_strdup("{string}");

\tconst char *word = longest_word(string);

\tif (word != string + {offset}) {{
\t\tprintf("Самое длинное слово \\"{word}\\" находится в позициии {offset}.\\n");
\t\tif (word == NULL) {{
\t\t\tprintf("Ваша реализация его не нашла.\\n");
\t\t}} else {{
\t\t\tprintf("Ваша реализация сообщает о позиции %tu.\\n", word - string);
\t\t}}
\t\tfree(string);
\t\treturn EXIT_FAILURE;
\t}}

\tfree(string);
\treturn EXIT_SUCCESS;
}}
""".strip()


UNIT_TEST_FOUND_CONST = """
#include <stdio.h>
#include <stdlib.h>


extern const char *longest_word(const char *string);


int main()
{{
\tconst char *string = "{string}";

\tconst char *word = longest_word(string);

\tif (word != string + {offset}) {{
\t\tprintf("Самое длинное слово \\"{word}\\" находится в позициии {offset}.\\n");
\t\tif (word == NULL) {{
\t\t\tprintf("Ваша реализация его не нашла.\\n");
\t\t}} else {{
\t\t\tprintf("Ваша реализация сообщает о позиции %tu.\\n", word - string);
\t\t}}
\t\treturn EXIT_FAILURE;
\t}}

\treturn EXIT_SUCCESS;
}}
""".strip()


UNIT_TEST_NOT_FOUND = """
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


static char *my_strdup(const char *string)
{{
\tsize_t size = strlen(string);
\tchar *result = malloc(size + 1);
\tmemcpy(result, string, size + 1);
\treturn result;
}}


extern const char *longest_word(const char *string);


int main()
{{
\tchar *string = my_strdup("{string}");

\tconst char *word = longest_word(string);

\tif (word != NULL) {{
\t\tprintf("В исходной строке нет слов.\\n");
\t\tprintf("Ваша реализация сообщает о позиции %tu.\\n", word - string);
\t\tfree(string);
\t\treturn EXIT_FAILURE;
\t}}

\tfree(string);
\treturn EXIT_SUCCESS;
}}
""".strip()


UNIT_TEST_NOT_FOUND_CONST = """
#include <stdio.h>
#include <stdlib.h>


extern const char *longest_word(const char *string);


int main()
{{
\tconst char *string = "{string}";

\tconst char *word = longest_word(string);

\tif (word != NULL) {{
\t\tprintf("В исходной строке нет слов.\\n");
\t\tprintf("Ваша реализация сообщает о позиции %tu.\\n", word - string);
\t\treturn EXIT_FAILURE;
\t}}

\treturn EXIT_SUCCESS;
}}
""".strip()


if __name__ == "__main__":
    main()
