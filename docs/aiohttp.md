# aiohttp (server): default limits, tested

> Measured 2026-12-23 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,190 characters** in version 3.14.5.
Past that: HTTP 400 Got more than 8190 bytes when reading: bytearray(b'/aaa…

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: max_line_size (8190)

Fix, tested with 50,000:

```python
web.run_app(app, max_line_size=65536)
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**8,190 characters** in version 3.14.5.
Past that: HTTP 400 Got more than 8190 bytes when reading: b'aaa…

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: max_field_size (8190)

Fix, tested with 50,000:

```python
web.run_app(app, max_field_size=65536)
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**508,017 bytes** in version 3.14.5. (about 496.1 KB)
Past that: HTTP 400 Too many headers received.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: This is the limit on the number of headers at work, reached with lines of 4,000 bytes. With longer lines more bytes fit, with shorter ones fewer.

## Number of request headers

**128 headers** in version 3.14.5.
Past that: HTTP 400 Too many headers received.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 3.14.5.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**75 seconds** in version 3.14.5.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: keepalive_timeout

## Time allowed to finish sending headers

**75 seconds** in version 3.14.5.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 3.14.5.

- Counted: Requests one connection gets before the server closes it.

## Largest JSON body

**1,048,576 bytes** in version 3.14.5. (1 MB)
Past that: HTTP 413 Maximum request body size 1048576 exceeded.

- Counted: Bytes in the whole JSON body.
- Setting: client_max_size (1 MB)

Fix, tested with 5,242,880:

```python
app = web.Application(client_max_size=10 * 1024 * 1024)
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest text field in a multipart form

**1,048,494 bytes** in version 3.14.5. (about 1023.9 KB)
Past that: HTTP 413 Maximum request body size 1048576 exceeded.

- Counted: Bytes in one non-file field.
- Setting: client_max_size (1 MB)

Fix, tested with 5,242,880:

```python
app = web.Application(client_max_size=10 * 1024 * 1024)
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
