# Hono: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Served by @hono/node-server. No body limit middleware.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**No limit found up to 134,217,728 bytes** in version 5.0.5.

- Counted: Bytes in the whole JSON body.
- Versions: 5.0.5 (npm): no limit up to 134,217,728; 5.0.4 (npm): no limit up to 134,217,728
- Note: There is no limit until you add the bodyLimit middleware, so anyone can send a huge body.

## Largest text field in a multipart form

**No limit found up to 134,217,728 bytes** in version 5.0.5.

- Counted: Bytes in one non-file field.
- Versions: 5.0.5 (npm): no limit up to 134,217,728; 5.0.4 (npm): no limit up to 134,217,728
- Note: There is no limit until you add the bodyLimit middleware.
