# Linux: default limits, tested

> Measured 2026-12-22 by running the program until it broke. Plain system calls on an ext4 disk.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest file name

**255 bytes** in version kernel 7.0.0.
Past that: File name too long.

- Counted: Bytes in one name.
- Versions: kernel 7.0.0 (test machine): 255; kernel 6.18.44 (test machine): 255

## Longest path

**4,095 bytes** in version kernel 7.0.0.
Past that: File name too long.

- Counted: Bytes in one path given to a system call.
- Versions: kernel 7.0.0 (test machine): 4,095; kernel 6.18.44 (test machine): 4,095

## Symlinks in a row

**40 links** in version kernel 7.0.0.
Past that: Too many levels of symbolic links.

- Counted: Links that lead to each other.
- Versions: kernel 7.0.0 (test machine): 40; kernel 6.18.44 (test machine): 40

## One command line argument

**131,071 bytes** in version kernel 7.0.0. (128 KB)
Past that: Argument list too long.

- Counted: Bytes in a single argument.
- Versions: kernel 7.0.0 (test machine): 131,071; kernel 6.18.44 (test machine): 131,071

## All command line arguments

**4,156,863 bytes** in version kernel 7.0.0. (about 4 MB)
Past that: Argument list too long.

- Counted: Bytes in many 1,000 byte arguments, with an empty environment and the usual 8 MB stack limit.
- Versions: kernel 7.0.0 (test machine): 4,156,863; kernel 6.18.44 (test machine): 2,078,413
- Note: 2 MB in total, but every argument also costs 8 bytes for its pointer. A quarter of the stack limit (ulimit -s) decides, so it can differ.

## Unix socket path

**107 bytes** in version kernel 7.0.0.
Past that: AF_UNIX path too long.

- Counted: Bytes, without the closing zero.
- Versions: kernel 7.0.0 (test machine): 107; kernel 6.18.44 (test machine): 107

## Pipe buffer

**65,536 bytes** in version kernel 7.0.0. (64 KB)
Past that: the writer waits until someone reads.

- Counted: Bytes a program can write before it has to wait for the reader.
- Versions: kernel 7.0.0 (test machine): 65,536; kernel 6.18.44 (test machine): 65,536
- Note: This is why a program can hang when you start it, wait for it to finish, and only then read its output.

## Line typed or pasted into a terminal

**4,095 characters** in version kernel 7.0.0.
Past that: No error. The program receives only 4095 characters. **This one is silent.**

- Counted: Characters before Enter, when a program reads normal input.
- Versions: kernel 7.0.0 (test machine): 4,095; kernel 6.18.44 (test machine): 4,095
- Note: Long tokens pasted into a prompt lose their end. Use a file or a pipe instead.

## Process and thread name

**15 characters** in version kernel 7.0.0.
Past that: No error. The name was cut to 15 characters. **This one is silent.**

- Counted: Characters.
- Versions: kernel 7.0.0 (test machine): 15; kernel 6.18.44 (test machine): 15

## Host name

**64 characters** in version kernel 7.0.0.
Past that: hostname: name too long.

- Counted: Characters.
- Versions: kernel 7.0.0 (test machine): 64; kernel 6.18.44 (test machine): 64

## The #! line of a script

**255 characters** in version kernel 7.0.0.
Past that: No error. The line was cut, so the program gets a shorter argument. **This one is silent.**

- Counted: Characters, #! included.
- Versions: kernel 7.0.0 (test machine): 255; kernel 6.18.44 (test machine): 255
- Note: The rest of the line is cut off without an error. If the cut falls inside the interpreter's path, the script does not start.

## User name

**32 characters** in version kernel 7.0.0.
Past that: useradd: invalid user name 'aaa…': use --badname to ignore.

- Counted: Characters, as accepted by useradd.
- Versions: kernel 7.0.0 (test machine): 32; kernel 6.18.44 (test machine): 32
