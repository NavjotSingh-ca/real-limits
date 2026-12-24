# lighttpd: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,158 characters** in version 1.4.84.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: server.max-request-field-size (8192)
- Versions: 1.4.84 (conda-forge): 8,158; 1.4.74 (Ubuntu 24.04 package): 8,158

Fix, tested with 40,000:

```lighttpd
server.max-request-field-size = 65535
```

Before you use it: In lighttpd.conf. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**8,147 characters** in version 1.4.84.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: server.max-request-field-size (8192)
- Versions: 1.4.84 (conda-forge): 8,147; 1.4.74 (Ubuntu 24.04 package): 8,147

Fix, tested with 40,000:

```lighttpd
server.max-request-field-size = 65535
```

Before you use it: In lighttpd.conf. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**8,174 bytes** in version 1.4.84.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: server.max-request-field-size (8192)
- Versions: 1.4.84 (conda-forge): 8,174; 1.4.74 (Ubuntu 24.04 package): 8,174

Fix, tested with 40,000:

```lighttpd
server.max-request-field-size = 65535
```

Before you use it: In lighttpd.conf. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**752 headers** in version 1.4.84.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Header lines in one request, Host included.
- Setting: server.max-request-field-size (8192)
- Versions: 1.4.84 (conda-forge): 752; 1.4.74 (Ubuntu 24.04 package): 752

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 1.4.84.

- Counted: Bytes in one POST body.
- Versions: 1.4.84 (conda-forge): no limit up to 2,147,483,648; 1.4.74 (Ubuntu 24.04 package): no limit up to 2,147,483,648

## Largest response header

**65,455 characters** in version 1.4.84. (about 63.9 KB)
Past that: HTTP 502 Bad Gateway.

- Counted: Characters in one header of the answer.
- Versions: 1.4.84 (conda-forge): 65,455; 1.4.74 (Ubuntu 24.04 package): 65,455

## Number of response headers

**5,549 headers** in version 1.4.84.
Past that: HTTP 502 Bad Gateway.

- Counted: Header lines in one answer.
- Versions: 1.4.84 (conda-forge): 5,549; 1.4.74 (Ubuntu 24.04 package): 5,549

## Idle time before a connection is closed

**6 seconds** in version 1.4.84.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: server.max-keep-alive-idle (5)
- Versions: 1.4.84 (conda-forge): 6; 1.4.74 (Ubuntu 24.04 package): 6

## Time allowed to finish sending headers

**62 seconds** in version 1.4.84.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: server.max-read-idle (60)
- Versions: 1.4.84 (conda-forge): 62; 1.4.74 (Ubuntu 24.04 package): 62

## Requests per connection

**1,001 requests** in version 1.4.84.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
- Setting: server.max-keep-alive-requests (1000)
- Versions: 1.4.84 (conda-forge): 1,001; 1.4.74 (Ubuntu 24.04 package): 1,001
- Note: The setting counts the requests after the first one, so 1000 means 1,001.

## Wait for a slow app

**No limit found up to 400 seconds** in version 1.4.84.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Versions: 1.4.84 (conda-forge): no limit up to 400; 1.4.74 (Ubuntu 24.04 package): no limit up to 400
