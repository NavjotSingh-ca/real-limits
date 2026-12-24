# uWSGI: default limits, tested

> Measured 2026-12-23 by running the program until it broke. --http-socket with a WSGI app.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**1,952 characters** in version 2.0.24.
Past that: The connection is dropped with no answer.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: buffer-size (4096). The URL is stored twice, so it gets half.
- Note: This is for a long path. With a short path and a long query it was 3,920. The connection is simply dropped, with no HTTP error. The reason is only in the uWSGI log.

Fix, tested with 20,000:

```sh
uwsgi --buffer-size 65535
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**3,888 characters** in version 2.0.24.
Past that: The connection is dropped with no answer.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: buffer-size (4096)

Fix, tested with 50,000:

```sh
uwsgi --buffer-size 65535
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**3,915 bytes** in version 2.0.24.
Past that: The connection is dropped with no answer.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: buffer-size (4096)

## Number of request headers

**119 headers** in version 2.0.24.
Past that: The connection is dropped with no answer.

- Counted: Header lines in one request, Host included.
- Setting: buffer-size (4096)

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 2.0.24.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**0 seconds** in version 2.0.24.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**4 seconds** in version 2.0.24.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: socket-timeout (4)

## Requests per connection

**1 request** in version 2.0.24.
Past that: The connection is closed.

- Counted: Requests one connection gets before the server closes it.
