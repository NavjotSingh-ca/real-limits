# Uvicorn (h11 parser): default limits, tested

> Measured 2026-12-24 by running the program until it broke. --http h11. This is what you get when you install plain uvicorn without [standard].
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**16,966 characters** in version 0.58.0. (about 16.6 KB)
Past that: HTTP 400 Invalid HTTP request received.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: --h11-max-incomplete-event-size (16384)
- Note: Up to 127,939 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

Fix, tested with 500,000:

```sh
uvicorn --h11-max-incomplete-event-size 1048576 app:app
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**16,955 characters** in version 0.58.0. (about 16.6 KB)
Past that: HTTP 400 Invalid HTTP request received.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: --h11-max-incomplete-event-size (16384)
- Note: Up to 127,928 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

Fix, tested with 500,000:

```sh
uvicorn --h11-max-incomplete-event-size 1048576 app:app
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**16,982 bytes** in version 0.58.0. (about 16.6 KB)
Past that: HTTP 400 Invalid HTTP request received.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: --h11-max-incomplete-event-size (16384)
- Note: Up to 127,955 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

Fix, tested with 500,000:

```sh
uvicorn --h11-max-incomplete-event-size 1048576 app:app
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**1,507 headers** in version 0.58.0.
Past that: HTTP 400 Invalid HTTP request received.

- Counted: Header lines in one request, Host included.
- Setting: --h11-max-incomplete-event-size (16384)
- Note: Up to 10,697 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 0.58.0.

- Counted: Bytes in one POST body.

## Idle time before a connection is closed

**5 seconds** in version 0.58.0.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: --timeout-keep-alive (5)

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 0.58.0.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 0.58.0.

- Counted: Requests one connection gets before the server closes it.
