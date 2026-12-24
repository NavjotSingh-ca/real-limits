# koa-bodyparser: default limits, tested

> Measured 2026-12-24 by running the program until it broke. bodyParser() with no options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**1,048,576 bytes** in version 4.4.1. (1 MB)
Past that: HTTP 413 request entity too large.

- Counted: Bytes in the whole JSON body.
- Setting: jsonLimit ('1mb')

Fix, tested with 5,242,880:

```js
app.use(bodyParser({ jsonLimit: '10mb' }));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest form body (urlencoded)

**57,344 bytes** in version 4.4.1. (56 KB)
Past that: HTTP 413 request entity too large.

- Counted: Bytes in the whole form body.
- Setting: formLimit ('56kb')

Fix, tested with 5,242,880:

```js
app.use(bodyParser({ formLimit: '10mb' }));
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
