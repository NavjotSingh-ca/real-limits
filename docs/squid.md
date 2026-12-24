# Squid: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Run as a reverse proxy (accelerator) with caching off.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,175 characters** in version 6.14.
Past that: HTTP 400 ERROR: The requested URL could not be retrieved.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**65,490 characters** in version 6.14. (about 64 KB)
Past that: HTTP 431 ERROR: The requested URL could not be retrieved.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**65,517 bytes** in version 6.14. (about 64 KB)
Past that: HTTP 431 ERROR: The requested URL could not be retrieved.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: request_header_max_size (64 KB)

Fix, tested with 200,000:

```squid
request_header_max_size 256 KB
```

Before you use it: In squid.conf. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**5,551 headers** in version 6.14.
Past that: HTTP 431 ERROR: The requested URL could not be retrieved.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 6.14.

- Counted: Bytes in one POST body.

## Largest response header

**65,455 characters** in version 6.14. (about 63.9 KB)
Past that: HTTP 502 ERROR: The requested URL could not be retrieved.

- Counted: Characters in one header of the answer.
- Setting: reply_header_max_size (64 KB)

## Number of response headers

**5,549 headers** in version 6.14.
Past that: HTTP 502 ERROR: The requested URL could not be retrieved.

- Counted: Header lines in one answer.

## Idle time before a connection is closed

**120 seconds** in version 6.14.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: client_idle_pconn_timeout (2 minutes)

## Time allowed to finish sending headers

**300 seconds** in version 6.14.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: request_start_timeout (5 minutes)

## Requests per connection

**No limit found up to 5,000 requests** in version 6.14.

- Counted: Requests one connection gets before the server closes it.

## Wait for a slow app

**No limit found up to 400 seconds** in version 6.14.

- Counted: Seconds the proxy waits for the app behind it to start answering.
