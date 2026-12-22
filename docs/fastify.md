# Fastify: default limits, tested

> Measured 2026-12-21 by running the program until it broke. fastify() with no options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**1,048,576 bytes** in version 5.12.10. (1 MB)
Past that: HTTP 413 {"statusCode":413,"code":"FST_ERR_CTP_BODY_TOO_LARGE","error":"Payload Too Large","message":"Request body is too large"}.

- Counted: Bytes in the whole JSON body.
- Setting: bodyLimit (1048576)

Fix, tested with 5,242,880:

```js
const app = fastify({ bodyLimit: 10 * 1024 * 1024 });
```

## Longest route parameter

**100 characters** in version 5.12.10.
Past that: HTTP 414 {"error":"Bad Request","code":"FST_ERR_MAX_PARAM_LENGTH","message":"'/item/aaa…

- Counted: Characters in one :parameter of a route.
- Setting: routerOptions.maxParamLength (100)

Fix, tested with 400:

```js
const app = fastify({ routerOptions: { maxParamLength: 500 } });
```
