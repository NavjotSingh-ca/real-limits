# PHP built-in server (php -S): default limits, tested

> Measured 2026-12-22 by running the program until it broke. php -n -S, so no php.ini. Meant for development.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**81,886 characters** in version 8.6.1. (about 80 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**81,875 characters** in version 8.6.1. (about 80 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**81,902 bytes** in version 8.6.1. (about 80 KB)
Past that: The connection is dropped with no answer.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.

## Number of request headers

**6,917 headers** in version 8.6.1.
Past that: The connection is dropped with no answer.

- Counted: Header lines in one request, Host included.

## Largest request body

**8,388,608 bytes** in version 8.6.1. (8 MB)
Past that: HTTP 413 Request Entity Too Large.

- Counted: Bytes in one POST body.
- Setting: post_max_size (8M)

## Idle time before a connection is closed

**0 seconds** in version 8.6.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 8.6.1.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**1 request** in version 8.6.1.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
