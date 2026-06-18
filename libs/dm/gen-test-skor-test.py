#!/usr/bin/env python3

import os
import shutil
import sys


BASE_DIR=os.path.dirname(__file__) + '/skor'


def main():
    param = sys.argv[-1]

    shutil.copyfile(f'{BASE_DIR}/{param}', 'input.txt')
    shutil.copyfile(f'{BASE_DIR}/{param}.a', 'expected-output.txt')


if __name__=='__main__':
    main()
