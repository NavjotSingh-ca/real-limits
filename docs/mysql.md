# MySQL: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Fresh install with --no-defaults, InnoDB, default SQL mode.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest table or column name

**64 characters** in version 9.7.4.
Past that: Identifier name 'aaa…' is too long.

- Counted: Characters (one byte each here).
- Versions: 9.7.4 (conda-forge): 64; 8.0.46 (Ubuntu 24.04 package): 64

## Columns in a table

**1,017 columns** in version 9.7.4.
Past that: Too many columns.

- Counted: INT columns in one CREATE TABLE.
- Versions: 9.7.4 (conda-forge): 1,017; 8.0.46 (Ubuntu 24.04 package): 1,017
- Note: InnoDB's own limit. The 4,096 in many guides is for other engines.

## Columns in an index

**16 columns** in version 9.7.4.
Past that: Too many key parts specified; max 16 parts allowed.

- Counted: Columns in one index.
- Versions: 9.7.4 (conda-forge): 16; 8.0.46 (Ubuntu 24.04 package): 16

## JSON nesting

**100 levels** in version 9.7.4.
Past that: The JSON document exceeds the maximum depth.

- Counted: Arrays inside each other, with one number in the innermost.
- Versions: 9.7.4 (conda-forge): 100; 8.0.46 (Ubuntu 24.04 package): 100

## Connections at the same time

**151 connections** in version 9.7.4.
Past that: Too many connections.

- Counted: Open connections when a normal user is refused.
- Setting: max_connections (151)
- Versions: 9.7.4 (conda-forge): 151; 8.0.46 (Ubuntu 24.04 package): 151

Fix, tested with 400:

```ini
[mysqld]
max_connections = 500
```

Before you use it: In my.cnf, which MySQL reads when it starts. Each connection costs memory. A pool of connections in the app often helps more.

## Longest column alias

**256 characters** in version 9.7.4.
Past that: No error. The name was cut to 256 characters. MySQL 8.0 only warns about something else: “Leading spaces are removed from name”. **This one is silent.**

- Counted: Characters in SELECT 1 AS alias.
- Versions: 9.7.4 (conda-forge): 256; 8.0.46 (Ubuntu 24.04 package): 256
- Note: The alias is cut in the middle, and the only warning is about something else.

## Largest VARCHAR(n) in utf8mb4

**16,383 characters** in version 9.7.4. (16 KB)
Past that: Column length too big for column 'x' (max = 16383); use BLOB or TEXT instead.

