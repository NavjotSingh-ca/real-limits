# reqwest (Rust): default limits, tested

> Measured 2026-12-22 by running the program until it broke. reqwest::get(url).
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**507,857 characters** in version 0.13.5. (about 496 KB)
Past that: message head is too large.

- Counted: Characters in one header of the answer.

## Number of response headers

**100 headers** in version 0.13.5.
Past that: message head is too large.

- Counted: Header lines in one answer.

## Redirects followed

**10 redirects** in version 0.13.5.
Past that: too many redirects.

- Counted: Redirects in a row that still end in a normal answer.

## Wait for a response

**No limit found up to 400 seconds** in version 0.13.5.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
