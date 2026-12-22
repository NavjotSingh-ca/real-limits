# hapi: default limits, tested

> Measured 2026-12-22 by running the program until it broke. A route with no payload options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**1,048,576 bytes** in version 21.4.15. (1 MB)
Past that: HTTP 413 {"statusCode":413,"error":"Request Entity Too Large","message":"Payload content length greater than maximum allowed: 104.

- Counted: Bytes in the whole JSON body.
- Setting: payload.maxBytes (1048576)

Fix, tested with 5,242,880:

```js
options: { payload: { maxBytes: 10485760 } }  // on the route
```
