# fetch() in Bun: default limits, tested

> Measured 2026-12-24 by running the program until it broke. No options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**1,244,515 characters** in version 1.4.5. (about 1.2 MB)
Past that: ResponseHeadersTooLarge fetching "http://localhost/…". For more information, pass `verbose: true` in the second argument to fetch() (ResponseHeadersTooLarge).

- Counted: Characters in one header of the answer.
- Note: Measured twice: 1,244,515 and 1,271,649. The lower one is shown.

## Number of response headers

**256 headers** in version 1.4.5.
Past that: Malformed_HTTP_Response fetching "http://localhost/…". For more information, pass `verbose: true` in the second argument to fetch() (Malformed_HTTP_Response).

- Counted: Header lines in one answer.

## Redirects followed

**126 redirects** in version 1.4.5.
Past that: TooManyRedirects: The response redirected too many times. For more information, pass `verbose: true` in the second argument to fetch() (TooManyRedirects).

- Counted: Redirects in a row that still end in a normal answer.

## Wait for a response

**360 seconds** in version 1.4.5.
Past that: The operation timed out. (23).

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
