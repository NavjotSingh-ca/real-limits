# file_get_contents in PHP: default limits, tested

> Measured 2026-12-23 by running the program until it broke. php -n, so no php.ini.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**No limit found up to 16,777,216 characters** in version 8.6.1.

- Counted: Characters in one header of the answer.
- Versions: 8.6.1 (conda-forge): no limit up to 16,777,216; 8.3.6 (Ubuntu 24.04 package): no limit up to 16,777,216

## Number of response headers

**No limit found up to 20,000 headers** in version 8.6.1.

- Counted: Header lines in one answer.
- Versions: 8.6.1 (conda-forge): no limit up to 20,000; 8.3.6 (Ubuntu 24.04 package): no limit up to 20,000

## Redirects followed

**19 redirects** in version 8.6.1.
Past that: file_get_contents(): Failed to open stream: Redirection limit reached, aborting.

- Counted: Redirects in a row that still end in a normal answer.
- Setting: max_redirects (20)
- Versions: 8.6.1 (conda-forge): 19; 8.3.6 (Ubuntu 24.04 package): 19

Fix, tested with 80:

```php
$context = stream_context_create(['http' => ['max_redirects' => 100]]);
file_get_contents($url, false, $context);
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**60 seconds** in version 8.6.1.
Past that: file_get_contents(): Failed to open stream: HTTP request failed!

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: default_socket_timeout (60)
- Versions: 8.6.1 (conda-forge): 60; 8.3.6 (Ubuntu 24.04 package): 60
