# Fastify: default limits, tested

> Measured 2026-12-24 by running the program until it broke. fastify() with no options.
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

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Longest route parameter

**100 characters** in version 5.12.10.
Past that: HTTP 414 FST_ERR_MAX_PARAM_LENGTH.

- Counted: Characters in one :parameter of a route.
- Setting: routerOptions.maxParamLength (100)

Fix, tested with 400:

```js
const app = fastify({ routerOptions: { maxParamLength: 500 } });
```

Before you use it: In older versions: fastify({ maxParamLength: 500 }). Long parameters are slow if the route uses a regular expression.
