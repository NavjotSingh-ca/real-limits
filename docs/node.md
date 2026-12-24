# Node.js: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Built-in http server and runtime, no flags.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**16,370 characters** in version 26.15.1. (about 16 KB)
Past that: HTTP 431.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: --max-http-header-size (16384)
- Versions: 26.15.1 (conda-forge): 16,370; 24.24.0 (conda-forge): 16,370; 20.20.2 (conda-forge): 16,370; 18.20.5 (conda-forge): 16,370

Fix, tested with 50,000:

```sh
node --max-http-header-size=65536 server.js
```

Before you use it: On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**16,363 characters** in version 26.15.1. (about 16 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: --max-http-header-size (16384)
- Versions: 26.15.1 (conda-forge): 16,363; 24.24.0 (conda-forge): 16,363; 20.20.2 (conda-forge): 16,363; 18.20.5 (conda-forge): 16,363

Fix, tested with 50,000:

```sh
node --max-http-header-size=65536 server.js
```

Before you use it: On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**16,406 bytes** in version 26.15.1. (about 16 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: --max-http-header-size (16384)
- Versions: 26.15.1 (conda-forge): 16,406; 24.24.0 (conda-forge): 16,406; 20.20.2 (conda-forge): 16,406; 18.20.5 (conda-forge): 16,406

Fix, tested with 50,000:

```sh
node --max-http-header-size=65536 server.js
```

Before you use it: On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**1,000 headers** in version 26.15.1.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.
- Versions: 26.15.1 (conda-forge): 1,000; 24.24.0 (conda-forge): 1,000; 20.20.2 (conda-forge): 1,023; 18.20.5 (conda-forge): 1,023
- Note: Changed: Node 18 and 20 silently drop headers after about 1,000. Newer versions answer 431 instead.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 26.15.1.

- Counted: Bytes in one POST body.
- Versions: 26.15.1 (conda-forge): no limit up to 2,147,483,648; 24.24.0 (conda-forge): no limit up to 2,147,483,648; 20.20.2 (conda-forge): no limit up to 2,147,483,648; 18.20.5 (conda-forge): no limit up to 2,147,483,648

## Idle time before a connection is closed

**6 seconds** in version 26.15.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: server.keepAliveTimeout (5000 ms) plus, since Node 20, a 1 second buffer
- Versions: 26.15.1 (conda-forge): 6; 24.24.0 (conda-forge): 6; 20.20.2 (conda-forge): 6; 18.20.5 (conda-forge): 5
- Note: If a proxy in front of Node keeps idle connections open longer than this, it can send a request into a connection Node is just closing, and users see a random 502. Make Node's value longer than the proxy's.

## Time allowed to finish sending headers

**77 seconds** in version 26.15.1.
Past that: HTTP/1.1 408 Request Timeout.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: server.headersTimeout (60 s), checked every 30 s, so it lands between 60 and 90
- Versions: 26.15.1 (conda-forge): 77; 24.24.0 (conda-forge): 73; 20.20.2 (conda-forge): 68; 18.20.5 (conda-forge): 65
- Note: Checked on a timer, so the real value is anywhere from 60 to 90 seconds. Measured twice: 77 and 81. The lower one is shown.

## Requests per connection

**No limit found up to 5,000 requests** in version 26.15.1.

- Counted: Requests one connection gets before the server closes it.
- Versions: 26.15.1 (conda-forge): no limit up to 5,000; 24.24.0 (conda-forge): no limit up to 5,000; 20.20.2 (conda-forge): no limit up to 5,000; 18.20.5 (conda-forge): no limit up to 5,000

## Longest setTimeout() delay

**2,147,483,647 milliseconds** in version 26.15.1. (about 24.8 days)
Past that: No error. It fires immediately. It prints a TimeoutOverflowWarning. **This one is silent.**

- Counted: Milliseconds. The limit is about 24.8 days.
- Versions: 26.15.1 (conda-forge): 2,147,483,647; 24.24.0 (conda-forge): 2,147,483,647; 20.20.2 (conda-forge): 2,147,483,647; 18.20.5 (conda-forge): 2,147,483,647
- Note: 2,147,483,647 ms is about 24.8 days. One more and it runs straight away.

Fix, tested with 3,000,000,000:

```js
const wait = (ms) => ms > 2147483647
  ? new Promise((r) => setTimeout(r, 2147483647)).then(() => wait(ms - 2147483647))
  : new Promise((r) => setTimeout(r, ms));
```

Before you use it: The timer is lost when the program restarts. For waits of weeks, save the date and check it once in a while.

## Longest string

**536,870,888 characters** in version 26.15.1. (512 MB)
Past that: RangeError: Invalid string length.

- Counted: Characters (UTF-16 units).
- Versions: 26.15.1 (conda-forge): 536,870,888; 24.24.0 (conda-forge): 536,870,888; 20.20.2 (conda-forge): 536,870,888; 18.20.5 (conda-forge): 536,870,888

## crypto.getRandomValues() size

**65,536 bytes** in version 26.15.1. (64 KB)
Past that: QuotaExceededError: The requested length exceeds 65,536 bytes.

- Counted: Bytes in one call.
- Versions: 26.15.1 (conda-forge): 65,536; 24.24.0 (conda-forge): 65,536; 20.20.2 (conda-forge): 65,536

## Arguments when spreading an array

**125,218 arguments** in version 26.15.1.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Items in Math.max(...array). Depends on how much stack is already in use.
- Versions: 26.15.1 (conda-forge): 125,218; 24.24.0 (conda-forge): 125,162; 20.20.2 (conda-forge): 123,114; 18.20.5 (conda-forge): 123,108

## Largest BigInt

**1,073,741,824 bits** in version 26.15.1.
Past that: RangeError: Maximum BigInt size exceeded.

- Counted: Bits.
- Versions: 26.15.1 (conda-forge): 1,073,741,824; 24.24.0 (conda-forge): 1,073,741,824; 20.20.2 (conda-forge): 1,073,741,824; 18.20.5 (conda-forge): 1,073,741,824

## Recursion depth

**12,523 calls** in version 26.15.1.
Past that: RangeError: Maximum call stack size exceeded.

- Counted: Calls of a tiny function inside itself. Real functions use more stack, so expect less.
- Versions: 26.15.1 (conda-forge): 12,523; 24.24.0 (conda-forge): 12,517; 20.20.2 (conda-forge): 13,681; 18.20.5 (conda-forge): 13,680

## Entries in a Map

**16,777,216 entries** in version 26.15.1.
Past that: RangeError: Map maximum size exceeded.

- Counted: Entries in one Map.
- Versions: 26.15.1 (conda-forge): 16,777,216; 24.24.0 (conda-forge): 16,777,216; 20.20.2 (conda-forge): 16,777,216; 18.20.5 (conda-forge): 16,777,216

## JSON.parse() nesting

**No limit found up to 4,194,304 levels** in version 26.15.1.

- Counted: Arrays inside each other, with one number in the innermost.
- Versions: 26.15.1 (conda-forge): no limit up to 4,194,304; 24.24.0 (conda-forge): no limit up to 4,194,304; 20.20.2 (conda-forge): no limit up to 4,194,304; 18.20.5 (conda-forge): no limit up to 4,194,304

## child_process.exec() output

**1,048,576 bytes** in version 26.15.1. (1 MB)
Past that: stdout maxBuffer length exceeded.

- Counted: Bytes a command may print.
- Setting: maxBuffer (1024 * 1024)
- Versions: 26.15.1 (conda-forge): 1,048,576; 24.24.0 (conda-forge): 1,048,576; 20.20.2 (conda-forge): 1,048,576; 18.20.5 (conda-forge): 1,048,576
- Elsewhere: [xjavascript.com](https://www.xjavascript.com/blog/execute-an-exe-file-using-node-js/) says 200 KB (out of date).

Fix, tested with 10,485,760:

```js
exec(command, { maxBuffer: 50 * 1024 * 1024 }, callback);
```

Before you use it: All output is held in memory. For very much of it, use spawn() and read it piece by piece.

## Largest whole number in JSON

**9,007,199,254,740,992** in version 26.15.1.
Past that: No error. 9007199254740993 becomes 9007199254740992. **This one is silent.**

- Counted: Every whole number up to this one is read exactly.
- Versions: 26.15.1 (conda-forge): 9,007,199,254,740,992; 18.20.5 (conda-forge): 9,007,199,254,740,992
- Note: 9,007,199,254,740,993 is read as …992, so when you see …992 you can't know which one was sent. Number.isSafeInteger() therefore stops one earlier, at 9,007,199,254,740,991. IDs from databases, Discord or X can be bigger than this, so send them as text.

Fix, tested with 9,007,199,254,740,995,000:

```js
const id = '9007199254740995000';  // send big IDs as strings, or read them with BigInt
```

Before you use it: The side that sends the JSON has to put the number in quotes. JSON.parse() alone has already rounded it.
