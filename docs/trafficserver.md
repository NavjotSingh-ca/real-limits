# Apache Traffic Server: default limits, tested

> Measured 2026-12-22 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration. Caching was off.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,520 characters** in version 9.2.3. (about 64 KB)
Past that: HTTP 400 Bad Request Bad Request Description: Could not process this request.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**131,027 characters** in version 9.2.3. (about 128 KB)
Past that: HTTP 400 Bad Request Bad Request Description: Could not process this request.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: proxy.config.http.request_header_max_size (131072)

## All request headers together

**131,054 bytes** in version 9.2.3. (about 128 KB)
Past that: HTTP 400 Bad Request Bad Request Description: Could not process this request.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: proxy.config.http.request_header_max_size (131072)

## Number of request headers

**2,049 headers** in version 9.2.3.
Past that: The request hangs. No answer comes.

- Counted: Header lines in one request, Host included.
- Note: Past this the request hangs with no answer, and the exact number moves between runs. Measured twice: 2,049 and 2,559. The lower one is shown.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 9.2.3.

- Counted: Bytes in one POST body.

## Largest response header

**130,992 characters** in version 9.2.3. (about 127.9 KB)
Past that: HTTP 502 Web Server Error Web Server Error Description: The host requested did not return the document correctly.

- Counted: Characters in one header of the answer.

## Number of response headers

**2,111 headers** in version 9.2.3.
Past that: The request hangs. No answer comes.

- Counted: Header lines in one answer.
- Note: Measured twice: 2,111 and 2,303. The lower one is shown.

## Idle time before a connection is closed

**121 seconds** in version 9.2.3.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**31 seconds** in version 9.2.3.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 9.2.3.

- Counted: Requests one connection gets before the server closes it.

## Wait for a slow app

**122 seconds** in version 9.2.3.
Past that: HTTP 504.

- Counted: Seconds the proxy waits for the app behind it to start answering.
