# node-fetch (npm): default limits, tested

> Measured 2026-12-21 by running the program until it broke. No options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**16,361 characters** in version 3.3.2. (about 16 KB)
Past that: request to http://localhost/… failed, reason: Parse Error: Header overflow (HPE_HEADER_OVERFLOW)

- Counted: Characters in one header of the answer.

Fix, tested with 50,000:

```sh
node --max-http-header-size=65536 app.js
```

## Number of response headers

**1,000 headers** in version 3.3.2.
Past that: No error. Headers were dropped. **This one is silent.**

- Counted: Header lines in one answer.

## Redirects followed

**20 redirects** in version 3.3.2.
Past that: maximum redirect reached at: http://localhost/…

- Counted: Redirects in a row that still end in a normal answer.
- Setting: follow (20)

Fix, tested with 40:

```js
fetch(url, { follow: 50 })
```

## Wait for a response

**No limit found up to 400 seconds** in version 3.3.2.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
