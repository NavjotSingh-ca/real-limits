# MongoDB: default limits, tested

> Measured 2026-12-22 by running the program until it broke. A single server with no config. This package is a debug build; a limit known to differ in debug builds was left out.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest database name

**63 characters** in version 9.0.9.
Past that: db name must be at most 63 characters, found: 64.

- Counted: Characters.

## Largest document

**16,777,216 bytes** in version 9.0.9. (16 MB)
Past that: object to insert too large. size in bytes: 16777217, max size: 16777216.

- Counted: Bytes in one BSON document.

## Nesting in a document

**180 levels** in version 9.0.9.
Past that: cannot insert document :: caused by :: object exceeds 180 levels of nesting.

- Counted: Objects inside the outer document.
- Note: MongoDB's manual promises only 100. More worked in this test, but stay under 100 to be safe.
- Elsewhere: [MongoDB manual](https://www.mongodb.com/ja-jp/docs/v8.2/reference/limits/) says no more than 100 levels (lower than what worked).

## Fields in a compound index

**32 fields** in version 9.0.9.
Past that: too many compound keys.

- Counted: Fields in one index.

## Indexes per collection

**64 indexes** in version 9.0.9.
Past that: add index fails, too many indexes.

- Counted: Indexes, the one on _id included.

## Longest collection name

**251 characters** in version 9.0.9.
Past that: Fully qualified namespace is too long. Namespace: lim.ccc… Max: 255.

- Counted: Characters, in a database with a 3 letter name. Database, dot and name together may be 255 bytes.
- Note: The 255 byte limit covers the database name, the dot and the collection name together.

## Longest regular expression

**32,764 characters** in version 9.0.9. (32 KB)
Past that: Regular expression is invalid: pattern string is longer than the limit set by the application.

- Counted: Characters in one $regex.

## Documents in one insert

**100,000 documents** in version 9.0.9.
Past that: Write batch sizes must be between 1 and 100000. Got 100001 operations.

- Counted: Documents in one insert command. Drivers split larger lists for you.
