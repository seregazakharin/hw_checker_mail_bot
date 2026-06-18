#!/usr/bin/env python3

import base64
import random
import sys


def main():
    param = sys.argv[-1]
    if param == "task":
        decoded = b"Hello"
    else:
        if param.startswith("a"):
            param = param[1:]
            generator = gen_ascii
        else:
            generator = gen_binary

        try:
            length = int(param)
        except ValueError:
            length = random.randint(10, 100)

        decoded = generator(length)

    encoded = base64.encodebytes(decoded).decode("latin-1").replace("\n", "")
    format_unit_test(encoded, decoded)


def gen_ascii(count):
    return bytes(random.randint(33, 126) for _ in range(count))


def gen_binary(count):
    while True:
        result = bytes(random.randint(0, 255) for _ in range(count))
        if all(32 <= b <= 126 for b in result):
            continue
        return result


def format_unit_test(encoded, decoded):
    def format_char(char):
        if char in b"'\\":
            image = f"\\{chr(char)}"
        elif 32 <= char <= 126:
            image = chr(char)
        else:
            image = "\\x{:02X}".format(char)
        return f"'{image}'"

    def format_chars(begin, chars, end):
        return begin + ", ".join(map(format_char, chars)) + end

    WINDOW = 16
    if len(decoded) < WINDOW:
        input_c = format_chars(" ", decoded, " ")
    else:
        input_c = "\n"
        for start in range(0, len(decoded), WINDOW):
            input_c += format_chars("\t", decoded[start : start + WINDOW], ",\n")

    params = dict(
        input_c=input_c,
        encoded=encoded,
        encoded_len=len(encoded),
    )
    print(UNIT_TEST.format(**params))


UNIT_TEST = """
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


static char *memdup(const char *mem, size_t size)
{{
\tchar *result = malloc(size);
\tmemcpy(result, mem, size);
\treturn result;
}}


extern unsigned long base64_encode(const char *input, unsigned long input_len,
\t\tchar *decoded);


static const char INPUT[] = {{{input_c}}};
static const char ENCODED[] = "{encoded}";


int main()
{{
\tchar *input = memdup(INPUT, sizeof(INPUT));
\tchar *encoded = malloc({encoded_len});

\tunsigned long length = base64_encode(input, sizeof(INPUT), encoded);

\tif (length != {encoded_len}) {{
\t\tprintf("Длины не совпадают, ожидалось {encoded_len}, получено %lu\\n", length);
\t\tfree(encoded);
\t\tfree(input);
\t\treturn EXIT_FAILURE;
\t}}

\tif (memcmp(encoded, ENCODED, {encoded_len}) != 0) {{
\t\tprintf("Последовательности байтов не совпадают (длина {encoded_len})\\n");
\t\tprintf("Ожидалось:\\n%s\\n", ENCODED);
\t\tprintf("Получено:\\n%.{encoded_len}s\\n", encoded);
\t\tfree(encoded);
\t\tfree(input);
\t\treturn EXIT_FAILURE;
\t}};

\tfree(encoded);
\tfree(input);
\treturn EXIT_SUCCESS;
}}
""".strip()


if __name__ == "__main__":
    main()
