#!/usr/bin/env python3

import sys


def main():
    errors = False
    if len(sys.argv) == 1:
        errors = check(sys.stdin)
    else:
        for filename in sys.argv[1:]:
            with open(filename) as f:
                errors = check(f, filename) or errors
    sys.exit(1 if errors else 0)


# Посмотрел сданные отчёты и выписал наиболее осмысленные
AVAILABLE_LANGUAGES = (
    "",
    "asm",
    "bas",
    "basic",
    "bash",
    "bison",
    "bnf",
    "c",
    "c++",
    "c#",
    "clojure",
    "cmd",
    "cpp",
    "csharp",
    "csv",
    "dart",
    "diff",
    "dot",
    "ebnf",
    "fc",
    "go",
    "golang",
    "graphviz",
    "haskell",
    "java",
    "javascript",
    "js",
    "julia",
    "lex",
    "flex",
    "lua",
    "make",
    "markdown",
    "oberon",
    "pas",
    "pascal",
    "perl",
    "py",
    "python",
    "r5rs",
    "rbnf",
    "refal",
    "ruby",
    "rust",
    "scala",
    "sh",
    "shell",
    "scheme",
    "sql",
    "switf",
    "text",
    "txt",
    "vb",
    "vbscript",
    "verilog",
    "yacc",
    "yaml",
)


def check(stream, filename="<sys.stdin>"):
    no, line, prev = 0, None, ""

    def next_line():
        nonlocal no, line, prev
        prev, line = line, next(stream, None)
        no += 1

    errors = False

    def error(message):
        nonlocal no, line, errors
        print(f"{filename}:{no}:{message}")

        if line is not None:
            print(f"{filename}:{no}:Проблемная строчка:")
            print(line.rstrip())

        errors += 1

    def header_error(message):
        error(f"Шапка слетела — {message}")

    next_line()

    if line.startswith("Возможность отправки отчёта разблокирована% "):
        header_error(
            "удалите «Возможность отправки отчёта разблокирована» "
            "в первой строчке"
        )
        line = line[len("Возможность отправки отчёта разблокирована") :]

    while line is not None and line.rstrip() == "":
        header_error("лишняя пустая строчка в начале")
        next_line()

    for header_no in range(3):
        while line is not None and line.rstrip() == "":
            header_error("лишняя пустая строчка")
            next_line()

        if line is None:
            header_error("неожиданный конец файла")
        elif not line.startswith("% "):
            header_error("строка должна начинаться на '% '")
        else:
            if header_no == 1 and ("<" in line or ">" in line):
                header_error("вставьте дату в заголовок")

            next_line()
            while line is not None and line.startswith("  "):
                next_line()

            while (
                header_no < 2
                and line is not None
                and line.rstrip() != ""
                and not line.startswith("% ")
            ):
                header_error("похоже, Вы забыли два пробела в начале строки")
                next_line()

    while line is not None:
        if line.startswith("```"):
            language = line.removeprefix("```").rstrip()
            if (
                language.lower() not in AVAILABLE_LANGUAGES
                and "```" not in language
            ):
                if language.lower() in ("с", "с++"):  # кириллицей
                    error(f"Вы ввели название языка {language} кириллицей")
                else:
                    error(f"Неопознанный язык подсветки синтаксиса {language}")
                    print(
                        "После «```» может располагаться название языка, "
                        "например, «```scheme», «```c++», «```python»"
                    )

            start = no
            next_line()
            while line is not None and line.rstrip() != "```":
                next_line()

            if line is None:
                print(f"{filename}:{start}:Незакрытый листинг кода")
                errors += 1
            else:
                next_line()
        else:
            if any(line.startswith("#" * n + " ") for n in range(1, 6)):
                if (prev or "").rstrip() != "":
                    error("Добавьте пустую строчку перед заголовком")
            elif line.startswith("#"):
                error("Добавьте пробел после «#»")
            next_line()

    return errors


if __name__ == "__main__":
    main()
