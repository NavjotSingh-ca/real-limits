# httpx: default limits, tested

> Measured 2026-12-23 by running the program until it broke. httpx.get(url, follow_redirects=True).
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**131,025 characters** in version 0.29.0. (about 128 KB)
Past that: RemoteProtocolError: Receive buffer too long.

- Counted: Characters in one header of the answer.

## Number of response headers

**10,935 headers** in version 0.29.0.
Past that: RemoteProtocolError: Receive buffer too long.

- Counted: Header lines in one answer.

## Redirects followed

**20 redirects** in version 0.29.0.
Past that: TooManyRedirects: Exceeded maximum allowed redirects.

- Counted: Redirects in a row that still end in a normal answer.
- Setting: max_redirects (20)

Fix, tested with 80:

```python
httpx.Client(follow_redirects=True, max_redirects=100)
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**5 seconds** in version 0.29.0.
Past that: ReadTimeout: timed out.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: timeout (5 seconds)
