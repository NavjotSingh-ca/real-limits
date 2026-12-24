# Bottle: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Served by Waitress.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**102,400 bytes** in version 0.13.5. (100 KB)
Past that: HTTP 413 Content Too Large.

- Counted: Bytes in the whole JSON body.
- Setting: BaseRequest.MEMFILE_MAX (102400)

Fix, tested with 5,242,880:

```python
bottle.BaseRequest.MEMFILE_MAX = 10 * 1024 * 1024
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.

## Largest form body (urlencoded)

**102,400 bytes** in version 0.13.5. (100 KB)
Past that: HTTP 413 Content Too Large.

- Counted: Bytes in the whole form body.
- Setting: BaseRequest.MEMFILE_MAX (102400)

Fix, tested with 5,242,880:

```python
bottle.BaseRequest.MEMFILE_MAX = 10 * 1024 * 1024
```

Before you use it: The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
