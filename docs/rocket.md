# Rocket (Rust): default limits, tested

> Measured 2026-12-23 by running the program until it broke. The usual data guards: Json, String, Form and Vec<u8>. No Rocket.toml.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,534 characters** in version 0.5.4. (64 KB)
Past that: HTTP 414.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**417,955 characters** in version 0.5.4. (about 408.2 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Note: Up to 491,475 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## All request headers together

**396,017 bytes** in version 0.5.4. (about 386.7 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: This is the limit on the number of headers at work, reached with lines of 4,000 bytes. With longer lines more bytes fit, with shorter ones fewer.

## Number of request headers

**100 headers** in version 0.5.4.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.

## Largest request body

**8,192 bytes** in version 0.5.4.
Past that: HTTP 400 Bad Request.

- Counted: Bytes in one POST body.
- Setting: limits.bytes (8 KiB)
- Note: Only 8 KB, and the answer is 400 Bad Request, which does not say that the body was too long.

Fix, tested with 5,242,880:

```toml
# Rocket.toml
[default.limits]
bytes = "10 MiB"
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Idle time before a connection is closed

**No limit found up to 400 seconds** in version 0.5.4.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 0.5.4.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 0.5.4.

- Counted: Requests one connection gets before the server closes it.

## Largest JSON body

**1,048,576 bytes** in version 0.5.4. (1 MB)
Past that: HTTP 413 Payload Too Large.

- Counted: Bytes in the whole JSON body.
- Setting: limits.json (1 MiB)

Fix, tested with 5,242,880:

```toml
# Rocket.toml
[default.limits]
json = "10 MiB"
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest form body (urlencoded)

**32,768 bytes** in version 0.5.4. (32 KB)
Past that: HTTP 413 Payload Too Large.

- Counted: Bytes in the whole form body.
- Setting: limits.form (32 KiB)

Fix, tested with 5,242,880:

```toml
# Rocket.toml
[default.limits]
form = "10 MiB"
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest text body

**8,192 bytes** in version 0.5.4.
Past that: HTTP 400 Bad Request.

- Counted: Bytes in the whole body.
- Setting: limits.string (8 KiB)
- Note: Only 8 KB, and the answer is 400 Bad Request, which does not say that the text was too long.

Fix, tested with 5,242,880:

```toml
# Rocket.toml
[default.limits]
string = "10 MiB"
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
