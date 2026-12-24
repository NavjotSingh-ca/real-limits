# Wget: default limits, tested

> Measured 2026-12-23 by running the program until it broke. wget -t 1.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**65,488 characters** in version 1.21.4. (about 64 KB)
Past that: HTTP request sent, awaiting response... Read error (Cannot allocate memory) in headers.

- Counted: Characters in one header of the answer.

## Number of response headers

**5,551 headers** in version 1.21.4.
Past that: HTTP request sent, awaiting response... Read error (Cannot allocate memory) in headers.

- Counted: Header lines in one answer.

## Redirects followed

**20 redirects** in version 1.21.4.
Past that: 20 redirections exceeded.

- Counted: Redirects in a row that still end in a normal answer.
- Setting: --max-redirect (20)

Fix, tested with 80:

```sh
wget --max-redirect=100 https://example.com
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**No limit found up to 400 seconds** in version 1.21.4.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: --timeout (900)
