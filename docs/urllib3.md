# urllib3: default limits, tested

> Measured 2026-12-24 by running the program until it broke. urllib3.request('GET', url).
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**65,527 characters** in version 2.8.1. (about 64 KB)
Past that: MaxRetryError: HTTPConnectionPool(host='localhost'): Max retries exceeded with url: /… (Caused by ProtocolError('Connection aborted.', LineTooLong('got more than 65536 bytes when reading header line'))).

- Counted: Characters in one header of the answer.

## Number of response headers

**99 headers** in version 2.8.1.
Past that: MaxRetryError: HTTPConnectionPool(host='localhost'): Max retries exceeded with url: /… (Caused by ProtocolError('Connection aborted.', HTTPException('got more than 100 headers'))).

- Counted: Header lines in one answer.

## Redirects followed

**3 redirects** in version 2.8.1.
Past that: MaxRetryError: HTTPConnectionPool(host='localhost'): Max retries exceeded with url: http://localhost/… (Caused by ResponseError('too many redirects')).

- Counted: Redirects in a row that still end in a normal answer.
- Setting: retries (3)

Fix, tested with 40:

```python
urllib3.request('GET', url, retries=urllib3.Retry(redirect=50, total=50))
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**3 seconds** in version 2.8.1.
Past that: MaxRetryError: HTTPConnectionPool(host='localhost'): Max retries exceeded with url: /… (Caused by ReadTimeoutError("HTTPConnectionPool(host='localhost'): Read timed out. (read timeout=3)")).

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: timeout (3 seconds in urllib3.request(), none in PoolManager)
- Note: Only for the shortcut urllib3.request(). A PoolManager, which most code uses, has no timeout and waits forever. These are seconds per try: it tries 4 times, so a plain call gives up after about 12 seconds.
