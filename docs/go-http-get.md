# http.Get in Go: default limits, tested

> Measured 2026-12-23 by running the program until it broke. The default client.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**10,485,713 characters** in version 1.27.5. (10 MB)
Past that: Get "http://localhost/…": net/http: HTTP/1.x transport connection broken: net/http: server response headers exceeded 10485760 bytes; aborted.

- Counted: Characters in one header of the answer.

## Number of response headers

**No limit found up to 20,000 headers** in version 1.27.5.

- Counted: Header lines in one answer.

## Redirects followed

**9 redirects** in version 1.27.5.
Past that: Get "http://localhost/…": stopped after 10 redirects.

- Counted: Redirects in a row that still end in a normal answer.

## Wait for a response

**No limit found up to 400 seconds** in version 1.27.5.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: Client.Timeout (none)
