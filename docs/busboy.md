# Busboy: default limits, tested

> Measured 2026-12-24 by running the program until it broke. busboy() with only headers.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest text field

**1,048,576 bytes** in version 1.6.0. (1 MB)
Past that: No error. The app saw 1048576 of 1048577. Only info.valueTruncated says so. **This one is silent.**

- Counted: Bytes in one non-file field.
- Setting: limits.fieldSize (1 MB)
- Note: Multer, which is built on Busboy, answers with an error instead.

Fix, tested with 5,242,880:

```js
busboy({ headers: req.headers, limits: { fieldSize: 10 * 1024 * 1024 } })
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Longest field name

**16,340 characters** in version 1.6.0. (about 16 KB)
Past that: HTTP 400 Malformed part header.

- Counted: Characters in one field name.
