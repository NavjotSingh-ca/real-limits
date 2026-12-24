# Axum (Rust): default limits, tested

> Measured 2026-12-24 by running the program until it broke. axum::serve() with the usual extractors: Json, String, Form, Bytes and Multipart.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,534 characters** in version 0.8.9. (64 KB)
Past that: HTTP 414.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**417,955 characters** in version 0.8.9. (about 408.2 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Note: Up to 489,471 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts. Measured twice: 417,955 and 491,475. The lower one is shown.

## All request headers together

**396,017 bytes** in version 0.8.9. (about 386.7 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: This is the limit on the number of headers at work, reached with lines of 4,000 bytes. With longer lines more bytes fit, with shorter ones fewer.

## Number of request headers

**100 headers** in version 0.8.9.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.

## Largest request body

**2,097,152 bytes** in version 0.8.9. (2 MB)
Past that: HTTP 413 Failed to buffer the request body: length limit exceeded.

- Counted: Bytes in one POST body.
- Setting: DefaultBodyLimit (2 MB)

Fix, tested with 5,242,880:

```rust
let app = app.layer(axum::extract::DefaultBodyLimit::max(10 * 1024 * 1024));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Idle time before a connection is closed

**No limit found up to 400 seconds** in version 0.8.9.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 0.8.9.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 0.8.9.

- Counted: Requests one connection gets before the server closes it.

## Largest JSON body

**2,097,152 bytes** in version 0.8.9. (2 MB)
Past that: HTTP 413 Failed to buffer the request body: length limit exceeded.

- Counted: Bytes in the whole JSON body.
- Setting: DefaultBodyLimit (2 MB)

Fix, tested with 5,242,880:

```rust
let app = app.layer(axum::extract::DefaultBodyLimit::max(10 * 1024 * 1024));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest form body (urlencoded)

**2,097,152 bytes** in version 0.8.9. (2 MB)
Past that: HTTP 413 Failed to buffer the request body: length limit exceeded.

- Counted: Bytes in the whole form body.
- Setting: DefaultBodyLimit (2 MB)

Fix, tested with 5,242,880:

```rust
let app = app.layer(axum::extract::DefaultBodyLimit::max(10 * 1024 * 1024));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest text body

**2,097,152 bytes** in version 0.8.9. (2 MB)
Past that: HTTP 413 Failed to buffer the request body: length limit exceeded.

- Counted: Bytes in the whole body.
- Setting: DefaultBodyLimit (2 MB)

Fix, tested with 5,242,880:

```rust
let app = app.layer(axum::extract::DefaultBodyLimit::max(10 * 1024 * 1024));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest file

**2,097,026 bytes** in version 0.8.9. (2 MB)
Past that: HTTP 413 Request payload is too large.

- Counted: Bytes in one uploaded file.
- Setting: DefaultBodyLimit (2 MB)
- Note: The whole form may have 2 MB, so the file has a little less.

Fix, tested with 5,242,880:

```rust
let app = app.layer(axum::extract::DefaultBodyLimit::max(10 * 1024 * 1024));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
