# Deno: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Deno.serve() and runtime, no flags.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,506 characters** in version 2.9.8. (about 64 KB)
Past that: HTTP 400.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**65,495 characters** in version 2.9.8. (about 64 KB)
Past that: HTTP 400.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**65,522 bytes** in version 2.9.8. (about 64 KB)
Past that: HTTP 400.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**128 headers** in version 2.9.8.
Past that: HTTP 400.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 2.9.8.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**No limit found up to 400 seconds** in version 2.9.8.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 2.9.8.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 2.9.8.

- Counted: Requests one connection gets before the server closes it.

## Longest setTimeout() delay

**2,147,483,647 milliseconds** in version 2.9.8. (about 24.8 days)
Past that: No error. It fires immediately. It prints a TimeoutOverflowWarning. **This one is silent.**

- Counted: Milliseconds. The limit is about 24.8 days.

## Longest string

**536,870,888 characters** in version 2.9.8. (512 MB)
Past that: RangeError: Invalid string length.

- Counted: Characters (UTF-16 units).

## crypto.getRandomValues() size

**65,536 bytes** in version 2.9.8. (64 KB)
Past that: QuotaExceededError: The ArrayBufferView's byte length (65537) exceeds the number of bytes of entropy available via this API (65536).

- Counted: Bytes in one call.

## Arguments when spreading an array

**129,652 arguments** in version 2.9.8.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Items in Math.max(...array). Depends on how much stack is already in use.

## Largest BigInt

**1,073,741,760 bits** in version 2.9.8.
Past that: RangeError: Maximum BigInt size exceeded.

- Counted: Bits.

## Recursion depth

**19,823 calls** in version 2.9.8.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Calls of a tiny function inside itself. Real functions use more stack, so expect less.
- Note: Measured twice: 19,823 and 21,337. The lower one is shown.

## Entries in a Map

**16,777,216 entries** in version 2.9.8.
Past that: RangeError: Map maximum size exceeded.

- Counted: Entries in one Map.

## JSON.parse() nesting

**No limit found up to 4,194,304 levels** in version 2.9.8.

- Counted: Arrays inside each other, with one number in the innermost.

## child_process.exec() output

**1,048,576 bytes** in version 2.9.8. (1 MB)
Past that: stdout maxBuffer length exceeded.

- Counted: Bytes a command may print.
- Setting: maxBuffer
