# HttpURLConnection in Java: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Defaults.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**393,083 characters** in version 27.0.1.1. (about 383.9 KB)
Past that: java.net.ProtocolException: Header size too big: 393217 > 393216.

- Counted: Characters in one header of the answer.

## Number of response headers

**9,856 headers** in version 27.0.1.1.
Past that: java.net.ProtocolException: Header size too big: 393217 > 393216.

- Counted: Header lines in one answer.

## Redirects followed

**19 redirects** in version 27.0.1.1.
Past that: java.net.ProtocolException: Server redirected too many times (20).

- Counted: Redirects in a row that still end in a normal answer.

## Wait for a response

**No limit found up to 400 seconds** in version 27.0.1.1.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
