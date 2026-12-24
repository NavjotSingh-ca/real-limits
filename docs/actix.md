# Actix Web (Rust): default limits, tested

> Measured 2026-12-23 by running the program until it broke. HttpServer with the usual extractors: web::Json, String, web::Form and web::Bytes.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**65,534 characters** in version 4.24.2. (64 KB)
Past that: HTTP 400.

- Counted: Characters after the host name: path and query together, in one GET request.

## Largest single request header

**131,027 characters** in version 4.24.2. (about 128 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Note: Up to 131,955 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## All request headers together

**131,054 bytes** in version 4.24.2. (about 128 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Note: Up to 131,982 can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.

## Number of request headers

**96 headers** in version 4.24.2.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.

## Largest request body

**262,144 bytes** in version 4.24.2. (256 KB)
Past that: HTTP 413 Payload reached size limit.

- Counted: Bytes in one POST body.
- Setting: PayloadConfig::limit (256 KB)

Fix, tested with 5,242,880:

```rust
App::new().app_data(web::PayloadConfig::default().limit(10 * 1024 * 1024))
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Idle time before a connection is closed

**5 seconds** in version 4.24.2.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.

## Time allowed to finish sending headers

**5 seconds** in version 4.24.2.
Past that: HTTP/1.1 408 Request Timeout.

- Counted: Seconds from connecting until the server gives up on headers that never finish.

## Requests per connection

**No limit found up to 5,000 requests** in version 4.24.2.

- Counted: Requests one connection gets before the server closes it.

## Largest JSON body

**2,097,152 bytes** in version 4.24.2. (2 MB)
Past that: HTTP 413 JSON payload (2097153 bytes) is larger than allowed (limit: 2097152 bytes).

- Counted: Bytes in the whole JSON body.
- Setting: JsonConfig::limit (2 MB)

Fix, tested with 5,242,880:

```rust
App::new().app_data(web::JsonConfig::default().limit(10 * 1024 * 1024))
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest form body (urlencoded)

**32,768 bytes** in version 4.24.2. (32 KB)
Past that: HTTP 413 URL-encoded payload is larger (32769 bytes) than allowed (limit: 32768 bytes).

- Counted: Bytes in the whole form body.
- Setting: FormConfig::limit (32 KB)

Fix, tested with 5,242,880:

```rust
App::new().app_data(web::FormConfig::default().limit(10 * 1024 * 1024))
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest text body

**262,144 bytes** in version 4.24.2. (256 KB)
Past that: HTTP 413 Payload reached size limit.

- Counted: Bytes in the whole body.
- Setting: PayloadConfig::limit (256 KB)

Fix, tested with 5,242,880:

```rust
App::new().app_data(web::PayloadConfig::default().limit(10 * 1024 * 1024))
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
