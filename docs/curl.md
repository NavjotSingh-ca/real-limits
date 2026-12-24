# curl: default limits, tested

> Measured 2026-12-23 by running the program until it broke. curl -sSL, no config file.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**1,048,519 characters** in version 8.24.0. (about 1023.9 KB)
Past that: curl: (100) HTTP request too large.

- Counted: Characters in the whole URL, read from a config file.
- Versions: 8.24.0 (conda-forge): 1,048,519; 8.5.0 (Ubuntu 24.04 package): 131,017
- Note: curl 8.5.0, the version in Ubuntu 24.04, sends only the first 128 KB of a longer request and then waits forever. Checked separately with a second server.

## Largest response header

**102,390 characters** in version 8.24.0. (about 100 KB)
Past that: curl: (100) A value or data field grew larger than allowed.

- Counted: Characters in one header of the answer.
- Versions: 8.24.0 (conda-forge): 102,390; 8.5.0 (Ubuntu 24.04 package): 102,390

## Number of response headers

**5,000 headers** in version 8.24.0.
Past that: curl: (100) Too many response headers, 5000 is max.

- Counted: Header lines in one answer.
- Versions: 8.24.0 (conda-forge): 5,000; 8.5.0 (Ubuntu 24.04 package): no limit up to 20,000
- Note: curl 8.5.0 had no limit we could find.

## Redirects followed

**50 redirects** in version 8.24.0.
Past that: curl: (47) Maximum (50) redirects followed.

- Counted: Redirects in a row that still end in a normal answer.
- Setting: --max-redirs (50)
- Versions: 8.24.0 (conda-forge): 50; 8.5.0 (Ubuntu 24.04 package): 50

Fix, tested with 80:

```sh
curl -L --max-redirs 100 https://example.com
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**No limit found up to 400 seconds** in version 8.24.0.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Versions: 8.24.0 (conda-forge): no limit up to 400; 8.5.0 (Ubuntu 24.04 package): no limit up to 400
