# aiohttp (client): default limits, tested

> Measured 2026-12-24 by running the program until it broke. A plain ClientSession.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**8,185 characters** in version 3.14.5.
Past that: ClientResponseError: 400, message="Got more than 8190 bytes when reading: b'aaa…...'.", url='http://localhost/…'.

- Counted: Characters in one header of the answer.

Fix, tested with 50,000:

```python
aiohttp.ClientSession(max_field_size=65536, max_line_size=65536)
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Number of response headers

**128 headers** in version 3.14.5.
Past that: ClientResponseError: 400, message='Too many headers received', url='http://localhost/…'.

- Counted: Header lines in one answer.

## Redirects followed

**9 redirects** in version 3.14.5.
Past that: TooManyRedirects: 0, message='', url='http://localhost/…'.

- Counted: Redirects in a row that still end in a normal answer.
- Setting: max_redirects (10)

Fix, tested with 40:

```python
session.get(url, max_redirects=50)
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**301 seconds** in version 3.14.5.
Past that: TimeoutError.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: ClientTimeout(total=300)
