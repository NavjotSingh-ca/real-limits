# fetch() in Node.js: default limits, tested

> Measured 2026-12-24 by running the program until it broke. The built-in fetch, no options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**16,363 characters** in version 26.15.1. (about 16 KB)
Past that: Headers Overflow Error (UND_ERR_HEADERS_OVERFLOW).

- Counted: Characters in one header of the answer.
- Setting: --max-http-header-size (16384)
- Versions: 26.15.1 (conda-forge): 16,363; 24.24.0 (conda-forge): 16,363
- Note: The error only says "fetch failed". The real reason is in error.cause.

Fix, tested with 50,000:

```sh
node --max-http-header-size=65536 app.js
```

Before you use it: On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of response headers

**2,185 headers** in version 26.15.1.
Past that: Headers Overflow Error (UND_ERR_HEADERS_OVERFLOW).

- Counted: Header lines in one answer.
- Versions: 26.15.1 (conda-forge): 2,185; 24.24.0 (conda-forge): 2,185

## Redirects followed

**20 redirects** in version 26.15.1.
Past that: redirect count exceeded.

- Counted: Redirects in a row that still end in a normal answer.
- Versions: 26.15.1 (conda-forge): 20; 24.24.0 (conda-forge): 20

## Wait for a response

**301 seconds** in version 26.15.1.
Past that: Headers Timeout Error (UND_ERR_HEADERS_TIMEOUT).

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: undici's headersTimeout (300 s)
- Versions: 26.15.1 (conda-forge): 301; 24.24.0 (conda-forge): 301
