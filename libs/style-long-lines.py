#!/usr/bin/env python3

# TODO: разрешить длинные строки для таблиц

import sys


MAX_LEN = 110


def main():
    errors = False
    if len(sys.argv) == 1:
        errors = check(sys.stdin)
    else:
        for filename in sys.argv[1:]:
            with open(filename) as f:
                errors = check(f, filename) or errors
    sys.exit(1 if errors else 0)


def check(stream, filename="<sys.stdin>"):
    errors, enable_long_line, in_listing = False, False, False
    for no, line in enumerate(stream, 1):
        if no == 1 and line.startswith(" "):
            print(f"{filename}:{no}:Лишний пробел")
            errors = True
        if "ENABLE LONG LINE" in line:
            enable_long_line = True
        if line.startswith("```"):
            in_listing = not in_listing
        if (
            not (in_listing and enable_long_line)
            and len(line.rstrip("\n").expandtabs()) > MAX_LEN
        ):
            print(
                f"{filename}:{no}: Строка длиннее {MAX_LEN} символов, "
                + "добавьте, пожалуйста, переводы строк"
            )
            errors = True
    return errors


if __name__ == "__main__":
    main()
