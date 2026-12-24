# PostgreSQL: default limits, tested

> Measured 2026-12-23 by running the program until it broke. A fresh database made by initdb, no settings changed.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest table or column name

**63 characters** in version 19.0.
Past that: No error. The name was cut to 63 bytes. PostgreSQL only sends a NOTICE. **This one is silent.**

- Counted: Characters (one byte each here).
- Setting: NAMEDATALEN, set when PostgreSQL is compiled
- Versions: 19.0 (conda-forge): 63; 18.7 (conda-forge): 63; 16.16 (Ubuntu 24.04 package): 63; 16.15 (Ubuntu 24.04 package): 63
- Note: PostgreSQL prints a NOTICE and cuts the name. Two long names that start the same then clash.

## Longest database name

**63 characters** in version 19.0.
Past that: No error. The name was cut to 63 bytes. PostgreSQL only sends a NOTICE. **This one is silent.**

- Counted: Characters.
- Versions: 19.0 (conda-forge): 63; 18.7 (conda-forge): 63; 16.16 (Ubuntu 24.04 package): 63; 16.15 (Ubuntu 24.04 package): 63

## Columns in a table

**1,600 columns** in version 19.0.
Past that: tables can have at most 1600 columns.

- Counted: INT columns in one CREATE TABLE.
- Versions: 19.0 (conda-forge): 1,600; 18.7 (conda-forge): 1,600; 16.16 (Ubuntu 24.04 package): 1,600; 16.15 (Ubuntu 24.04 package): 1,600

## Columns in a SELECT

**1,664 columns** in version 19.0.
Past that: target lists can have at most 1664 entries.

- Counted: Values in one SELECT list.
- Versions: 19.0 (conda-forge): 1,664; 18.7 (conda-forge): 1,664; 16.16 (Ubuntu 24.04 package): 1,664; 16.15 (Ubuntu 24.04 package): 1,664

## Columns of BIGINT you can fill in one row

**1,017 columns** in version 19.0.
Past that: row is too big: size 8168, maximum size 8160.

- Counted: Columns with a value, in one inserted row.
- Versions: 19.0 (conda-forge): 1,017; 18.7 (conda-forge): 1,017; 16.16 (Ubuntu 24.04 package): 1,017; 16.15 (Ubuntu 24.04 package): 1,017

## Largest VARCHAR(n)

**10,485,760 characters** in version 19.0. (10 MB)
Past that: length for type varchar cannot exceed 10485760.

- Counted: The n in varchar(n).
- Versions: 19.0 (conda-forge): 10,485,760; 18.7 (conda-forge): 10,485,760; 16.16 (Ubuntu 24.04 package): 10,485,760; 16.15 (Ubuntu 24.04 package): 10,485,760
- Note: The error "value too long for type character varying(255)" is not about this limit. It means that the column was made with varchar(255): change it with ALTER TABLE … ALTER COLUMN … TYPE text. Plain text or varchar without a number holds up to about 1 GB.

## Longest text in a unique index

**2,692 characters** in version 19.0.
Past that: index row size 2712 exceeds btree version 4 maximum 2704 for index "lim_x_key" DETAIL: Index row references tuple (0,1) in relation "lim". HINT: Values larger than 1/3 of a buffer page cannot be indexed. Consider a function index of an MD5…

- Counted: Characters of text that does not compress, such as a token.
- Versions: 19.0 (conda-forge): 2,692; 18.7 (conda-forge): 2,692; 16.16 (Ubuntu 24.04 package): 2,692; 16.15 (Ubuntu 24.04 package): 2,692
- Note: Text that repeats a lot compresses, so it can be longer. Tokens and hashes do not.

Fix, tested with 100,000:

```sql
ALTER TABLE t ADD EXCLUDE USING hash (token WITH =);
```

Before you use it: It works like UNIQUE for text of any length, and also speeds up WHERE token = …. Two things it can't do: ON CONFLICT DO UPDATE, and foreign keys.

## Largest text value

**1,069,547,496 bytes** in version 19.0. (1020 MB)
Past that: invalid memory alloc request size 1073741824.

- Counted: Bytes, filled with one repeated letter.
- Versions: 19.0 (conda-forge): 1,069,547,496; 18.7 (conda-forge): 1,073,741,771; 16.16 (Ubuntu 24.04 package): 1,073,741,771; 16.15 (Ubuntu 24.04 package): 1,073,741,771

## Parameters in a query

**65,535 parameters** in version 19.0.
Past that: executing query failed: number of parameters must be between 0 and 65535.

- Counted: Bound parameters ($1, $2…) in one statement.
- Versions: 19.0 (conda-forge): 65,535; 18.7 (conda-forge): 65,535; 16.16 (Ubuntu 24.04 package): 65,535; 16.15 (Ubuntu 24.04 package): 65,535

