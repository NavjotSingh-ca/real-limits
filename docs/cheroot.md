# Cheroot: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**No limit found up to 4,194,304 characters** in version 11.1.2.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**No limit found up to 4,194,304 characters** in version 11.1.2.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**No limit found up to 4,194,304 bytes** in version 11.1.2.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**No limit found up to 20,000 headers** in version 11.1.2.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 11.1.2.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**10 seconds** in version 11.1.2.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**10 seconds** in version 11.1.2.
Past that: HTTP/1.1 408 Request Timeout.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 11.1.2.

- Counted: Requests one connection gets before the server closes it.
