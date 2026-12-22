# ASP.NET Core (Kestrel): default limits, tested

> Measured 2026-12-21 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,177 characters** in version 11.0.0.
Past that: HTTP 414.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: MaxRequestLineSize (8192)

Fix, tested with 50,000:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestLineSize = 65536);
```

## Largest single request header

**32,741 characters** in version 11.0.0. (about 32 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: MaxRequestHeadersTotalSize (32768)

Fix, tested with 500,000:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestHeadersTotalSize = 1 << 20);
```

## All request headers together

**32,768 bytes** in version 11.0.0. (32 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: MaxRequestHeadersTotalSize (32768)

Fix, tested with 300,000:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestHeadersTotalSize = 1 << 20);
```

## Number of request headers

**100 headers** in version 11.0.0.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.
- Setting: MaxRequestHeaderCount (100)

Fix, tested with 500:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestHeaderCount = 1000);
```

## Largest request body

**30,000,000 bytes** in version 11.0.0. (about 28.6 MB)
Past that: HTTP 413.

- Counted: Bytes in one POST body.
- Setting: MaxRequestBodySize (30000000)

Fix, tested with 104,857,600:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestBodySize = 1L << 30);
```

## Idle time before a connection is closed

**132 seconds** in version 11.0.0.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: KeepAliveTimeout (130 s)

## Time allowed to finish sending headers

**32 seconds** in version 11.0.0.
Past that: HTTP/1.1 408 Request Timeout.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: RequestHeadersTimeout (30 s)

## Requests per connection

**No limit found up to 5,000 requests** in version 11.0.0.

- Counted: Requests one connection gets before the server closes it.

## Form fields

**1,024 fields** in version 11.0.0.
Past that: HTTP 500.

- Counted: Fields in one form.
- Setting: FormOptions.ValueCountLimit (1024)

Fix, tested with 5,000:

```csharp
builder.Services.Configure<FormOptions>(o =>
    o.ValueCountLimit = 10000);
```

## Largest form value

**4,194,304 bytes** in version 11.0.0. (4 MB)
Past that: HTTP 500.

- Counted: Bytes in one value of a urlencoded form.
- Setting: FormOptions.ValueLengthLimit (4194304)

Fix, tested with 20,971,520:

```csharp
builder.Services.Configure<FormOptions>(o =>
    o.ValueLengthLimit = 100 << 20);
```

## Longest form field name

**2,048 characters** in version 11.0.0.
Past that: HTTP 500.

- Counted: Characters in one field name.
- Setting: FormOptions.KeyLengthLimit (2048)

Fix, tested with 10,000:

```csharp
builder.Services.Configure<FormOptions>(o =>
    o.KeyLengthLimit = 65536);
```

## JSON nesting

**64 levels** in version 11.0.0.
Past that: HTTP 400.

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: JsonSerializerOptions.MaxDepth (64)

Fix, tested with 200:

```csharp
builder.Services.ConfigureHttpJsonOptions(o =>
    o.SerializerOptions.MaxDepth = 500);
```