## Function arguments

**100 arguments** in version 19.0.
Past that: functions cannot have more than 100 arguments.

- Counted: Arguments of one function.
- Versions: 19.0 (conda-forge): 100; 18.7 (conda-forge): 100; 16.16 (Ubuntu 24.04 package): 100; 16.15 (Ubuntu 24.04 package): 100

## Columns in an index

**32 columns** in version 19.0.
Past that: cannot use more than 32 columns in an index.

- Counted: Columns in one index.
- Versions: 19.0 (conda-forge): 32; 18.7 (conda-forge): 32; 16.16 (Ubuntu 24.04 package): 32; 16.15 (Ubuntu 24.04 package): 32

## Longest enum label

**63 characters** in version 19.0.
Past that: invalid enum label "aaa…".

- Counted: Characters in one label.
- Versions: 19.0 (conda-forge): 63; 18.7 (conda-forge): 63; 16.16 (Ubuntu 24.04 package): 63; 16.15 (Ubuntu 24.04 package): 63

## NUMERIC precision

**1,000 digits** in version 19.0.
Past that: NUMERIC precision 1001 must be between 1 and 1000.

- Counted: Digits in numeric(n).
- Versions: 19.0 (conda-forge): 1,000; 18.7 (conda-forge): 1,000; 16.16 (Ubuntu 24.04 package): 1,000; 16.15 (Ubuntu 24.04 package): 1,000

## Array dimensions

**6 dimensions** in version 19.0.
Past that: number of array dimensions exceeds the maximum allowed (6) LINE 1: select '{{{{{{{1}}}}}}}'::int[] ^.

- Counted: Dimensions of one array.
- Versions: 19.0 (conda-forge): 6; 18.7 (conda-forge): 6; 16.16 (Ubuntu 24.04 package): 6; 16.15 (Ubuntu 24.04 package): 6

## NOTIFY payload

**7,999 characters** in version 19.0.
Past that: payload string too long.

- Counted: Characters in one payload.
- Versions: 19.0 (conda-forge): 7,999; 18.7 (conda-forge): 7,999; 16.16 (Ubuntu 24.04 package): 7,999; 16.15 (Ubuntu 24.04 package): 7,999

## JSON nesting

**16,327 levels** in version 19.0.
Past that: stack depth limit exceeded HINT: Increase the configuration parameter "max_stack_depth" (currently 2048kB), after ensuring the platform's stack depth limit is adequate.

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: max_stack_depth (2MB)
- Versions: 19.0 (conda-forge): 16,327; 18.7 (conda-forge): 16,337; 16.16 (Ubuntu 24.04 package): 16,361; 16.15 (Ubuntu 24.04 package): 16,362

## Longest word in full text search

**2,047 bytes** in version 19.0.
Past that: word is too long (2048 bytes, max 2047 bytes).

- Counted: Bytes in one word.
- Versions: 19.0 (conda-forge): 2,047; 18.7 (conda-forge): 2,047; 16.16 (Ubuntu 24.04 package): 2,047; 16.15 (Ubuntu 24.04 package): 2,046
- Note: Changed: 2,046 in version 16.15. A later update, 16.16, made it 2,047 like the others.

## application_name length

**63 characters** in version 19.0.
Past that: No error. The name was cut. PostgreSQL only sends a NOTICE. **This one is silent.**

- Counted: Characters.
- Versions: 19.0 (conda-forge): 63; 18.7 (conda-forge): 63; 16.16 (Ubuntu 24.04 package): 63; 16.15 (Ubuntu 24.04 package): 63

## Latest year in a timestamp

**294,276** in version 19.0.
Past that: timestamp out of range: "294277-01-01".

- Counted: The year.
- Versions: 19.0 (conda-forge): 294,276; 18.7 (conda-forge): 294,276; 16.16 (Ubuntu 24.04 package): 294,276; 16.15 (Ubuntu 24.04 package): 294,276

## Connections at the same time

**97 connections** in version 19.0.
Past that: remaining connection slots are reserved for roles with the SUPERUSER attribute.

- Counted: Open connections when a normal user is refused.
- Setting: max_connections (100) minus superuser_reserved_connections (3)
- Versions: 19.0 (conda-forge): 97; 18.7 (conda-forge): 97; 16.16 (Ubuntu 24.04 package): 97; 16.15 (Ubuntu 24.04 package): 97
- Note: The last 3 of the 100 slots are kept for superusers.

Fix, tested with 250:

```ini
max_connections = 300  # postgresql.conf, needs a restart
```

Before you use it: Each connection costs memory, also when nothing happens on it. With many short ones, a pooler such as PgBouncer helps more.
