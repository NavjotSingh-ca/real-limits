# Werkzeug dev server: default limits, tested

> Measured 2026-12-21 by running the program until it broke. run_simple(), the server behind flask run. Meant for development.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,521 characters** in version 3.1.9. (about 64 KB)
Past that: HTTP 414 Error response.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**65,526 characters** in version 3.1.9. (about 64 KB)
Past that: HTTP 431 Error response.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**392,017 bytes** in version 3.1.9. (about 382.8 KB)
Past that: HTTP 431 Error response.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**99 headers** in version 3.1.9.
Past that: HTTP 431 Error response.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 3.1.9.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**0 seconds** in version 3.1.9.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 3.1.9.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**1 request** in version 3.1.9.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
