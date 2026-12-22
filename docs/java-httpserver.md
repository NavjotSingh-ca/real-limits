# Java HttpServer: default limits, tested

> Measured 2026-12-21 by running the program until it broke. com.sun.net.httpserver, the small server that comes with Java. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**389,027 characters** in version 27.0.1.1. (about 379.9 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**388,985 characters** in version 27.0.1.1. (about 379.9 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**386,036 bytes** in version 27.0.1.1. (about 377 KB)
Past that: The connection is dropped with no answer.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**200 headers** in version 27.0.1.1.
Past that: The connection is dropped with no answer.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 27.0.1.1.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**31 seconds** in version 27.0.1.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Note: Checked every 10 seconds, so it lands between 30 and 40. Measured twice: 31 and 40. The lower one is shown.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 27.0.1.1.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 27.0.1.1.

- Counted: Requests one connection gets before the server closes it.
