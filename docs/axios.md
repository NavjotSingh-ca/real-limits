# axios: default limits, tested

> Measured 2026-12-24 by running the program until it broke. axios.get(url) in Node.js.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest response header

**16,361 characters** in version 1.23.0. (about 16 KB)
Past that: Parse Error: Header overflow (HPE_HEADER_OVERFLOW).

- Counted: Characters in one header of the answer.
- Versions: 1.23.0 (npm): 16,361; 1.22.0 (npm): 16,361

Fix, tested with 50,000:

```sh
node --max-http-header-size=65536 app.js
```

Before you use it: On the command that starts your app, or in NODE_OPTIONS. Every request may now use up to this much memory, so raise it only as far as you need.

## Number of response headers

**1,000 headers** in version 1.23.0.
Past that: No error. Headers were dropped. **This one is silent.**

- Counted: Header lines in one answer.
- Versions: 1.23.0 (npm): 1,000; 1.22.0 (npm): 1,000

## Redirects followed

**21 redirects** in version 1.23.0.
Past that: Maximum number of redirects exceeded (ERR_FR_TOO_MANY_REDIRECTS).

- Counted: Redirects in a row that still end in a normal answer.
- Setting: maxRedirects
- Versions: 1.23.0 (npm): 21; 1.22.0 (npm): 21

Fix, tested with 40:

```js
axios.get(url, { maxRedirects: 50 })
```

Before you use it: A redirect loop now goes round this many times before it stops.

## Wait for a response

**No limit found up to 400 seconds** in version 1.23.0.

- Counted: Seconds the client waits for a server that accepted the request but has not answered.
- Setting: timeout (none)
- Versions: 1.23.0 (npm): no limit up to 400; 1.22.0 (npm): no limit up to 400
