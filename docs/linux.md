# Linux: default limits, tested

> Measured 2026-12-21 by running the program until it broke. Plain system calls on an ext4 disk.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest file name

**255 bytes** in version kernel 6.18.44.
Past that: File name too long.

- Counted: Bytes in one name.

## Longest path

**4,095 bytes** in version kernel 6.18.44.
Past that: File name too long.

- Counted: Bytes in one path given to a system call.

## Symlinks in a row

**40 links** in version kernel 6.18.44.
Past that: Too many levels of symbolic links.

- Counted: Links that lead to each other.

## One command line argument

**131,071 bytes** in version kernel 6.18.44. (128 KB)
Past that: Argument list too long.

- Counted: Bytes in a single argument.

## All command line arguments

**2,078,413 bytes** in version kernel 6.18.44. (about 2 MB)
Past that: Argument list too long.

- Counted: Bytes in many 1,000 byte arguments, with an empty environment and the usual 8 MB stack limit.
- Note: 2 MB in total, but every argument also costs 8 bytes for its pointer. A quarter of the stack limit (ulimit -s) decides, so it can differ.

## Unix socket path

**107 bytes** in version kernel 6.18.44.
Past that: AF_UNIX path too long.

- Counted: Bytes, without the closing zero.

## Pipe buffer

**65,536 bytes** in version kernel 6.18.44. (64 KB)
Past that: the writer waits until someone reads.

- Counted: Bytes a program can write before it has to wait for the reader.
- Note: This is why a program can hang when you start it, wait for it to finish, and only then read its output.

## Line typed or pasted into a terminal

**4,095 characters** in version kernel 6.18.44.
Past that: No error. The program receives only 4095 characters. **This one is silent.**

- Counted: Characters before Enter, when a program reads normal input.
- Note: Long tokens pasted into a prompt lose their end. Use a file or a pipe instead.

## Process and thread name

**15 characters** in version kernel 6.18.44.
Past that: No error. The name was cut to 15 characters. **This one is silent.**

- Counted: Characters.

## Host name

**64 characters** in version kernel 6.18.44.
Past that: hostname: name too long.

- Counted: Characters.

## The #! line of a script

**255 characters** in version kernel 6.18.44.
Past that: No error. The line was cut, so the program gets a shorter argument. **This one is silent.**

- Counted: Characters, #! included.
- Note: The rest of the line is cut off without an error. If the cut falls inside the interpreter's path, the script does not start.

## User name

**32 characters** in version kernel 6.18.44.
Past that: useradd: invalid user name 'aaa…': use --badname to ignore.

- Counted: Characters, as accepted by useradd.
