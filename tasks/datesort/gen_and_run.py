#!/usr/bin/env python3

import datetime
import random
import sys


def print_date_array(array, file):
    for x in array:
        print(datetime.date.fromordinal(x).strftime("%Y %m %d"), file=file)

START = datetime.date(1970, 1, 1).toordinal()
END = datetime.date(2030, 12, 31).toordinal()

param = sys.argv[-1]
if param.isdigit():
    nelems = int(param)
else:
    nelems = int(1.5**random.randint(1, 20))

array = [random.randint(START, END) for _ in range(nelems)]

with open('input.txt', 'w') as f:
    print(nelems, file=f)
    print_date_array(array, f)

array.sort()

with open('expected-output.txt', 'w') as f:
    print_date_array(array, f)
