# Multer: default limits, tested

> Measured 2026-12-23 by running the program until it broke. multer() with memory storage and no limits option.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest text field

**1,048,576 bytes** in version 2.5.0. (1 MB)
Past that: HTTP 500 MulterError: Field value too long.

- Counted: Bytes in one non-file field.
- Setting: limits.fieldSize (1 MB)

Fix, tested with 5,242,880:

```js
multer({ limits: { fieldSize: 10 * 1024 * 1024 } })
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Longest field name

**16,340 characters** in version 2.5.0. (about 16 KB)
Past that: HTTP 500 Error: Malformed part header.

- Counted: Characters in one field name.

## Largest file

**No limit found up to 134,217,728 bytes** in version 2.5.0.

- Counted: Bytes in one uploaded file.
- Note: Multer has no limit for files until you set limits.fileSize, so anyone can send huge ones. The error "File too large" (LIMIT_FILE_SIZE) means that the app has set one.
