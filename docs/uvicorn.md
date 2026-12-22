# Uvicorn: default limits, tested

> Measured 2026-12-22 by running the program until it broke. Installed as uvicorn[standard], which uses httptools.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,535 characters** in version 0.58.0. (64 KB)
Past that: HTTP 400 Invalid HTTP request received.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**No limit found up to 4,194,304 characters** in version 0.58.0.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**No limit found up to 4,194,304 bytes** in version 0.58.0.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**No limit found up to 20,000 headers** in version 0.58.0.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 0.58.0.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**5 seconds** in version 0.58.0.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: --timeout-keep-alive (5)

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 0.58.0.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 0.58.0.

- Counted: Requests one connection gets before the server closes it.
