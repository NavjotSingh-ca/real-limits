# Formidable: default limits, tested

> Measured 2026-12-23 by running the program until it broke. formidable({}).
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest file

**209,715,200 bytes** in version 3.5.4. (200 MB)
Past that: HTTP 413 {"error":"options.maxTotalFileSize (209715200 bytes) exceeded, received 209715201 bytes of file data"}.

- Counted: Bytes in one uploaded file.
- Setting: maxFileSize and maxTotalFileSize (200 MB)

Fix, tested with 262,144,000:

```js
formidable({ maxFileSize: 500 * 1024 * 1024, maxTotalFileSize: 500 * 1024 * 1024 })
```

Before you use it: Files are written to disk while they arrive, so large ones can fill it.

## All text fields together

**20,971,520 bytes** in version 3.5.4. (20 MB)
Past that: HTTP 413 {"error":"options.maxFieldsSize (20971520 bytes) exceeded, received 20971521 bytes of field data"}.

- Counted: Bytes in all non-file fields.
- Setting: maxFieldsSize (20 MB)

Fix, tested with 31,457,280:

```js
formidable({ maxFieldsSize: 50 * 1024 * 1024 })
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Form fields

**1,000 fields** in version 3.5.4.
Past that: HTTP 413 {"error":"options.maxFields (1000) exceeded"}.

- Counted: Fields in one form.
- Setting: maxFields (1000)

Fix, tested with 5,000:

```js
formidable({ maxFields: 10000 })
```

Before you use it: More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.
