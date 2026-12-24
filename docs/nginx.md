# nginx: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,177 characters** in version 1.31.11.
Past that: HTTP 414 Request-URI Too Large.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: large_client_header_buffers (4 8k)
- Versions: 1.31.11 (conda-forge): 8,177; 1.24.0 (Ubuntu 24.04 package): 8,177
- Elsewhere: [URLEncodeDecode](https://urlencodedecode.com/blog/url-length-limits-by-browser.html) says 4,096 bytes (too low).

Fix, tested with 60,000:

```nginx
large_client_header_buffers 8 256k;
```

Before you use it: In nginx.conf, inside http { }. When several sites share an address, nginx can use the value of the default one. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**8,182 characters** in version 1.31.11.
Past that: HTTP 400 Request Header Or Cookie Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: large_client_header_buffers (4 8k)
- Versions: 1.31.11 (conda-forge): 8,182; 1.24.0 (Ubuntu 24.04 package): 8,182
- Note: A cookie must also fit in the answer that sets it, and there nginx stops much earlier: see the largest response header.

Fix, tested with 60,000:

```nginx
large_client_header_buffers 8 256k;
```

Before you use it: In nginx.conf, inside http { }. When several sites share an address, nginx can use the value of the default one. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**32,207 bytes** in version 1.31.11. (about 31.5 KB)
Past that: HTTP 400 Request Header Or Cookie Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: large_client_header_buffers (4 8k)
- Versions: 1.31.11 (conda-forge): 32,207; 1.24.0 (Ubuntu 24.04 package): 32,207
- Note: Four buffers of 8 KB. Each header must fit in one buffer, so the total you reach depends on how well your headers fill them.

Fix, tested with 200,000:

```nginx
large_client_header_buffers 8 256k;
```

Before you use it: In nginx.conf, inside http { }. When several sites share an address, nginx can use the value of the default one. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**1,000 headers** in version 1.31.11.
Past that: HTTP 400 Request Header Or Cookie Too Large.

- Counted: Header lines in one request, Host included.
- Versions: 1.31.11 (conda-forge): 1,000; 1.24.0 (Ubuntu 24.04 package): 1,000

## Largest request body

**1,048,576 bytes** in version 1.31.11. (1 MB)
Past that: HTTP 413 Request Entity Too Large.

- Counted: Bytes in one POST body.
- Setting: client_max_body_size (1m)
- Versions: 1.31.11 (conda-forge): 1,048,576; 1.24.0 (Ubuntu 24.04 package): 1,048,576

Fix, tested with 52,428,800:

```nginx
client_max_body_size 100m;  # 0 means no limit
```

Before you use it: In http { }, server { } or one location { }. Large bodies are written to disk while they arrive, so they can fill it.

## Largest response header

**4,015 characters** in version 1.31.11.
Past that: HTTP 502 Bad Gateway.

- Counted: Characters in one header of the answer.
- Setting: proxy_buffer_size (4k or 8k, one memory page)
- Versions: 1.31.11 (conda-forge): 4,015; 1.24.0 (Ubuntu 24.04 package): 4,015
- Note: Exactly one character over, 4,016, is a special case: nginx answers 200 OK and the page arrives empty. From the next character on it answers 502. The exact number depends on what other headers the app sends: all of them share one 4,096 byte buffer here. On systems with larger memory pages the default is 8k.

Fix, tested with 60,000:

```nginx
proxy_buffer_size 256k;
proxy_buffers 8 256k;
proxy_busy_buffers_size 512k;
```

Before you use it: In http { }, server { } or one location { }. Every request may now use up to 2 MB of memory.

## Number of response headers

**377 headers** in version 1.31.11.
Past that: HTTP 502 Bad Gateway.

- Counted: Header lines in one answer.
- Setting: proxy_buffer_size (4k or 8k)
- Versions: 1.31.11 (conda-forge): 377; 1.24.0 (Ubuntu 24.04 package): 377

## Idle time before a connection is closed

**75 seconds** in version 1.31.11.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: keepalive_timeout (75s)
- Versions: 1.31.11 (conda-forge): 75; 1.24.0 (Ubuntu 24.04 package): 75

## Time allowed to finish sending headers

**60 seconds** in version 1.31.11.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: client_header_timeout (60s)
- Versions: 1.31.11 (conda-forge): 60; 1.24.0 (Ubuntu 24.04 package): 60

## Requests per connection

**1,000 requests** in version 1.31.11.
Past that: The connection is closed after the answer.

- Counted: Requests one connection gets before the server closes it.
- Setting: keepalive_requests (1000)
- Versions: 1.31.11 (conda-forge): 1,000; 1.24.0 (Ubuntu 24.04 package): 1,000

Fix, tested with 3,000:

```nginx
keepalive_requests 100000;
```

Before you use it: In http { } or server { }. nginx frees some memory only when a connection closes, so keep a limit.

## Wait for a slow app

**60 seconds** in version 1.31.11.
Past that: HTTP 504.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Setting: proxy_read_timeout (60s)
- Versions: 1.31.11 (conda-forge): 60; 1.24.0 (Ubuntu 24.04 package): 60
