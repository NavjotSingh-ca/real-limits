# HAProxy: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**15,243 characters** in version 2.8.30. (about 14.9 KB)
Past that: HTTP 400 Bad request Your browser sent an invalid request.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: tune.bufsize (16384) minus tune.maxrewrite (1024)

Fix, tested with 60,000:

```haproxy
global
  tune.bufsize 262144
```

Before you use it: In the global section you already have in haproxy.cfg. Memory use per connection grows with it, and HAProxy's manual says to lower maxconn by the same factor. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**15,228 characters** in version 2.8.30. (about 14.9 KB)
Past that: HTTP 400 Bad request Your browser sent an invalid request.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: tune.bufsize (16384)

Fix, tested with 60,000:

```haproxy
global
  tune.bufsize 262144
```

Before you use it: In the global section you already have in haproxy.cfg. Memory use per connection grows with it, and HAProxy's manual says to lower maxconn by the same factor. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**15,243 bytes** in version 2.8.30. (about 14.9 KB)
Past that: HTTP 400 Bad request Your browser sent an invalid request.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: tune.bufsize (16384)

Fix, tested with 100,000:

```haproxy
global
  tune.bufsize 262144
```

Before you use it: In the global section you already have in haproxy.cfg. Memory use per connection grows with it, and HAProxy's manual says to lower maxconn by the same factor. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**100 headers** in version 2.8.30.
Past that: HTTP 400 Bad request Your browser sent an invalid request.

- Counted: Header lines in one request, Host included.
- Setting: tune.http.maxhdr (101)

Fix, tested with 1,000:

```haproxy
global
  tune.bufsize 262144
  tune.http.maxhdr 5000
```

Before you use it: In the global section you already have in haproxy.cfg. Memory use per connection grows with it, and HAProxy's manual says to lower maxconn by the same factor. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 2.8.30.

- Counted: Bytes in one POST body.

## Largest response header

**15,189 characters** in version 2.8.30. (about 14.8 KB)
Past that: HTTP 502 Bad Gateway The server returned an invalid or incomplete response.

- Counted: Characters in one header of the answer.
- Setting: tune.bufsize (16384)

Fix, tested with 60,000:

```haproxy
global
  tune.bufsize 262144
```

Before you use it: In the global section you already have in haproxy.cfg. Memory use per connection grows with it, and HAProxy's manual says to lower maxconn by the same factor. On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of response headers

**100 headers** in version 2.8.30.
Past that: HTTP 502 Bad Gateway The server returned an invalid or incomplete response.

- Counted: Header lines in one answer.
- Setting: tune.http.maxhdr (101)

## Idle time before a connection is closed

**No limit found up to 400 seconds** in version 2.8.30.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: timeout client (none)
- Note: HAProxy has no time limit of its own, and warns about that when it starts. Always set one. The haproxy.cfg that Ubuntu and Debian install sets 50 seconds.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 2.8.30.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: timeout client (none)
- Note: HAProxy has no time limit of its own, and warns about that when it starts. Always set one. The haproxy.cfg that Ubuntu and Debian install sets 50 seconds.

## Requests per connection

**No limit found up to 5,000 requests** in version 2.8.30.

- Counted: Requests one connection gets before the server closes it.

## Wait for a slow app

**No limit found up to 400 seconds** in version 2.8.30.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Setting: timeout server (none)
- Note: HAProxy has no time limit of its own, and warns about that when it starts. Always set one. The haproxy.cfg that Ubuntu and Debian install sets 50 seconds.
