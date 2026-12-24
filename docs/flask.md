# Flask: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Served by Waitress. No config set.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**No limit found up to 134,217,728 bytes** in version 3.1.3.

- Counted: Bytes in the whole JSON body.
- Setting: MAX_CONTENT_LENGTH (none)
- Note: Flask has no limit until you set MAX_CONTENT_LENGTH, so anyone can send you a huge body.

## Largest form body (urlencoded)

**No limit found up to 134,217,728 bytes** in version 3.1.3.

- Counted: Bytes in the whole form body.

## Parts in a multipart form

**1,000 parts** in version 3.1.3.
Past that: HTTP 413 Request Entity Too Large.

- Counted: Fields in one multipart form.
- Setting: MAX_FORM_PARTS (1000)

Fix, tested with 5,000:

```python
app.config['MAX_FORM_PARTS'] = 10000
```

Before you use it: More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest text field in a multipart form

**500,000 bytes** in version 3.1.3. (about 488.3 KB)
Past that: HTTP 413 Request Entity Too Large.

- Counted: Bytes in one non-file field.
- Setting: MAX_FORM_MEMORY_SIZE (500000)

Fix, tested with 5,242,880:

```python
app.config['MAX_FORM_MEMORY_SIZE'] = 10 * 1024 * 1024
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
