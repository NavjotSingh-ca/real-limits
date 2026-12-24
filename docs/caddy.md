# Caddy: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Run as a reverse proxy in front of a small app, with no limits set in its configuration.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**20,460 characters** in version 2.11.9. (about 20 KB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: max_header_size (16 KB)
- Versions: 2.11.9 (conda-forge): 20,460; 2.6.2 (Ubuntu 24.04 package): 1,052,638
- Note: Changed: Caddy 2.6.2 accepted about 1 MB. Newer versions stop at about 20 KB (16 KB plus 4 KB of slack).

Fix, tested with 100,000:

```caddyfile
{
	servers {
		max_header_size 1MB
	}
}
```

Before you use it: At the very top of the Caddyfile. Every request may now use up to this much memory, so raise it only as far as you need.

## Largest single request header

**20,449 characters** in version 2.11.9. (about 20 KB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.
- Setting: max_header_size (16 KB)
- Versions: 2.11.9 (conda-forge): 20,449; 2.6.2 (Ubuntu 24.04 package): 1,052,627
- Note: Changed: Caddy 2.6.2 accepted about 1 MB. Newer versions stop at about 20 KB (16 KB plus 4 KB of slack). A large cookie or token that worked before can now fail.
- Elsewhere: [bdon.org (Jan 2025)](https://bdon.org/2025/01/13/multiple-http-ranges) says 1 MB (out of date).
- Elsewhere: [Caddy release notes](https://github.com/caddyserver/caddy/releases) says 16 KB, before it was 1 MB (matches, apart from about 4 KB of slack).

Fix, tested with 100,000:

```caddyfile
{
	servers {
		max_header_size 1MB
	}
}
```

Before you use it: At the very top of the Caddyfile. Every request may now use up to this much memory, so raise it only as far as you need.

## All request headers together

**20,476 bytes** in version 2.11.9. (20 KB)
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Bytes in all header lines, names and line endings included, sent as lines of up to 4,000 bytes.
- Setting: max_header_size (16 KB)
- Versions: 2.11.9 (conda-forge): 20,476; 2.6.2 (Ubuntu 24.04 package): 1,052,654
- Note: Changed: Caddy 2.6.2 accepted about 1 MB. Newer versions stop at about 20 KB.

Fix, tested with 100,000:

```caddyfile
{
	servers {
		max_header_size 1MB
	}
}
```

Before you use it: At the very top of the Caddyfile. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of request headers

**500 headers** in version 2.11.9.
Past that: HTTP 431 Request Header Fields Too Large.

- Counted: Header lines in one request, Host included.
- Versions: 2.11.9 (conda-forge): 500; 2.6.2 (Ubuntu 24.04 package): no limit up to 20,000
- Note: Changed: Caddy 2.6.2 had no limit we could find.

## Largest request body

**No limit found up to 2,147,483,648 bytes** in version 2.11.9.

- Counted: Bytes in one POST body.
- Versions: 2.11.9 (conda-forge): no limit up to 2,147,483,648; 2.6.2 (Ubuntu 24.04 package): no limit up to 2,147,483,648

## Largest response header

**No limit found up to 4,194,304 characters** in version 2.11.9.

- Counted: Characters in one header of the answer.
- Versions: 2.11.9 (conda-forge): no limit up to 4,194,304; 2.6.2 (Ubuntu 24.04 package): no limit up to 4,194,304

## Number of response headers

**No limit found up to 20,000 headers** in version 2.11.9.

- Counted: Header lines in one answer.
- Versions: 2.11.9 (conda-forge): no limit up to 20,000; 2.6.2 (Ubuntu 24.04 package): no limit up to 20,000

## Idle time before a connection is closed

**300 seconds** in version 2.11.9.
Past that: The connection is closed.

- Counted: Seconds an open connection may sit unused after a request.
- Setting: idle timeout (5m)
- Versions: 2.11.9 (conda-forge): 300; 2.6.2 (Ubuntu 24.04 package): 300

## Time allowed to finish sending headers

**60 seconds** in version 2.11.9.
Past that: The connection is closed.

- Counted: Seconds from connecting until the server gives up on headers that never finish.
- Setting: read_header timeout (1m)
- Versions: 2.11.9 (conda-forge): 60; 2.6.2 (Ubuntu 24.04 package): no limit up to 400

## Requests per connection

**No limit found up to 5,000 requests** in version 2.11.9.

- Counted: Requests one connection gets before the server closes it.
- Versions: 2.11.9 (conda-forge): no limit up to 5,000; 2.6.2 (Ubuntu 24.04 package): no limit up to 5,000

## Wait for a slow app

**No limit found up to 400 seconds** in version 2.11.9.

- Counted: Seconds the proxy waits for the app behind it to start answering.
- Versions: 2.11.9 (conda-forge): no limit up to 400; 2.6.2 (Ubuntu 24.04 package): no limit up to 400
