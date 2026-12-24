# SQLite: default limits, tested

> Measured 2026-12-24 by running the program until it broke. The sqlite3 command line program. SQLite's limits are chosen when it is compiled, so the copy inside your language or phone can differ.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest table name

**No limit found up to 500,000 characters** in version 3.55.0.

- Counted: Characters.
- Versions: 3.55.0 (conda-forge): no limit up to 500,000; 3.45.1 (Ubuntu 24.04 package): no limit up to 500,000

## Columns in a table

**2,000 columns** in version 3.55.0.
Past that: Parse error near line 1: too many columns on t.

- Counted: INT columns in one CREATE TABLE.
- Setting: SQLITE_MAX_COLUMN, set when compiled
- Versions: 3.55.0 (conda-forge): 2,000; 3.45.1 (Ubuntu 24.04 package): 2,000

## Parameters in a query

**250,000 parameters** in version 3.55.0.
Past that: Parse error near line 1: variable number must be between ?1 and ?250000.

- Counted: Bound parameters (?) in one statement.
- Setting: SQLITE_MAX_VARIABLE_NUMBER, set when SQLite is compiled
- Versions: 3.55.0 (conda-forge): 250,000; 3.45.1 (Ubuntu 24.04 package): 250,000
- Note: This is Ubuntu's and conda-forge's build. SQLite's own default is 32,766 since version 3.32 and was 999 before. Phones and bundled copies often use those.
- Elsewhere: [Sling Academy](https://www.slingacademy.com/article/sqlite-error-too-many-sql-variables/) says 999 (out of date).
- Elsewhere: [DB Pro](https://www.dbpro.app/learn/sqlite/errors/too-many-variables) says 32,766 since 3.32 (right for SQLite's own default, lower than this build).

## Function arguments

**1,000 arguments** in version 3.55.0.
Past that: Parse error near line 1: too many arguments on function max.

- Counted: Arguments of one function.
- Setting: SQLITE_MAX_FUNCTION_ARG, set when compiled
- Versions: 3.55.0 (conda-forge): 1,000; 3.45.1 (Ubuntu 24.04 package): 127
- Note: Changed: 127 in version 3.45.1.

## JSON nesting

**1,000 levels** in version 3.55.0.
Past that: json_valid() says the document is not valid.

- Counted: Arrays inside each other, with one number in the innermost.
- Versions: 3.55.0 (conda-forge): 1,000; 3.45.1 (Ubuntu 24.04 package): 1,000

## Tables in a join

**64 tables** in version 3.55.0.
Past that: Parse error near line 1: at most 64 tables in a join.

- Counted: Tables in one query.
- Versions: 3.55.0 (conda-forge): 64; 3.45.1 (Ubuntu 24.04 package): 64

## Largest SQL statement

**No limit found up to 67,108,864 bytes** in version 3.55.0.

- Counted: Bytes in one statement.
- Versions: 3.55.0 (conda-forge): no limit up to 67,108,864; 3.45.1 (Ubuntu 24.04 package): no limit up to 67,108,864

## Expression depth

**10,000 terms** in version 3.55.0.
Past that: Parse error near line 1: Expression tree is too large (maximum depth 10000).

- Counted: Terms in 1+1+1+….
- Setting: SQLITE_MAX_EXPR_DEPTH, set when compiled
- Versions: 3.55.0 (conda-forge): 10,000; 3.45.1 (Ubuntu 24.04 package): 1,000
- Note: Changed: 1,000 in version 3.45.1.

## SELECTs in a UNION ALL

**500 queries** in version 3.55.0.
Past that: Parse error near line 1: too many terms in compound SELECT.

- Counted: SELECTs joined together.
- Setting: SQLITE_MAX_COMPOUND_SELECT, set when compiled
- Versions: 3.55.0 (conda-forge): 500; 3.45.1 (Ubuntu 24.04 package): 500

## LIKE pattern

**50,000 bytes** in version 3.55.0. (about 48.8 KB)
Past that: Error near line 1: LIKE or GLOB pattern too complex.

- Counted: Bytes in the pattern.
- Setting: SQLITE_MAX_LIKE_PATTERN_LENGTH, set when compiled
- Versions: 3.55.0 (conda-forge): 50,000; 3.45.1 (Ubuntu 24.04 package): 50,000

## Attached databases

**10 databases** in version 3.55.0.
Past that: Error near line 1: too many attached databases - max 10.

- Counted: Databases attached at once.
- Setting: SQLITE_MAX_ATTACHED, set when compiled
- Versions: 3.55.0 (conda-forge): 10; 3.45.1 (Ubuntu 24.04 package): 10

## Largest value

**1,000,000,000 bytes** in version 3.55.0. (about 953.7 MB)
Past that: Error near line 1: string or blob too big.

- Counted: Bytes in one value.
- Setting: SQLITE_MAX_LENGTH, set when compiled
- Versions: 3.55.0 (conda-forge): 1,000,000,000; 3.45.1 (Ubuntu 24.04 package): 1,000,000,000

## Trigger recursion

**1,000 levels** in version 3.55.0.
Past that: Error near line 1: triggers nested too deep.

- Counted: Triggers inside each other.
- Setting: SQLITE_MAX_TRIGGER_DEPTH, set when compiled
- Versions: 3.55.0 (conda-forge): 1,000; 3.45.1 (Ubuntu 24.04 package): 1,000
