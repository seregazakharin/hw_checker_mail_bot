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
    decoded_c = ""
    for byte in decoded:
        if 32 <= byte <= 126 and chr(byte) not in "\"\\":
            decoded_c += chr(byte)
        else:
            decoded_c += "\\{:03o}".format(byte)

    params = dict(
        encoded=encoded,
        decoded_c=decoded_c,
        decoded_len=len(decoded),
    )
    print(UNIT_TEST.format(**params))


UNIT_TEST = """
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


static char *dup(const char *str)
{{
\tsize_t length = strlen(str);
\tchar *result = malloc(length + 1);
\tmemcpy(result, str, length + 1);
\treturn result;
}}


extern unsigned long base64_decode(const char *encoded, char *decoded);


static void print_bytes(const char *title, const char *bytes, size_t count)
{{
\tprintf("\\n%s:\\n", title);
\tfor(size_t i = 0; i < count; ++i) {{
\t\tprintf("%02x%c", bytes[i], i % 16 == 15 ? '\\n' : ' ');
\t}}
\tprintf("\\n");
}}


const char ENCODED[] = "{encoded}";
const char DECODED[] = "{decoded_c}";


int main()
{{
\tchar *encoded = dup(ENCODED);
\tchar *decoded = malloc({decoded_len});

\tunsigned long length = base64_decode(encoded, decoded);

\tif (length != {decoded_len}) {{
\t\tprintf("Длины не совпадают, ожидалось {decoded_len}, получено %lu\\n", length);
\t\tfree(encoded);
\t\tfree(decoded);
\t\treturn EXIT_FAILURE;
\t}}

\tif (memcmp(decoded, DECODED, {decoded_len}) != 0) {{
\t\tprintf("Последовательности байтов не совпадают\\n");
\t\tprint_bytes("Ожидалось", DECODED, {decoded_len});
\t\tprint_bytes("Получено", decoded, {decoded_len});
\t\tfree(encoded);
\t\tfree(decoded);
\t\treturn EXIT_FAILURE;
\t}};

\tfree(encoded);
\tfree(decoded);
\treturn EXIT_SUCCESS;
}}
""".strip()


if __name__ == "__main__":
    main()
