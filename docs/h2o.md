# H2O: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**417,758 characters** in version 2.2.5. (about 408 KB)
Past that: HTTP 400 Bad Request.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**417,747 characters** in version 2.2.5. (about 408 KB)
Past that: HTTP 400 Bad Request.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.

## All request headers together

**396,017 bytes** in version 2.2.5. (about 386.7 KB)
Past that: HTTP 400 Bad Request.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: This is the limit on the number of headers at work, reached with lines of 4,000 bytes. With longer lines more bytes fit, with shorter ones fewer.

## Number of request headers

**100 headers** in version 2.2.5.
Past that: HTTP 400 Bad Request.

- Counted: Header lines in one request, Host included.

## Largest request body

**1,073,741,824 bytes** in version 2.2.5. (1 GB)
Past that: HTTP 413 request entity is too large.

- Counted: Bytes in one POST body.
- Setting: limit-request-body (1 GB)

Fix, tested with 1,178,599,424:

```yaml
limit-request-body: 107374182400
```

Before you use it: In h2o.conf. This is 100 GB, so check that your disk and your app can take what people send.

## Largest response header

**No limit found up to 4,194,304 characters** in version 2.2.5.

- Counted: Characters in one header of the answer.

## Number of response headers

**100 headers** in version 2.2.5.
Past that: HTTP 502 failed to parse the response.

- Counted: Header lines in one answer.

## Idle time before a connection is closed

**10 seconds** in version 2.2.5.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: http1-request-timeout (10s)

## Time allowed to finish sending headers

**10 seconds** in version 2.2.5.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: http1-request-timeout (10s)

## Requests per connection

**No limit found up to 5,000 requests** in version 2.2.5.

- Counted: Requests one connection gets before the server closes it.

## Wait for a slow app

**30 seconds** in version 2.2.5.
Past that: HTTP 502.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Setting: proxy.timeout.io (30s)
