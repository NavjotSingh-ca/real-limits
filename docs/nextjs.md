# Next.js: default limits, tested

> Measured 2026-12-24 by running the program until it broke. A production build served with next start.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body in a Pages API route

**1,048,576 bytes** in version 16.5.3. (1 MB)
Past that: HTTP 413 Body exceeded 1mb limit.

- Counted: Bytes in the whole JSON body.
- Setting: export const config = { api: { bodyParser: { sizeLimit } } }

## Largest JSON body in an App Router route handler

**No limit found up to 134,217,728 bytes** in version 16.5.3.

- Counted: Bytes in the whole JSON body.
- Note: Route handlers have no limit of their own here. A hosting platform may add one.

## Largest Server Action body

**1,048,576 bytes** in version 16.5.3. (1 MB)
Past that: HTTP 500.

- Counted: Bytes in the whole request body.
- Setting: serverActions.bodySizeLimit ('1mb')
