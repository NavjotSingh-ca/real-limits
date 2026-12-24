# Redis: default limits, tested

> Measured 2026-12-24 by running the program until it broke. No config file.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest value

**536,870,912 bytes** in version 8.12.2. (512 MB)
Past that: ERR Protocol error: invalid bulk length.

- Counted: Bytes in one value sent with SET.
- Setting: proto-max-bulk-len (512mb)
- Versions: 8.12.2 (conda-forge): 536,870,912; 7.0.15 (Ubuntu 24.04 package): 536,870,912

## Largest string built with SETRANGE or APPEND

**536,870,912 bytes** in version 8.12.2. (512 MB)
Past that: ERR string exceeds maximum allowed size (proto-max-bulk-len).

- Counted: Bytes in the final value.
- Setting: proto-max-bulk-len (512mb)
- Versions: 8.12.2 (conda-forge): 536,870,912; 7.0.15 (Ubuntu 24.04 package): 536,870,912

## Largest key

**536,870,912 bytes** in version 8.12.2. (512 MB)
Past that: ERR Protocol error: invalid bulk length.

- Counted: Bytes in one key.
- Setting: proto-max-bulk-len (512mb)
- Versions: 8.12.2 (conda-forge): 536,870,912; 7.0.15 (Ubuntu 24.04 package): 536,870,912

## Inline command

**81,910 bytes** in version 8.12.2. (about 80 KB)
Past that: ERR Protocol error: too big inline request.

- Counted: Bytes in one plain text line (telnet style, not a normal client).
- Versions: 8.12.2 (conda-forge): 81,910; 7.0.15 (Ubuntu 24.04 package): 81,910
- Note: The check runs after each 16 KB is read, so more than the 64 KB in the source code gets through.

## Arguments per command

**No limit found up to 4,194,304 arguments** in version 8.12.2.

- Counted: Arguments in one command.
- Versions: 8.12.2 (conda-forge): no limit up to 4,194,304; 7.0.15 (Ubuntu 24.04 package): no limit up to 4,194,304

## Databases

**16 databases** in version 8.12.2.
Past that: ERR DB index is out of range.

- Counted: Numbered databases for SELECT.
- Setting: databases (16)
- Versions: 8.12.2 (conda-forge): 16; 7.0.15 (Ubuntu 24.04 package): 16
