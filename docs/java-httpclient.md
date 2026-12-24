# HttpClient in Java: default limits, tested

> Measured 2026-12-23 by running the program until it broke. followRedirects(NORMAL), otherwise defaults.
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

**4 redirects** in version 27.0.1.1.
Past that: No error. Stops and hands you the HTTP 302 redirect. **This one is silent.**

- Counted: Redirects in a row that still end in a normal answer.
- Note: Instead of an error, you get the redirect itself as the answer. Check the status code.

## Wait for a response

**No limit found up to 400 seconds** in version 27.0.1.1.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