- Counted: The n, for a table with only this column.
- Versions: 9.7.4 (conda-forge): 16,383; 8.0.46 (Ubuntu 24.04 package): 16,383
- Elsewhere: [Practical MySQL](https://www.digibeatrix.com/db/en/mysql-en/data-types-en/mysql-varchar-type-guide/) says 16,383 (matches).

## Largest VARCHAR(n) in latin1

**65,532 characters** in version 9.7.4. (64 KB)
Past that: Row size too large. The maximum row size for the used table type, not counting BLOBs, is 65535. This includes storage overhead, check the manual. You have to change some columns to TEXT or BLOBs.

- Counted: The n, for a table with only this column that allows NULL.
- Versions: 9.7.4 (conda-forge): 65,532; 8.0.46 (Ubuntu 24.04 package): 65,532
- Note: 65,535 bytes per row, minus 2 for the length and 1 for NULL.

## Largest indexed VARCHAR(n) in utf8mb4

**768 characters** in version 9.7.4.
Past that: Specified key was too long; max key length is 3072 bytes.

- Counted: The n in a UNIQUE key.
- Versions: 9.7.4 (conda-forge): 768; 8.0.46 (Ubuntu 24.04 package): 768
- Note: In tables with ROW_FORMAT=COMPACT the limit is 767 bytes, which is VARCHAR(191). That is where the 191 in many projects comes from.

## TEXT column size

**65,535 bytes** in version 9.7.4. (64 KB)
Past that: Data too long for column 'x' at row 1.

- Counted: Bytes in one TEXT value.
- Versions: 9.7.4 (conda-forge): 65,535; 8.0.46 (Ubuntu 24.04 package): 65,535
- Note: BLOB has the same limit. With strict SQL mode switched off, MySQL cuts the value and only warns.

## Indexes per table

**64 indexes** in version 9.7.4.
Past that: Too many keys specified; max 64 keys allowed.

- Counted: Secondary indexes on one table.
- Versions: 9.7.4 (conda-forge): 64; 8.0.46 (Ubuntu 24.04 package): 64

## Tables in a join

**61 tables** in version 9.7.4.
Past that: Too many tables; MySQL can only use 61 tables in a join.

- Counted: Tables in one query.
- Versions: 9.7.4 (conda-forge): 61; 8.0.46 (Ubuntu 24.04 package): 61

## GROUP_CONCAT() result

**1,024 bytes** in version 9.7.4.
Past that: No error. The result was cut (Row 1 was cut by GROUP_CONCAT()). There is only a warning, which you see if you ask with SHOW WARNINGS. **This one is silent.**

- Counted: Bytes in the result.
- Setting: group_concat_max_len (1024)
- Versions: 9.7.4 (conda-forge): 1,024; 8.0.46 (Ubuntu 24.04 package): 1,024
- Note: The result is cut in the middle, with only a warning. MariaDB's default is 1,000 times higher.

Fix, tested with 500,000:

```sql
SET SESSION group_concat_max_len = 1000000;
```

Before you use it: It counts for this connection only.

## Largest SQL statement

**67,108,862 bytes** in version 9.7.4. (64 MB)
Past that: Got a packet bigger than 'max_allowed_packet' bytes.

- Counted: Bytes in one statement.
- Setting: max_allowed_packet (64M)
- Versions: 9.7.4 (conda-forge): 67,108,862; 8.0.46 (Ubuntu 24.04 package): 67,108,862

Fix, tested with 104,857,600:

```ini
[mysqld]
max_allowed_packet = 256M
```

Before you use it: In my.cnf. The program that sends the query has a limit of its own: 16 MB in the mysql command, 24 MB in mysqldump.

## Column comment

**1,024 characters** in version 9.7.4.
Past that: The maximum supported character limit for the field, 'x', has been exceeded (max = 1024).

- Counted: Characters.
- Versions: 9.7.4 (conda-forge): 1,024; 8.0.46 (Ubuntu 24.04 package): 1,024

## Table comment

**2,048 characters** in version 9.7.4.
Past that: Comment for table 't' is too long (max = 2048).

- Counted: Characters.
- Versions: 9.7.4 (conda-forge): 2,048; 8.0.46 (Ubuntu 24.04 package): 2,048

## User name

**32 characters** in version 9.7.4.
Past that: String 'aaa…' is too long for user name (should be no longer than 32).

- Counted: Characters.
- Versions: 9.7.4 (conda-forge): 32; 8.0.46 (Ubuntu 24.04 package): 32

## ENUM values

**65,535 values** in version 9.7.4.
Past that: Too many enumeration values for column x.

- Counted: Different values in one ENUM.
- Versions: 9.7.4 (conda-forge): 65,535; 8.0.46 (Ubuntu 24.04 package): 65,535

## Placeholders in a prepared statement

**65,535 parameters** in version 9.7.4.
Past that: Prepared statement contains too many placeholders.

- Counted: ? marks in one statement.
- Versions: 9.7.4 (conda-forge): 65,535; 8.0.46 (Ubuntu 24.04 package): 65,535

## DECIMAL digits

**65 digits** in version 9.7.4.
Past that: Too-big precision 66 specified for 'x'. Maximum is 65.

- Counted: Digits in DECIMAL(n,0).
- Versions: 9.7.4 (conda-forge): 65; 8.0.46 (Ubuntu 24.04 package): 65
