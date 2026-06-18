#!/usr/bin/env python3

import sys
import commonsearch


needle, haystack, pos = commonsearch.main(sys.argv[-1])
commonsearch.save_files(needle, haystack, pos)
