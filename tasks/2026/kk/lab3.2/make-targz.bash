#!/usr/bin/bash

dos2unix *
unix2dos run.bat
tar czvf ../../../../src/web/static/assets/parser_bison-2026.tar.gz *.h *.l *.y run.* input.txt
