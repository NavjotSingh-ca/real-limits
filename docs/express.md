# Express: default limits, tested

> Measured 2026-12-22 by running the program until it broke. express.json(), express.urlencoded() and friends with no options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**102,400 bytes** in version 5.3.0. (100 KB)
Past that: HTTP 413 PayloadTooLargeError: request entity too large.

- Counted: Bytes in the whole JSON body.
- Setting: limit ('100kb')

Fix, tested with 5,242,880:

```js
app.use(express.json({ limit: '10mb' }));
```

## Largest form body (urlencoded)

**102,400 bytes** in version 5.3.0. (100 KB)
Past that: HTTP 413 PayloadTooLargeError: request entity too large.

- Counted: Bytes in the whole form body.
- Setting: limit ('100kb')

Fix, tested with 5,242,880:

```js
app.use(express.urlencoded({ extended: false, limit: '10mb' }));
```

## Largest text body

**102,400 bytes** in version 5.3.0. (100 KB)
Past that: HTTP 413 PayloadTooLargeError: request entity too large.

- Counted: Bytes in the whole body.
- Setting: limit ('100kb')

Fix, tested with 5,242,880:

```js
app.use(express.text({ limit: '10mb' }));
```

## Largest raw body

**102,400 bytes** in version 5.3.0. (100 KB)
Past that: HTTP 413 PayloadTooLargeError: request entity too large.

- Counted: Bytes in the whole body.
- Setting: limit ('100kb')

Fix, tested with 5,242,880:

```js
app.use(express.raw({ limit: '10mb' }));
```

## Form fields

**1,000 fields** in version 5.3.0.
Past that: HTTP 413 PayloadTooLargeError: too many parameters.

- Counted: Fields in one urlencoded form.
- Setting: parameterLimit (1000)
- Note: This one also answers 413, even though the body is small.

Fix, tested with 5,000:

```js
app.use(express.urlencoded({ extended: false, parameterLimit: 10000 }));
```
