# Go: default limits, tested

> Measured 2026-12-23 by running the program until it broke. net/http's ListenAndServe and the standard library.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**1,052,638 characters** in version 1.27.5. (1 MB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: Server.MaxHeaderBytes (1 MB)

## Largest single request header

**1,052,627 characters** in version 1.27.5. (1 MB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: Server.MaxHeaderBytes (1 MB)

## All request headers together

**1,052,654 bytes** in version 1.27.5. (1 MB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: Server.MaxHeaderBytes (1 MB)

## Number of request headers

**500 headers** in version 1.27.5.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Header lines in one request, Host included.
- Note: Programs built with this Go version refuse more than 500 headers. Traefik and new Caddy versions show the same number.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 1.27.5.

- Counted: Bytes in one POST body.
- Note: The error "http: request body too large" comes from http.MaxBytesReader, so from a limit that the app itself has set.

## Idle time before a connection is closed

**No limit found up to 400 seconds** in version 1.27.5.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: Server.IdleTimeout (none)

## Time allowed to finish sending headers

**No limit found up to 400 seconds** in version 1.27.5.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: Server.ReadHeaderTimeout (none)

## Requests per connection

**No limit found up to 5,000 requests** in version 1.27.5.

- Counted: Requests one connection gets before the server closes it.

## Largest form body (urlencoded)

**10,485,760 bytes** in version 1.27.5. (10 MB)
Past that: No error. r.FormValue() returns an empty string. Only r.ParseForm() returns the reason: http: POST too large. **This one is silent.**

- Counted: Bytes in the whole form body.
- Setting: a fixed 10 MB cap in ParseForm, unless you use http.MaxBytesReader
- Note: FormValue() ignores the error. Call r.ParseForm() yourself first and check what it returns.

## JSON nesting

**10,000 levels** in version 1.27.5.
Past that: exceeded max depth.

- Counted: Arrays inside each other, with one number in the innermost.

## bufio.Scanner line

**65,535 bytes** in version 1.27.5. (64 KB)
Past that: No error. Scan() returns false, as it does at the end of the input. Only s.Err() has the reason: bufio.Scanner: token too long. **This one is silent.**

- Counted: Bytes in one line.
- Setting: bufio.MaxScanTokenSize (64 * 1024)

Fix, tested with 5,242,880:

```go
scanner.Buffer(nil, 10*1024*1024)  // before the first Scan()
```

Before you use it: One line may now take up to 10 MB of memory.
