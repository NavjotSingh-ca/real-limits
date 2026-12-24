# Quart: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Served by Uvicorn.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**16,777,216 bytes** in version 0.23.1. (16 MB)
Past that: HTTP 413 Request Entity Too Large.

- Counted: Bytes in the whole JSON body.
- Setting: MAX_CONTENT_LENGTH (16 MB)

Fix, tested with 31,457,280:

```python
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
