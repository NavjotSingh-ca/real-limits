# http.get in Node.js: default limits, tested

> Measured 2026-12-23 by running the program until it broke. No options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**16,361 characters** in version 24.24.0. (about 16 KB)
Past that: Parse Error: Header overflow (HPE_HEADER_OVERFLOW).

- Counted: Characters in one header of the answer.
- Setting: maxHeaderSize (16384)

Fix, tested with 50,000:

```js
http.get(url, { maxHeaderSize: 65536 }, callback);
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Number of response headers

**1,000 headers** in version 24.24.0.
Past that: No error. Headers were dropped. **This one is silent.**

- Counted: Header lines in one answer.

## Wait for a response

**No limit found up to 400 seconds** in version 24.24.0.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
