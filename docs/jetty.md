# Jetty: default limits, tested

> Measured 2026-12-21 by running the program until it broke. The http module with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,170 characters** in version 9.4.53.
Past that: HTTP 431 Bad Message 431 reason: Request Header Fields Too Large.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: jetty.httpConfig.requestHeaderSize (8192)
- Note: Up to 4 characters more can work when the request arrives in small pieces.

## Largest single request header

**8,163 characters** in version 9.4.53.
Past that: HTTP 431 Bad Message 431 reason: Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: jetty.httpConfig.requestHeaderSize (8192)

## All request headers together

**8,190 bytes** in version 9.4.53.
Past that: HTTP 431 Bad Message 431 reason: Request Header Fields Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: jetty.httpConfig.requestHeaderSize (8192)

## Number of request headers

**754 headers** in version 9.4.53.
Past that: HTTP 431 Bad Message 431 reason: Request Header Fields Too Large.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 9.4.53.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**30 seconds** in version 9.4.53.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: jetty.http.idleTimeout (30000)

## Time allowed to finish sending headers

**30 seconds** in version 9.4.53.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: jetty.http.idleTimeout (30000)

## Requests per connection

**No limit found up to 5,000 requests** in version 9.4.53.

- Counted: Requests one connection gets before the server closes it.

## Form fields

**1,000 fields** in version 9.4.53.
Past that: HTTP 400 Error 400 Unable to parse form content.

- Counted: Fields in one form.
- Setting: maxFormKeys (1000)

## Largest form body (urlencoded)

**200,000 bytes** in version 9.4.53. (about 195.3 KB)
Past that: HTTP 400 Error 400 Unable to parse form content.

- Counted: Bytes in the whole form body.
- Setting: maxFormContentSize (200000)
