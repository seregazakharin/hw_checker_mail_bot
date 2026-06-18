#!/usr/bin/env python3

import os
import sys


def main(argv):
    fig_no = 1
    for source in argv[1:]:
        lines = []
        with open(source) as fsrc:
            for line in fsrc:
                lines.append(line)
                if line.strip() != "```dot":
                    continue

                figure_src = f"figure{fig_no}.dot"
                figure_out = f"figure{fig_no}.png"

                with open(figure_src, "w") as fdest:
                    for line in fsrc:
                        lines.append(line)
                        if line.strip() == "```":
                            break

                        print(line, end="", file=fdest)
                    else:
                        error("unclosed listing")

                command_line = f"dot {figure_src} -Tpng -o {figure_out}"
                retcode = os.system(command_line)
                if retcode != 0:
                    error("Can't run '{command_line}'")

                lines.append("\n")
                lines.append(f"![]({figure_out})\n")
                lines.append("\n")

                fig_no += 1

        with open(source, "w") as fdest:
            fdest.write("".join(lines))


def error(message):
    print("ERROR: {message}", file=sys.stderr)
    exit(1)


if __name__ == "__main__":
    main(sys.argv)
