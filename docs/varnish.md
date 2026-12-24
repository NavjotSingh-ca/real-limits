# Varnish: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration. Caching was off.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**32,734 characters** in version 7.1.1. (about 32 KB)
Past that: The connection is dropped with no answer.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: http_req_size (32k)

Fix, tested with 60,000:

```sh
varnishd -p http_req_hdr_len=256k -p http_req_size=512k \
  -p http_resp_hdr_len=256k -p http_resp_size=512k \
  -p workspace_client=2m -p workspace_backend=2m -p http_max_hdr=1024
```

Before you use it: Add the -p options to the command that starts varnishd. Every request takes this workspace, so Varnish needs much more memory. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**8,184 characters** in version 7.1.1.
Past that: HTTP 400.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: http_req_hdr_len (8k)

Fix, tested with 60,000:

```sh
varnishd -p http_req_hdr_len=256k -p http_req_size=512k \
  -p http_resp_hdr_len=256k -p http_resp_size=512k \
  -p workspace_client=2m -p workspace_backend=2m -p http_max_hdr=1024
```

Before you use it: Add the -p options to the command that starts varnishd. Every request takes this workspace, so Varnish needs much more memory. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**32,750 bytes** in version 7.1.1. (about 32 KB)
Past that: The connection is dropped with no answer.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: http_req_size (32k)

Fix, tested with 200,000:

```sh
varnishd -p http_req_hdr_len=256k -p http_req_size=512k \
  -p http_resp_hdr_len=256k -p http_resp_size=512k \
  -p workspace_client=2m -p workspace_backend=2m -p http_max_hdr=1024
```

Before you use it: Add the -p options to the command that starts varnishd. Every request takes this workspace, so Varnish needs much more memory. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**58 headers** in version 7.1.1.
Past that: HTTP 500.

- Counted: Header lines in one request, Host included.
- Setting: http_max_hdr (64, some are used internally)

Fix, tested with 500:

```sh
varnishd -p http_req_hdr_len=256k -p http_req_size=512k \
  -p http_resp_hdr_len=256k -p http_resp_size=512k \
  -p workspace_client=2m -p workspace_backend=2m -p http_max_hdr=1024
```

Before you use it: Add the -p options to the command that starts varnishd. Every request takes this workspace, so Varnish needs much more memory. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 7.1.1.

- Counted: Bytes in one POST body.

## Largest response header

**8,185 characters** in version 7.1.1.
Past that: HTTP 503 Backend fetch failed.

- Counted: Characters in one header of the answer.
- Setting: http_resp_hdr_len (8k)

Fix, tested with 60,000:

```sh
varnishd -p http_req_hdr_len=256k -p http_req_size=512k \
  -p http_resp_hdr_len=256k -p http_resp_size=512k \
  -p workspace_client=2m -p workspace_backend=2m -p http_max_hdr=1024
```

Before you use it: Add the -p options to the command that starts varnishd. Every request takes this workspace, so Varnish needs much more memory. On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of response headers

**54 headers** in version 7.1.1.
Past that: HTTP 500.

- Counted: Header lines in one answer.
- Setting: http_max_hdr (64)

## Idle time before a connection is closed

**5 seconds** in version 7.1.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: timeout_idle (5s)

## Time allowed to finish sending headers

**5 seconds** in version 7.1.1.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: timeout_idle (5s)

## Requests per connection

**No limit found up to 5,000 requests** in version 7.1.1.

- Counted: Requests one connection gets before the server closes it.

## Wait for a slow app

**60 seconds** in version 7.1.1.
Past that: HTTP 503.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Setting: first_byte_timeout (60s)
