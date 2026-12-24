# Traefik: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**1,052,652 characters** in version 3.8.3. (1 MB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: http.maxHeaderBytes (1048576)

Fix, tested with 1,500,000:

```yaml
entryPoints:
  web:
    address: ":80"
    http:
      maxHeaderBytes: 4194304
```

Before you use it: In the static configuration (traefik.yml), not with the routes. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**1,052,641 characters** in version 3.8.3. (1 MB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: http.maxHeaderBytes (1048576)

Fix, tested with 1,500,000:

```yaml
entryPoints:
  web:
    address: ":80"
    http:
      maxHeaderBytes: 4194304
```

Before you use it: In the static configuration (traefik.yml), not with the routes. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**1,052,668 bytes** in version 3.8.3. (1 MB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: http.maxHeaderBytes (1048576)

Fix, tested with 1,500,000:

```yaml
entryPoints:
  web:
    address: ":80"
    http:
      maxHeaderBytes: 4194304
```

Before you use it: In the static configuration (traefik.yml), not with the routes. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**500 headers** in version 3.8.3.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Header lines in one request, Host included.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 3.8.3.

- Counted: Bytes in one POST body.

## Largest response header

**No limit found up to 4,194,304 characters** in version 3.8.3.

- Counted: Characters in one header of the answer.

## Number of response headers

**No limit found up to 20,000 headers** in version 3.8.3.

- Counted: Header lines in one answer.

## Idle time before a connection is closed

**180 seconds** in version 3.8.3.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: respondingTimeouts.idleTimeout (180s)

## Time allowed to finish sending headers

**60 seconds** in version 3.8.3.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: respondingTimeouts.readTimeout (60s)

## Requests per connection

**No limit found up to 5,000 requests** in version 3.8.3.

- Counted: Requests one connection gets before the server closes it.

## Wait for a slow app

**No limit found up to 400 seconds** in version 3.8.3.

- Counted: Seconds the proxy waits for the app behind it to start answering.
