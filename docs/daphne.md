# Daphne: default limits, tested

> Measured 2026-12-22 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**16,356 characters** in version 4.2.3. (about 16 KB)
Past that: HTTP 400.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**16,347 characters** in version 4.2.3. (about 16 KB)
Past that: HTTP 400.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**16,382 bytes** in version 4.2.3. (16 KB)
Past that: HTTP 400.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**500 headers** in version 4.2.3.
Past that: HTTP 400.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 4.2.3.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**60 seconds** in version 4.2.3.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**60 seconds** in version 4.2.3.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 4.2.3.

- Counted: Requests one connection gets before the server closes it.
