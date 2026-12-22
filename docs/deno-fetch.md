# fetch() in Deno: default limits, tested

> Measured 2026-12-21 by running the program until it broke. No options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**507,857 characters** in version 2.9.8. (about 496 KB)
Past that: error sending request from localhost for http://localhost/… (localhost): client error (SendRequest): message head is too large.

- Counted: Characters in one header of the answer.

## Number of response headers

**100 headers** in version 2.9.8.
Past that: error sending request from localhost for http://localhost/… (localhost): client error (SendRequest): message head is too large.

- Counted: Header lines in one answer.

## Redirects followed

**20 redirects** in version 2.9.8.
Past that: Fetch failed: Maximum number of redirects (20) reached.

- Counted: Redirects in a row that still end in a normal answer.

## Wait for a response

**No limit found up to 400 seconds** in version 2.9.8.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
