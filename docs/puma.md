# Puma: default limits, tested

> Measured 2026-12-22 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,192 characters** in version 6.4.2.
Past that: HTTP 400 Puma caught this error: HTTP element REQUEST_PATH is longer than the (8192) allowed length (was 8193) (Puma::HttpParserE.

- Counted: Characters after the host name: path and query together, in one GET request.
- Note: This is for a long path. A long query after the ? has its own limit of 10,240 characters.

## Largest single request header

**81,920 characters** in version 6.4.2. (80 KB)
Past that: HTTP 400 Puma caught this error: HTTP element FIELD_VALUE is longer than the 80 * 1024 allowed length (was 81921) (Puma::HttpPars.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**114,670 bytes** in version 6.4.2. (about 112 KB)
Past that: The connection is dropped with no answer.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**9,647 headers** in version 6.4.2.
Past that: The connection is dropped with no answer.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 6.4.2.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**20 seconds** in version 6.4.2.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**30 seconds** in version 6.4.2.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 6.4.2.

- Counted: Requests one connection gets before the server closes it.
