# Python: default limits, tested

> Measured 2026-12-23 by running the program until it broke. CPython, no flags.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Function arguments

**No limit found up to 100,000 arguments** in version 3.15.3.

- Counted: Arguments in one call.
- Versions: 3.15.3 (conda-forge): no limit up to 100,000; 3.12.3 (Ubuntu 24.04 package): no limit up to 100,000; 3.10.22 (conda-forge): no limit up to 100,000

## JSON nesting

**52,008 levels** in version 3.15.3.
Past that: RecursionError: Stack overflow (used 8136 kB) while decoding a JSON array from a unicode string.

- Counted: Arrays inside each other, with one number in the innermost.
- Versions: 3.15.3 (conda-forge): 52,008; 3.12.3 (Ubuntu 24.04 package): 9,997; 3.10.22 (conda-forge): 995
- Note: Changed: about 995 in Python 3.10 and 9,997 in 3.12, which had fixed limits. Python 3.15 stops when the stack is really full, so it depends on the machine. Measured twice: 52,008 and 52,012. The lower one is shown.

## Digits when turning text into an int

**4,300 digits** in version 3.15.3.
Past that: ValueError: Exceeds the limit (4300 digits) for integer string conversion: value has 4301 digits; use sys.set_int_max_str_digits() to increase the limit.

- Counted: Digits in int('999…').
- Setting: sys.set_int_max_str_digits() (4300)
- Versions: 3.15.3 (conda-forge): 4,300; 3.12.3 (Ubuntu 24.04 package): 4,300; 3.10.22 (conda-forge): 4,300

Fix, tested with 50,000:

```python
sys.set_int_max_str_digits(100000)
```

Before you use it: The limit is there because turning very long numbers into an int takes very long, and that can be used to block a server. 0 would switch it off.

## Largest CSV field

**131,072 characters** in version 3.15.3. (128 KB)
Past that: Error: field larger than field limit (131072).

- Counted: Characters in one field.
- Setting: csv.field_size_limit() (131072)
- Versions: 3.15.3 (conda-forge): 131,072; 3.12.3 (Ubuntu 24.04 package): 131,072; 3.10.22 (conda-forge): 131,072

Fix, tested with 5,242,880:

```python
csv.field_size_limit(10 * 1024 * 1024)
```

Before you use it: One field may now take up to 10 MB of memory. It counts for the whole program.

## Nested brackets in source code

**200 levels** in version 3.15.3.
Past that: SyntaxError: too many nested parentheses.

- Counted: Brackets inside each other.
- Versions: 3.15.3 (conda-forge): 200; 3.12.3 (Ubuntu 24.04 package): 200; 3.10.22 (conda-forge): 200

## Nested loops in source code

**21 levels** in version 3.15.3.
Past that: SyntaxError: too many statically nested blocks.

- Counted: for loops inside each other.
- Versions: 3.15.3 (conda-forge): 21; 3.12.3 (Ubuntu 24.04 package): 20; 3.10.22 (conda-forge): 20
- Note: Changed: 20 in Python 3.10 and 3.12.

## Indentation levels

**99 levels** in version 3.15.3.
Past that: IndentationError: too many levels of indentation.

- Counted: Levels of indentation.
- Versions: 3.15.3 (conda-forge): 99; 3.12.3 (Ubuntu 24.04 package): 99; 3.10.22 (conda-forge): 99

## Latest year in datetime

**9,999** in version 3.15.3.
Past that: ValueError: year must be in 1..9999, not 10000.

- Counted: The year.
- Versions: 3.15.3 (conda-forge): 9,999; 3.12.3 (Ubuntu 24.04 package): 9,999; 3.10.22 (conda-forge): 9,999

## Recursion depth

**999 calls** in version 3.15.3.
Past that: RecursionError: maximum recursion depth exceeded.

- Counted: Calls of a tiny function inside itself.
- Setting: sys.setrecursionlimit() (1000)
- Versions: 3.15.3 (conda-forge): 999; 3.12.3 (Ubuntu 24.04 package): 999; 3.10.22 (conda-forge): 998

Fix, tested with 5,000:

```python
sys.setrecursionlimit(10000)
```

Before you use it: It can crash Python instead of raising an error when the real stack runs out, most of all before version 3.12. A loop is safer.
