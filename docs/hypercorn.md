# Hypercorn: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**16,966 characters** in version 0.18.0. (about 16.6 KB)
Past that: HTTP 431.

- Counted: Characters after the host name: path and query together, in one GET request.
- Note: Up to 65,502 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## Largest single request header

**16,955 characters** in version 0.18.0. (about 16.6 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Note: Up to 65,491 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## All request headers together

**16,982 bytes** in version 0.18.0. (about 16.6 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: Up to 65,518 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## Number of request headers

**1,507 headers** in version 0.18.0.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.
- Note: Up to 5,551 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 0.18.0.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**5 seconds** in version 0.18.0.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: keep_alive_timeout (5)

## Time allowed to finish sending headers

**5 seconds** in version 0.18.0.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**1,000 requests** in version 0.18.0.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
- Setting: keep_alive_max_requests (1000)
