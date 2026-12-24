# Granian: default limits, tested

> Measured 2026-12-24 by running the program until it broke. --interface asgi.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,534 characters** in version 2.8.10. (64 KB)
Past that: HTTP 414.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**417,955 characters** in version 2.8.10. (about 408.2 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Note: The exact edge moves with how the data arrives. The number given is the lowest one seen. Up to 524,243 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## All request headers together

**396,017 bytes** in version 2.8.10. (about 386.7 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: This is the limit on the number of headers at work, reached with lines of 4,000 bytes. With longer lines more bytes fit, with shorter ones fewer.

## Number of request headers

**100 headers** in version 2.8.10.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 2.8.10.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**30 seconds** in version 2.8.10.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**30 seconds** in version 2.8.10.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 2.8.10.

- Counted: Requests one connection gets before the server closes it.
