# Memcached: default limits, tested

> Measured 2026-12-24 by running the program until it broke. No options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest value

**1,048,516 bytes** in version 1.6.24. (about 1023.9 KB)
Past that: SERVER_ERROR object too large for cache.

- Counted: Bytes in one value, with a 1 letter key.
- Setting: -I (1m)

Fix, tested with 5,242,880:

```sh
memcached -I 8m
```

Before you use it: All items together still have only the memory from -m, 64 MB by default, so raise that too.

## Longest key

**250 bytes** in version 1.6.24.
Past that: CLIENT_ERROR bad command line format ERROR.

- Counted: Bytes in one key.

## Longest expiry time in seconds

**2,592,000 seconds** in version 1.6.24. (30 days)
Past that: No error. Answers STORED, but the item is already gone when you read it. **This one is silent.**

- Counted: Seconds given as the expiry. Larger numbers are read as a calendar date.
- Note: 2,592,000 is 30 days. One second more is read as a date in January 1970, so the item expires at once. Memcached still answers STORED.

Fix, tested with 5,184,000:

```python
expires = int(time.time()) + 60 * 86400  # past 30 days, send a date instead of a number of seconds
```

Before you use it: The clocks of both computers must be right.
