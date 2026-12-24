# MariaDB: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Fresh install with --no-defaults, InnoDB, default SQL mode.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest table or column name

**64 characters** in version 10.11.14.
Past that: Incorrect table name 'aaa…'.

- Counted: Characters (one byte each here).

## Columns in a table

**1,017 columns** in version 10.11.14.
Past that: Can't create table `lim`.`t` (errno: 185 "Too many columns").

- Counted: INT columns in one CREATE TABLE.

## Columns in an index

**32 columns** in version 10.11.14.
Past that: Too many key parts specified; max 32 parts allowed.

- Counted: Columns in one index.

## JSON nesting

**31 levels** in version 10.11.14.
Past that: json_valid() says the document is not valid.

- Counted: Arrays inside each other, with one number in the innermost.

## Connections at the same time

**151 connections** in version 10.11.14.
Past that: Too many connections.

- Counted: Open connections when a normal user is refused.
- Setting: max_connections (151)
- Note: A normal user is refused after 151 connections.

## Longest column alias

**255 characters** in version 10.11.14.
Past that: No error. The name was cut to 255 characters. **This one is silent.**

- Counted: Characters in SELECT 1 AS alias.

## Largest VARCHAR(n) in utf8mb4

**16,383 characters** in version 10.11.14. (16 KB)
Past that: Column length too big for column 'x' (max = 16383); use BLOB or TEXT instead.

- Counted: The n, for a table with only this column.

## Largest VARCHAR(n) in latin1

**65,532 characters** in version 10.11.14. (64 KB)
Past that: Column length too big for column 'x' (max = 65532); use BLOB or TEXT instead.

- Counted: The n, for a table with only this column that allows NULL.

## Largest indexed VARCHAR(n) in utf8mb4

**No limit found up to 16,000 characters** in version 10.11.14.

- Counted: The n in a UNIQUE key.
- Note: MariaDB quietly uses a hash index for long unique keys. A normal (not unique) index still stops at 3,072 bytes.

## TEXT column size

**65,535 bytes** in version 10.11.14. (64 KB)
Past that: Data too long for column 'x' at row 1.

- Counted: Bytes in one TEXT value.

## Indexes per table

**64 indexes** in version 10.11.14.
Past that: Too many keys specified; max 64 keys allowed.

- Counted: Secondary indexes on one table.

## Tables in a join

**61 tables** in version 10.11.14.
Past that: Too many tables; MariaDB can only use 61 tables in a join.

- Counted: Tables in one query.

## GROUP_CONCAT() result

**1,048,576 bytes** in version 10.11.14. (1 MB)
Past that: No error. The result was cut (Row 1 was cut by GROUP_CONCAT()). There is only a warning, which you see if you ask with SHOW WARNINGS. **This one is silent.**

- Counted: Bytes in the result.
- Setting: group_concat_max_len (1M)

## Largest SQL statement

**16,777,214 bytes** in version 10.11.14. (16 MB)
Past that: Got a packet bigger than 'max_allowed_packet' bytes.

- Counted: Bytes in one statement.
- Setting: max_allowed_packet (16M)

## Column comment

**1,024 characters** in version 10.11.14.
Past that: Comment for field 'x' is too long (max = 1024).

- Counted: Characters.

## Table comment

**2,048 characters** in version 10.11.14.
Past that: Comment for table 't' is too long (max = 2048).

- Counted: Characters.

## User name

**128 characters** in version 10.11.14.
Past that: String 'aaa…...' is too long for user name (should be no longer than 128).

- Counted: Characters.

## Placeholders in a prepared statement

**65,535 parameters** in version 10.11.14.
Past that: Prepared statement contains too many placeholders.

- Counted: ? marks in one statement.

## DECIMAL digits

**65 digits** in version 10.11.14.
Past that: Too big precision specified for 'x'. Maximum is 65.

- Counted: Digits in DECIMAL(n,0).
