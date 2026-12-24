# Gunicorn (gthread workers): default limits, tested

> Measured 2026-12-23 by running the program until it broke. -k gthread --threads 8.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**4,081 characters** in version 27.0.1.
Past that: HTTP 414 URI Too Long.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: --limit-request-line (4094)

## Largest single request header

**8,180 characters** in version 27.0.1.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: --limit-request-field_size (8190)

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

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 27.0.1.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**2 seconds** in version 27.0.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: --keep-alive (2)

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 27.0.1.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 27.0.1.

- Counted: Requests one connection gets before the server closes it.
