# Bun: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Bun.serve() and runtime, no flags.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**16,350 characters** in version 1.4.5. (about 16 KB)
Past that: HTTP 431.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**16,339 characters** in version 1.4.5. (about 16 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**16,366 bytes** in version 1.4.5. (about 16 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**198 headers** in version 1.4.5.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.

## Largest request body

**134,217,728 bytes** in version 1.4.5. (128 MB)
Past that: HTTP 413.

- Counted: Bytes in one POST body.
- Setting: maxRequestBodySize (128 MB)

## Idle time before a connection is closed

**12 seconds** in version 1.4.5.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**12 seconds** in version 1.4.5.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 1.4.5.

- Counted: Requests one connection gets before the server closes it.

## Longest setTimeout() delay

**2,147,483,647 milliseconds** in version 1.4.5. (about 24.8 days)
Past that: No error. It fires immediately. It prints a TimeoutOverflowWarning. **This one is silent.**

- Counted: Milliseconds. The limit is about 24.8 days.

## Longest string

**2,147,483,647 characters** in version 1.4.5. (2 GB)
Past that: RangeError: Out of memory.

- Counted: Characters (UTF-16 units).

## crypto.getRandomValues() size

**No limit found up to 1,048,576 bytes** in version 1.4.5.

- Counted: Bytes in one call.

## Arguments when spreading an array

**638,530 arguments** in version 1.4.5.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Items in Math.max(...array). Depends on how much stack is already in use.

## Largest BigInt

**1,073,741,824 bits** in version 1.4.5.
Past that: RangeError: Out of memory: BigInt generated from this operation is too big.

- Counted: Bits.

## Recursion depth

**53,211 calls** in version 1.4.5.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Calls of a tiny function inside itself. Real functions use more stack, so expect less.

## Entries in a Map

**No limit found up to 40,000,000 entries** in version 1.4.5.

- Counted: Entries in one Map.

## JSON.parse() nesting

**No limit found up to 4,194,304 levels** in version 1.4.5.

- Counted: Arrays inside each other, with one number in the innermost.

## child_process.exec() output

**1,048,576 bytes** in version 1.4.5. (1 MB)
Past that: stdout maxBuffer length exceeded.

- Counted: Bytes a command may print.
- Setting: maxBuffer
