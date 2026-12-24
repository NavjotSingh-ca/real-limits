# requests: default limits, tested

> Measured 2026-12-24 by running the program until it broke. requests.get(url).
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**65,527 characters** in version 2.34.2. (about 64 KB)
Past that: ConnectionError: ('Connection aborted.', LineTooLong('got more than 65536 bytes when reading header line')).

- Counted: Characters in one header of the answer.

## Number of response headers

**99 headers** in version 2.34.2.
Past that: ConnectionError: ('Connection aborted.', HTTPException('got more than 100 headers')).

- Counted: Header lines in one answer.

## Redirects followed

**30 redirects** in version 2.34.2.
Past that: TooManyRedirects: Exceeded 30 redirects.

- Counted: Redirects in a row that still end in a normal answer.
- Setting: Session.max_redirects (30)

Fix, tested with 80:

```python
session = requests.Session()
session.max_redirects = 100
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**No limit found up to 400 seconds** in version 2.34.2.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: timeout (none)
- Note: requests has no default timeout. Always pass one: requests.get(url, timeout=10).
