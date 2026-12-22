# Apache httpd: default limits, tested

> Measured 2026-12-21 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration. Your distribution's own config files may set more limits.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,178 characters** in version 2.4.58.
Past that: HTTP 414 Request-URI Too Long.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: LimitRequestLine (8190)

Fix, tested with 60,000:

```apache
LimitRequestLine 262144
```

## Largest single request header

**8,183 characters** in version 2.4.58.
Past that: HTTP 400 Bad Request.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: LimitRequestFieldSize (8190)

Fix, tested with 60,000:

```apache
LimitRequestFieldSize 262144
```

## All request headers together

**396,017 bytes** in version 2.4.58. (about 386.7 KB)
Past that: HTTP 400 Bad Request.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: LimitRequestFields and LimitRequestFieldSize

## Number of request headers

**100 headers** in version 2.4.58.
Past that: HTTP 400 Bad Request.

- Counted: Header lines in one request, Host included.
- Setting: LimitRequestFields (100)

Fix, tested with 2,000:

```apache
LimitRequestFields 10000
```

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 2.4.58.

- Counted: Bytes in one POST body.
- Note: Tested as a reverse proxy, where nothing was refused. LimitRequestBody can still apply to content Apache handles itself.

## Largest response header

**8,184 characters** in version 2.4.58.
Past that: HTTP 502 Bad Gateway.

- Counted: Characters in one header of the answer.
- Setting: responsefieldsize on ProxyPass (8192)

Fix, tested with 60,000:

```apache
ProxyPass "/" "http://127.0.0.1:3000/" responsefieldsize=262144
```

## Number of response headers

**No limit found up to 20,000 headers** in version 2.4.58.

- Counted: Header lines in one answer.

## Idle time before a connection is closed

**5 seconds** in version 2.4.58.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: KeepAliveTimeout (5)

## Time allowed to finish sending headers

**60 seconds** in version 2.4.58.
Past that: HTTP/1.1 408 Request Timeout.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: Timeout (60), or mod_reqtimeout if loaded

## Requests per connection

**101 requests** in version 2.4.58.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
- Setting: MaxKeepAliveRequests (100)
- Note: MaxKeepAliveRequests counts the requests after the first one, so 100 means 101.

Fix, tested with 3,000:

```apache
MaxKeepAliveRequests 0  # 0 means no limit
```

## Wait for a slow app

**60 seconds** in version 2.4.58.
Past that: HTTP 502.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Setting: ProxyTimeout, which follows Timeout (60)
