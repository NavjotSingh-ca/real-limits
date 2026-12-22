# Tornado: default limits, tested

> Measured 2026-12-22 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,502 characters** in version 6.6.2. (about 64 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: max_header_size (65536)

Fix, tested with 500,000:

```python
app.listen(8888, max_header_size=1 << 20)
```

## Largest single request header

**65,491 characters** in version 6.6.2. (about 64 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: max_header_size (65536)

Fix, tested with 500,000:

```python
app.listen(8888, max_header_size=1 << 20)
```

## All request headers together

**65,518 bytes** in version 6.6.2. (about 64 KB)
Past that: The connection is dropped with no answer.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: max_header_size (65536)

Fix, tested with 500,000:

```python
app.listen(8888, max_header_size=1 << 20)
```

## Number of request headers

**5,551 headers** in version 6.6.2.
Past that: The connection is dropped with no answer.

- Counted: Header lines in one request, Host included.

## Largest request body

**104,857,600 bytes** in version 6.6.2. (100 MB)
Past that: HTTP 400.

- Counted: Bytes in one POST body.
- Setting: max_body_size, which follows max_buffer_size (100 MB)

## Idle time before a connection is closed

**No limit found up to 400 seconds** in version 6.6.2.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 6.6.2.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 6.6.2.

- Counted: Requests one connection gets before the server closes it.
