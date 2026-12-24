# ASP.NET Core (Kestrel): default limits, tested

> Measured 2026-12-24 by running the program until it broke. Serving a small app directly, with default settings.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**8,177 characters** in version 11.0.1.
Past that: HTTP 414.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: MaxRequestLineSize (8192)
- Versions: 11.0.1 (conda-forge): 8,177; 11.0.0 (conda-forge): 8,177

Fix, tested with 50,000:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestLineSize = 65536);
```

Before you use it: In Program.cs. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**32,741 characters** in version 11.0.1. (about 32 KB)
Past that: HTTP 431.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: MaxRequestHeadersTotalSize (32768)
- Versions: 11.0.1 (conda-forge): 32,741; 11.0.0 (conda-forge): 32,741

Fix, tested with 500,000:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestHeadersTotalSize = 1 << 20);
```

Before you use it: In Program.cs. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**32,768 bytes** in version 11.0.1. (32 KB)
Past that: HTTP 431.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: MaxRequestHeadersTotalSize (32768)
- Versions: 11.0.1 (conda-forge): 32,768; 11.0.0 (conda-forge): 32,768

Fix, tested with 300,000:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestHeadersTotalSize = 1 << 20);
```

Before you use it: In Program.cs. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**100 headers** in version 11.0.1.
Past that: HTTP 431.

- Counted: Header lines in one request, Host included.
- Setting: MaxRequestHeaderCount (100)
- Versions: 11.0.1 (conda-forge): 100; 11.0.0 (conda-forge): 100

Fix, tested with 500:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestHeaderCount = 1000);
```

Before you use it: In Program.cs. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest request body

**30,000,000 bytes** in version 11.0.1. (about 28.6 MB)
Past that: HTTP 413.

- Counted: Bytes in one POST body.
- Setting: MaxRequestBodySize (30000000)
- Versions: 11.0.1 (conda-forge): 30,000,000; 11.0.0 (conda-forge): 30,000,000

Fix, tested with 104,857,600:

```csharp
builder.WebHost.ConfigureKestrel(o =>
    o.Limits.MaxRequestBodySize = 1L << 30);
```

Before you use it: In Program.cs. It counts for every route. The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Idle time before a connection is closed

**132 seconds** in version 11.0.1.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: KeepAliveTimeout (130 s)
- Versions: 11.0.1 (conda-forge): 132; 11.0.0 (conda-forge): 132

## Time allowed to finish sending headers

**32 seconds** in version 11.0.1.
Past that: HTTP/1.1 408 Request Timeout.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: RequestHeadersTimeout (30 s)
- Versions: 11.0.1 (conda-forge): 32; 11.0.0 (conda-forge): 32

## Requests per connection

**No limit found up to 5,000 requests** in version 11.0.1.

- Counted: Requests one connection gets before the server closes it.
- Versions: 11.0.1 (conda-forge): no limit up to 5,000; 11.0.0 (conda-forge): no limit up to 5,000

## Form fields

**1,024 fields** in version 11.0.1.
Past that: HTTP 500.

- Counted: Fields in one form.
- Setting: FormOptions.ValueCountLimit (1024)
- Versions: 11.0.1 (conda-forge): 1,024; 11.0.0 (conda-forge): 1,024

Fix, tested with 5,000:

```csharp
builder.Services.Configure<FormOptions>(o =>
    o.ValueCountLimit = 10000);
```

Before you use it: In Program.cs. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest form value

**4,194,304 bytes** in version 11.0.1. (4 MB)
Past that: HTTP 500.

- Counted: Bytes in one value of a urlencoded form.
- Setting: FormOptions.ValueLengthLimit (4194304)
- Versions: 11.0.1 (conda-forge): 4,194,304; 11.0.0 (conda-forge): 4,194,304

Fix, tested with 20,971,520:

```csharp
builder.Services.Configure<FormOptions>(o =>
    o.ValueLengthLimit = 100 << 20);
```

Before you use it: In Program.cs. The whole request still has its own limit of 30,000,000 bytes.

## Longest form field name

**2,048 characters** in version 11.0.1.
Past that: HTTP 500.

- Counted: Characters in one field name.
- Setting: FormOptions.KeyLengthLimit (2048)
- Versions: 11.0.1 (conda-forge): 2,048; 11.0.0 (conda-forge): 2,048

Fix, tested with 10,000:

```csharp
builder.Services.Configure<FormOptions>(o =>
    o.KeyLengthLimit = 65536);
```

Before you use it: In Program.cs. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## JSON nesting

**64 levels** in version 11.0.1.
Past that: HTTP 400.

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: JsonSerializerOptions.MaxDepth (64)
- Versions: 11.0.1 (conda-forge): 64; 11.0.0 (conda-forge): 64

Fix, tested with 200:

```csharp
builder.Services.ConfigureHttpJsonOptions(o =>
    o.SerializerOptions.MaxDepth = 500);
```

Before you use it: In Program.cs. This is for minimal APIs. Controllers need AddControllers().AddJsonOptions() instead. Deeper data needs more of the stack. Stay low for data that comes from outside.
