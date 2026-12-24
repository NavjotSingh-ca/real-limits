# urllib (Python): default limits, tested

> Measured 2026-12-23 by running the program until it broke. urllib.request.urlopen(url).
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**65,527 characters** in version 3.15.3. (about 64 KB)
Past that: LineTooLong: got more than 65536 bytes when reading header line.

- Counted: Characters in one header of the answer.
- Versions: 3.15.3 (conda-forge): 65,527; 3.12.3 (Ubuntu 24.04 package): 65,527

## Number of response headers

**100 headers** in version 3.15.3.
Past that: HTTPException: got more than 100 headers.

- Counted: Header lines in one answer.
- Versions: 3.15.3 (conda-forge): 100; 3.12.3 (Ubuntu 24.04 package): 99

## Redirects followed

**10 redirects** in version 3.15.3.
Past that: HTTPError: HTTP Error 302: The HTTP server returned a redirect error that would lead to an infinite loop.

- Counted: Redirects in a row that still end in a normal answer.
- Versions: 3.15.3 (conda-forge): 10; 3.12.3 (Ubuntu 24.04 package): 10

## Wait for a response

**No limit found up to 400 seconds** in version 3.15.3.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Versions: 3.15.3 (conda-forge): no limit up to 400; 3.12.3 (Ubuntu 24.04 package): no limit up to 400
