# Advent of Code 2026 🎄

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Clean, efficient, and modern solutions for the [Advent of Code 2026](https://adventofcode.com/2026) event. 

This repository is built as a modular Python project, prioritizing standard library tools, strict typing, and test-driven development without relying on heavy external dependencies.

## Project Layout

```text
advent-of-code-2026/
├── README.md
├── LICENSE                  # MIT License
├── .gitignore               # Ignores inputs/ and __pycache__/
├── aoc2026/                 # Main Python package
│   ├── __init__.py
│   ├── util.py              # Shared CLI and I/O utilities
│   ├── day01.py             # Dusty Shed (Parts 1 & 2)
│   └── day02.py             # Fulminating Farmland (Parts 1 & 2)
├── inputs/                  # Personal puzzle inputs (gitignored!)
│   ├── day01.txt
│   └── day02.txt
└── tests/                   # Unittest suites using official examples
    ├── __init__.py
        ├── test_day01.py
            └── test_day02.py
```
