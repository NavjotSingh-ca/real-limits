# Java (javac): default limits, tested

> Measured 2026-12-23 by running the program until it broke. Small generated classes compiled with javac.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Array dimensions

**255 dimensions** in version 27.0.1.1.
Past that: array type has too many dimensions.

- Counted: Pairs of [] in one type.

## Longest string literal

**65,534 bytes** in version 27.0.1.1. (64 KB)
Past that: constant string too long.

- Counted: Bytes in one constant.

## Method parameters

**255 parameters** in version 27.0.1.1.
Past that: too many parameters.

- Counted: int parameters of a static method.

## Items in an int array literal

**10,943 items** in version 27.0.1.1.
Past that: code too large.

- Counted: Numbers in one static int[] = {…}.
- Note: A method may be 64 KB of bytecode, and each number costs a few bytes. Bigger numbers mean fewer items.

## Enum constants

**4,103 constants** in version 27.0.1.1.
Past that: code too large.

- Counted: Constants with short names in one enum.
- Note: The same 64 KB method limit. Longer names or constructor arguments mean fewer constants.

## Fields in a class

**65,521 fields** in version 27.0.1.1.
Past that: too many constants.

- Counted: Static int fields with short names.
