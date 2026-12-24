# Gunicorn: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Default sync workers.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**4,081 characters** in version 27.0.1.
Past that: HTTP 414 URI Too Long.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: --limit-request-line (4094)

Fix, tested with 60,000:

```sh
gunicorn --limit-request-line 0 app:app  # 0 means no limit
```

Before you use it: Gunicorn allows at most 8,190 here, or no limit at all. Use 0 only behind a proxy that has a limit of its own.

## Largest single request header

**8,180 characters** in version 27.0.1.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: --limit-request-field_size (8190)

Fix, tested with 60,000:

```sh
gunicorn --limit-request-field_size 65536 app:app
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**396,017 bytes** in version 27.0.1. (about 386.7 KB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: This is the limit on the number of headers at work, reached with lines of 4,000 bytes. With longer lines more bytes fit, with shorter ones fewer.

## Number of request headers

**100 headers** in version 27.0.1.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Header lines in one request, Host included.
- Setting: --limit-request-fields (100)

Fix, tested with 500:

```sh
gunicorn --limit-request-fields 1000 app:app
```

Before you use it: More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 27.0.1.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**0 seconds** in version 27.0.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**31 seconds** in version 27.0.1.
Past that: HTTP/1.1 500 Internal Server Error.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: --timeout (30), which kills the whole worker
- Note: One client that never finishes its headers blocks a whole sync worker until it is killed. Put a buffering proxy such as nginx in front.

## Requests per connection

**1 request** in version 27.0.1.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
